#!/usr/bin/env python3
"""Build the static product pages, the shared navigation and sitemap.xml.

Edit the CATALOG below (names, texts, images), then run from the repo root:

    python3 tools/build_pages.py

It (re)writes:
  - products.html and one page per category and per product
  - the navigation menu inside index.html, contact.html, gallery.html, privacy-policy.html
  - sitemap.xml
"""
import html
import json
import re
from pathlib import Path

from make_thumbs import srcset_attrs

ROOT = Path(__file__).resolve().parent.parent
PARTIALS = Path(__file__).resolve().parent / 'partials'
DOMAIN = 'https://solennehome.ca'
OG_IMAGE = DOMAIN + '/img/hero-poster.jpg'
LASTMOD = '2026-12-05'

HIGHLIGHTS = [
    ('fa-ruler-combined', 'Custom made to your exact measurements'),
    ('fa-home', '100% free in-home estimation'),
    ('fa-tools', 'Professional installation included'),
]

SCREEN_GUIDE = '''
        <section class="product-guide">
          <h2>Which One Should You Choose?</h2>
          <ul>
            <li><strong>1% Openness:</strong> Maximum sun control, reduced glare, and greater daytime privacy. Ideal for bedrooms and windows with strong direct sunlight.</li>
            <li><strong>3% Openness:</strong> A balanced combination of natural light, outside visibility, and sun protection. Ideal for living rooms and everyday use.</li>
            <li><strong>5% Openness:</strong> Allows more natural light and provides better visibility to the outside. Ideal for kitchens and windows overlooking gardens or backyards.</li>
          </ul>
          <h2>Important Notes</h2>
          <ul>
            <li>A 1% openness factor does not mean that only 1% of sunlight passes through the fabric. It refers to the physical open area of the weave.</li>
            <li>Actual light transmission and UV protection also depend on fabric colour and construction.</li>
            <li>Solar screen fabrics provide daytime privacy, but they do not provide nighttime privacy when indoor lights are on.</li>
          </ul>
        </section>'''

LF_BO = {'label': None, 'values': ['Light Filtering', 'Blackout']}

# Portrait mosaics for the Natural Stone Art page (handcrafted by HAAS Mosaic).
# (slug, name, details); images: img/products/stone/mosaic-<slug>.jpg
STONE_PORTRAITS = [
    ('mona-lisa', 'Mona Lisa', '120 &times; 80 cm &middot; 100% natural stone'),
    ('golden-lips', 'Golden Lips', '120 &times; 65 cm &middot; 100% natural stone'),
    ('the-turtle-trainer', 'The Turtle Trainer', '100 &times; 70 cm &middot; 100% natural stone'),
    ('afghan-girl', 'Afghan Girl', '70 &times; 50 cm &middot; 70% natural, 30% artificial stone'),
    ('mustafa-kemal-ataturk', 'Mustafa Kemal Atat&uuml;rk', 'Natural stone &middot; size on request'),
    ('girl-with-a-pearl-earring', 'Girl with a Pearl Earring', 'Natural stone &middot; size on request'),
    ('symphony-of-stone', 'Symphony of Stone', 'Natural stone &middot; size on request'),
    ('silent-gaze', 'Silent Gaze', 'Natural stone &middot; size on request'),
    ('the-half-faced-muse', 'The Half-Faced Muse', 'Natural stone &middot; size on request'),
    ('echo-of-her-soul', 'Echo of Her Soul', 'Natural stone &middot; size on request'),
    ('golden-tears', 'Golden Tears', 'Natural stone &middot; size on request'),
    ('family-portrait', 'Family Portrait', 'Your favourite family photo, made in stone'),
    ('personalized-portrait', 'Personalized Portrait', 'Send us a photo and we recreate it in stone'),
]

STONE_SECTION = """
<section class="mosaic-collection" id="portraits">
  <span class="eyebrow">Collection</span>
  <h2>Mosaic Portraits</h2>
  <p class="mosaic-intro">Portrait mosaic is the most demanding branch of mosaic art. Each piece is set by hand,
  stone by stone, by the master artisans of HAAS Mosaic in Antakya, home to some of the finest ancient
  mosaics in the world.</p>
  <ul class="mosaic-specs">
    <li>5 mm stone on mesh backing</li>
    <li>Delivered rolled, ready to install</li>
    <li>45&ndash;60 days production time</li>
  </ul>
  <div class="mosaic-grid">
%s
  </div>
  <h3 class="mosaic-subtitle">Made From Your Photo</h3>
  <p class="mosaic-intro">Turn a family photo, a loved one or a favourite place into a stone portrait,
  a gift for anniversaries, birthdays, Mother&rsquo;s and Father&rsquo;s Day.</p>
  <div class="mosaic-grid mosaic-grid-custom">
%s
  </div>
  <p class="mosaic-cta">Have a photo you love?
  <a href="contact.html?product=natural-stone-art#quoteForm">Ask for a quote</a>.</p>
</section>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/glightbox/dist/css/glightbox.min.css">
<script src="https://cdn.jsdelivr.net/npm/glightbox/dist/js/glightbox.min.js"></script>
"""


def stone_portraits_html():
    from make_thumbs import thumb_path
    cards = []
    for slug, name, details in STONE_PORTRAITS:
        src = 'img/products/stone/mosaic-%s.jpg' % slug
        cards.append(
            '    <article class="mosaic-card">\n'
            '      <a href="%s" class="mosaic-image glightbox" data-gallery="portraits" data-glightbox="title: %s">'
            '<img %s alt="%s, natural stone mosaic portrait" loading="lazy" width="400" height="400"></a>\n'
            '      <h3>%s</h3>\n'
            '      <p class="mosaic-details">%s</p>\n'
            '      <p class="mosaic-price">Price on request</p>\n'
            '    </article>' % (thumb_path(src, 1600), name,
                                srcset_attrs(src, '(max-width: 600px) 46vw, 220px'), name, name, details))
    custom = ('family-portrait', 'personalized-portrait')
    keys = [slug for slug, _, _ in STONE_PORTRAITS]
    main = [c for k, c in zip(keys, cards) if k not in custom]
    own = [c for k, c in zip(keys, cards) if k in custom]
    return STONE_SECTION % ('\n'.join(main), '\n'.join(own))


CATALOG = [
    {
        'slug': 'blinds', 'name': 'Blinds', 'icon': 'fa-window-maximize',
        'title': 'Custom Blinds in Toronto | Zebra, Roller, Screen & Roman | Solenne Home',
        'meta': 'Custom zebra, roller, solar screen, roman and motorized blinds in Toronto. Made to measure, with free in-home estimation and professional installation.',
        'intro': 'Made-to-measure blinds that balance light, privacy and quiet elegance.',
        'products': [
            {
                'slug': 'zebra-blinds', 'nav': 'Zebra', 'name': 'Zebra Blinds', 'badge': 'Most Loved',
                'image': 'img/products/ZEBRA2.jpeg', 'quote': 'Zebra Blinds', 'options': LF_BO,
                'title': 'Zebra Blinds in Toronto | Custom Made | Solenne Home',
                'meta': 'Custom zebra blinds in Toronto, in light filtering or blackout fabrics. Move from soft daylight to full privacy with one pull. Free in-home estimation.',
                'summary': 'Alternating sheer and opaque bands glide past each other, so you can move from soft, filtered daylight to full privacy with a single pull.',
                'body': [
                    'Zebra blinds, also known as dual or day-and-night shades, are made from two layers of fabric with alternating sheer and solid stripes. Shifting the layers lets you move between open, filtered light and a closed, private view without raising the blind.',
                    'They suit almost any room and pair well with sheers or drapery for a layered look. Choose a light filtering fabric for living spaces or a blackout fabric for bedrooms, and add motorization if you would like to control them with a remote or your phone.',
                ],
                'ideal': ['Living and dining rooms', 'Bedrooms, with blackout fabric', 'Home offices where the light changes through the day'],
            },
            {
                'slug': 'roller-blinds', 'nav': 'Roller', 'name': 'Roller Blinds', 'badge': 'An Everyday Essential',
                'image': 'img/products/Roller Shades 133.jpg', 'quote': 'Roller Blinds', 'options': LF_BO,
                'title': 'Roller Blinds in Toronto | Light Filtering & Blackout | Solenne Home',
                'meta': 'Custom roller blinds in Toronto in light filtering or blackout fabrics. A clean, minimal look, made to measure and professionally installed.',
                'summary': 'Sleek and versatile, roller blinds offer smooth light control and a clean, minimal look in light-filtering or blackout fabrics.',
                'body': [
                    'A roller blind is a single panel of fabric that rolls up neatly at the top of the window. The simple profile keeps the window clean and lets the fabric be the focus.',
                    'Light filtering fabrics soften daylight while keeping the room bright; blackout fabrics block light for bedrooms, nurseries and media rooms. Roller blinds can also be motorized and layered with curtains.',
                ],
                'ideal': ['Bedrooms and nurseries, with blackout fabric', 'Kitchens and bathrooms', 'Modern and minimal interiors'],
            },
            {
                'slug': 'screen-roller-blinds', 'nav': 'Screen Roller', 'name': 'Screen Roller Blinds', 'badge': 'View Preserving',
                'image': 'img/products/grey-screen-blind.jpg', 'quote': 'Solar Screen Blinds',
                'options': {'label': 'Openness Factor', 'values': ['1%', '3%', '5%']},
                'title': 'Solar Screen Roller Blinds in Toronto | 1%, 3%, 5% Openness | Solenne Home',
                'meta': 'Custom solar screen roller blinds in Toronto. Cut glare and UV while keeping your view, in 1%, 3% or 5% openness. Free in-home estimation.',
                'summary': 'Woven screen fabrics cut glare and UV while keeping your view of the outdoors, ideal for sun-filled living rooms and offices.',
                'body': [
                    'Screen roller blinds use a woven solar screen fabric. The open weave reduces glare and heat from direct sun while you can still see outside, so rooms stay bright without the harsh light.',
                    'The openness factor describes how open the weave is. A lower openness gives more sun control and daytime privacy; a higher openness keeps more of the view. The guide below helps you choose.',
                ],
                'ideal': ['Sunny living rooms with large windows', 'Home offices and screens prone to glare', 'Rooms where you want to keep the view'],
                'extra': SCREEN_GUIDE,
            },
            {
                'slug': 'roman-blinds', 'nav': 'Roman Blinds', 'name': 'Roman Blinds', 'badge': 'Tailored Classic',
                'image': 'img/products/roman-blinds.jpg', 'quote': 'Roman Shades', 'options': LF_BO,
                'title': 'Roman Blinds in Toronto | Custom Fabric Roman Shades | Solenne Home',
                'meta': 'Custom roman blinds in Toronto, in light filtering or blackout fabrics. Soft fabric folds with a tailored finish, made to measure and installed.',
                'summary': 'Soft fabric folds that stack neatly as they rise, bringing the warmth of drapery with the tidy profile of a blind.',
                'body': [
                    'Roman blinds are made from fabric that folds into soft, even pleats as it is raised and lies flat when lowered. They bring the texture and warmth of curtains to windows where a blind fits better.',
                    'Choose a light filtering fabric for a gentle glow or a blackout fabric for bedrooms. Roman blinds work in classic and modern rooms alike and can be matched to your curtains or cushions.',
                ],
                'ideal': ['Bedrooms and dining rooms', 'Kitchen and bay windows', 'Rooms that need softness without full curtains'],
            },
            {
                'slug': 'motorized-blinds', 'nav': 'Motorized Blinds', 'name': 'Motorized Blinds', 'badge': 'Effortless Control',
                'image': 'img/products/motorized-blinds.jpg', 'quote': 'Motorized Window Coverings', 'options': None,
                'title': 'Motorized Blinds in Toronto | Remote, App & Smart Home | Solenne Home',
                'meta': 'Motorized zebra, roller, screen and roman blinds in Toronto. Control them by remote, wall switch, phone or schedule. Free in-home estimation.',
                'summary': 'Any of our blinds, raised and lowered at the touch of a remote, a wall switch, your phone or a schedule you set once.',
                'body': [
                    'Any of our zebra, roller, screen or roman blinds can be motorized. Open and close one window or a whole room at once with a remote, a wall switch or an app on your phone.',
                    'Schedules let your blinds open in the morning and close at sunset, even when you are away. Motorized blinds have no cords, which keeps windows tidy and is safer for children and pets.',
                ],
                'ideal': ['Tall or hard-to-reach windows', 'Homes with children and pets', 'Smart homes and busy households'],
            },
        ],
    },
    {
        'slug': 'curtains', 'name': 'Curtains', 'icon': 'fa-person-booth',
        'title': 'Custom Curtains in Toronto | Sheers & Drapery | Solenne Home',
        'meta': 'Custom sheer curtains, drapery, decorative drapery and motorized curtains in Toronto. Premium fabrics, made to measure and professionally installed.',
        'intro': 'Premium fabrics, tailored to your windows and finished by hand.',
        'products': [
            {
                'slug': 'sheer-curtains', 'nav': 'Sheer', 'name': 'Sheer Curtains', 'badge': 'Daylight Harmony',
                'image': 'img/products/Tulle - Sheer Curtains 4.jpg', 'quote': 'Curtains', 'options': None,
                'title': 'Sheer Curtains in Toronto | Custom Made Sheers | Solenne Home',
                'meta': 'Custom sheer curtains in Toronto. Light, airy fabrics that soften daylight and add privacy without darkening the room. Free in-home estimation.',
                'summary': 'Light, airy sheers that soften daylight and add privacy without darkening the room.',
                'body': [
                    'Sheer curtains filter daylight into a soft, even glow and give daytime privacy while keeping the room bright and open.',
                    'They can be used on their own for an airy look or layered with drapery or blinds, so you have soft light during the day and full privacy at night.',
                ],
                'ideal': ['Living rooms and open spaces', 'Layering with drapery or blinds', 'Floor-to-ceiling windows'],
            },
            {
                'slug': 'drapery', 'nav': 'Drapery', 'name': 'Drapery', 'badge': 'Timeless Elevation',
                'image': 'img/products/Drapery 2.jpg', 'quote': 'Curtains', 'options': None,
                'title': 'Custom Drapery in Toronto | Made-to-Measure Drapes | Solenne Home',
                'meta': 'Custom drapery in Toronto in premium fabrics, textures and colours. Made to measure, finished by hand and professionally installed.',
                'summary': 'Custom drapes in premium fabrics that elevate any room with rich textures, colors and effortless style.',
                'body': [
                    'Drapery frames a window and finishes a room. Made to measure for your windows, the panels fall evenly and reach exactly the length you want.',
                    'Choose from a range of fabrics, textures and colours, and pair them with sheers or blinds for layered light control.',
                ],
                'ideal': ['Living rooms and bedrooms', 'Tall windows and sliding doors', 'Layering over sheers'],
            },
            {
                'slug': 'decorative-drapery', 'nav': 'Decorative Drapery', 'name': 'Decorative Drapery', 'badge': 'Statement Pieces',
                'image': 'img/products/decorative-drapery.jpg', 'quote': 'Curtains', 'options': None,
                'title': 'Decorative Drapery in Toronto | Custom Window Treatments | Solenne Home',
                'meta': 'Custom decorative drapery in Toronto: layered panels, patterns and refined headings that frame your windows. Free in-home estimation.',
                'summary': 'Layered panels, bold patterns and refined headings designed to frame a window and finish the room.',
                'body': [
                    'Decorative drapery is about the finishing touch: layered panels, patterns and headings chosen to frame the window and complete the look of the room.',
                    'We help you choose fabrics and details during the in-home estimation, so the result fits both your window and your interior.',
                ],
                'ideal': ['Living and dining rooms', 'Statement windows', 'Classic and transitional interiors'],
            },
            {
                'slug': 'motorized-curtains', 'nav': 'Motorized Curtains', 'name': 'Motorized Curtains', 'badge': 'Silent Tracks',
                'image': 'img/products/motorized-blinds.jpg', 'quote': 'Motorized Window Coverings', 'options': None,
                'title': 'Motorized Curtains in Toronto | Quiet Smart Tracks | Solenne Home',
                'meta': 'Motorized curtains in Toronto on quiet tracks. Open and close by remote, app or schedule. Custom made and professionally installed.',
                'summary': 'Whisper-quiet motorized tracks that open and close your curtains on command or on schedule.',
                'body': [
                    'Motorized tracks open and close your sheers or drapery smoothly and quietly with a remote, an app or a schedule.',
                    'They are especially useful on wide windows and sliding doors, and keep heavy or long curtains looking neat because they are not pulled by hand.',
                ],
                'ideal': ['Wide windows and sliding doors', 'Heavy or floor-to-ceiling curtains', 'Bedrooms with morning and evening schedules'],
            },
        ],
    },
    {
        'slug': 'motorization', 'name': 'Motorization', 'icon': 'fa-sliders-h',
        'title': 'Motorized Window Coverings in Toronto | Smart Blinds & Curtains | Solenne Home',
        'meta': 'Motorized blinds and curtains in Toronto: battery or hard-wired motors, remotes, wall switches and smart-home control. Free in-home estimation.',
        'intro': 'Smart, quiet motors that bring your window fashions to life.',
        'products': [
            {
                'slug': 'motorized-products', 'nav': 'Motorized Products', 'name': 'Motorized Products', 'badge': 'Smart Home Ready',
                'image': 'img/products/motorized-blinds.jpg', 'quote': 'Motorized Window Coverings', 'options': None,
                'title': 'Motorized Products in Toronto | Motors, Remotes & Smart Control | Solenne Home',
                'meta': 'Battery or hard-wired motors, remotes, wall switches and smart-home control for blinds and curtains in Toronto. Installed by Solenne Home.',
                'summary': 'Battery or hard-wired motors, remotes, wall switches and smart-home integration for blinds and curtains throughout your home.',
                'body': [
                    'Motorization can be added to blinds and curtains throughout your home. Battery-powered motors need no wiring; hard-wired motors are a good fit for new builds and renovations.',
                    'Control options include remotes, wall switches, phone apps and smart-home integration, so you can move one window, a room or the whole house at once.',
                ],
                'ideal': ['Whole-home control', 'New builds and renovations', 'Tall, wide or hard-to-reach windows'],
            },
        ],
        'also': ['motorized-blinds', 'motorized-curtains'],
    },
    {
        'slug': 'home-accents', 'name': 'Home Accents', 'icon': 'fa-gem',
        'title': 'Home Accents in Toronto | Stone Art & Custom Cushions | Solenne Home',
        'meta': 'Natural stone art and custom cushions made from the same premium fabrics as your curtains. Finishing touches by Solenne Home, Toronto.',
        'intro': 'Finishing touches that make a space feel complete.',
        'products': [
            {
                'slug': 'natural-stone-art', 'nav': 'Natural Stone Art', 'name': 'Natural Stone Art', 'badge': 'One of a Kind',
                'image': 'img/products/stone/mosaic-cover.jpg', 'quote': 'Other', 'options': None,
                'title': 'Natural Stone Art | Home Accents | Solenne Home Toronto',
                'meta': 'Handcrafted natural stone art pieces, each with its own veining, texture and character. Home accents by Solenne Home, Toronto.',
                'summary': 'Handcrafted natural stone mosaics, from iconic portraits to a personal piece made from your own photo.',
                'body': ['Every mosaic is set by hand from small pieces of natural stone, so no two are exactly alike. The colours and veining of the stone give each portrait a depth that print or paint cannot match.', 'Browse the collection below, or send us a photo of your family, a loved one or a favourite place and we will have it made as a one-of-a-kind stone portrait.'],
                'ideal': ['Living rooms and entryways', 'Statement walls', 'Anniversary, birthday and family gifts'],
                'extra': stone_portraits_html(),
            },
            {
                'slug': 'custom-cushions', 'nav': 'Custom Cushions', 'name': 'Custom Cushions', 'badge': 'Made to Match',
                'image': 'img/products/custom-cushions.jpg', 'quote': 'Other', 'options': None,
                'title': 'Custom Cushions | Matching Fabrics | Solenne Home Toronto',
                'meta': 'Custom cushions sewn from the same premium fabrics as your curtains, for a cohesive, designer-finished room. Solenne Home, Toronto.',
                'summary': 'Cushions sewn from the same premium fabrics as your curtains, for a cohesive, designer-finished room.',
                'body': ['Cushions made from the same fabrics as your curtains or roman blinds tie a room together. Choose sizes and fabrics during your in-home estimation.'],
                'ideal': ['Matching curtains and cushions', 'Sofas, beds and window seats', 'Refreshing a room without a full redesign'],
            },
        ],
    },
]

PRODUCTS = {p['slug']: (c, p) for c in CATALOG for p in c['products']}
ALL_PRODUCTS_TITLE = 'Custom Blinds, Curtains &amp; Motorization | Solenne Home Toronto'
ALL_PRODUCTS_META = 'Zebra, roller, solar screen and roman blinds, sheers, drapery and motorized window coverings, made to measure and installed in Toronto by Solenne Home.'

e = html.escape
ACTIVE = ' class="active"'


def page_url(slug):
    return f'{slug}.html'


# ---------------------------------------------------------------- navigation
def nav_html(active=None):
    """active: 'home', 'contact', 'projects' or a category slug."""
    def cls(key):
        return ' class="active"' if key == active else ''
    out = ['      <ul class="nav-links" id="navbarNav">',
           f'        <li><a href="/"{cls("home")}>Home</a></li>']
    for c in CATALOG:
        out.append('        <li class="has-dropdown">')
        out.append(f'          <a href="{page_url(c["slug"])}"{cls(c["slug"])}>{e(c["name"])}</a>')
        out.append('          <ul class="nav-dropdown">')
        out.append(f'            <li class="dropdown-all"><a href="{page_url(c["slug"])}">All {e(c["name"])}</a></li>')
        for p in c['products']:
            out.append(f'            <li><a href="{page_url(p["slug"])}">{e(p["nav"])}</a></li>')
        out.append('          </ul>')
        out.append('        </li>')
    out += ['        <li class="has-dropdown">',
            f'          <a href="gallery.html"{cls("projects")}>Projects</a>',
            '          <ul class="nav-dropdown">',
            '            <li class="dropdown-all"><a href="gallery.html">All Projects</a></li>',
            '            <li><a href="gallery.html#zebra-roller">Zebra Blinds &amp; Roller Shades</a></li>',
            '            <li><a href="gallery.html#sheers-draperies">Sheers &amp; Draperies</a></li>',
            '            <li><a href="gallery.html#motorized">Motorized Solutions</a></li>',
            '          </ul>',
            '        </li>',
            f'        <li><a href="contact.html"{cls("contact")}>Contact Us</a></li>',
            '      </ul>']
    return '\n'.join(out)


def header_html(active):
    return f'''  <div class="top-bar">Custom-Made Window Coverings Solutions</div>
  <header>
    <nav class="container">
      <div class="logo">
        <a href="/" class="brand-wordmark" aria-label="Solenne Home">
          <span class="brand-name">SOLENNE</span>
          <span class="brand-sub">HOME</span>
        </a>
      </div>
{nav_html(active)}
      <a href="contact.html" class="cta-button">Get a Quote</a>
      <button class="mobile-menu-toggle" type="button" aria-label="Open menu">
        <span>☰</span>
      </button>
    </nav>
  </header>'''


# ---------------------------------------------------------------- page parts
def head_html(title, meta, path, ld):
    url = DOMAIN + '/' + path
    assets = (PARTIALS / 'head-assets.html').read_text()
    ld_tags = ''.join(
        f'  <script type="application/ld+json">\n{json.dumps(x, indent=2, ensure_ascii=False)}\n  </script>\n' for x in ld)
    return f'''<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="{e(meta)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Solenne Home">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{e(meta)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{OG_IMAGE}">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="720">
  <meta property="og:locale" content="en_CA">
  <meta name="twitter:card" content="summary_large_image">
  <title>{title}</title>
{assets}{ld_tags}</head>
'''


def breadcrumb_ld(items):
    return {
        '@context': 'https://schema.org', '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': name, 'item': DOMAIN + '/' + path}
            for i, (name, path) in enumerate(items)
        ],
    }


def breadcrumb_html(items):
    parts = []
    for i, (name, path) in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<span aria-current="page">{e(name)}</span>')
        else:
            parts.append(f'<a href="{path or "/"}">{e(name)}</a>')
    return '<nav class="breadcrumb-trail" aria-label="Breadcrumb">' + '<span class="sep">/</span>'.join(parts) + '</nav>'


def media(p, icon, lazy=False):
    if p['image']:
        load = ' loading="lazy"' if lazy else ''
        sizes = '(max-width: 600px) 92vw, 440px'
        return f'<img {srcset_attrs(e(p["image"]), sizes)} alt="{e(p["name"])} by Solenne Home"{load} width="400" height="300">'
    return f'<div class="media-placeholder"><i class="fas {icon}"></i><span>{e(p["name"])}</span></div>'


def options_html(p):
    o = p.get('options')
    if not o:
        return ''
    label = f'<span class="product-options-label">{e(o["label"])}:</span> ' if o['label'] else ''
    return f'<p class="product-options">{label}' + '<span class="sep">|</span>'.join(e(v) for v in o['values']) + '</p>'


def sidebar(current):
    groups = []
    for c in CATALOG:
        items = ''.join(
            '\n              <li><a href="%s"%s>%s</a></li>' % (page_url(p['slug']), ACTIVE if p['slug'] == current else '', e(p['nav']))
            for p in c['products'])
        act = ' class="active"' if c['slug'] == current else ''
        groups.append(f'''          <div class="sidebar-group">
            <a href="{page_url(c["slug"])}"{act}>{e(c["name"])}</a>
            <ul>{items}
            </ul>
          </div>''')
    return '        <aside class="catalog-sidebar" aria-label="All products">\n' + '\n'.join(groups) + '\n        </aside>'


def card(p, icon, heading='h3'):
    return f'''            <div class="product-card">
              <div class="product-image">
                <a href="{page_url(p["slug"])}">{media(p, icon, lazy=True)}</a>
              </div>
              <div class="product-content">
                <{heading}><a href="{page_url(p["slug"])}">{e(p["name"])}</a></{heading}>
                {options_html(p)}
                <p class="product-badge">{e(p["badge"])}</p>
                <p>{e(p["summary"])}</p>
                <a href="{page_url(p["slug"])}" class="product-link"><i class="fas fa-arrow-right me-1"></i>View Details</a>
              </div>
            </div>'''


def page(title, meta, path, ld, active, eyebrow, h1, lead, crumbs, main_inner, current):
    footer = (PARTIALS / 'footer.html').read_text()
    return f'''{head_html(title, meta, path, ld)}
<body>
{header_html(active)}

  <main>
    <section class="page-hero">
      <div class="container">
        {breadcrumb_html(crumbs)}
        <span class="eyebrow">{e(eyebrow)}</span>
        <h1>{e(h1)}</h1>
        <p>{e(lead)}</p>
      </div>
    </section>

    <section class="catalog">
      <div class="container">
        <div class="catalog-layout">
{sidebar(current)}
          <div class="catalog-main">
{main_inner}
          </div>
        </div>
      </div>
    </section>
  </main>

{footer}</body>

</html>
'''


# ---------------------------------------------------------------- builders
def build_product(c, p):
    path = page_url(p['slug'])
    crumbs = [('Home', ''), (c['name'], page_url(c['slug'])), (p['name'], path)]
    highlights = ''.join(f'\n                <li><i class="fas {i}"></i>{e(t)}</li>' for i, t in HIGHLIGHTS)
    body = ''.join(f'\n          <p>{e(t)}</p>' for t in p['body'])
    ideal = ''.join(f'\n            <li>{e(t)}</li>' for t in p['ideal'])
    related = [q for q in c['products'] if q['slug'] != p['slug']]
    if c['slug'] == 'motorization':
        related = [PRODUCTS[s][1] for s in c.get('also', [])]
    related_html = ''
    if related:
        related_html = f'''
        <section class="related-products">
          <h2>More {e(c["name"])}</h2>
          <div class="products-grid">
{chr(10).join(card(q, PRODUCTS[q["slug"]][0]["icon"]) for q in related)}
          </div>
        </section>'''
    inner = f'''            <article class="product-detail">
              <div class="product-detail-media">{media(p, c["icon"])}</div>
              <div class="product-detail-info">
                <span class="eyebrow">{e(c["name"])}</span>
                <h2>{e(p["name"])}</h2>
                {options_html(p)}
                <p class="product-badge">{e(p["badge"])}</p>
                <p>{e(p["summary"])}</p>
                <ul class="product-highlights">{highlights}
                </ul>
                <a href="contact.html?product={p["slug"]}#quoteForm" class="btn-primary"><i class="fas fa-home me-2"></i>Get a Quote</a>
              </div>
            </article>

            <section class="product-body">
              <div class="product-body-text">
                <h2>About {e(p["name"])}</h2>{body}
              </div>
              <div class="product-ideal">
                <h3>Ideal for</h3>
                <ul>{ideal}
                </ul>
              </div>
            </section>
{p.get("extra", "")}
{related_html}'''
    ld = [breadcrumb_ld(crumbs), {
        '@context': 'https://schema.org', '@type': 'Service',
        'name': p['name'], 'serviceType': p['name'], 'description': p['summary'],
        'areaServed': {'@type': 'City', 'name': 'Toronto'},
        'provider': {'@type': 'HomeAndConstructionBusiness', 'name': 'Solenne Home', 'url': DOMAIN + '/'},
        'url': DOMAIN + '/' + path,
        **({'image': DOMAIN + '/' + p['image'].replace(' ', '%20')} if p['image'] else {}),
    }]
    return page(p['title'], p['meta'], path, ld, c['slug'], c['name'], p['name'],
                'Custom made in Toronto, with free in-home estimation and professional installation.',
                crumbs, inner, p['slug'])


def build_category(c):
    path = page_url(c['slug'])
    crumbs = [('Home', ''), (c['name'], path)]
    items = list(c['products'])
    if c['slug'] == 'motorization':
        items += [PRODUCTS[s][1] for s in c.get('also', [])]
    inner = f'''            <div class="products-grid">
{chr(10).join(card(p, PRODUCTS[p["slug"]][0]["icon"], "h2") for p in items)}
            </div>'''
    return page(c['title'], c['meta'], path, [breadcrumb_ld(crumbs)], c['slug'], 'Solenne Home Collections',
                c['name'], c['intro'], crumbs, inner, c['slug'])


def build_all_products():
    path = 'products.html'
    crumbs = [('Home', ''), ('Products', path)]
    sections = []
    for c in CATALOG:
        sections.append(f'''            <section class="catalog-category">
              <h2><a href="{page_url(c["slug"])}">{e(c["name"])}</a></h2>
              <p class="catalog-category-intro">{e(c["intro"])}</p>
              <div class="products-grid">
{chr(10).join(card(p, c["icon"]) for p in c["products"])}
              </div>
            </section>''')
    inner = '\n'.join(sections)
    return page(ALL_PRODUCTS_TITLE, ALL_PRODUCTS_META, path, [breadcrumb_ld(crumbs)], None,
                'Solenne Home Collections', 'Our Products',
                'Tailored window fashions and home accents, made to measure for your space.', crumbs, inner, None)


def update_nav_in(file, active):
    f = ROOT / file
    s = f.read_text()
    new, n = re.subn(r'      <ul class="nav-links" id="navbarNav">.*?\n      </ul>(?=\n      <a href="[^"]*" class="cta-button">)',
                     lambda m: nav_html(active), s, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f'nav not found in {file}')
    f.write_text(new)


def build_sitemap(paths):
    pri = {'': '1.0', 'products.html': '0.9', 'gallery.html': '0.8', 'contact.html': '0.8', 'privacy-policy.html': '0.3'}
    urls = []
    for p in paths:
        urls.append(f'  <url>\n    <loc>{DOMAIN}/{p}</loc>\n    <lastmod>{LASTMOD}</lastmod>\n    <priority>{pri.get(p, "0.8")}</priority>\n  </url>')
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(urls) + '\n</urlset>\n')


def main():
    written = []
    (ROOT / 'products.html').write_text(build_all_products())
    for c in CATALOG:
        (ROOT / page_url(c['slug'])).write_text(build_category(c))
        written.append(page_url(c['slug']))
        for p in c['products']:
            (ROOT / page_url(p['slug'])).write_text(build_product(c, p))
            written.append(page_url(p['slug']))
    for file, active in [('index.html', 'home'), ('contact.html', 'contact'), ('gallery.html', 'projects'), ('privacy-policy.html', None)]:
        update_nav_in(file, active)
    build_sitemap(['', 'products.html'] + written + ['gallery.html', 'contact.html', 'privacy-policy.html'])
    import cache_bust
    cache_bust.main()
    print('Built products.html and', len(written), 'pages:', ', '.join(written))


if __name__ == '__main__':
    main()
