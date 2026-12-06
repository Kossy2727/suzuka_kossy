"""Local comparison fixture. Run alongside tools/serve.py for pixel comparison."""
import sys
import tempfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import copytree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from build import configuration, render

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        for name in ("site","modules","config","media"):
            if (ROOT / name).exists():
                copytree(ROOT / name,tmp / "source" / name)
        extra = tmp / "source/modules/probe"
        extra.mkdir()
        (extra/"index.html").write_text('<meta name="robots" content="noindex"><title>Test</title>Test',encoding="utf-8")
        (extra/"publish.json").write_text('["index.html"]')
        data = configuration()
        data["modules"].append(dict(id="probe",title="Test",subtitle="",label="",order=99999,
                                    visible=True,page="index.html",inline="",image=""))
        render(tmp/"source",tmp/"public/suzuka_kossy",data)
        port = int(sys.argv[1]) if len(sys.argv) > 1 else 8028
        with ThreadingHTTPServer(("127.0.0.1",port),partial(SimpleHTTPRequestHandler,directory=tmp/"public")) as server:
            print(f"Comparison preview on port {port}",flush=True)
            server.serve_forever()
