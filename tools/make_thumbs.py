#!/usr/bin/env python3
"""Generate web-sized WebP copies of site photos for responsive <img srcset>.

For every image in the source folders, writes
    img/thumbs/<slug>-480.webp, -960.webp and -1600.webp (lightbox size)
(never upscaled). Existing, up-to-date files are skipped. EXIF/GPS data is
dropped. Photos in WATERMARK_FOLDERS (our own project photos) also get the
Solenne Home wordmark in the bottom-right corner; full-size originals never
need to be published.

Usage:  python3 tools/make_thumbs.py                 # default folders
        python3 tools/make_thumbs.py img/projects/x  # extra folders (watermarked
                                                     # if under img/projects)
        python3 tools/make_thumbs.py --force         # rebuild everything
"""
import os
import re
import sys

from PIL import Image, ImageFilter, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'img', 'thumbs')
SOURCES = ['img/products', 'img/services', 'img/projects']
WATERMARK_FOLDERS = ('img/projects',)
WATERMARK = os.path.join(ROOT, 'tools', 'assets', 'watermark.png')
WIDTHS = (480, 960)          # used in srcset
LIGHTBOX = 1600              # largest copy, opened in the gallery lightbox
EXTS = ('.jpg', '.jpeg', '.png', '.webp')


def slug(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    return re.sub(r'[^a-z0-9]+', '-', stem.lower()).strip('-')


def thumb_path(src, width):
    """Site-relative path of a resized copy for a site-relative source path."""
    return 'img/thumbs/%s-%d.webp' % (slug(src), width)


def srcset_attrs(src, sizes):
    """src/srcset/sizes attribute string for an <img>, or plain src if no thumbs."""
    if not os.path.exists(os.path.join(ROOT, thumb_path(src, WIDTHS[0]))):
        return 'src="%s"' % src
    srcset = ', '.join('%s %dw' % (thumb_path(src, w), w) for w in WIDTHS)
    return 'src="%s" srcset="%s" sizes="%s"' % (thumb_path(src, WIDTHS[-1]), srcset, sizes)


def watermark(im):
    """Semi-transparent wordmark in the bottom-right corner, scaled to the photo."""
    mark = Image.open(WATERMARK).convert('RGBA')
    w = max(90, round(im.width * 0.2))
    mark = mark.resize((w, round(mark.height * w / mark.width)), Image.LANCZOS)
    alpha = mark.getchannel('A')
    mark.putalpha(alpha.point(lambda a: a * 0.8))
    # soft dark glow behind the letters so the mark reads on light walls too
    pad = max(4, w // 12)
    glow = Image.new('L', (mark.width + 2 * pad, mark.height + 2 * pad), 0)
    glow.paste(alpha, (pad, pad))
    glow = glow.filter(ImageFilter.GaussianBlur(pad / 2)).point(lambda a: min(255, a * 0.55))
    shadow = Image.new('RGBA', glow.size, (20, 22, 24, 0))
    shadow.putalpha(glow)
    margin = round(im.width * 0.03)
    pos = (im.width - mark.width - margin, im.height - mark.height - margin)
    out = im.convert('RGBA')
    out.alpha_composite(shadow, (pos[0] - pad, pos[1] - pad))
    out.alpha_composite(mark, pos)
    return out.convert('RGB')


def make(src_abs, rel, force=False):
    marked = rel.startswith(WATERMARK_FOLDERS)
    im = None
    for w in WIDTHS + (LIGHTBOX,):
        out = os.path.join(ROOT, thumb_path(rel, w))
        if (not force and os.path.exists(out)
                and os.path.getmtime(out) >= os.path.getmtime(src_abs)):
            continue
        if im is None:
            im = ImageOps.exif_transpose(Image.open(src_abs)).convert('RGB')
        t = im.copy()
        if t.width > w:
            t = t.resize((w, round(t.height * w / t.width)), Image.LANCZOS)
        if marked:
            t = watermark(t)
        t.save(out, 'WEBP', quality=80 if w == LIGHTBOX else 78, method=6)
        print('%-56s %6.0f KB%s' % (os.path.relpath(out, ROOT),
                                     os.path.getsize(out) / 1024, '  +mark' if marked else ''))


def main():
    args = sys.argv[1:]
    force = '--force' in args
    folders = SOURCES + [a.rstrip('/') for a in args if a != '--force']
    os.makedirs(OUT, exist_ok=True)
    for folder in folders:
        path = os.path.join(ROOT, folder)
        if not os.path.isdir(path):
            continue
        for dirpath, _, names in sorted(os.walk(path)):
            for name in sorted(names):
                if name.lower().endswith(EXTS):
                    rel = os.path.relpath(os.path.join(dirpath, name), ROOT)
                    make(os.path.join(dirpath, name), rel, force)


if __name__ == '__main__':
    main()
