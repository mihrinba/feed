"""Panorama: güç sıralaması + playoff ihtimali tek sayfada (21 Ara 2026, Serhat: "güç sıralaması ve playoff ihtimalini tek sayfada şık").

    python3 site/rontgen/render_panorama.py content.json cikti.png

content.json içinde c["panorama"] = {
  "title": "PANORAMA", "lead": "HTML",
  "spots": 8,                                                   # playoff çizgisi bu satırdan sonra
  "rows": [{"team": "Roosters", "lig": 1, "pts": "47,5", "pts_n": 47.5, "po": 100, "prev": 100,
            "form": [85, 54, …], "trend": "up|dn|eq", "note": "HTML (en çok ~70 harf, iki satır; satırlar sabit 92 px): ne bekliyoruz — yalnız takım için önemli olan (pahalı / yıldız oyuncunun uzun yokluğu ya da dönüşü, belirgin form); 3–5 maçlık kısa sakatlık yazılmaz"}],   # puan tablosu sırasıyla
  "foot": "HTML"
}
Sütunlar (21 Ara 18:30, Serhat): tablo sırası · takım + altında tek satır "ne bekliyoruz" (ör. "Fox ve Banchero dönünce çıkışa geçer") ·
lidere fark (liderde yalnız çizgi, diğerleri +fark) · form: haftalık "herkesle" oranının 3 haftalık kayan ortalaması, 8 hafta mini çizgi,
çizgi rengi son 3 haftanın düzeyi (≥%60 yeşil, ≤%35 kırmızı, arası gri), ok yönü (▲ / ▼ / →: son 3 hafta sezon ortalamasının 8 puan üstü / altı) · playoff ihtimali çubuğu + geçen haftaya göre değişim.
8. satırdan sonra kesik çizgi: playoff çizgisi. Eşleşme rekoru ve güç sırası rozeti yok (güç sırası "sıra değişimi" gibi okunuyordu).
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_v2 import head, doc  # noqa: E402
from brosur import shot  # noqa: E402

E = html.escape
EXTRA = """
.lead{font-size:24px;line-height:1.4;color:#3d4350;white-space:normal;margin:0 6px 22px}
.lead b{color:#15171d}
.pn{background:#fff;border-radius:26px;padding:8px 24px 12px}
.pn .ch,.pn .pr{display:grid;grid-template-columns:44px minmax(0,1fr) 96px 150px 262px;align-items:center;gap:14px}
.pn .ch{height:48px;font-size:15px;font-weight:800;letter-spacing:.12em;color:#8a909c;border-bottom:2px solid #e6e9ef}
.pn .ch span{text-align:center}.pn .ch span:nth-child(2),.pn .ch span:nth-child(5){text-align:left}
.pn .pr{height:92px}
.pn .pr+.pr{border-top:1px solid #f0f2f6}
.pn .rk{font-family:Oswald;font-size:34px;font-weight:700;color:#16213a;text-align:center}
.pn .tm{font-family:Oswald;font-size:31px;font-weight:700;color:#15171d;line-height:1}
.pn .tm small{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-family:Inter;font-size:16px;font-weight:500;color:#5d6370;margin-top:6px;white-space:normal;line-height:1.3;max-height:42px}
.pn .tm small b{color:#15171d;font-weight:700;white-space:normal}
.pn .pt{font-family:Oswald;font-size:32px;font-weight:700;color:#8a909c;text-align:center}
.pn .pt.ld{color:#16213a}.pn .pt.ld small{display:block;font-family:Inter;font-size:13px;font-weight:800;letter-spacing:.1em;color:#ff6a2b;margin-top:2px}
.pn .fm{display:flex;align-items:center;gap:6px;justify-content:center}
.pn .fm svg{width:112px;height:40px;overflow:visible}
.pn .fm b{font-size:22px;line-height:1}
.pn .fm.lg path{stroke:#1f9d55}.pn .fm.lg circle{fill:#1f9d55}.pn .fm.lr path{stroke:#d64531}.pn .fm.lr circle{fill:#d64531}
.pn .fm.lm path{stroke:#9aa1ad}.pn .fm.lm circle{fill:#9aa1ad}
.pn .fm.up b{color:#1f9d55}.pn .fm.dn b{color:#d64531}.pn .fm.eq b{color:#9aa1ad}
.pn .po{display:grid;grid-template-columns:minmax(0,1fr) 78px 50px;align-items:center;gap:8px}
.pn .bt{height:24px;border-radius:12px;background:#eef0f4;overflow:hidden}
.pn .bt i{display:block;height:100%;border-radius:12px}
.pn .pv{font-family:Oswald;font-size:32px;font-weight:700;text-align:right}
.pn .dl{font-size:16px;font-weight:800}
.pn .dl.up{color:#1f9d55}.pn .dl.dn{color:#d64531}.pn .dl.eq{color:#c3c8d0}
.pn .cg i{background:#1f9d55}.pn .cg .pv{color:#1f9d55}.pn .cb i{background:#3b6fd8}.pn .cb .pv{color:#3b6fd8}
.pn .co i{background:#ff6a2b}.pn .co .pv{color:#ff6a2b}.pn .cr i{background:#d64531}.pn .cr .pv{color:#d64531}
.pn .cut{display:flex;align-items:center;gap:14px;height:32px;font-size:15px;font-weight:800;letter-spacing:.14em;color:#d64531}
.pn .cut::before,.pn .cut::after{content:"";flex:1;border-top:3px dashed #d64531;opacity:.7}
"""


def spark(v, trend):
    """8 haftalık form: 3 haftalık kayan ortalama, 0–100 ölçeği; son nokta işaretli."""
    sm = [sum(v[max(0, i - 2):i + 1]) / len(v[max(0, i - 2):i + 1]) for i in range(len(v))]
    W, H = 112, 40; n = len(sm)
    pts = [(W * i / (n - 1), H - H * x / 100) for i, x in enumerate(sm)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    x, y = pts[-1]
    return (f'<svg viewBox="0 0 {W} {H}"><line x1="0" y1="{H/2}" x2="{W}" y2="{H/2}" stroke="#e3e6ec" stroke-width="2" stroke-dasharray="4 4"/>'
            f'<path d="{d}" fill="none" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6"/></svg>')


def page(c):
    p = c["panorama"]; rows = p["rows"]; cut = p.get("spots", 8); lead_pts = rows[0]["pts_n"]
    out = ['<div class="pn"><div class="ch"><span>#</span><span>TAKIM · NE BEKLİYORUZ</span><span>LİDERE</span><span>FORM</span><span>PLAYOFF İHTİMALİ</span></div>']
    for i, r in enumerate(rows):
        if i == cut:
            out.append(f'<div class="cut">{E(p.get("cut_label", "PLAYOFF ÇİZGİSİ"))}</div>')
        gap = lead_pts - r["pts_n"]
        pt = ('<div class="pt ld">—</div>' if gap < .05
              else f'<div class="pt">+{gap:.1f}</div>'.replace(".", ","))
        tr = r.get("trend", "eq")
        s3 = sum(r["form"][-3:]) / 3; lv = "lg" if s3 >= 60 else "lr" if s3 <= 35 else "lm"
        fm = f'<div class="fm {tr} {lv}">{spark(r["form"], tr)}<b>{"▲" if tr == "up" else "▼" if tr == "dn" else "→"}</b></div>'
        cc = "cg" if r["po"] >= 90 else "cb" if r["po"] >= 50 else "co" if r["po"] >= 20 else "cr"
        ch = r["po"] - r["prev"]
        dl = f'<span class="dl up">▲{ch}</span>' if ch > 0 else f'<span class="dl dn">▼{-ch}</span>' if ch < 0 else '<span class="dl eq">–</span>'
        out.append(f'<div class="pr {cc}"><div class="rk">{r["lig"]}</div>'
                   f'<div class="tm">{E(r["team"])}<small>{r.get("note", "")}</small></div>{pt}{fm}'
                   f'<div class="po"><div class="bt"><i style="width:{max(2, r["po"])}%"></i></div><div class="pv">%{r["po"]}</div>{dl}</div></div>')
    out.append('</div>')
    body = (f'<div class="wrap"><div class="lead">{p["lead"]}</div>{"".join(out)}'
            + (f'<div class="foot">{p["foot"]}</div>' if p.get("foot") else "") + '</div>')
    return doc(head(c, f'<div class="ttl">{E(p["title"])}</div>') + body).replace("</style>", EXTRA + "</style>", 1)


if __name__ == "__main__":
    src, out = sys.argv[1:3]
    shot(page(json.load(open(src))), out)
    print(out)
