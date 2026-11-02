"""Draft karnesi: üç fiyat grubunda (40+, 10–39, 1–9) fiyatına göre en iyi 3 oyuncu.

    python3 site/rontgen/render_draft.py draftval.json cikti.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brosur import *  # noqa
X = """
.tier{margin-top:34px} .tier:first-child{margin-top:0}
.th{display:flex;align-items:center;gap:14px;margin:0 4px 14px}
.th b{font-family:Oswald;font-size:34px;font-weight:700;letter-spacing:.06em;color:#1b2740}
.th span{font-family:Oswald;font-size:26px;font-weight:600;color:#fff;background:#ff6a2b;border-radius:10px;padding:0 12px}
.th em{font-style:normal;font-size:18px;font-weight:700;color:#7a7f8a;margin-left:auto}
.row{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.cd{background:#fff;border-radius:22px;padding:18px 20px 16px;min-width:0;display:flex;flex-direction:column}
.cd.one{background:#1b2740;color:#fff}
.own{display:flex;justify-content:space-between;align-items:center}
.own span{font-size:22px;font-weight:800;color:#1b2740;background:#e3e8f1;border-radius:999px;padding:6px 16px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cd.one .own span{background:#ff6a2b;color:#fff}
.own i{font-style:normal;font-family:Oswald;font-size:26px;font-weight:700;color:#c3c9d4}
.cd.one .own i{color:#ff6a2b}
.n{font-family:Oswald;font-size:38px;font-weight:700;line-height:1.2;margin-top:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.nums{display:grid;grid-template-columns:1fr 1fr;margin-top:10px;border-top:1px solid #e6eaf2;padding-top:10px}
.cd.one .nums{border-color:rgba(255,255,255,.15)}
.nums div+div{border-left:1px solid #e6eaf2;padding-left:14px}
.cd.one .nums div+div{border-color:rgba(255,255,255,.15)}
.nums b{display:block;font-family:Oswald;font-size:58px;font-weight:700;line-height:1}
.nums small{display:block;font-size:14px;font-weight:800;letter-spacing:.08em;color:#7a7f8a;margin-top:4px}
.cd.one .nums small{color:#aab4c8}
.k{margin-top:12px;font-size:16px;font-weight:600;color:#7a7f8a;white-space:nowrap}
.cd.one .k{color:#aab4c8}
.k b{font-family:Oswald;font-size:21px;font-weight:600;color:#1f8a4c}
.cd.one .k b{color:#3fd07f}
.k u{text-decoration:none;font-family:Oswald;font-size:19px;font-weight:600;color:#4d5360}
.cd.one .k u{color:#d6dbe6}
"""
def nm(n):
    n2 = ' '.join(w for w in n.split() if w not in ('Jr.', 'III', 'II'))
    return n2 if len(n2) <= 14 else n2[0] + '. ' + last(n2)
def card(r, i):
    pg = r['pg']
    return (f'<div class="cd {"one" if i == 0 else ""}"><div class="own"><span>{E(sm(r["team"]))}</span><i>{i+1}</i></div>'
            f'<div class="n">{E(nm(r["dname"]))}</div>'
            f'<div class="nums"><div><b>${r["price"]}</b><small>ALINDI</small></div><div><b>#{r["rank"]}</b><small>MAÇ BAŞI SIRA</small></div></div>'
            f'<div class="k"><b>+${r["surplus"]}</b> kâr · <u>{f1(pg["pts"])}</u> sy · <u>{f1(pg["reb"])}</u> rb · <u>{f1(pg["ast"])}</u> as</div></div>')
d = json.load(open(sys.argv[1])); R = d['rows']
tiers = [('YILDIZ ALIMLAR', '$40+', 40, 999), ('ORTA ALIMLAR', '$10–39', 10, 39), ('UCUZ ALIMLAR', '$1–9', 1, 9)]
body = ''
for t, k, lo, hi in tiers:
    g = sorted([r for r in R if lo <= r['price'] <= hi], key=lambda r: -r['surplus'])[:3]
    body += f'<div class="tier"><div class="th"><b>{t}</b><span>{k}</span><em>fiyatına göre en iyi 3</em></div><div class="row">{"".join(card(r, i) for i, r in enumerate(g))}</div></div>'
foot = (f'<b>Maç başı sıra:</b> 9 kategori z-skoru toplamıyla, sağlam oyuncular arasında. <b>Kâr:</b> o sıradaki oyuncuya draft’ta ödenen fiyat − bu oyuncuya ödenen. '
        f'Sakatlar ({len(d["out"])}: IL, hiç oynamayan, 2+ maç kaçıran) hariç. ESPN, {thru(d)}’a kadar.')
shot(doc(X, head(f'MihriNBA · 2026-27 · {thru(d).upper()}’A KADAR', 'DRAFT KARNESİ') + f'<div class="wrap">{body}<div class="foot">{foot}</div></div>'), sys.argv[2])
