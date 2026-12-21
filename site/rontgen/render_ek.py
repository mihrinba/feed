"""Röntgen ek sayfaları (14 Ara 2026, Serhat: "başka birkaç sayfa daha üret, yeni içeriklerle, muhabbet açsın").

    python3 site/rontgen/render_ek.py <anahtar> content.json cikti.png

content.json içinde c["ek"][<anahtar>] = {
  "title": "KIL PAYI", "lead": "tek cümle (HTML: <b>)",
  "cards": [{"tone": "o|g|r|b", "k": "küçük başlık", "team": "büyük satır", "big": "1", "unit": "sayı", "line": "HTML",
             "sub": "büyük satırın yanında gri not (isteğe bağlı)",
             "swing": [["5–4", "GERÇEK SKOR", "w"], ["2–7", "MURRAY'SİZ", "l"]]}],   # isteğe bağlı: önce → sonra skor kutuları (w yeşil, l kırmızı)
  "table": {"title": "SEZON · …", "rows": [["ad", "alt satır", "değer"]], "unit": "…", "dense": true},   # isteğe bağlı; dense: sıkı satırlar; "tables": [..] birden çok tablo
  "squares": {"title": "…", "cols": ["1", …] | null, "head": [["etiket", "kod"], …] | null,
              "rows": [["AD", "alt not", "wwwl…", "8–0", "g|r|o|b", ["", "SKY", …]]]},   # 6. alan isteğe bağlı: karelerin içine kısa yazı (ör. kaybedilen haftanın rakibi)   # isteğe bağlı, kartlardan önce: her olay bir kare
      # kodlar: w yeşil (kazandı / oynadı), l kırmızı (kaybetti), t gri (berabere), s açık yeşil (beklenen kadar),
      # x turuncu (beklenenden fazla), m boş gri (kaçırdı). head: ilk satırın üstünde parçaları adlandırır; cols: sütun başlıkları
  "bars": {"title": "…", "rows": [["FG%", "alt not", 100, "8–0", "g|r|o|b", 64]],   # isteğe bağlı, kartlardan önce: yüzde çubukları
           "legend": "HTML"},   # 6. alan isteğe bağlı: beklenen değer çizgisi (%); legend: çubukların üstünde nasıl okunur (<u></u> çizgi, <i class=gr></i> yeşil çubuk)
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
.br{background:#fff;border-radius:22px;padding:18px 28px;margin-bottom:22px}
.br .bl{display:grid;grid-template-columns:340px minmax(0,1fr) 110px;align-items:center;gap:18px;min-height:64px;padding:4px 0}
.br .bl+.bl{border-top:1px solid #eef0f4}
.br .bn{font-family:Oswald,sans-serif;font-size:28px;font-weight:700;color:#15171d;line-height:1}
.br .bn small{display:block;font-family:Inter,sans-serif;font-size:15px;font-weight:600;color:#7a808c;margin-top:4px;white-space:normal;line-height:1.25}
.br .bt{height:22px;border-radius:11px;background:#eef0f4;overflow:hidden;position:relative}
.br .bt u{position:absolute;top:-4px;bottom:-4px;width:5px;margin-left:-2px;background:#15171d;border-radius:2px}
.br .bt.m{overflow:visible}
.br .blg{font-family:Inter,sans-serif;letter-spacing:0;text-transform:none;white-space:normal;line-height:1.45;font-size:19px;color:#3d4350;font-weight:500;padding:8px 0 14px;border-bottom:1px solid #eef0f4}
.br .blg b{color:#15171d}.br .blg .gr{display:inline-block;width:34px;height:14px;border-radius:7px;background:#1f9d55;vertical-align:-1px;margin-right:6px}
.br .blg u{display:inline-block;width:5px;height:20px;background:#15171d;border-radius:2px;vertical-align:-3px;margin:0 6px 0 0}
.br .bt i{display:block;height:100%;border-radius:11px}
.br .bv{font-family:Oswald,sans-serif;font-size:34px;font-weight:700;text-align:right}
.br .g i{background:#1f9d55}.br .g .bv{color:#1f9d55}.br .r i{background:#d6452f}.br .r .bv{color:#d6452f}
.br .o i{background:#ff6b2c}.br .o .bv{color:#ff6b2c}.br .b i{background:#3b6fd8}.br .b .bv{color:#3b6fd8}
.sq{background:#fff;border-radius:22px;padding:14px 28px 18px;margin-bottom:22px}
.sq .sr{display:grid;grid-template-columns:250px minmax(0,1fr) 110px;align-items:center;gap:18px;min-height:52px}
.sq .sr+.sr{border-top:1px solid #eef0f4}
.sq .sn{font-family:Oswald,sans-serif;font-size:28px;font-weight:700;color:#15171d;line-height:1}
.sq .sn small{display:block;font-family:Inter,sans-serif;font-size:15px;font-weight:600;color:#7a808c;margin-top:4px;line-height:1.25}
.sq .cells{display:flex;gap:4px}
.sq .cells i{flex:1;height:30px;border-radius:5px;display:block;max-width:56px;font-style:normal;font-size:13px;font-weight:800;
  color:#fff;text-align:center;line-height:30px;letter-spacing:.02em;overflow:hidden}
.sq .w{background:#1f9d55}.sq .l{background:#d6452f}.sq .t{background:#b8bec8}
.sq .s{background:#a8dcbd}.sq .x{background:#ff6b2c}.sq .m{background:#fff;box-shadow:inset 0 0 0 2px #d6dae1}
.sq .sv{font-family:Oswald,sans-serif;font-size:34px;font-weight:700;text-align:right}
.sq .g .sv{color:#1f9d55}.sq .r .sv{color:#d6452f}.sq .o .sv{color:#ff6b2c}.sq .b .sv{color:#3b6fd8}
.sq .sqh{display:grid;grid-template-columns:250px minmax(0,1fr) 110px;gap:18px;padding-bottom:6px}
.sq .sqh .seg{display:flex;gap:4px}
.sq .sqh .seg span{font-size:15px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;white-space:nowrap;
  border-bottom:3px solid currentColor;padding-bottom:4px;text-align:center}
.sq .sqh .seg .cs{flex:1;max-width:56px;border:0;color:#8a909c;font-weight:700;letter-spacing:0}
.sq .hs{color:#5fb985}.sq .hx{color:#ff6b2c}.sq .hm{color:#a2a8b3}.sq .hw{color:#1f9d55}
.ek1.cmp{gap:12px}
.ek1 .a.cm{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:18px;padding:16px 24px 16px 30px}
.ek1 .a.cm .tm{font-size:34px}.ek1 .a.cm .sub{font-size:19px}
.ek1 .a.cm .ln{font-size:18px;margin-top:6px;line-height:1.3}
.ek1 .a.cm .sw{margin:0;gap:10px}.ek1 .a.cm .sw .bx{min-width:118px;padding:8px 12px 6px}
.ek1 .a.cm .sw .bx b{font-size:44px}.ek1 .a.cm .sw .bx span{font-size:12px}.ek1 .a.cm .rv.dz .rr{padding:4px 0}.rv.dz .rr .pn{font-size:23px}.rv.dz .rr .pn small{font-size:16px;margin-top:1px}.rv.dz .rr b{font-size:32px}
.sw .ar{font-size:30px}
.rv.dz .rr{padding:4px 0}.rv.dz .rr .pn{font-size:23px}.rv.dz .rr .pn small{font-size:16px;margin-top:1px}.rv.dz .rr b{font-size:32px}
.sw .ar{font-size:44px;color:#9aa1ad;font-weight:700}
"""


def page(c, key):
    e = c["ek"][key]
    if e.get("compact"):   # 21 Ara: her eşleşme bir satır (maçın adamı 7 maç): solda başlık + ad + cümle, sağda skor kutuları
        cards = "".join(
            f'<div class="a cm {E(x.get("tone", "o"))}"><div class="cl"><div class="k">{E(x.get("k", ""))}</div>'
            f'<div class="row"><div class="tm">{E(x["team"])}</div>' + (f'<div class="sub">{E(x["sub"])}</div>' if x.get("sub") else "") + '</div>'
            f'<div class="ln">{x["line"]}</div></div>'
            + ('<div class="sw">' + '<div class="ar">→</div>'.join(
                f'<div class="bx {E(t)}"><b>{E(v)}</b><span>{E(l)}</span></div>' for v, l, t in x["swing"]) + '</div>' if x.get("swing") else "")
            + '</div>' for x in e.get("cards", []))
    else:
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
    for t in (e.get("tables") or ([e["table"]] if e.get("table") else [])):   # "tables": birden çok tablo alt alta
        tb += (f'<h3 style="margin-top:22px">{E(t["title"])}</h3><div class="rv{" dz" if t.get("dense") else ""}">'
               + "".join(f'<div class="rr"><span class="pn">{E(n)}<small>{E(s)}</small></span><b class="n">{E(str(v))}<small>{E(t.get("unit", ""))}</small></b></div>'
                         for n, s, v in t["rows"]) + '</div>')
    sq = ""
    if e.get("squares"):
        q = e["squares"]; first = q["rows"][0][2]
        hd = ""
        if q.get("head"):
            segs = "".join(f'<span class="h{E(k)}" style="flex:{first.count(k)} 0 0">{E(lbl)}</span>' for lbl, k in q["head"] if first.count(k))
            hd = f'<div class="sqh"><div></div><div class="seg">{segs}</div><div></div></div>'
        elif q.get("cols"):
            hd = ('<div class="sqh"><div></div><div class="seg">' + "".join(f'<span class="cs">{E(x)}</span>' for x in q["cols"])
                  + '</div><div></div></div>')
        sq = (f'<h3>{E(q["title"])}</h3><div class="sq">{hd}'
              + "".join(f'<div class="sr {E(r[4])}"><div class="sn">{E(r[0])}<small>{E(r[1])}</small></div>'
                        f'<div class="cells">' + "".join(f'<i class="{E(ch)}">{E((r[5] if len(r) > 5 else [""] * len(r[2]))[j] or "")}</i>' for j, ch in enumerate(r[2])) + f'</div><div class="sv">{E(r[3])}</div></div>'
                        for r in q["rows"]) + '</div>')
    br = ""
    if e.get("bars"):
        b = e["bars"]
        br = (f'<h3>{E(b["title"])}</h3><div class="br">'
              + (f'<div class="blg">{b["legend"]}</div>' if b.get("legend") else "")
              + "".join(f'<div class="bl {E(r[4])}"><div class="bn">{E(r[0])}<small>{E(r[1])}</small></div>'
                        f'<div class="bt{" m" if len(r) > 5 else ""}"><i style="width:{max(2, min(100, r[2]))}%"></i>'
                        + (f'<u style="left:{r[5]}%"></u>' if len(r) > 5 else "")
                        + f'</div><div class="bv">{E(r[3])}</div></div>'
                        for r in b["rows"])
              + '</div>')
    body = (f'<div class="wrap"><div class="lead">{e["lead"]}</div>{sq}{br}<div class="ek1{' cmp' if e.get('compact') else ''}">{cards}</div>{tb}'
            + (f'<div class="foot">{e["foot"]}</div>' if e.get("foot") else "") + '</div>')
    html_ = doc(head(c, f'<div class="ttl">{E(e["title"])}</div>') + body).replace("</style>", EXTRA + "</style>", 1)
    return html_


if __name__ == "__main__":
    key, src, out = sys.argv[1:4]
    c = json.load(open(src))
    shot(page(c, key), out)
    print(out)
