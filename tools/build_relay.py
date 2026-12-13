"""Assemble the two entry points of the static note relay."""

import argparse
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / 'relay' / 'index.html'


def build(destination):
    page = SOURCE.read_bytes()
    destination.mkdir(parents=True)
    (destination / 'note').mkdir()
    (destination / 'index.html').write_bytes(page)
    (destination / 'note' / 'index.html').write_bytes(page)
    (destination / '.nojekyll').touch()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='新規の出力フォルダ')
    args = parser.parse_args()
    try:
        build(args.destination)
    except FileExistsError:
        parser.error('出力には新しいフォルダを指定してください。')
