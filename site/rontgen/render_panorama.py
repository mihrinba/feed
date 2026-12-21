"""Panorama: güç sıralaması + playoff ihtimali tek sayfada (21 Ara 2026, Serhat: "güç sıralaması ve playoff ihtimalini tek sayfada şık").

    python3 site/rontgen/render_panorama.py content.json cikti.png

content.json içinde c["panorama"] = {
  "title": "PANORAMA", "lead": "HTML",
  "spots": 8,                                                   # playoff çizgisi bu satırdan sonra
  "rows": [{"team": "Roosters", "rec": "8–0", "lig": 1, "pts": "47,5", "power": 1, "po": 100, "prev": 100}],   # puan tablosu sırasıyla
  "notes": [{"tone": "g|r|b|o", "k": "ŞANSLI", "line": "HTML"}],
  "foot": "HTML"
}
Sütunlar (21 Ara 18:26, Serhat: "lig sıralamasına göre sırala, ilk bakışta anlaşılır olsun"): tablo sırası · takım (eşleşme rekoru) · puan ·
güç sırası (herkesle oranı; ▲ yeşil = gücü tablodaki yerinden iyi, ▼ kırmızı = kötü) · playoff ihtimali çubuğu (≥90 yeşil, ≥50 mavi,
≥20 turuncu, altı kırmızı) + geçen haftaya göre değişim. 8. satırdan sonra kesik çizgi: playoff çizgisi.
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_v2 import head, doc  # noqa: E402
from brosur import shot  # noqa: E402

E = html.escape
EXTRA = """
.lead{font-size:24px;line-height:1.4;color:#3d4350;white-space:normal;margin:0 6px 22px}
.lead b{color:#15171d}
.pn{background:#fff;border-radius:26px;padding:8px 26px 14px}
.pn .ch,.pn .pr{display:grid;grid-template-columns:50px minmax(0,1fr) 110px 120px 330px;align-items:center;gap:14px}
.pn .ch{height:50px;font-size:16px;font-weight:800;letter-spacing:.12em;color:#8a909c;border-bottom:2px solid #e6e9ef}
.pn .ch span{text-align:center}.pn .ch span:nth-child(2),.pn .ch span:nth-child(5){text-align:left}
.pn .pr{height:68px}
.pn .pr+.pr{border-top:1px solid #f0f2f6}
.pn .rk{font-family:Oswald;font-size:36px;font-weight:700;color:#16213a;text-align:center}
.pn .tm{font-family:Oswald;font-size:33px;font-weight:700;color:#15171d;line-height:1;overflow:hidden;text-overflow:ellipsis}
.pn .tm small{display:block;font-family:Inter;font-size:17px;font-weight:600;color:#8a909c;margin-top:8px}
.pn .pt{font-family:Oswald;font-size:38px;font-weight:700;color:#16213a;text-align:center}
.pn .gc{display:flex;justify-content:center}
.pn .gp{font-family:Oswald;font-size:28px;font-weight:700;border-radius:12px;padding:2px 14px;min-width:78px;text-align:center;background:#f1f3f6;color:#6b717d}
.pn .gp.up{background:#e3f4ea;color:#1f9d55}.pn .gp.dn{background:#fbe5e2;color:#d64531}
.pn .po{display:grid;grid-template-columns:minmax(0,1fr) 84px 54px;align-items:center;gap:10px}
.pn .bt{height:26px;border-radius:13px;background:#eef0f4;overflow:hidden}
.pn .bt i{display:block;height:100%;border-radius:13px}
.pn .pv{font-family:Oswald;font-size:34px;font-weight:700;text-align:right}
.pn .dl{font-size:17px;font-weight:800}
.pn .dl.up{color:#1f9d55}.pn .dl.dn{color:#d64531}.pn .dl.eq{color:#c3c8d0}
.pn .cg i{background:#1f9d55}.pn .cg .pv{color:#1f9d55}.pn .cb i{background:#3b6fd8}.pn .cb .pv{color:#3b6fd8}
.pn .co i{background:#ff6a2b}.pn .co .pv{color:#ff6a2b}.pn .cr i{background:#d64531}.pn .cr .pv{color:#d64531}
.pn .cut{display:flex;align-items:center;gap:14px;height:34px;font-size:15px;font-weight:800;letter-spacing:.14em;color:#d64531}
.pn .cut::before,.pn .cut::after{content:"";flex:1;border-top:3px dashed #d64531;opacity:.7}
.nt{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;margin-top:22px}
.nt .a{padding:18px 20px 20px}
.nt .a .ln{font-size:19px;margin-top:8px}
"""


def page(c):
    p = c["panorama"]; rows = p["rows"]; cut = p.get("spots", 8)
    out = ['<div class="pn"><div class="ch"><span>#</span><span>TAKIM</span><span>PUAN</span><span>GÜÇ SIRASI</span><span>PLAYOFF İHTİMALİ</span></div>']
    for i, r in enumerate(rows):
        if i == cut:
            out.append(f'<div class="cut">{E(p.get("cut_label", "PLAYOFF ÇİZGİSİ"))}</div>')
        d = r["power"] - r["lig"]
        gp = (f'<span class="gp up">{r["power"]} ▲</span>' if d < 0 else f'<span class="gp dn">{r["power"]} ▼</span>' if d > 0
              else f'<span class="gp">{r["power"]}</span>')
        cc = "cg" if r["po"] >= 90 else "cb" if r["po"] >= 50 else "co" if r["po"] >= 20 else "cr"
        ch = r["po"] - r["prev"]
        dl = f'<span class="dl up">▲{ch}</span>' if ch > 0 else f'<span class="dl dn">▼{-ch}</span>' if ch < 0 else '<span class="dl eq">–</span>'
        out.append(f'<div class="pr {cc}"><div class="rk">{r["lig"]}</div>'
                   f'<div class="tm">{E(r["team"])}<small>{E(r["rec"])}</small></div>'
                   f'<div class="pt">{E(r["pts"])}</div><div class="gc">{gp}</div>'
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
