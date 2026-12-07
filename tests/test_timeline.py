import copy
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from build import configuration, render
from editor_store import publishable
from timeline import distinct_json, validate_events


class TimelineTests(unittest.TestCase):
    def test_empty_release_and_preview_visibility(self):
        data = configuration()
        self.assertTrue(all(row["visible"] for row in data["events"]))
        data["events"] = [
            {"id":"test-unknown","year":2021,"title":"日付なしの試験","visible":True},
            {"id":"test-private","year":2021,"start":"2021-08","title":"LOCAL_ONLY_TEST","visible":False},
            {"id":"test-range","year":2021,"start":"2022-03-15","end":"2022-03-16",
             "title":"複数日の試験","visible":True,"articles":[
                 {"url":"https://example.invalid/article","published":"2022-04-02"}]},
            {"id":"test-month","year":2021,"start":"2021-09","title":"月単位の試験","visible":True},
        ]
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder)
            render(ROOT,dest,data)
            page = (dest/"modules/years/index.html").read_text(encoding="utf8")
            self.assertNotIn("LOCAL_ONLY_TEST",page)
            self.assertFalse(any(dest.rglob("events.json")))
            self.assertLess(page.index("月単位の試験"), page.index("複数日の試験"))
            self.assertLess(page.index("複数日の試験"), page.index("日付なしの試験"))
            self.assertIn('datetime="2021-09"',page)
            self.assertNotIn('datetime="2021-09-01"',page)
            self.assertIn('記事掲載日　<time datetime="2022-04-02">',page)
        self.assertNotIn("test-private",{row["id"] for row in publishable(data)["events"]})

    def test_rejects_duplicates_and_invalid_fields(self):
        row = {"id":"check","year":2023,"start":"2023-05","title":"Test","visible":False}
        validate_events([row])
        for invalid in [
            [row,row], [row,{**row,"id":"other"}], [{**row,"start":"2023-02"}],
            [{**row,"start":"2023-05-32"}], [{**row,"end":"2023-04-12"}],
            [{**row,"articles":[{"url":"javascript:example"}]}],
            [{**row,"visible":"false"}],
        ]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    validate_events(invalid)
        with self.assertRaises(ValueError):
            distinct_json('[{"title":"a","title":"b"}]')

    def test_title_order_and_visibility_preserve_stable_paths(self):
        data = copy.deepcopy(configuration())
        row = next(row for row in data["modules"] if row["id"]=="school-days")
        row.update(title="名前を変更",subtitle="説明",order=1)
        next(row for row in data["modules"] if row["id"]=="sounds")["visible"] = False
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder)
            render(ROOT,dest,data)
            top = (dest/"index.html").read_text(encoding="utf8")
            self.assertLess(top.index('id="school-days"'),top.index('id="years"'))
            self.assertIn("名前を変更",(dest/"modules/school-days/index.html").read_text(encoding="utf8"))
            self.assertFalse((dest/"modules/sounds").exists())
