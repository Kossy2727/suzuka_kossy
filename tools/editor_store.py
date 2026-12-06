"""Atomic local drafts. Only the three configured documents are publishable."""
import difflib
import hashlib
import json
import os
import re
import tempfile
import uuid
from datetime import datetime
from pathlib import Path

from build import KEYS, configuration, read, render

FILES = tuple(f"config/{key}.json" for key in KEYS)


class DeskError(Exception):
    """A reason suitable for the local operator."""


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def fingerprint(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def restore_changes(base, saved, current, field="設定"):
    if saved == base:
        return current
    if current == base or saved == current:
        return saved
    if all(isinstance(v,dict) for v in (base,saved,current)) and base.keys() == saved.keys() == current.keys():
        return {key:restore_changes(base[key],saved[key],current[key],field+"."+key) for key in base}
    raise DeskError(field+" はバックアップと制作版の両方で変更されています。自動復元を停止しました。バックアップの内容を確認し、必要な変更を入力してください。")


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def validate(root, data):
    if not isinstance(data, dict) or set(data) != set(KEYS):
        raise DeskError("設定には site・modules・updates の3項目が必要です。")
    if not isinstance(data["site"], dict) or not all(isinstance(data[key], list) for key in ("modules","updates")):
        raise DeskError("設定の形式を確認してください。")
    if type(data["site"].get("motion")) is not bool:
        raise DeskError("動きの設定にはオン・オフを指定してください。")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            render(root, Path(tmp), data)
    except (AttributeError, TypeError, ValueError, KeyError, OSError) as exc:
        raise DeskError("設定を検証できません。項目・値・素材の場所を確認してください。 " + str(exc)) from exc


class Drafts:
    def __init__(self, root):
        self.root = root
        self.folder = root / ".local-admin"
        self.draft = self.folder / "draft.json"
        self.backups = self.folder / "backups"

    def source(self):
        return configuration(self.root)

    def load(self):
        return read(self.draft) if self.draft.is_file() else None

    def revision(self, head):
        return fingerprint([head, self.source(), self.load()])

    def check_revision(self, head, revision):
        if revision != self.revision(head):
            raise DeskError("別の画面または制作作業で内容が変わりました。入力中の設定を書き出し、再読み込みして差分を確認してください。")

    def backup(self, reason, head):
        ident = datetime.now().strftime("%Y%m%d-%H%M%S-%f") + "-" + uuid.uuid4().hex[:8]
        atomic_write(self.backups / (ident + ".json"), encoded({
            "reason":reason, "head":head, "source":self.source(), "draft":self.load()
        }))
        return ident

    def list_backups(self):
        return sorted((p.stem for p in self.backups.glob("*.json")), reverse=True)

    def save(self, head, revision, data, reason="下書き保存"):
        self.check_revision(head, revision)
        old = self.load()
        source = self.source()
        if old and (old["base"] != head or old["source"] != fingerprint(source)):
            raise DeskError("下書きの基準と制作版が異なります。下書きを書き出すか退避し、最新版と見比べてください。")
        validate(self.root, data)
        self.backup(reason, head)
        atomic_write(self.draft, encoded({"base":head,"source":fingerprint(source),"baseline":source,"data":data}))

    def restore(self, head, revision, ident):
        if not isinstance(ident,str) or not re.fullmatch(r"\d{8}-\d{6}-\d{6}-[0-9a-f]{8}", ident):
            raise DeskError("バックアップを選んでください。")
        saved = read(self.backups / (ident + ".json"))
        data = saved["draft"]["data"] if saved["draft"] else saved["source"]
        if saved["draft"] and saved["draft"]["base"] != head:
            data = restore_changes(saved["draft"]["baseline"], data, self.source())
        self.save(head, revision, data, reason="復元前")

    def discard(self, head, revision):
        self.check_revision(head, revision)
        self.backup("下書きの退避", head)
        self.draft.unlink(missing_ok=True)

    def changes(self):
        draft = self.load()
        if not draft:
            raise DeskError("まず下書きを保存してください。")
        source = self.source()
        changes = {}
        for key in KEYS:
            if source[key] != draft["data"][key]:
                name = f"config/{key}.json"
                old = (self.root / name).read_text(encoding="utf-8-sig").splitlines(keepends=True)
                new = encoded(draft["data"][key]).decode().splitlines(keepends=True)
                changes[name] = "".join(difflib.unified_diff(old,new,"制作版/"+name,"下書き/"+name))
        if not changes:
            raise DeskError("保存した下書きと制作版は同じ内容です。")
        return changes
