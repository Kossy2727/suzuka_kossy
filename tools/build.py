"""Build a portable static site. Python 3.10+, standard library only."""
import json
import math
import re
import shutil
import tempfile
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from datetime import datetime, timedelta, timezone
from timeline import timeline_markup, validate_events

ROOT = Path(__file__).resolve().parents[1]
KEYS = ("site", "modules", "updates", "events")


def today():
    return datetime.now(timezone(timedelta(hours=9))).date()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def configuration(root=ROOT):
    return {key: read(root / "config" / (key + ".json")) for key in KEYS}


def local_name(value):
    if not isinstance(value, str) or not value or re.search(r"[:\\?#%\"<>|\x00-\x1f]", value):
        raise ValueError(f"ローカルパスを確認してください {value!r}")
    if any(part in ("", ".", "..") or part.startswith(".") for part in value.split("/")):
        raise ValueError(f"相対パスを確認してください {value!r}")
    return value


def bounded(number, low, high):
    if type(number) not in (int, float) or not math.isfinite(number) or not low <= number <= high:
        raise ValueError(f"設定値は {low} ～ {high} の範囲で指定してください。")
    return number


def put(folder, name, text):
    dest = folder / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8", newline="\n")


def copy_file(source, name, dest):
    local_name(name)
    target = source / name
    if not target.resolve().is_relative_to(source.resolve()) or not target.is_file():
        raise ValueError(f"素材を確認してください {target}")
    out = dest / name
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(target, out)


def fill(template, values):
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda match: values[match[1]], template)


def multiline(value):
    return "<br>".join(escape(value).splitlines())


def chapter(row, base):
    """Use the shared spread, or let an independent document compose the entire scene."""
    title = escape(row["title"])
    ident = row["id"]
    frame = ""
    if row["inline"]:
        frame = f'<iframe class="module" loading="lazy" src="{base}{escape(row["inline"])}" title="{title}"></iframe>'
    link = ""
    if row["page"]:
        link = f'<a class="textlink" href="{base}{escape(row["page"])}">{title}を開く</a>'
    layout = row.get("scene", "spread")
    if layout == "canvas" and frame:
        return f'<section class="chapter canvas" id="{ident}"><h2 class="sr-only">{title}</h2>{frame}{link}</section>'
    if layout != "spread":
        raise ValueError(f"{ident} の scene を確認してください。canvas には inline が必要です。")
    image = ""
    if row.get("image"):
        alt = escape(row.get("imageAlt", ""))
        image = f'<figure class="print"><img loading="lazy" src="{base}{escape(row["image"])}" alt="{alt}"></figure>'
    spread = "spread-layout" if image else "single-layout"
    notice = '<p>準備中</p>' if row.get("preparing") else ""
    return (f'<section class="chapter" id="{ident}"><div class="{spread}">{image}'
            f'<div class="chapter-text"><h2>{title}</h2><p class="subtitle">{escape(row["subtitle"])}</p>'
            f'{notice}{frame}{link}</div></div></section>')


def render(root, dest, data):
    site, records, updates, events = (data[key] for key in KEYS)
    validate_events(events)
    source = root / "site"
    template = (source / "index.html").read_text(encoding="utf-8")
    for field in ("name", "title", "intro", "credit", "coverAlt"):
        if not isinstance(site[field], str) or not site[field].strip():
            raise ValueError(f"{field} の文字列を入力してください。")
    for name in ["main.css", "shell.js", "exhibition.css", "exhibition.js", "embed.js", "media.js",
                 "art/mark.svg", site["cover"], site["coverSmall"]]:
        copy_file(source, name, dest)
    for base in site["storage"].values():
        parts = urlsplit(base)
        if not base.endswith("/") or not (base.startswith("./") or (parts.scheme == "https" and parts.hostname)):
            raise ValueError("保存先は ./ または https:// から始め、末尾に / を付けます。")
        if base.startswith("./") and base != "./":
            local_name(base[2:-1])
    put(dest, "storage.json", json.dumps(site["storage"], ensure_ascii=False))
    for name in read(root / "config/media-files.json"):
        copy_file(root / "media", name, dest / "media")
    seen = set()
    visible = []
    for record in records:
        ident = record["id"]
        if not re.fullmatch(r"[a-z][a-z0-9-]*", ident) or ident in seen or ident in {"archive","about","top","content","credit","menu-open","menu-dialog","credit-dialog","cover-art"}:
            raise ValueError(f"企画IDの重複または形式を確認してください {ident}")
        seen.add(ident)
        if not isinstance(record["visible"], bool):
            raise ValueError("visible には true / false を指定してください。")
        if record["visible"]:
            if not record["title"].strip() or not (record["inline"] or record["page"]):
                raise ValueError("企画にはタイトルと閲覧ファイルが必要です。")
            bounded(record["order"], -100000, 100000)
            visible.append(record)
    visible.sort(key=lambda record: record["order"])
    nav = "".join(f'<a href="#{row["id"]}">{escape(row["title"])}</a>' for row in visible)
    name = escape(site["name"])
    detail_nav = nav.replace('href="#', 'href="../../#')
    header = (source / "detail-header.html").read_text(encoding="utf-8")
    header = fill(header, {"NAME":name,"NAV":detail_nav}).replace('href="#top"','href="../../#top"').replace('href="#about"','href="../../#about"')
    header = '<a class="skip" href="#content">本文へ移動</a>' + header
    sections = []
    for row in visible:
        ident = row["id"]
        module = root / "modules" / ident
        base = "modules/" + ident + "/"
        manifest = read(module / "publish.json")
        if not isinstance(manifest, list) or len(set(manifest)) != len(manifest):
            raise ValueError(f"{ident} の publish.json を確認してください。")
        for ref in ("inline","page","image"):
            if row.get(ref) and row[ref] not in manifest:
                raise ValueError(f"{ident} の {ref} を publish.json に登録してください。")
        for path in manifest:
            copy_file(module, path, dest / base)
            if path.lower().endswith((".html",".htm")):
                file = dest / base / path
                html = file.read_text(encoding="utf-8")
                if not re.search(r'<meta\s+name=["\']robots["\']\s+content=["\']noindex\b', html, re.I):
                    raise ValueError(f"{path} に noindex を設定してください。")
                depth = len(Path(path).parts) - 1
                adjusted = header.replace('href="../../', 'href="' + "../" * depth + "../../")
                parts = {"COMMON_HEADER": adjusted, "MODULE_TITLE": escape(row["title"]),
                         "MODULE_SUBTITLE": escape(row["subtitle"])}
                if ident == "years" and "{{TIMELINE}}" in html:
                    parts["TIMELINE"] = timeline_markup(events)
                html = re.sub(r"\{\{([A-Z_]+)\}\}",
                              lambda match: parts.get(match[1], match[0]), html)
                put(dest / base, path, html)
        sections.append(chapter(row, escape(base)))
    history = []
    for entry in sorted(updates,key=lambda entry: entry["date"],reverse=True):
        day = date.fromisoformat(entry["date"])
        if day > today() or not entry["text"].strip():
            raise ValueError("更新履歴には実際の更新日と内容を入力してください。")
        history.append(f'<li><time datetime="{day}">{day:%Y.%m.%d}</time><span>{escape(entry["text"])}</span></li>')
    styles = {"pos":str(bounded(site["position"],0,100))+"%", "brightness":bounded(site["brightness"],50,150)/100,
              "title-scale":bounded(site["titleScale"],75,130)/100, "space":bounded(site["spacing"],60,150)/100}
    values = dict(NAME=name, NAV=nav, TITLE=multiline(site["title"]), INTRO=multiline(site["intro"]),
                  ALT=escape(site["coverAlt"]), COVER=escape(site["cover"]), SMALL=escape(site["coverSmall"]),
                  CREDIT=escape(site["credit"]), SECTIONS="".join(sections), UPDATES="".join(history),
                  MOTION="motion" if site["motion"] else "", STYLE=";".join(f"--{k}:{v}" for k,v in styles.items()))
    put(dest,"index.html",fill(template,values))
    put(dest,".nojekyll","")


def build():
    # Stage a complete successful build before replacing our own generated directory.
    dist = ROOT / "dist"
    if dist.exists() and (dist.is_symlink() or not (dist / ".nojekyll").is_file()):
        raise ValueError("dist が生成物と確認できません。別の場所に退避してください。")
    with tempfile.TemporaryDirectory(dir=ROOT) as stage:
        result = Path(stage) / "result"
        render(ROOT,result,configuration())
        previous = Path(stage) / "previous"
        if dist.exists():
            dist.rename(previous)
        try:
            result.rename(dist)
        except OSError:
            if previous.exists():
                previous.rename(dist)
            raise
    print("Built dist/")


if __name__ == "__main__":
    build()
