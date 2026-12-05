#!/usr/bin/env python3
"""Import our own project photos and videos into the Projects gallery.

Originals stay outside the repository (e.g. the Google Drive download).
Only watermarked, web-sized copies are written into the site:

    img/gallery/<group>-NN-{480,960,1600}.webp   photos
    img/gallery/<group>-vNN.mp4 + -vNN.webp      muted short clips + posters

then the gallery sections in gallery.html are regenerated.

Usage:
    python3 tools/import_gallery.py SELECTION.json SOURCE_DIR

SELECTION.json:
{
  "photos": {"zebra-roller": [["ZEBRA-ROLLER-ROMAN/IMG_1.JPG", "Zebra Blinds"], ...], ...},
  "videos": {"motorized": [["MOTORIZED/clip.mp4", "Motorized Zebra Blinds", 0, 18], ...]}
}
"""
import html
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_thumbs import ROOT, WATERMARK, watermark  # noqa: E402

OUT = 'img/gallery'
WIDTHS = (480, 960, 1600)
SIZES = '(max-width: 600px) 92vw, 440px'
GROUPS = [
    ('zebra-roller', 'Zebra Blinds, Roller &amp; Roman Shades'),
    ('sheers-draperies', 'Sheers &amp; Draperies'),
    ('motorized', 'Motorized Solutions'),
]


def photo(src, base):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')  # drops EXIF/GPS
    for w in WIDTHS:
        t = im.copy()
        if t.width > w:
            t = t.resize((w, round(t.height * w / t.width)), Image.LANCZOS)
        watermark(t).save(os.path.join(ROOT, '%s-%d.webp' % (base, w)), 'WEBP', quality=80, method=6)
    return im.size


def video(src, base, start, end):
    """Muted H.264 clip, short side 540px, watermark bottom-right, plus a poster."""
    mp4 = os.path.join(ROOT, base + '.mp4')
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                            'stream=width,height:stream_side_data=rotation', '-of', 'json', src],
                           capture_output=True, text=True)
    st = json.loads(probe.stdout)['streams'][0]
    rot = abs(int(next((d.get('rotation', 0) for d in st.get('side_data_list', [])), 0)))
    w, h = (st['height'], st['width']) if rot in (90, 270) else (st['width'], st['height'])
    scale = 'scale=-2:540' if w >= h else 'scale=540:-2'
    mark_w = round((540 if w < h else 540 * w / h) * 0.2)
    fc = ('[0:v]%s,format=yuv420p[v];[1:v]scale=%d:-1,format=rgba,colorchannelmixer=aa=0.8[m];'
          '[v][m]overlay=W-w-W*0.03:H-h-W*0.03[out]') % (scale, mark_w)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-to', str(end), '-i', src,
                    '-i', WATERMARK, '-filter_complex', fc, '-map', '[out]', '-an',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '27', '-profile:v', 'high',
                    '-movflags', '+faststart', mp4], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.5', '-i', mp4, '-frames:v', '1',
                    '-c:v', 'libwebp', '-quality', '75', os.path.join(ROOT, base + '.webp')], check=True)
    return w, h


def photo_html(base, caption, alt):
    srcset = ', '.join('%s-%d.webp %dw' % (base, w, w) for w in WIDTHS[:2])
    return ('            <a href="{b}-1600.webp" class="gallery-item glightbox" data-gallery="projects" '
            'data-glightbox="title: {c}">\n'
            '              <img src="{b}-960.webp" srcset="{s}" sizes="{z}" alt="{a}" loading="lazy" '
            'width="400" height="300">\n'
            '              <span>{c}</span>\n'
            '            </a>').format(b=base, c=caption, s=srcset, z=SIZES, a=alt)


def video_html(base, caption):
    return ('            <a href="{b}.mp4" class="gallery-item gallery-video glightbox" data-gallery="projects" '
            'data-glightbox="title: {c}; type: video">\n'
            '              <video muted loop playsinline preload="none" poster="{b}.webp" '
            'aria-label="{c} video"><source src="{b}.mp4" type="video/mp4"></video>\n'
            '              <span>{c}</span>\n'
            '            </a>').format(b=base, c=caption)


def main():
    sel = json.load(open(sys.argv[1]))
    src_root = sys.argv[2]
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    items = {g: [] for g, _ in GROUPS}
    for group, entries in sel.get('videos', {}).items():
        for n, (path, caption, start, end) in enumerate(entries, 1):
            base = '%s/%s-v%02d' % (OUT, group, n)
            video(os.path.join(src_root, path), base, start, end)
            items[group].append(video_html(base, html.escape(caption)))
            print('video', base, caption)
    for group, entries in sel.get('photos', {}).items():
        for n, (path, caption) in enumerate(entries, 1):
            base = '%s/%s-%02d' % (OUT, group, n)
            photo(os.path.join(src_root, path), base)
            alt = '%s installed by Solenne Home' % html.unescape(caption)
            items[group].append(photo_html(base, html.escape(caption), html.escape(alt)))
            print('photo', base, caption)

    blocks = []
    for group, title in GROUPS:
        blocks.append('        <div class="gallery-group" id="%s">\n          <h2>%s</h2>\n'
                      '          <div class="gallery-grid">\n%s\n          </div>\n        </div>'
                      % (group, title, '\n'.join(items[group])))
    path = os.path.join(ROOT, 'gallery.html')
    page = open(path).read()
    new = re.sub(r'(<section class="gallery-section">\s*<div class="container">\n).*?(\n      </div>\n    </section>)',
                 lambda m: m.group(1) + '\n\n'.join(blocks) + m.group(2), page, count=1, flags=re.S)
    assert new != page or '\n\n'.join(blocks) in page, 'gallery section not found'
    open(path, 'w').write(new)


if __name__ == '__main__':
    main()
