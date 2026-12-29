#!/usr/bin/env python3
"""Builds the SEU Studios site from content/*.json.

  content/_site.json     studio copy: hero, "how we build", contact, footer, nav
  content/<slug>.json    one file per app: text, status, links, screenshots, look

Output, in two languages (Turkish at the root, English under /en/):
  index.html, <slug>/index.html           (Turkish)
  en/index.html, en/<slug>/index.html     (English)
  sitemap.xml                             (with hreflang alternates)

Generated files are never edited by hand. Run from anywhere:  python3 tools/build.py
Standard library only; no install needed.
"""
import hashlib
import html
import json
import pathlib
import subprocess
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://seustudios.com'
LANGS = ('tr', 'en')

SITE = json.loads((ROOT / 'content' / '_site.json').read_text(encoding='utf-8'))
APPS = sorted((json.loads(p.read_text(encoding='utf-8')) for p in (ROOT / 'content').glob('*.json')
               if not p.name.startswith('_')), key=lambda a: a['order'])
EMAIL = SITE['email']

# schema.org application categories (JSON-LD). A "schema_category" field in an app's JSON wins.
CATEGORY = {'makas': 'BusinessApplication', 'aidatcepte': 'FinanceApplication', 'metroplay': 'GameApplication',
            'billbye': 'FinanceApplication', 'afterroll': 'PhotographyApplication', 'karo4': 'GameApplication',
            'homepapers': 'UtilitiesApplication', 'wovenroads': 'GameApplication'}

# Labels for the extra legal pages listed in "privacy_extra" (file name -> (tr, en)).
LEGAL_LABELS = {'delete-account.html': ('Hesap silme', 'Delete account'),
                'kosullar/': ('Kullanım koşulları', 'Terms of use'),
                'kvkk/': ('KVKK aydınlatma metni', 'KVKK notice'),
                'terms/': ('Kullanım koşulları', 'Terms of use')}


# ---------- helpers ----------

def pick(v, L):
    """Bilingual value {"tr":..,"en":..} -> one language; plain strings pass through."""
    if isinstance(v, dict) and 'tr' in v:
        return v[L]
    return v or ''


def esc(s):
    return html.escape(s, quote=True)


def prefix(L):
    return '' if L == 'tr' else '/en'


def url(L, path):
    """Site path in language L: '/makas/' -> '/en/makas/' for English."""
    return prefix(L) + path


def alt(L):
    return 'en' if L == 'tr' else 'tr'


def asset(path):
    """Asset URL with a content hash, so a changed file is never served stale."""
    p = ROOT / path.lstrip('/')
    v = hashlib.sha1(p.read_bytes()).hexdigest()[:8] if p.exists() else '0'
    return f'/{path.lstrip("/")}?v={v}'


def logo(a):
    for ext in ('svg', 'png'):
        if (ROOT / 'assets' / 'logos' / f'{a["slug"]}.{ext}').exists():
            return f'/assets/logos/{a["slug"]}.{ext}'
    raise SystemExit(f'assets/logos/{a["slug"]}.svg|png eksik')


def logo_type(a):
    return 'image/svg+xml' if logo(a).endswith('.svg') else 'image/png'


def kind(a):
    """live = on Google Play, test = closed testing, soon = announced only."""
    if a.get('play_url'):
        return 'live'
    if a.get('in_development'):
        return 'soon'
    return 'test'


def ordered():
    """Home order: on Google Play first, then closed testing, then coming soon; "order" breaks ties."""
    rank = {'live': 0, 'test': 1, 'soon': 2}
    return sorted(APPS, key=lambda a: (rank[kind(a)], a['order']))


def privacy_url(a, L):
    return a['privacy'] + ('en/' if L == 'en' else '')


def legal_links(a, L):
    out = [(pick({'tr': 'Gizlilik politikası', 'en': 'Privacy policy'}, L), privacy_url(a, L))]
    for x in a.get('privacy_extra', []):
        is_en = x.startswith('en/')
        if is_en != (L == 'en'):
            continue
        key = x[3:] if is_en else x
        if key in LEGAL_LABELS:
            out.append((LEGAL_LABELS[key][1 if L == 'en' else 0], a['privacy'] + x))
    if a.get('terms'):  # terms page with its own address in this repo, e.g. /makas-terms/ (EN under en/)
        out.append((pick({'tr': 'Kullanım şartları', 'en': 'Terms of use'}, L), a['terms'] + ('en/' if L == 'en' else '')))
    return out


def git_date(*paths):
    try:
        r = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', *paths], cwd=ROOT,
                           capture_output=True, text=True, check=True)
        return r.stdout.strip() or None
    except Exception:
        return None


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'


# ---------- shared page chrome ----------

def head(L, *, title, desc, path, theme, css, og_image, ld=(), style='', icon=None):
    """<head> for a page at site path `path` (Turkish path, e.g. '/makas/')."""
    other = alt(L)
    canon = BASE + url(L, path)
    og_loc = 'tr_TR' if L == 'tr' else 'en_US'
    og_alt = 'en_US' if L == 'tr' else 'tr_TR'
    icon_tag = icon or f'<link rel="icon" href="/assets/logos/seu.svg" type="image/svg+xml">'
    links = ''.join(f'<link rel="stylesheet" href="{asset(c)}">' for c in css)
    theme_tags = ''.join(f'<meta name="theme-color" content="{c}"{m}>' for c, m in theme)
    return f'''<!DOCTYPE html>
<html lang="{L}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{theme_tags}
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="tr" href="{BASE}{path}">
<link rel="alternate" hreflang="en" href="{BASE}/en{path}">
<link rel="alternate" hreflang="x-default" href="{BASE}{path}">
{icon_tag}
<link rel="apple-touch-icon" href="/assets/logos/apple-touch-icon.png">
<meta property="og:site_name" content="SEU Studios">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{og_loc}">
<meta property="og:locale:alternate" content="{og_alt}">
<meta property="og:image" content="{BASE}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{BASE}{og_image}">
{links}
{style}
{''.join(ld)}
</head>
'''


def lang_switch(L, path):
    cur, oth = L, alt(L)
    a_tr = f'<a lang="tr" hreflang="tr" href="{path}"' + (' aria-current="true"' if L == 'tr' else '') + '>TR</a>'
    a_en = f'<a lang="en" hreflang="en" href="/en{path}"' + (' aria-current="true"' if L == 'en' else '') + '>EN</a>'
    return f'<span class="lang" role="group" aria-label="{pick(SITE["nav"]["lang"], L)}">{a_tr}{a_en}</span>'


def lang_bar(L):
    b = SITE['lang_bar']
    return (f'<div class="lang-bar" id="lang-bar" hidden><p>{pick(b["text"], L)}</p>'
            f'<a href="{"/en" if L == "tr" else ""}" data-lang-go="{alt(L)}">{pick(b["go"], L)}</a>'
            f'<button type="button" data-lang-close aria-label="{pick(b["close"], L)}">×</button></div>')


def skip(L):
    return f'<a class="skip" href="#main">{pick(SITE["nav"]["skip"], L)}</a>'


def footer(L, a=None):
    nav = SITE['nav']
    f = SITE['footer']
    apps = ''.join(f'<li><a href="{url(L, o["link"])}">{o["name"]}</a></li>' for o in ordered() if o.get('link'))
    priv = ''.join(f'<li><a href="{privacy_url(o, L)}">{o["name"]}</a></li>' for o in ordered() if o.get('privacy'))
    who = ''
    if a:
        text = (a['name'] + ', bir <a href="/">SEU Studios</a> uygulamasıdır.') if L == 'tr' else (a['name'] + ' is an app by <a href="/en/">SEU Studios</a>.')
        who = f'<p class="foot-note">{text}</p>'
    return f'''<footer class="foot">
  <div class="wrap foot-grid">
    <div class="foot-brand">
      <a class="brand" href="{url(L, '/')}" aria-label="SEU Studios"><img src="/assets/logos/seu.svg" alt="" width="36" height="36"><b>SEU Studios</b></a>
      {who}
      <a class="foot-mail" href="mailto:{EMAIL}">{EMAIL}</a>
    </div>
    <nav aria-label="{pick(f['apps_label'], L)}"><h2>{pick(f['apps_label'], L)}</h2><ul>{apps}</ul></nav>
    <nav aria-label="{pick(f['privacy_label'], L)}"><h2>{pick(f['privacy_label'], L)}</h2><ul>{priv}</ul></nav>
  </div>
  <div class="wrap foot-legal">{pick(f['legal'], L)}</div>
</footer>
<script src="{asset('assets/site.js')}" defer></script>
'''


def top(L, path, *, back=None, privacy=None):
    """Sticky top bar. Home: brand + menu. App page: breadcrumb + menu."""
    nav = SITE['nav']
    if back:
        left = (f'<nav class="crumbs" aria-label="Breadcrumb"><a href="{url(L, "/")}">SEU Studios</a>'
                f'<span aria-hidden="true">/</span><span aria-current="page">{back}</span></nav>')
        links = (f'<a class="plain" href="{privacy}">{pick(nav["privacy"], L)}</a>'
                 f'<a class="plain" href="mailto:{EMAIL}">{pick(nav["contact"], L)}</a>')
    else:
        left = (f'<a class="brand" href="{url(L, "/")}" aria-label="SEU Studios"><img src="/assets/logos/seu.svg" alt="" width="40" height="40">'
                f'<span><b>SEU Studios</b><small>{pick(SITE["tagline"], L)}</small></span></a>')
        links = (f'<a class="plain" href="#uygulamalar">{pick(nav["apps"], L)}</a>'
                 f'<a class="plain" href="#iletisim">{pick(nav["contact"], L)}</a>')
    return f'''<header class="top">
  <div class="wrap">
    {left}
    <nav class="nav" aria-label="{pick(nav['menu'], L)}">{links}{lang_switch(L, path)}</nav>
  </div>
</header>
'''


# ---------- app pages ----------

def play_button(a, L):
    if not a.get('play_url'):
        return ''
    for ext in ('svg', 'png'):
        p = ROOT / 'assets' / 'badges' / f'google-play-{L}.{ext}'
        if p.exists():
            alt_txt = 'Google Play’den indir' if L == 'tr' else 'Get it on Google Play'
            return f'<a class="badge-play" href="{a["play_url"]}"><img src="/assets/badges/{p.name}" alt="{alt_txt}" height="52"></a>'
    small = 'Şuradan edinin' if L == 'tr' else 'Get it on'
    return (f'<a class="btn play" href="{a["play_url"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4 2.5v19l16.5-9.5z"/></svg>'
            f'<span><small>{small}</small>Google Play</span></a>')


def test_button(a, L):
    if kind(a) != 'test' or not SITE.get('test_signup'):
        return ''
    tt = SITE['test']
    q = urllib.parse.urlencode({'subject': pick(tt['subject'], L).format(app=a['name']),
                                'body': pick(tt['body'], L).format(app=a['name'])}, quote_via=urllib.parse.quote)
    return f'<a class="btn" href="mailto:{EMAIL}?{q}">{pick(tt["cta"], L)}</a>'


def visual(a, L):
    if a.get('screenshots'):
        w, h = a.get('screenshot_size', [540, 960])
        shots = a['screenshots']
        if isinstance(shots, dict):  # {"tr": [...], "en": [...]}: separate images per language
            shots = shots.get(L) or shots.get('tr') or []
        imgs = ''.join(f'<img src="/{a["slug"]}/{s}" alt="" width="{w}" height="{h}" loading="eager">' for s in shots[:2])
        frame = a.get('screenshot_frame', '#0F172A')
        return f'<div class="shots" style="--frame:{frame}">{imgs}</div>'
    return a.get('visual_html', '')


def features_section(a, L):
    rows = ''.join(f'<div class="row{" lead" if i == 0 else ""}"><h3>{pick(f["title"], L)}</h3><p>{pick(f["text"], L)}</p></div>'
                   for i, f in enumerate(a['features']))
    return f'''<section class="wrap section split">
  <div class="split-head"><h2>{pick({'tr': 'Neler yapar?', 'en': 'What it does'}, L)}</h2></div>
  <div class="rows">{rows}</div>
</section>'''


def packages_section(a, L):
    if not a.get('packages'):
        return ''
    cols = ''.join(f'<div class="pack"><span class="price">{pick(p["price"], L)}</span><h3>{pick(p["name"], L)}</h3>'
                   + ''.join(f'<p>{pick(line, L)}</p>' for line in p['lines']) + '</div>' for p in a['packages'])
    note = f'<p class="muted pack-note">{pick(a["packages_note"], L)}</p>' if a.get('packages_note') else ''
    return f'''<section class="wrap section split">
  <div class="split-head"><h2>{pick({'tr': 'Paketler', 'en': 'Packages'}, L)}</h2></div>
  <div><div class="packs">{cols}</div>{note}</div>
</section>'''


def privacy_section(a, L):
    rows = ''.join(f'<div class="row"><h3><span class="mark"></span>{pick(f["title"], L)}</h3><p>{pick(f["text"], L)}</p></div>'
                   for f in a['privacy_facts'])
    return f'''<section id="gizlilik" class="wrap section split">
  <div class="split-head">
    <h2>{pick({'tr': 'Gizlilik, kısaca', 'en': 'Privacy, in short'}, L)}</h2>
    <p class="muted">{pick({'tr': 'Ayrıntılar gizlilik politikasında, sade bir dille.', 'en': 'The details are in the privacy policy, in plain language.'}, L)}</p>
    <a class="btn" href="{privacy_url(a, L)}">{pick({'tr': 'Gizlilik politikasını oku', 'en': 'Read the privacy policy'}, L)}</a>
  </div>
  <div class="rows">{rows}</div>
</section>'''


def faq_section(a, L):
    if not a.get('faq'):
        return ''
    items = ''.join(f'<details class="faq-item"><summary>{pick(q["q"], L)}</summary><p>{pick(q["a"], L)}</p></details>' for q in a['faq'])
    note = f'<p class="faq-note muted">{pick(a["faq_note"], L)}</p>' if a.get('faq_note') else ''
    return f'''<section class="wrap section split">
  <div class="split-head"><h2>{pick({'tr': 'Sık sorulanlar', 'en': 'Questions'}, L)}</h2></div>
  <div><div class="faq">{items}</div>{note}</div>
</section>'''


def support_section(a, L):
    links = ''.join(f'<li><a href="{u}">{label}</a></li>' for label, u in legal_links(a, L))
    if a.get('developer'):  # optional: who is behind the app, name only (no address, no phone)
        links += f'<li><span style="display:block;padding-block:16px">{pick({"tr": "Geliştirici: ", "en": "Developer: "}, L)}{esc(pick(a["developer"], L))}</span></li>'
    links += f'<li><a href="mailto:{EMAIL}">{pick({"tr": "İletişim: ", "en": "Contact: "}, L)}{EMAIL}</a></li>'
    return f'''<section class="wrap section split support">
  <div class="split-head"><h2>{pick({'tr': 'Destek ve yasal', 'en': 'Support and legal'}, L)}</h2></div>
  <ul class="legal-links">{links}</ul>
</section>'''


def others_section(a, L):
    others = ''.join(f'<a href="{url(L, o["link"])}"><img src="{logo(o)}" alt="" width="28" height="28">{o["name"]}</a>'
                     for o in ordered() if o['slug'] != a['slug'] and o.get('link'))
    return f'''<section class="wrap section split others-sec">
  <div class="split-head"><h2>{pick({'tr': 'Diğer uygulamalarımız', 'en': 'More from SEU Studios'}, L)}</h2></div>
  <div class="others">{others}</div>
</section>'''


def app_jsonld(a, L, path):
    d = pick(a['description'], L)
    app = {'@context': 'https://schema.org', '@type': 'MobileApplication', 'name': a['name'], 'description': d,
           'operatingSystem': 'Android', 'applicationCategory': a.get('schema_category') or CATEGORY.get(a['slug'], 'UtilitiesApplication'),
           'inLanguage': L, 'url': BASE + url(L, path), 'image': BASE + logo(a),
           'author': {'@type': 'Organization', 'name': 'SEU Studios', 'url': BASE + '/'}}
    if a.get('play_url'):
        app['downloadUrl'] = a['play_url']
        app['installUrl'] = a['play_url']
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'SEU Studios', 'item': BASE + url(L, '/')},
        {'@type': 'ListItem', 'position': 2, 'name': a['name'], 'item': BASE + url(L, path)}]}
    out = [jsonld(app), jsonld(crumbs)]
    if a.get('faq'):
        out.append(jsonld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': pick(q['q'], L),
             'acceptedAnswer': {'@type': 'Answer', 'text': pick(q['a'], L)}} for q in a['faq']]}))
    return out


def og_for(a):
    p = f'/assets/og/{a["slug"]}.png'
    return p if (ROOT / p.lstrip('/')).exists() else '/assets/og.png'


def app_page(a, L):
    path = a['link']
    band = a.get('dark_hero_band')
    under = f'<div class="under">{a["under_lead_html"]}</div>' if a.get('under_lead_html') else ''
    st = kind(a)
    note = f'<p class="test-note muted">{pick(SITE["test"]["note"], L)}</p>' if (st == 'test' and SITE.get('test_signup')) else ''
    ph = head(L, title=f'{a["name"]} · SEU Studios', desc=pick(a['description'], L), path=path,
              theme=[(a['theme_color'], '')], css=['assets/fonts.css', 'assets/base.css', 'assets/app.css'],
              og_image=og_for(a), ld=app_jsonld(a, L, path),
              style=f'<style>:root{{{a["style_vars"]}}}{a.get("style_extra", "")}</style>',
              icon=f'<link rel="icon" href="{logo(a)}" type="{logo_type(a)}">')
    return f'''{ph}<body>
<!-- Generated by tools/build.py from content/{a['slug']}.json. Edit that file, not this one. -->
{skip(L)}
{top(L, path, back=a['name'], privacy=privacy_url(a, L))}
{lang_bar(L)}
<main id="main">
{'<div class="app-hero-band">' if band else ''}<section class="wrap app-hero">
  <div class="text">
    <div class="app-id"><img src="{logo(a)}" alt="" width="72" height="72"><span>{pick(a['kicker'], L)}</span></div>
    <h1>{a['name']}</h1>
    <p class="lead">{pick(a['lead'], L)}</p>
    {under}
    <div class="actions">
      {play_button(a, L)}{test_button(a, L)}
      <a class="btn ghost" href="{privacy_url(a, L)}">{pick({'tr': 'Gizlilik politikası', 'en': 'Privacy policy'}, L)}</a>
    </div>
    <p class="status {st}"><i></i>{pick(a['status'], L)}</p>
    {note}
  </div>
  <div class="motif">{visual(a, L)}</div>
</section>{'</div>' if band else ''}

{features_section(a, L)}
{packages_section(a, L)}
{privacy_section(a, L)}
{faq_section(a, L)}
{support_section(a, L)}
{others_section(a, L)}
</main>
{footer(L, a)}
</body>
</html>
'''


# ---------- home page ----------

def chip(a, L):
    st = kind(a)
    return f'<span class="chip {st}"><i></i>{pick(a["home_status"], L)}</span>'


def strip(L):
    items = ordered()
    cells = ''.join(f'<li class="{kind(a)}" style="--c:{a["line_color"]}"><a href="{url(L, a["link"]) if a.get("link") else "#" + a["slug"]}">'
                    f'<img src="{logo(a)}" alt="" width="76" height="76"><span>{a["name"]}</span></a></li>' for a in items)
    return f'<ul class="strip" style="--n:{len(items)}" aria-label="{pick(SITE["apps"]["map_label"], L)}">{cells}</ul>'


def stop(a, L, i):
    st = kind(a)
    accent = a.get('card_accent') or a['line_color']
    links = []
    if a.get('link'):
        links.append(f'<a class="main" href="{url(L, a["link"])}">{pick({"tr": "Uygulama sayfası", "en": "App page"}, L)}</a>')
    if a.get('play_url'):
        links.append(f'<a href="{a["play_url"]}">Google Play</a>')
    if a.get('privacy'):
        links.append(f'<a href="{privacy_url(a, L)}">{pick({"tr": "Gizlilik", "en": "Privacy"}, L)}</a>')
    name = f'<a href="{url(L, a["link"])}">{a["name"]}</a>' if a.get('link') else a['name']
    return f'''
      <li id="{a['slug']}" class="stop {st}" style="--c:{accent};--i:{i}">
        <span class="rail" aria-hidden="true"><i></i></span>
        <div class="stop-body">
          <img src="{logo(a)}" alt="" width="64" height="64">
          <div class="stop-text">
            <div class="stop-head"><h3>{name}</h3>{chip(a, L)}</div>
            <p>{pick(a['card'], L)}</p>
            <div class="stop-links">{''.join(links)}</div>
          </div>
        </div>
      </li>'''


def stop_groups(L):
    ap = SITE['apps']
    out = []
    n = 0
    for k, label in (('live', 'group_live'), ('test', 'group_test'), ('soon', 'group_soon')):
        group = [a for a in ordered() if kind(a) == k]
        if not group:
            continue
        items = ''.join(stop(a, L, n + i) for i, a in enumerate(group))
        n += len(group)
        out.append(f'''
    <div class="group {k}">
      <h3 class="sign"><span>{pick(ap[label], L)}</span><small>{len(group)}</small></h3>
      <ol class="stops">{items}
      </ol>
    </div>''')
    return ''.join(out)


def home_ld(L):
    org = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'SEU Studios', 'url': BASE + '/',
           'logo': BASE + '/assets/logos/apple-touch-icon.png', 'email': EMAIL,
           'description': pick(SITE['og_description'], L), 'areaServed': 'TR'}
    site = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'SEU Studios', 'url': BASE + url(L, '/'), 'inLanguage': L}
    lst = {'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': BASE + url(L, a['link']), 'name': a['name']}
        for i, a in enumerate(x for x in ordered() if x.get('link'))]}
    return [jsonld(org), jsonld(site), jsonld(lst)]


def home_page(L):
    h = SITE['hero']
    names = ', '.join(a['name'] for a in ordered())
    desc = pick({'tr': f'SEU Studios, Türkiye’den bağımsız bir Android stüdyosu. {names}: tek işi iyi yapan, az izin isteyen uygulamalar.',
                 'en': f'SEU Studios is an independent Android studio from Türkiye. {names}: apps that do one job well and ask for little.'}, L)
    how = ''.join(f'<li><h3>{pick(i["title"], L)}</h3><p>{pick(i["text"], L)}</p></li>' for i in SITE['how']['items'])
    ct = SITE['contact']
    ap = SITE['apps']
    ph = head(L, title=pick(SITE['title'], L), desc=desc, path='/',
              theme=[('#F5F5F2', ' media="(prefers-color-scheme: light)"'), ('#101214', ' media="(prefers-color-scheme: dark)"')],
              css=['assets/fonts.css', 'assets/base.css', 'assets/home.css'], og_image='/assets/og.png', ld=home_ld(L),
              style='<meta name="color-scheme" content="light dark">')
    return f'''{ph}<body>
<!-- Generated by tools/build.py from content/_site.json and content/<app>.json. Edit those, not this file. -->
{skip(L)}
{top(L, '/')}
{lang_bar(L)}
<main id="main">
  <section class="wrap hero">
    <p class="place">{pick(h['place'], L)}</p>
    <h1>{pick(h['h1'], L)}</h1>
    <p class="lead">{pick(h['lead'], L)}</p>
    {strip(L)}
  </section>

  <section id="uygulamalar" class="wrap section apps">
    <div class="apps-head">
      <h2>{pick(ap['title'], L)}</h2>
      <p class="muted">{pick(ap['intro'], L)}</p>
    </div>
    <div class="groups">{stop_groups(L)}
    </div>
  </section>

  <section class="wrap section how">
    <h2>{pick(SITE['how']['title'], L)}</h2>
    <ul class="how-list">{how}</ul>
  </section>

  <section id="iletisim" class="wrap section">
    <div class="contact">
      <div><h2>{pick(ct['title'], L)}</h2><p>{pick(ct['text'], L)}</p></div>
      <a class="btn" href="mailto:{EMAIL}">{EMAIL}</a>
    </div>
  </section>
</main>
{footer(L)}
</body>
</html>
'''


# ---------- sitemap ----------

def sitemap():
    """sitemap.xml: home, app pages (TR + EN with hreflang alternates) and the privacy pages from the privacy repos."""
    paths = ['/'] + [a['link'] for a in APPS if a.get('has_page')]
    latest = git_date('content', 'assets', 'tools')
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']

    def entry(loc, alts=None, lastmod=None):
        s = f'  <url><loc>{BASE}{loc}</loc>'
        if lastmod:
            s += f'<lastmod>{lastmod}</lastmod>'
        for lang, u in (alts or []):
            s += f'<xhtml:link rel="alternate" hreflang="{lang}" href="{BASE}{u}"/>'
        return s + '</url>'

    n = 0
    for p in paths:
        lm = latest if p == '/' else (git_date(f'content/{p.strip("/")}.json') or latest)
        alts = [('tr', p), ('en', '/en' + p), ('x-default', p)]
        lines += [entry(p, alts, lm), entry('/en' + p, alts, lm)]
        n += 2
    for a in APPS:
        pv = a.get('privacy')
        if pv:
            for x in [pv, pv + 'en/'] + [pv + e for e in a.get('privacy_extra', [])]:
                lines.append(entry(x))
                n += 1
        if a.get('terms'):
            for x in [a['terms'], a['terms'] + 'en/']:
                lines.append(entry(x))
                n += 1
    lines.append('</urlset>')
    (ROOT / 'sitemap.xml').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('sitemap sitemap.xml', f'({n} adres)')


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
    print('page   ', path.relative_to(ROOT))


def main():
    for L in LANGS:
        base = ROOT / ('en' if L == 'en' else '')
        write(base / 'index.html', home_page(L))
        for a in APPS:
            if a.get('has_page'):
                write(base / a['slug'] / 'index.html', app_page(a, L))
    sitemap()


if __name__ == '__main__':
    main()
