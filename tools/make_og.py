#!/usr/bin/env python3
"""Her uygulama için assets/og/<slug>.png (1200x630) üretir. Geliştirme aracıdır, build.py'ye dahil değil.
Gerekenler: pip install playwright (chromium). Kullanım: python3 tools/make_og.py"""
import base64, json, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'og'
OUT.mkdir(exist_ok=True)
SITE = json.loads((ROOT / 'content' / '_site.json').read_text(encoding='utf-8'))


def logo_uri(slug):
    for ext, mime in (('svg', 'image/svg+xml'), ('png', 'image/png')):
        p = ROOT / 'assets' / 'logos' / f'{slug}.{ext}'
        if p.exists():
            return f'data:{mime};base64,' + base64.b64encode(p.read_bytes()).decode()
    raise SystemExit(f'logo yok: {slug}')


def font_css():
    css = ''
    for fam, w, names in (('Barlow Condensed', 800, ['barlow-condensed-latin-800-normal', 'barlow-condensed-latin-ext-800-normal']),
                          ('Atkinson Hyperlegible Next', 400, ['atkinson-hyperlegible-next-latin-400-normal', 'atkinson-hyperlegible-next-latin-ext-400-normal']),
                          ('Atkinson Hyperlegible Next', 800, ['atkinson-hyperlegible-next-latin-800-normal', 'atkinson-hyperlegible-next-latin-ext-800-normal'])):
        for n in names:
            b = base64.b64encode((ROOT / 'assets' / 'fonts' / f'{n}.woff2').read_bytes()).decode()
            css += f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{b}) format('woff2')}}"
    return css


def card(a):
    color = a.get('card_accent') or a['line_color']
    live = bool(a.get('play_url'))
    dash = '' if live else 'stroke-dasharray="26 18"'
    label = 'Google Play' if live else 'Yakında' if a.get('in_development') else 'Kapalı test'
    return f'''<html><head><style>{font_css()}</style></head><body style="margin:0;width:1200px;height:630px;background:#F5F5F2;font-family:'Barlow Condensed','Arial Narrow',sans-serif;position:relative;overflow:hidden">
<svg width="1200" height="630" style="position:absolute;inset:0"><line x1="0" y1="540" x2="1200" y2="540" stroke="{color}" stroke-width="14" {dash}/>
<circle cx="150" cy="540" r="26" fill="#F5F5F2" stroke="{color}" stroke-width="12"/></svg>
<div style="position:absolute;left:80px;top:70px;display:flex;align-items:center;gap:36px">
<img src="{logo_uri(a['slug'])}" width="200" height="200" style="border-radius:44px;box-shadow:0 20px 40px rgba(0,0,0,.18)">
<div><div style="font-size:150px;font-weight:800;line-height:.95;color:#15171A">{a['name']}</div>
<div style="font:800 34px 'Atkinson Hyperlegible Next',system-ui,sans-serif;color:#565B61;margin-top:26px">{label}</div></div></div>
<div style="position:absolute;left:80px;top:320px;width:900px;font:400 36px/1.35 'Atkinson Hyperlegible Next',system-ui,sans-serif;color:#15171A">{a['card']['tr']}</div>
<div style="position:absolute;left:80px;bottom:22px;font-size:40px;font-weight:800;color:#15171A">SEU Studios <span style="font:400 28px 'Atkinson Hyperlegible Next',system-ui;color:#565B61;margin-left:14px">seustudios.com</span></div>
</body></html>'''


def main():
    from playwright.sync_api import sync_playwright
    apps = [json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT / 'content').glob('*.json')) if not p.name.startswith('_')]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']) if pathlib.Path('/usr/bin/google-chrome').exists() else p.chromium.launch()
        pg = b.new_page(viewport={'width': 1200, 'height': 630})
        for a in apps:
            if not a.get('has_page'):
                continue
            pg.set_content(card(a)); pg.wait_for_timeout(200)
            pg.screenshot(path=str(OUT / f'{a["slug"]}.png'))
            print('og', a['slug'])
        b.close()


if __name__ == '__main__':
    main()
