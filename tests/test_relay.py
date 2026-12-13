import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from build_relay import build


class RelayPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.robots = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == 'a':
            self.links.append(fields.get('href'))
        if tag in {'img', 'script', 'iframe'}:
            raise ValueError(f'中継ページに不要な要素があります {tag}')
        if tag == 'meta' and fields.get('name') == 'robots':
            self.robots = fields.get('content')
        if tag == 'meta' and fields.get('http-equiv', '').lower() == 'refresh':
            raise ValueError('中継ページは自動転送しません。')


class RelayTests(unittest.TestCase):
    def test_both_routes_only_include_the_relay(self):
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder) / 'dist'
            build(destination)
            files = {path.relative_to(destination).as_posix() for path in destination.rglob('*') if path.is_file()}
            self.assertEqual(files, {'.nojekyll', 'index.html', 'note/index.html'})
            root = (destination / 'index.html').read_bytes()
            self.assertEqual(root, (destination / 'note/index.html').read_bytes())
            parser = RelayPage()
            parser.feed(root.decode('utf-8'))
            self.assertIn('noindex', parser.robots.split(','))
            self.assertEqual(len(parser.links), 1)
            link = urlsplit(parser.links[0])
            self.assertEqual((link.scheme, link.netloc), ('https', 'note.com'))
            self.assertTrue(link.path.strip('/'))

    def test_existing_build_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder)
            marker = destination / 'previous.html'
            marker.write_bytes(b'existing')
            with self.assertRaises(FileExistsError):
                build(destination)
            self.assertEqual(marker.read_bytes(), b'existing')
