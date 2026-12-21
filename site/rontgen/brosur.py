"""Draft broşürleri için ortak parçalar (render.py teması)."""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import CSS, LOGO, faces
E = html.escape
SH = {'Game Time': 'GTD', 'Game Time Decision': 'GTD', 'TheHouseNegroCollective': 'THNC', 'Young Bloods': 'Y. Bloods', 'WonderKid': 'Wonderkid'}
AY = ["", "Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
def f1(x): return f"{x:.1f}".replace('.', ',')
def sm(t): return SH.get(t, t)
def last(n):
    p = n.split(); return p[-2] if p[-1] in ('Jr.', 'III', 'II') else p[-1]
def thru(d): m = d['through']; return f"{int(m[8:])} {AY[int(m[5:7])]}"
def head(lg, ttl):
    return f'<div class="hd"><div class="top"><div class="logo">{LOGO}</div><div><div class="lg">{lg}</div><div class="ttl">{ttl}</div></div></div></div>'
def shot(page_html, out, w=1080):
    page = os.path.splitext(out)[0] + '.html'; open(page, 'w').write(page_html)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': w, 'height': 1350})
        pg.goto('file://' + os.path.abspath(page)); pg.wait_for_timeout(800)
        h = pg.evaluate('document.body.scrollHeight')
        # 21 Ara 2026 (Serhat: "bazılarının boyu uzun, bazılarının kısa, sabit format"): RONTGEN_H=1920 → her sayfa 1080×1920;
        # kısa sayfa alttan zemin rengiyle uzar, uzun sayfa için UYARI (içerik kısaltılmalı, kesilmez)
        H = int(os.environ.get('RONTGEN_H') or 0)
        if H and h <= H:
            pg.evaluate(f"document.documentElement.style.height='{H}px';document.body.style.minHeight='{H}px'"); h = H
        elif H:
            print(f'UYARI: {out} {h} px > {H} px, kısalt')
        pg.set_viewport_size({'width': w, 'height': h})
        pg.screenshot(path=out, clip={'x': 0, 'y': 0, 'width': w, 'height': h}); b.close()
    print(out, h)
def doc(css, body): return f'<!doctype html><html><head><meta charset="utf-8"><style>{faces()}{CSS}{css}</style></head><body>{body}</body></html>'
