#!/usr/bin/env python3
"""Builds the SEU Studios site from content/*.json.

Each app's text, status, links, screenshots and look live in content/<slug>.json.
This script writes <slug>/index.html for every app with "has_page": true and
refreshes the app line, app cards and privacy links in index.html (between the
BUILD markers). Run from the repository root:  python3 tools/build.py
Standard library only; no install needed.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
APPS = sorted((json.loads(p.read_text(encoding='utf-8')) for p in (ROOT / 'content').glob('*.json')),
              key=lambda a: a['order'])


def t(v):
    """Bilingual text: {"tr": ..., "en": ...} -> two spans; plain strings pass through."""
    if isinstance(v, dict):
        if v['tr'] == v['en']:
            return v['tr']
        return f'<span class="tr">{v["tr"]}</span><span class="en">{v["en"]}</span>'
    return v or ''


def T(tr, en):
    return t({'tr': tr, 'en': en})


def logo(a):
    return f'/assets/logos/{a["slug"]}.svg'


def href(a):
    return a.get('link') or f'#{a["slug"]}'


# ---------- app pages ----------

def play_button(a):
    if not a.get('play_url'):
        return ''
    return (f'<a class="btn" href="{a["play_url"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4 2.5v19l16.5-9.5z"/></svg>'
            f'{T("Google Play’den indir", "Get it on Google Play")}</a>')


def visual(a):
    if a.get('screenshots'):
        w, h = a.get('screenshot_size', [540, 960])
        imgs = ''.join(f'<img src="{s}" alt="" width="{w}" height="{h}">' for s in a['screenshots'][:2])
        frame = a.get('screenshot_frame', '#0F172A')
        return f'<div class="shots" style="--frame:{frame}">{imgs}</div>'
    return a.get('visual_html', '')


def faq_section(a):
    """Optional "faq" list ({"q": .., "a": ..}) and "faq_note" in content/<slug>.json."""
    if not a.get('faq'):
        return ''
    items = ''.join(f'<details class="faq-item"><summary>{t(q["q"])}</summary><p>{t(q["a"])}</p></details>' for q in a['faq'])
    note = f'<p class="faq-note muted rv">{t(a["faq_note"])}</p>' if a.get('faq_note') else ''
    return f'''
<section class="wrap section" style="padding-top:0">
  <div class="section-head rv"><h2>{T('Sık sorulanlar', 'Questions')}</h2></div>
  <div class="faq rv">{items}</div>
  {note}
</section>
'''


def packages_section(a):
    """Optional "packages" list ({"name", "price", "lines": [..]}) and "packages_note" in content/<slug>.json."""
    if not a.get('packages'):
        return ''
    cards = ''.join(
        f'<div class="card feature rv" style="--d:{i * 0.06:.2f}s"><span class="num">{t(p["price"])}</span>'
        f'<h3>{t(p["name"])}</h3>' + ''.join(f'<p>{t(line)}</p>' for line in p['lines']) + '</div>'
        for i, p in enumerate(a['packages']))
    note = f'<p class="muted rv" style="margin-top:14px;font-size:14px">{t(a["packages_note"])}</p>' if a.get('packages_note') else ''
    return f'''
<section class="wrap section" style="padding-top:0">
  <div class="section-head rv"><h2>{T('Paketler', 'Packages')}</h2></div>
  <div class="features" style="grid-template-columns:repeat(auto-fit,minmax(200px,1fr))">{cards}</div>
  {note}
</section>
'''


def app_page(a):
    others = ''.join(f'<a href="{href(o)}"><img src="{logo(o)}" alt="" width="26" height="26">{o["name"]}</a>'
                     for o in APPS if o['slug'] != a['slug'] and o.get('link'))
    feats = ''.join(f'<div class="card feature rv" style="--d:{i * 0.06:.2f}s"><span class="num">0{i + 1}</span>'
                    f'<h3>{t(f["title"])}</h3><p>{t(f["text"])}</p></div>' for i, f in enumerate(a['features']))
    facts = ''.join(f'<div class="card fact rv" style="--d:{(i % 2) * 0.06:.2f}s"><h3><span class="mark"></span>{t(f["title"])}</h3>'
                    f'<p>{t(f["text"])}</p></div>' for i, f in enumerate(a['privacy_facts']))
    band = a.get('dark_hero_band')
    name, desc = a['name'], html.escape(a['description']['tr'])
    under = f'<div class="rv" style="--d:.12s">{a["under_lead_html"]}</div>' if a.get('under_lead_html') else ''
    return f'''<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} · SEU Studios</title>
<meta name="title-tr" content="{name} · SEU Studios">
<meta name="title-en" content="{name} · SEU Studios">
<meta name="description" content="{desc}">
<meta name="theme-color" content="{a['theme_color']}">
<link rel="canonical" href="https://seustudios.com/{a['slug']}/">
<link rel="icon" href="{logo(a)}" type="image/svg+xml">
<meta property="og:title" content="{name} · SEU Studios">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://seustudios.com/{a['slug']}/">
<meta property="og:type" content="website">
<link rel="stylesheet" href="/assets/fonts.css">
<link rel="stylesheet" href="/assets/base.css">
<link rel="stylesheet" href="/assets/app.css">
<style>:root{{{a['style_vars']}}}{a.get('style_extra', '')}</style>
</head>
<body>
<!-- Generated by tools/build.py from content/{a['slug']}.json. Edit that file, not this one. -->
<a class="skip" href="#main">{T('İçeriğe geç', 'Skip to content')}</a>
<header class="top">
  <div class="wrap">
    <a class="back" href="/">← SEU Studios</a>
    <nav class="nav" aria-label="Menü / Menu">
      <a class="plain" href="#gizlilik">{T('Gizlilik', 'Privacy')}</a>
      <a href="mailto:madebyseu@gmail.com">{T('İletişim', 'Contact')}</a>
      <span class="lang" role="group" aria-label="Dil / Language"><button type="button" data-set-lang="tr" aria-pressed="true">TR</button><button type="button" data-set-lang="en" aria-pressed="false">EN</button></span>
    </nav>
  </div>
</header>
<main id="main">
{'<div class="app-hero-band">' if band else ''}<section class="wrap app-hero">
  <div class="text">
    <div class="app-id rv"><img src="{logo(a)}" alt="" width="72" height="72"><span>{t(a['kicker'])}</span></div>
    <h1 class="rv" style="--d:.05s">{name}</h1>
    <p class="lead rv" style="--d:.1s">{t(a['lead'])}</p>
    {under}
    <div class="actions rv" style="--d:.15s">
      {play_button(a)}
      <span class="status"><i></i>{t(a['status'])}</span>
      <a class="btn ghost" href="{a['privacy']}">{T('Gizlilik politikası', 'Privacy policy')}</a>
    </div>
  </div>
  <div class="motif rv" style="--d:.2s">{visual(a)}</div>
</section>{'</div>' if band else ''}

<section class="wrap section">
  <div class="section-head rv"><h2>{T('Neler yapar?', 'What it does')}</h2></div>
  <div class="features">{feats}</div>
</section>
{packages_section(a)}
<section id="gizlilik" class="wrap section" style="padding-top:0">
  <div class="privacy">
    <div class="intro rv">
      <h2>{T('Gizlilik, kısaca', 'Privacy, in short')}</h2>
      <p class="muted">{T('Ayrıntılar gizlilik politikasında, sade bir dille.', 'The details are in the privacy policy, in plain language.')}</p>
      <a class="btn" href="{a['privacy']}" style="align-self:flex-start">{T('Gizlilik politikasını oku', 'Read the privacy policy')} →</a>
    </div>
    <div class="facts">{facts}</div>
  </div>
</section>
{faq_section(a)}
<section class="wrap section" style="padding-top:0">
  <div class="section-head rv"><h2 style="font-size:24px">{T('Diğer SEU Studios uygulamaları', 'More from SEU Studios')}</h2></div>
  <div class="others rv">{others}</div>
</section>
</main>
<footer class="foot"><div class="wrap"><span>{T(name + ', bir <a href="/">SEU Studios</a> uygulamasıdır.', name + ' is an app by <a href="/">SEU Studios</a>.')}</span><a href="mailto:madebyseu@gmail.com">madebyseu@gmail.com</a></div></footer>
<script src="/assets/site.js"></script>
</body>
</html>
'''


# ---------- home page blocks ----------

def home_track():
    return ''.join(f'<span style="--c:{a["line_color"]}"></span>' for a in APPS)


def home_stops():
    return ''.join(f'\n      <li><a href="{href(a)}"><img src="{logo(a)}" alt="" width="76" height="76">{a["name"]}</a></li>' for a in APPS) + '\n    '


def home_cards():
    out = []
    for i, a in enumerate(APPS):
        soon = a.get('in_development')
        links = []
        if a.get('link'):
            links.append(f'<a class="main" href="{a["link"]}">{T("Uygulama sayfası", "App page")}</a>')
        if a.get('play_url'):
            links.append(f'<a href="{a["play_url"]}">Google Play</a>')
        if a.get('privacy'):
            links.append(f'<a href="{a["privacy"]}">{T("Gizlilik", "Privacy")}</a>')
        st_cls = 'st live' if a.get('play_url') else 'st'
        st_style = ' style="color: var(--accent)"' if soon else ''
        style = f' style="{a["name_style"]}"' if a.get('name_style') else ''
        bits = []
        if i % 2:
            bits.append('--d:.05s')
        accent = a.get('card_accent') or a.get('line_color')  # card_accent: optional override when line_color is too dark/light for a card
        if not soon and accent:
            bits.append(f'--app:{accent}')  # thin top stripe in the app's own colour
        delay = f' style="{";".join(bits)}"' if bits else ''
        out.append(f'''
      <article id="{a['slug']}" class="card app{' soon' if soon else ''} rv"{delay}>
        <img src="{logo(a)}" alt="" width="56" height="56">
        <div class="head"><h3{style}>{a['name']}</h3><span class="{st_cls}"{st_style}>{t(a['home_status'])}</span></div>
        <p>{t(a['card'])}</p>
        {'<div class="links">' + ''.join(links) + '</div>' if links else ''}
      </article>''')
    return ''.join(out) + '\n    '


def home_privacy():
    return ''.join(f'<a href="{a["privacy"]}">{a["name"]}</a>' for a in APPS if a.get('privacy'))


def fill(text, name, body):
    pat = re.compile(rf'(<!-- BUILD:{name} -->)(.*?)(<!-- /BUILD:{name} -->)', re.S)
    if not pat.search(text):
        raise SystemExit(f'index.html is missing the BUILD:{name} markers')
    return pat.sub(lambda m: m.group(1) + body + m.group(3), text)


def sitemap():
    """sitemap.xml: ana sayfa, uygulama sayfaları ve gizlilik sayfaları (TR + EN).
    Gizlilik sayfaları ayrı repolarda durur; adresleri content/<uygulama>.json'daki
    `privacy` ve isteğe bağlı `privacy_extra` alanlarından gelir (EN: /en/ altında)."""
    base = 'https://seustudios.com'
    paths = ['/']
    for a in APPS:
        if a.get('has_page'):
            paths.append(f'/{a["slug"]}/')
    for a in APPS:
        pv = a.get('privacy')
        if pv:
            paths += [pv, pv + 'en/'] + [pv + x for x in a.get('privacy_extra', [])]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    lines += [f'  <url><loc>{base}{x}</loc></url>' for x in paths]
    lines.append('</urlset>')
    (ROOT / 'sitemap.xml').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('sitemap sitemap.xml', f'({len(paths)} adres)')


def main():
    for a in APPS:
        if a.get('has_page'):
            d = ROOT / a['slug']
            d.mkdir(exist_ok=True)
            (d / 'index.html').write_text(app_page(a), encoding='utf-8')
            print('page   ', f'{a["slug"]}/index.html')
    idx = ROOT / 'index.html'
    s = idx.read_text(encoding='utf-8')
    s = fill(s, 'track', home_track())
    s = re.sub(r'(<section class="wrap line rv" style="--d:.2s; --n:)\d+', lambda m: m.group(1) + str(len(APPS)), s)
    s = fill(s, 'stops', home_stops())
    s = fill(s, 'cards', home_cards())
    s = fill(s, 'privacy', home_privacy())
    s = re.sub(r'<b>\d+</b> <span class="tr">uygulama</span>', f'<b>{len(APPS)}</b> <span class="tr">uygulama</span>', s)
    idx.write_text(s, encoding='utf-8')
    print('home    index.html')
    sitemap()


if __name__ == '__main__':
    main()
