import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build import chapter


class ChapterTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(id="scenes", title="風景", subtitle="窓辺", inline="view.html", page="detail.html")

    def test_old_registration_without_image_or_scene(self):
        html = chapter(self.row, "modules/scenes/")
        self.assertIn('class="single-layout"', html)
        self.assertIn('href="modules/scenes/detail.html"', html)
        self.assertIn('src="modules/scenes/view.html"', html)

    def test_spread_uses_module_image_and_escapes_description(self):
        self.row.update(image="window.webp", imageAlt='窓と "机"')
        html = chapter(self.row, "modules/scenes/")
        self.assertIn('class="spread-layout"', html)
        self.assertIn('src="modules/scenes/window.webp"', html)
        self.assertIn('alt="窓と &quot;机&quot;"', html)

    def test_independent_scene_owns_the_full_width(self):
        self.row.update(scene="canvas", page="")
        html = chapter(self.row, "modules/scenes/")
        self.assertIn('class="chapter canvas"', html)
        self.assertIn('title="風景"', html)
        self.assertNotIn('class="chapter-text"', html)
        self.row.update(inline="", page="detail.html")
        with self.assertRaises(ValueError):
            chapter(self.row, "modules/scenes/")
