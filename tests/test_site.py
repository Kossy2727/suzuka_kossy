import copy
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from shutil import copytree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build import configuration, render


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls, self.ids, self.noindex = [], [], False

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if "id" in fields:
            self.ids.append(fields["id"])
        if tag == "meta" and fields.get("name") == "robots":
            self.noindex = "noindex" in fields.get("content", "")
        for name in ("href", "src", "srcset"):
            if name in fields:
                self.urls.append(fields[name])


class SiteTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.data = configuration()
        self.out = self.tmp / "public" / "suzuka_kossy"
        render(ROOT, self.out, self.data)

    def test_project_prefix_links_and_privacy(self):
        pages = {}
        for page in self.out.rglob("*.html"):
            parser = Links()
            parser.feed(page.read_text(encoding="utf-8"))
            self.assertTrue(parser.noindex, page)
            self.assertEqual(len(parser.ids), len(set(parser.ids)), page)
            pages[page.resolve()] = parser
        for page, parser in pages.items():
            for url in parser.urls:
                if url.startswith(("https://", "mailto:")):
                    continue
                self.assertFalse(url.startswith("/"), url)
                path, _, fragment = url.partition("#")
                target = (page.parent / path).resolve() if path else page
                if target.is_dir():
                    target = target / "index.html"
                self.assertTrue(target.is_relative_to(self.out.resolve()), url)
                self.assertTrue(target.is_file(), (page, url))
                if fragment:
                    self.assertIn(fragment, pages[target].ids)
        for directory in ("dev","config","tools","tests",".github","originals"):
            self.assertFalse((self.out / directory).exists())

    def test_addition_is_isolated_and_hidden_files_stay_out(self):
        source = self.tmp / "source"
        for directory in ("site","modules","config"):
            copytree(ROOT / directory, source / directory)
        if (ROOT / "media").exists():
            copytree(ROOT / "media",source / "media")
        new = source / "modules/probe"
        new.mkdir()
        fixture = '<meta name="robots" content="noindex"><h1>Probe</h1>'
        (new / "index.html").write_text(fixture,encoding="utf-8")
        (new / "publish.json").write_text('["index.html"]')
        (new / "unlisted.txt").write_text("development only")
        added = {"id":"probe","title":"Probe","label":"Test","subtitle":"","visible":True,
                 "order":-99999,"page":"index.html","inline":"","image":""}
        self.data["modules"].append(added)
        out = self.tmp / "extended"
        render(source, out, self.data)
        for file in self.out.rglob("*"):
            name = file.relative_to(self.out)
            if not file.is_file() or name == Path("index.html"):
                continue
            if file.suffix == ".html":
                # Shared navigation gains precisely the new link. The module body stays identical.
                old = file.read_text(encoding="utf-8")
                actual = (out/name).read_text(encoding="utf-8").replace('<a href="../../#probe">Probe</a>', '')
                self.assertEqual(old,actual,name)
            else:
                self.assertEqual(file.read_bytes(),(out/name).read_bytes(),name)
        self.assertFalse((out / "modules/probe/unlisted.txt").exists())
        self.assertIn('id="probe"',(out/"index.html").read_text(encoding="utf-8"))
        added["visible"] = False
        render(source,self.tmp / "hidden",self.data)
        self.assertFalse((self.tmp / "hidden/modules/probe").exists())
        self.assertEqual((self.out/"index.html").read_bytes(),(self.tmp/"hidden/index.html").read_bytes())

    def test_invalid_inputs_block_release(self):
        for change in [
                lambda data: data["modules"].extend(copy.deepcopy(data["modules"])),
                lambda data: data["site"].update(cover="../private.webp"),
                lambda data: data["updates"].append({"date":"9999-12-31","text":"future"}),
                lambda data: data["site"].update(position=999)]:
            with self.subTest(change=change):
                data = copy.deepcopy(self.data)
                change(data)
                with self.assertRaises(ValueError):
                    render(ROOT,self.tmp/"invalid",data)

    def test_history_sorted_and_text_escaped(self):
        self.data["updates"] = [{"date":"2021-04-01","text":"Older"},{"date":"2022-04-01","text":"Newer <test>"}]
        render(ROOT,self.tmp/"history",self.data)
        html = (self.tmp/"history/index.html").read_text(encoding="utf-8")
        self.assertLess(html.index("Newer &lt;test&gt;"),html.index("Older"))
        self.assertNotIn('href="#updates"',html)
