#!/usr/bin/env python3
"""Generate small WebP copies of site photos for responsive <img srcset>.

For every image in the source folders, writes
    img/thumbs/<slug>-480.webp  and  img/thumbs/<slug>-960.webp
(never upscaled). Existing, up-to-date thumbnails are skipped.

Usage:  python3 tools/make_thumbs.py            # default folders
        python3 tools/make_thumbs.py img/gallery  # extra folders
"""
import os
import re
import sys

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'img', 'thumbs')
SOURCES = ['img/products', 'img/services']
WIDTHS = (480, 960)
EXTS = ('.jpg', '.jpeg', '.png', '.webp')


def slug(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    return re.sub(r'[^a-z0-9]+', '-', stem.lower()).strip('-')


def thumb_path(src, width):
    """Site-relative path of a thumbnail for a site-relative source path."""
    return 'img/thumbs/%s-%d.webp' % (slug(src), width)


def srcset_attrs(src, sizes):
    """src/srcset/sizes attribute string for an <img>, or plain src if no thumbs."""
    if not os.path.exists(os.path.join(ROOT, thumb_path(src, WIDTHS[0]))):
        return 'src="%s"' % src
    srcset = ', '.join('%s %dw' % (thumb_path(src, w), w) for w in WIDTHS)
    return 'src="%s" srcset="%s" sizes="%s"' % (thumb_path(src, WIDTHS[-1]), srcset, sizes)


def make(src_abs, rel):
    im = None
    for w in WIDTHS:
        out = os.path.join(ROOT, thumb_path(rel, w))
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src_abs):
            continue
        if im is None:
            im = ImageOps.exif_transpose(Image.open(src_abs)).convert('RGB')  # drops EXIF/GPS
        t = im.copy()
        if t.width > w:
            t = t.resize((w, round(t.height * w / t.width)), Image.LANCZOS)
        t.save(out, 'WEBP', quality=78, method=6)
        print('%-60s %6.0f KB' % (os.path.relpath(out, ROOT), os.path.getsize(out) / 1024))


def main():
    os.makedirs(OUT, exist_ok=True)
    for folder in SOURCES + sys.argv[1:]:
        for name in sorted(os.listdir(os.path.join(ROOT, folder))):
            if name.lower().endswith(EXTS):
                make(os.path.join(ROOT, folder, name), '%s/%s' % (folder, name))


if __name__ == '__main__':
    main()
