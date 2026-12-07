"""Windows shortcut entry point. Serves the editor and the preview on separate origins."""
import argparse
import contextlib
import ctypes
import hmac
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import urllib.request
import uuid
import webbrowser
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from build import ROOT, render
from editor_publish import Publisher
from editor_store import DeskError, fingerprint
from timeline import distinct_json, validate_events
from serve import PREFIX, PreviewHandler, prepare

PORT = 8137
URL = f"http://127.0.0.1:{PORT}"
IDENTITY = fingerprint(["suzuka-local-desk", str(ROOT.resolve())])


@contextlib.contextmanager
def single_instance(folder):
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/"instance.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as exc:
            raise DeskError("この制作フォルダの管理室は起動中です。数秒待ってもう一度開いてください。") from exc
        yield


def explain(exc):
    if isinstance(exc, DeskError):
        return str(exc)
    if isinstance(exc, subprocess.TimeoutExpired):
        return "検証が制限時間を超えました。公開状況を確認してください。"
    if isinstance(exc, OSError):
        return "ファイルまたは通信の処理に失敗しました。空き容量、書き込み権限、ネット接続を確認してください。"
    return "設定や処理結果の形式を確認できませんでした。管理室を開き直し、下書きとGitの状態を確認してください。"


class ReadOnlyPreview(PreviewHandler):
    def do_POST(self):
        self.send_error(405)

    def log_message(self,*args):
        pass


class LocalServer(ThreadingHTTPServer):
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket,"SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()


class Desk:
    def __init__(self, root, temporary, preview_url):
        self.root = root
        self.temporary = temporary
        self.preview_url = preview_url
        self.publisher = Publisher(root)
        self.drafts = self.publisher.drafts
        self.token = secrets.token_urlsafe(32)
        self.lock = threading.Lock()
        self.job = {"busy":False,"message":"","ok":False}
        self.confirmation = None

    def preview(self, data):
        part = "/draft/"+uuid.uuid4().hex+PREFIX
        render(self.root, self.temporary/part.strip("/"), data)
        return self.preview_url+part

    def state(self):
        head = self.publisher.head()
        source = self.drafts.source()
        saved = self.drafts.load()
        data = saved["data"] if saved else source
        receipt = self.publisher.pending()
        return {"token":self.token,"root":str(self.root),"head":head,"data":data,
                "baseUrl":self.preview(source),"lab":self.preview_url+PREFIX+"dev/lab.html",
                "draftUrl":self.preview(data) if saved else None,"saved":bool(saved),
                "revision":fingerprint([head,source,saved]),"backups":self.drafts.list_backups(),
                "pending":bool(receipt and not receipt["complete"]), "job":self.job}

    def start_job(self, function):
        self.job = {"busy":True,"message":"準備しています。","ok":False}
        def report(message):
            self.job = {"busy":True,"message":message,"ok":False}
        def worker():
            try:
                message = function(report)
                result = {"busy":False,"message":message,"ok":True}
            except Exception as exc:
                result = {"busy":False,"message":explain(exc),"ok":False}
            with self.lock:
                self.job = result
        threading.Thread(target=worker,daemon=True).start()
        return {"started":True}

    def action(self, name, payload):
        if self.job["busy"]:
            raise DeskError("公開処理中です。完了または停止の結果を待ってください。")
        rev = payload.get("revision")
        if name == "preview":
            return {"url":self.preview(payload["data"])}
        if name == "event-import":
            try:
                added = distinct_json(payload["json"])
                validate_events(added)
                validate_events(payload["existing"] + added)
            except (ValueError, TypeError) as exc:
                raise DeskError("一括登録を中止しました。 "+str(exc)) from exc
            return {"added":added}
        if name == "review":
            result = self.publisher.review(rev)
            self.confirmation = result["confirmation"]
            return result
        if name == "publish":
            token = payload.get("confirmation")
            if not self.confirmation or self.confirmation != token:
                raise DeskError("もう一度公開差分を確認してください。")
            self.confirmation = None
            return self.start_job(lambda report:self.publisher.publish(rev,token,report))
        if name == "recheck":
            return self.start_job(self.publisher.check_result)
        self.confirmation = None
        if name == "save":
            self.drafts.save(self.publisher.head(),rev,payload["data"])
            message = "下書きを保存しました。"
        elif name == "discard":
            self.drafts.discard(self.publisher.head(),rev)
            message = "下書きをバックアップに退避しました。"
        elif name == "restore":
            self.drafts.restore(self.publisher.head(),rev,payload["id"])
            message = "選んだバックアップを下書きに復元しました。"
        elif name == "sync":
            message = self.publisher.sync(rev)
        else:
            raise DeskError("この操作には対応していません。")
        return {"state":self.state(),"message":message}


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    @property
    def desk(self):
        return self.server.desk

    def send(self, code, body, kind="application/json; charset=utf-8"):
        if not isinstance(body,bytes):
            body = json.dumps(body,ensure_ascii=False).encode()
        self.send_response(code)
        for key,value in {
            "Content-Type":kind,"Content-Length":str(len(body)),"Cache-Control":"no-store",
            "X-Frame-Options":"DENY","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer",
            "Content-Security-Policy":f"default-src 'self'; frame-src {self.desk.preview_url}; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"
        }.items():
            self.send_header(key,value)
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

    def do_GET(self):
        if not self.allowed():
            return self.send(403,{"error":"接続元を確認してください。"})
        p = self.path
        try:
            if p == "/identity":
                return self.send(200,{"id":IDENTITY})
            if p == "/job":
                return self.send(200,self.desk.job)
            if p == "/state":
                with self.desk.lock:
                    return self.send(200,self.desk.state())
            dev = self.desk.root/"dev"
            if p in ("/","/editor.html"):
                html = (dev/"editor.html").read_text(encoding="utf-8")
                html = html.replace('src="editor.js"', 'src="manager.js"></script><script defer src="timeline-editor.js"></script><script defer src="editor.js"')
                html = html.replace("<!--年譜編集-->",(dev/"timeline-editor.html").read_text(encoding="utf-8"))
                html = html.replace("<!--管理操作-->",(dev/"desk-controls.html").read_text(encoding="utf-8"))
                html = html.replace('src="../"','src="about:blank"')
                html = html.replace('下書きをプレビューし、使いたい設定を書き出して config フォルダに保存してください。','編集内容を下書きに保存し、差分を確認して公開します。')
                return self.send(200,html.encode(),"text/html; charset=utf-8")
            if p == "/timeline-template.json":
                return self.send(200,(dev/p[1:]).read_bytes())
            if p in ("/editor.js","/manager.js","/editor.css","/timeline-editor.js"):
                kind = "text/css" if p.endswith(".css") else "text/javascript"
                return self.send(200,(dev/p[1:]).read_bytes(),kind+"; charset=utf-8")
            self.send(404,{"error":"ページがありません。"})
        except Exception as exc:
            self.send(400,{"error":explain(exc)})

    def do_POST(self):
        origin = f"http://127.0.0.1:{self.server.server_port}"
        if (not self.allowed() or self.headers.get("Origin") != origin or
                not hmac.compare_digest(self.headers.get("X-Desk-Session","").encode(),self.desk.token.encode()) or
                self.headers.get_content_type() != "application/json"):
            return self.send(403,{"error":"管理室を開き直してください。操作元を確認できません。"})
        try:
            length = int(self.headers.get("Content-Length",0))
            if not 0 < length <= 500000:
                return self.send(413,{"error":"設定ファイルが大きすぎるか空です。"})
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload,dict):
                raise DeskError("設定の形式が正しくありません。")
            with self.desk.lock:
                if self.path == "/stop" and not self.desk.job["busy"]:
                    self.send(200,{"message":"管理室を終了しました。"})
                    threading.Thread(target=self.server.shutdown,daemon=True).start()
                    return
                result = self.desk.action(self.path[1:],payload)
            self.send(200,result)
        except Exception as exc:
            self.send(409 if isinstance(exc,DeskError) else 400,{"error":explain(exc)})


def launch(open_browser):
    try:
        with urllib.request.urlopen(URL+"/identity",timeout=1) as response:
            existing = json.load(response)
    except (OSError, ValueError):
        existing = None
    if existing and existing.get("id") == IDENTITY:
        if open_browser:
            webbrowser.open(URL+"/")
        return
    with single_instance(ROOT/".local-admin"), tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        prepare(base)
        with LocalServer(("127.0.0.1",0),partial(ReadOnlyPreview,directory=tmp)) as preview:
            with LocalServer(("127.0.0.1",PORT),Handler) as admin:
                admin.desk = Desk(ROOT,base,f"http://127.0.0.1:{preview.server_port}")
                threading.Thread(target=preview.serve_forever,daemon=True).start()
                if open_browser:
                    webbrowser.open(URL+"/")
                try:
                    admin.serve_forever()
                finally:
                    preview.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--open",action="store_true")
    args = parser.parse_args()
    try:
        launch(args.open)
    except Exception as exc:
        message = explain(exc)
        if isinstance(exc,OSError) and getattr(exc,"winerror",0) in (10013,10048):
            message = f"ポート {PORT} を別のアプリが使用しています。別の管理室が開いていないか確認してください。"
        if not sys.stderr and os.name == "nt":
            ctypes.windll.user32.MessageBoxW(0,message,"卒業記念サイト管理室",0x10)
        else:
            print(message,file=sys.stderr)
        sys.exit(1)
