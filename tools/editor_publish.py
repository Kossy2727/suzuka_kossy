"""Review, synchronize and publish only an explicitly reviewed settings snapshot."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from urllib.error import HTTPError, URLError

from build import read, render
from editor_store import DeskError, Drafts, FILES, atomic_write, encoded, fingerprint, publishable, validate

REPO = "Kossy2727/suzuka_kossy"
PUBLIC = "https://kossy2727.github.io/suzuka_kossy/"
API = f"https://api.github.com/repos/{REPO}/actions"
ALLOWED_REMOTES = {f"https://github.com/{REPO}", f"git@github.com:{REPO}", f"ssh://git@github.com/{REPO}"}
PREPARED_REF = "refs/suzuka-admin/prepared"


def find_git():
    if os.name == "nt":
        for base in (Path(os.getenv("LOCALAPPDATA",".")) / "Programs", Path(os.getenv("ProgramFiles","."))):
            candidate = base / "Git/cmd/git.exe"
            if candidate.is_file():
                return str(candidate)
    found = shutil.which("git")
    if not found:
        raise DeskError("Git for Windows が見つかりません。インストール後に管理室を開き直してください。")
    return found


def request(url, *, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent":"suzuka-kossy-local-editor","Cache-Control":"no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=20) as result:
            return result.read() if raw else json.load(result)
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        raise DeskError("GitHubの配信結果を取得できません。接続・APIの利用制限を確認し「配信結果を再確認」を押してください。") from exc


class Publisher:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.git_bin = find_git()
        self.drafts = Drafts(self.root)
        self.receipt = self.drafts.folder / "publication.json"

    def git(self, *args, cwd=None, timeout=120):
        opts = dict(cwd=cwd or self.root, capture_output=True, encoding="utf-8", errors="replace",
                    env={**os.environ, "GIT_TERMINAL_PROMPT":"0", "LC_ALL":"C"},
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            result = subprocess.run([self.git_bin, *args], timeout=timeout, **opts)
        except subprocess.TimeoutExpired as exc:
            raise DeskError("Gitの応答がありません。ネット接続と、背面のGitHub認証画面を確認してください。") from exc
        if result.returncode:
            error = result.stderr.lower()
            if any(word in error for word in ("authentication","permission","credentials","username","password","403")):
                raise DeskError("GitHub認証または書き込み権限を確認してください。Git Credential Managerの認証画面で許可されたアカウントを選んでください。")
            if "non-fast-forward" in error or "fetch first" in error or "rejected" in error:
                raise DeskError("GitHub側に別の更新、またはブランチへの書き込み制限があります。送信を停止しました。")
            if any(word in error for word in ("resolve host","connect","timed out","network")):
                raise DeskError("GitHubへ接続できません。ネット接続を確認してください。")
            raise DeskError(f"Gitの {args[0]} に失敗しました。作業中の変更、ブランチ、Gitの認証設定を確認してください。")
        return result.stdout.strip()

    def head(self):
        return self.git("rev-parse","HEAD")

    def clean(self):
        if Path(self.git("rev-parse","--show-toplevel")).resolve() != self.root or self.git("branch","--show-current") != "main":
            raise DeskError("正式な制作フォルダの main ブランチで開いてください。")
        for flags in ([],["--push"]):
            urls = self.git("remote","get-url",*flags,"--all","origin").splitlines()
            if len(urls) != 1 or urls[0].removesuffix(".git") not in ALLOWED_REMOTES:
                raise DeskError("origin の取得先・送信先が正式なGitHubリポジトリと一致しません。")
        for marker in ("MERGE_HEAD","CHERRY_PICK_HEAD","REVERT_HEAD","rebase-apply","rebase-merge","BISECT_START"):
            git_path = Path(self.git("rev-parse","--git-path",marker))
            if (self.root/git_path).exists():
                raise DeskError("Gitで進行中の操作があります。解決するまで同期・公開を停止します。")
        if self.git("status","--porcelain=v1","--untracked-files=all"):
            raise DeskError("制作フォルダに未コミット・ステージ済み・未追跡のファイルがあります。Gitの差分を確認してください。下書きは保持しています。")

    def remote(self):
        self.git("fetch","--no-tags","origin","refs/heads/main:refs/remotes/origin/main")
        return self.git("rev-parse","refs/remotes/origin/main")

    def ready(self, revision):
        self.clean()
        head = self.head()
        self.drafts.check_revision(head, revision)
        remote = self.remote()
        if remote != head and not self.prepared(head, remote):
            raise DeskError("GitHubとローカルの main が異なります。下書きを退避し、最新版を取得して差分を確認してください。")
        draft = self.drafts.load()
        if draft and (draft["base"] != head or draft["source"] != fingerprint(self.drafts.source())):
            raise DeskError("現在の制作版を基準に下書きを保存してください。")
        for name in FILES:
            if self.git("rev-parse",head+":"+name) != self.git("hash-object",name):
                raise DeskError("制作フォルダの設定とGitの基準が一致しません。差分を確認してください。")
        return head, remote

    def prepared(self, head, remote):
        marked = self.git("for-each-ref","--format=%(objectname)",PREPARED_REF)
        return marked == head and self.git("show","-s","--format=%P",head) == remote

    def sync(self, revision):
        self.clean()
        head = self.head()
        self.drafts.check_revision(head, revision)
        target = self.remote()
        if target == head:
            return "すでにGitHubの最新版です。"
        if self.prepared(head, target):
            return "初回の年譜機能の更新が公開待ちです。「公開内容を確認」で差分を確認できます。"
        if self.drafts.load():
            raise DeskError("保存した下書きがあります。退避してから同期し、新しい制作版と見比べてください。")
        if self.git("merge-base",head,target) != head:
            raise DeskError("未公開のコミットまたは分岐があります。Gitの履歴を確認してください。")
        self.clean()
        self.drafts.check_revision(self.head(), revision)
        self.drafts.backup("同期前",head)
        self.git("merge","--ff-only",target)
        return "最新版を取得しました。管理室のプログラム更新も使用するには、終了してショートカットで開き直してください。"

    def review(self, revision):
        head, remote = self.ready(revision)
        draft = self.drafts.load()
        data = draft["data"] if draft else self.drafts.source()
        validate(self.root,data)
        settings = self.drafts.changes(publishable(data))
        changes = dict(settings)
        if head != remote:
            changes = {"更新の差分": self.git("diff",remote,head,"--"), **settings}
        if not changes:
            raise DeskError("公開する変更がありません。非表示の行事は下書きに保存されています。")
        return {"diff":changes,"settings":list(settings),"base":head,"remote":remote,
                "confirmation":fingerprint([head,remote,revision,changes])}

    def write_receipt(self, record):
        atomic_write(self.receipt, encoded(record))

    def pending(self):
        return read(self.receipt) if self.receipt.exists() else None

    def verify_candidate(self, folder):
        proc = subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-v"],
                              cwd=folder,capture_output=True,timeout=240,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if proc.returncode:
            raise DeskError("既存の自動テストに失敗しました。送信していません。制作フォルダで tests を確認してください。")

    def publish(self, revision, confirmation, progress):
        review = self.review(revision)
        if review["confirmation"] != confirmation:
            raise DeskError("確認した差分が変わりました。もう一度、公開内容を確認してください。")
        head = review["base"]
        draft = self.drafts.load()
        data = publishable(draft["data"] if draft else self.drafts.source())
        names = sorted(review["settings"])
        if not set(names) <= set(FILES):
            raise DeskError("確認対象外のファイルがあります。")
        self.drafts.backup("公開前",head)
        progress("公開候補を分離して検証しています。")
        with tempfile.TemporaryDirectory() as tmp:
            candidate = Path(tmp)/"candidate"
            self.git("worktree","add","--quiet","--detach",str(candidate),head)
            try:
                for name in names:
                    (candidate/name).write_bytes(encoded(data[Path(name).stem]))
                self.verify_candidate(candidate)
                built = Path(tmp)/"built"
                render(candidate,built,data)
                verified_pages = ("index.html","modules/years/index.html")
                hashes = {page:hashlib.sha256((built/page).read_bytes()).hexdigest()
                          for page in verified_pages if (built/page).is_file()}
                if sorted(self.git("diff","--name-only",cwd=candidate).splitlines()) != names:
                    raise DeskError("公開候補の変更ファイルが確認内容と異なります。")
                for name in names:
                    if (candidate/name).read_bytes() != encoded(data[Path(name).stem]):
                        raise DeskError("テスト後に設定が変わったため停止しました。")
                reviewed = {name:self.git("hash-object",name,cwd=candidate) for name in names}
                if names:
                    self.git("-c","user.name=卒業記念サイト管理室","-c","user.email=archive-editor@localhost",
                             "commit","--only","-m","管理室で確認した設定を更新","--",*names,cwd=candidate)
                sha = self.git("rev-parse","HEAD",cwd=candidate)
                if sorted(self.git("diff","--name-only",head,sha,cwd=candidate).splitlines()) != names:
                    raise DeskError("コミットに確認対象外の差分があります。")
                for name in names:
                    if self.git("rev-parse",sha+":"+name,cwd=candidate) != reviewed[name]:
                        raise DeskError("コミットされた設定が確認内容と異なります。")
                if self.ready(revision) != (head, review["remote"]):
                    raise DeskError("公開の基準が変わったため停止しました。")
                self.git("update-ref","refs/suzuka-admin/releases/"+sha,sha)
                record = {"sha":sha,"base":head,"remote":review["remote"],
                          "draft":fingerprint(draft),"pages":hashes,"complete":False}
                self.write_receipt(record)
                progress("GitHubへ送信しています。初回は認証画面を確認してください。")
                self.git("push","origin",sha+":refs/heads/main",timeout=240)
            finally:
                self.git("worktree","remove","--force",str(candidate))
        return self.check_result(progress)

    def check_result(self, progress):
        record = self.pending()
        if not record:
            raise DeskError("確認対象の公開記録がありません。")
        sha = record["sha"]
        target = self.remote()
        if target != sha:
            if target == record.get("remote",record["base"]):
                raise DeskError("この公開候補の送信は確認できません。下書きは保持されています。差分を再確認して送信できます。")
            raise DeskError("GitHubの main は別のコミットです。履歴を確認してください。")
        progress("送信済み。GitHub Actionsの配信結果を確認しています。")
        for attempt in range(24):
            listing = request(f"{API}/workflows/pages.yml/runs?branch=main&event=push&head_sha={sha}&per_page=10")
            run = next((r for r in listing["workflow_runs"] if r["head_sha"] == sha and r["head_branch"] == "main"),None)
            if run and run["status"] == "completed":
                if run["conclusion"] != "success":
                    raise DeskError("GitHub Actionsで配信が完了しませんでした。実行記録を確認し、修正または再実行してから配信結果を再確認してください。 "+run["html_url"])
                jobs = request(f"{API}/runs/{run['id']}/attempts/{run['run_attempt']}/jobs")
                if not any(j["name"] == "deploy" and j["conclusion"] == "success" for j in jobs["jobs"]):
                    raise DeskError("deployジョブの成功を確認できません。GitHub Actionsを確認してください。")
                pages = record["pages"] if "pages" in record else {"index.html":record["html"]}
                if all(hashlib.sha256(request(PUBLIC+page+"?release="+sha,raw=True)).hexdigest() == digest
                       for page,digest in pages.items()):
                    self.clean()
                    if self.remote() != sha:
                        raise DeskError("確認中にGitHubが更新されました。最新版を確認してください。")
                    if self.head() not in (sha,record["base"]):
                        raise DeskError("配信後に制作フォルダの履歴が変わりました。下書きを保持して停止します。")
                    if self.head() != sha:
                        self.git("merge","--ff-only",sha)
                    draft = self.drafts.load()
                    if draft and fingerprint(draft) == record["draft"]:
                        self.drafts.retain_private(draft["data"])
                        self.drafts.draft.unlink(missing_ok=True)
                    record.update(complete=True,run=run["html_url"])
                    self.write_receipt(record)
                    return "本番公開が完了しました。Actionsの成功と公開ページの内容を確認しました。"
            if attempt < 23:
                time.sleep(12)
        raise DeskError("配信結果はまだ確認できていません。しばらく待って「配信結果を再確認」を押してください。")
