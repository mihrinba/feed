"""Panorama: güç sıralaması + playoff ihtimali tek sayfada (21 Ara 2026, Serhat: "güç sıralaması ve playoff ihtimalini tek sayfada şık").

    python3 site/rontgen/render_panorama.py content.json cikti.png

content.json içinde c["panorama"] = {
  "title": "PANORAMA", "lead": "HTML",
  "tiers": [["ZİRVE", 0, 2], ["PEŞİNDE", 3, 6], ...],          # satır aralıkları (0 tabanlı, dahil)
  "rows": [{"team": "Roosters", "rec": "8–0", "lig": 1, "power": 1, "ap": 84, "po": 100, "prev": 100}],   # güç sırasıyla
  "notes": [{"tone": "g|r|b|o", "k": "ŞANSLI", "line": "HTML"}],
  "foot": "HTML"
}
Sütunlar: güç sırası · takım (eşleşme rekoru, puan tablosundaki yeri: yeşil = gücünden yukarıda, kırmızı = aşağıda) · herkesle % ·
playoff ihtimali çubuğu (renk: ≥90 yeşil, ≥50 mavi, ≥20 turuncu, altı kırmızı) + geçen haftaya göre değişim.
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_v2 import head, doc  # noqa: E402
from brosur import shot  # noqa: E402

E = html.escape
EXTRA = """
.lead{font-size:24px;line-height:1.4;color:#3d4350;white-space:normal;margin:0 6px 22px}
.lead b{color:#15171d}
.pn{background:#fff;border-radius:26px;padding:10px 26px 14px}
.pn .ch,.pn .pr{display:grid;grid-template-columns:52px minmax(0,1fr) 120px 360px;align-items:center;gap:16px}
.pn .ch{height:44px;font-size:16px;font-weight:800;letter-spacing:.12em;color:#8a909c}
.pn .ch span:nth-child(3){text-align:center}
.pn .tr{font-family:Oswald;font-size:18px;font-weight:700;letter-spacing:.16em;color:#16213a;opacity:.55;padding:12px 0 2px;border-top:2px solid #e6e9ef}
.pn .pr{height:64px}
.pn .pr+.pr{border-top:1px solid #f0f2f6}
.pn .rk{font-family:Oswald;font-size:34px;font-weight:700;color:#16213a;text-align:center}
.pn .tm{font-family:Oswald;font-size:32px;font-weight:700;color:#15171d;line-height:1;overflow:hidden;text-overflow:ellipsis}
.pn .tm small{display:block;font-family:Inter;font-size:16px;font-weight:600;color:#8a909c;margin-top:8px}
.pn .tm small b{font-weight:800}.pn .tm small .up{color:#1f9d55}.pn .tm small .dn{color:#d64531}
.pn .ap{font-family:Oswald;font-size:38px;font-weight:700;color:#16213a;text-align:center}
.pn .ap small{font-size:20px;color:#8a909c;margin-right:2px}
.pn .po{display:grid;grid-template-columns:minmax(0,1fr) 86px 60px;align-items:center;gap:10px}
.pn .bt{height:24px;border-radius:12px;background:#eef0f4;overflow:hidden}
.pn .bt i{display:block;height:100%;border-radius:12px}
.pn .pv{font-family:Oswald;font-size:34px;font-weight:700;text-align:right}
.pn .dl{font-size:17px;font-weight:800;text-align:left}
.pn .dl.up{color:#1f9d55}.pn .dl.dn{color:#d64531}.pn .dl.eq{color:#b8bec8}
.pn .cg i{background:#1f9d55}.pn .cg .pv{color:#1f9d55}.pn .cb i{background:#3b6fd8}.pn .cb .pv{color:#3b6fd8}
.pn .co i{background:#ff6a2b}.pn .co .pv{color:#ff6a2b}.pn .cr i{background:#d64531}.pn .cr .pv{color:#d64531}
.nt{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;margin-top:22px}
.nt .a{padding:18px 20px 20px}
.nt .a .ln{font-size:19px;margin-top:8px}
"""


def page(c):
    p = c["panorama"]; rows = p["rows"]; T = {a: (n, b) for n, a, b in p["tiers"]}
    out = ['<div class="pn"><div class="ch"><span></span><span>GÜÇ SIRASI</span><span>HERKESLE</span><span>PLAYOFF İHTİMALİ</span></div>']
    for i, r in enumerate(rows):
        if i in T:
            out.append(f'<div class="tr">{E(T[i][0])}</div>')
        d = r["lig"] - r["power"]
        lc = "up" if d < 0 else "dn" if d > 0 else ""
        cc = "cg" if r["po"] >= 90 else "cb" if r["po"] >= 50 else "co" if r["po"] >= 20 else "cr"
        ch = r["po"] - r["prev"]
        dl = f'<span class="dl up">▲{ch}</span>' if ch > 0 else f'<span class="dl dn">▼{-ch}</span>' if ch < 0 else '<span class="dl eq">–</span>'
        out.append(f'<div class="pr {cc}"><div class="rk">{r["power"]}</div>'
                   f'<div class="tm">{E(r["team"])}<small>{E(r["rec"])} · <b class="{lc}">tabloda {r["lig"]}.</b></small></div>'
                   f'<div class="ap">%{r["ap"]}</div>'
                   f'<div class="po"><div class="bt"><i style="width:{max(2, r["po"])}%"></i></div><div class="pv">%{r["po"]}</div>{dl}</div></div>')
    out.append('</div>')
    nt = "".join(f'<div class="a {E(n.get("tone", "b"))}"><div class="k">{E(n["k"])}</div><div class="ln">{n["line"]}</div></div>' for n in p.get("notes", []))
    body = (f'<div class="wrap"><div class="lead">{p["lead"]}</div>{"".join(out)}'
            + (f'<div class="nt">{nt}</div>' if nt else "")
            + (f'<div class="foot">{p["foot"]}</div>' if p.get("foot") else "") + '</div>')
    return doc(head(c, f'<div class="ttl">{E(p["title"])}</div>') + body).replace("</style>", EXTRA + "</style>", 1)


if __name__ == "__main__":
    src, out = sys.argv[1:3]
    shot(page(json.load(open(src))), out)
    print(out)
