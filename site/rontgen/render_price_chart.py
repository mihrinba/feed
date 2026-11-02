"""Fiyat vs performans grafiği + en büyük 5 kâr / zarar.

    python3 site/rontgen/render_price_chart.py draftval.json cikti.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brosur import *  # noqa
X = """
body{background:#1b2740}
.wrap{padding-top:10px}
.chart{background:#fff;border-radius:26px;padding:20px 18px 12px}
.cap{font-size:20px;font-weight:600;color:#aab4c8;margin:0 6px 16px;line-height:1.4;white-space:normal}
.cap b{color:#fff}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:16px}
.ls{background:#fff;border-radius:22px;padding:16px 20px 8px;min-width:0}
.ls h4{margin:0 0 4px;font-size:16px;font-weight:800;letter-spacing:.1em;color:#1f8a4c}
.ls.bad h4{color:#c8432f}
.li{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;height:54px;gap:8px}
.li+.li{border-top:1px solid #e6eaf2}
.li .n{font-size:21px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.li .n small{display:block;font-size:15px;font-weight:600;color:#7a7f8a}
.li .v{font-family:Oswald;font-size:32px;font-weight:700;color:#1f8a4c}
.ls.bad .li .v{color:#c8432f}
.ttl{margin-top:10px}
.hd{border-bottom:1px solid rgba(255,255,255,.08)}
.foot{color:#8f9ab0} .foot b{color:#d6dbe6}
"""
d = json.load(open(sys.argv[1])); R = d['rows']
S = sorted(R, key=lambda r: -r['surplus']); good, bad = S[:5], S[-5:][::-1]
W, H, L, B, T, Rm = 1012, 900, 64, 60, 16, 16
mx = 116
x = lambda v: L + v / mx * (W - L - Rm); y = lambda v: H - B - v / mx * (H - B - T)
g = ''
for v in range(0, 111, 20):
    g += f'<line x1="{L}" x2="{W-Rm}" y1="{y(v):.0f}" y2="{y(v):.0f}" stroke="#eef1f6" stroke-width="2"/>'
    g += f'<text x="{L-10}" y="{y(v)+6:.0f}" text-anchor="end" font-size="18" fill="#9aa0ab" font-family="Oswald">${v}</text>'
    g += f'<text x="{x(v):.0f}" y="{H-B+30}" text-anchor="middle" font-size="18" fill="#9aa0ab" font-family="Oswald">${v}</text>'
g += f'<polygon points="{x(0)},{y(0)} {x(0)},{y(mx)} {x(mx)},{y(mx)}" fill="#1f8a4c" opacity=".07"/>'
g += f'<polygon points="{x(0)},{y(0)} {x(mx)},{y(0)} {x(mx)},{y(mx)}" fill="#c8432f" opacity=".04"/>'
g += f'<line x1="{x(0)}" y1="{y(0)}" x2="{x(mx)}" y2="{y(mx)}" stroke="#1b2740" stroke-width="2" stroke-dasharray="8 7" opacity=".4"/>'
g += f'<text x="{x(6)}" y="{y(108)}" font-size="24" font-weight="800" fill="#1f8a4c" font-family="Inter">UCUZA KAPILAN ↖</text>'
g += f'<text x="{x(110)}" y="{y(4)}" text-anchor="end" font-size="24" font-weight="800" fill="#c8432f" font-family="Inter">PAHALIYA KALAN ↘</text>'
lab = {r['name']: '#15171d' for r in good} | {r['name']: '#c8432f' for r in bad}
for r in R:
    if r['price'] >= 100: lab[r['name']] = '#15171d'
# label offsets (dx, dy, anchor) tweak per player
OFF = {'Dončić': (-18, -10, 'end'), 'Wembanyama': (-18, 26, 'end'), 'Jokić': (-18, 6, 'end'), 'Ball': (16, -14, 'start'),
       'Murphy': (14, -10, 'start'), 'Giddey': (0, 30, 'middle'), 'Sabonis': (16, 6, 'start'), 'George': (-16, 6, 'end'),
       'Gilgeous-Alexander': (-16, -14, 'end'), 'Cunningham': (16, 6, 'start'), 'Jerome': (16, 6, 'start'), 'Williamson': (16, 8, 'start')}
dots = ''; txt = ''
for r in sorted(R, key=lambda r: r['name'] in lab):
    c = '#1f8a4c' if r['surplus'] > 0 else ('#c8432f' if r['surplus'] < 0 else '#9aa0ab'); bg = r['name'] in lab
    dots += f'<circle cx="{x(r["price"]):.1f}" cy="{y(r["worth"]):.1f}" r="{12 if bg else 7}" fill="{c}" opacity="{1 if bg else .5}" stroke="#fff" stroke-width="{3 if bg else 1.5}"/>'
    if bg:
        ln = last(r['dname']); dx, dy, a = OFF.get(ln, (16, 7, 'start'))
        if ln == 'Murphy': continue
        nm = {'Gilgeous-Alexander': 'SGA', 'Antetokounmpo': 'Giannis', 'Ball': 'Ball · Murphy'}.get(ln, ln)
        txt += f'<text x="{x(r["price"])+dx:.0f}" y="{y(r["worth"])+dy:.0f}" text-anchor="{a}" font-size="21" font-weight="800" fill="{lab[r["name"]]}" font-family="Inter" paint-order="stroke" stroke="#fff" stroke-width="5">{E(nm)}</text>'
g += dots + txt
g += f'<text x="{(L+W-Rm)/2}" y="{H-4}" text-anchor="middle" font-size="18" font-weight="800" letter-spacing="2" fill="#7a7f8a" font-family="Inter">DRAFT’TA ÖDENEN →</text>'
g += f'<text x="16" y="{(T+H-B)/2}" text-anchor="middle" font-size="18" font-weight="800" letter-spacing="2" fill="#7a7f8a" font-family="Inter" transform="rotate(-90 16 {(T+H-B)/2})">PERFORMANSIN DEĞERİ →</text>'
svg = f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg">{g}</svg>'
li = lambda r, s: f'<div class="li"><div class="n">{E(r["dname"])}<small>{E(sm(r["team"]))} · ${r["price"]} → ${r["worth"]}</small></div><div class="v">{s}{abs(r["surplus"])}</div></div>'
two = (f'<div class="two"><div class="ls"><h4>▲ EN BÜYÜK KÂR</h4>{"".join(li(r, "+") for r in good)}</div>'
       f'<div class="ls bad"><h4>▼ EN BÜYÜK ZARAR</h4>{"".join(li(r, "−") for r in bad)}</div></div>')
cap = f'<div class="cap">Her nokta bir draft oyuncusu ({len(R)}). <b>Kesikli çizginin üstü:</b> ödediğinden fazlasını veriyor; altı: daha azını.</div>'
foot = f'<b>Değer:</b> maç başı 9 kategori z-skoru sırasına draft’ta ödenen fiyat. Sakatlar ({len(d["out"])}) hariç. ESPN, {thru(d)}’a kadar.'
shot(doc(X, head(f'MihriNBA · DRAFT · {thru(d).upper()}’A KADAR', 'FİYAT vs PERFORMANS') + f'<div class="wrap">{cap}<div class="chart">{svg}</div>{two}<div class="foot">{foot}</div></div>'), sys.argv[2])
