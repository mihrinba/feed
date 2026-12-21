"""Röntgen ek sayfaları (14 Ara 2026, Serhat: "başka birkaç sayfa daha üret, yeni içeriklerle, muhabbet açsın").

    python3 site/rontgen/render_ek.py <anahtar> content.json cikti.png

content.json içinde c["ek"][<anahtar>] = {
  "title": "KIL PAYI", "lead": "tek cümle (HTML: <b>)",
  "cards": [{"tone": "o|g|r|b", "k": "küçük başlık", "team": "büyük satır", "big": "1", "unit": "sayı", "line": "HTML",
             "sub": "büyük satırın yanında gri not (isteğe bağlı)",
             "swing": [["5–4", "GERÇEK SKOR", "w"], ["2–7", "MURRAY'SİZ", "l"]]}],   # isteğe bağlı: önce → sonra skor kutuları (w yeşil, l kırmızı)
  "table": {"title": "SEZON · …", "rows": [["ad", "alt satır", "değer"]], "unit": "…"},   # isteğe bağlı
  "foot": "HTML"
}
week / range üst seviyede (render_v2 ile aynı). Tasarım render_v2 ile aynı (dikey 1080 px).
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_v2 import CSS, head, doc  # noqa: E402
from brosur import shot  # noqa: E402

E = html.escape
EXTRA = """
.ek1{display:grid;grid-template-columns:1fr;gap:16px}
.ek1 .a .tm{font-size:40px;white-space:normal}
.ek1 .a .row{display:flex;align-items:baseline;gap:18px}
.ek1 .a .bg{font-size:70px}
.lead{font-size:24px;line-height:1.4;color:#3d4350;white-space:normal;margin:0 6px 22px}
.lead b{color:#15171d}
.rr b.n{color:#16213a}
.ek1 .a .sub{font-size:22px;color:#8a909c;font-weight:600;white-space:nowrap}
.sw{display:flex;align-items:center;gap:18px;margin:14px 0 12px}
.sw .bx{border-radius:14px;padding:10px 22px 8px;text-align:center;min-width:170px}
.sw .bx b{display:block;font-family:Oswald,sans-serif;font-size:58px;line-height:1;font-weight:700}
.sw .bx span{display:block;font-size:15px;font-weight:800;letter-spacing:.12em;margin-top:6px}
.sw .w{background:#e3f4ea;color:#1f9d55}.sw .l{background:#fbe5e2;color:#d6452f}
.sw .ar{font-size:44px;color:#9aa1ad;font-weight:700}
"""


def page(c, key):
    e = c["ek"][key]
    cards = "".join(
        f'<div class="a {E(x.get("tone", "o"))}"><div class="k">{E(x.get("k", ""))}</div>'
        f'<div class="row"><div class="tm">{E(x["team"])}</div>'
        + (f'<div class="sub">{E(x["sub"])}</div>' if x.get("sub") else "") + '</div>'
        + ('<div class="sw">' + '<div class="ar">→</div>'.join(
            f'<div class="bx {E(t)}"><b>{E(v)}</b><span>{E(l)}</span></div>' for v, l, t in x["swing"]) + '</div>'
           if x.get("swing") else "")
        + (f'<div class="bg">{E(x["big"])}<small>{E(x.get("unit", ""))}</small></div>' if x.get("big") else "")
        + f'<div class="ln">{x["line"]}</div></div>'
        for x in e.get("cards", []))
    tb = ""
    if e.get("table"):
        t = e["table"]
        tb = (f'<h3 style="margin-top:34px">{E(t["title"])}</h3><div class="rv">'
              + "".join(f'<div class="rr"><span class="pn">{E(n)}<small>{E(s)}</small></span><b class="n">{E(str(v))}<small>{E(t.get("unit", ""))}</small></b></div>'
                        for n, s, v in t["rows"]) + '</div>')
    body = (f'<div class="wrap"><div class="lead">{e["lead"]}</div><div class="ek1">{cards}</div>{tb}'
            + (f'<div class="foot">{e["foot"]}</div>' if e.get("foot") else "") + '</div>')
    html_ = doc(head(c, f'<div class="ttl">{E(e["title"])}</div>') + body).replace("</style>", EXTRA + "</style>", 1)
    return html_


if __name__ == "__main__":
    key, src, out = sys.argv[1:4]
    c = json.load(open(src))
    shot(page(c, key), out)
    print(out)
