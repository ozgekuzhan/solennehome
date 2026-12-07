#!/usr/bin/env python3
"""Add ?v=<content hash> to local css/js links in every page.

The host caches static files for 7 days, so without a version in the URL
visitors keep seeing an old stylesheet after a change. Run after editing
CSS/JS (build_pages.py runs it automatically).
"""
import hashlib
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
REF = re.compile(r'((?:href|src)=")((?:css|js)/[^"?]+)(?:\?v=[0-9a-f]+)?(")')


def version(path, cache={}):
    if path not in cache:
        f = ROOT / path
        cache[path] = hashlib.md5(f.read_bytes()).hexdigest()[:8] if f.exists() else None
    return cache[path]


def sub(m):
    v = version(m.group(2))
    return m.group(1) + m.group(2) + ('?v=' + v if v else '') + m.group(3)


def main():
    files = list(ROOT.glob('*.html')) + list((ROOT / 'tools' / 'partials').glob('*.html'))
    for f in files:
        s = f.read_text()
        new = REF.sub(sub, s)
        if new != s:
            f.write_text(new)


if __name__ == '__main__':
    main()
