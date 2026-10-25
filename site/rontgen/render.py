"""Hafta röntgeni resmini çizer. İçeriği Claude seçer (content.json), tasarım burada sabit.

    python3 site/rontgen/render.py content.json cikti.png

content.json:
{
  "week": 4, "range": "9–15 Kas", "league": "MihriNBA", "sample": true,
  "results": [["Emekli", 7, 2, "TEKGERÇEK"], ...],            # kazanan solda; facts.py'den aynen
  "tiles": [                                                    # 3 kutu (ilk kutu turuncu vurgulu)
    {"k": "★ HAFTANIN TAKIMI", "team": "Roosters", "big": "6,3", "unit": "ort. puan", "sub": ""},
    {"k": "☘ EN HARAM", "team": "Emekli", "big": "+1,8", "unit": "puan", "sub": "7 aldı · 5,2 hak etti", "tone": "g"},
    {"k": "☂ EN MAĞDUR", "team": "SRTKLR", "big": "−3,8", "unit": "puan", "sub": "2 aldı · 5,8 hak etti", "tone": "r"}
  ],
  "table": {"title": "PUAN TABLOSU", "rows": [{"rank": 1, "team": "skynet", "value": "23", "move": 2}, ...]},   # isteğe bağlı
  "side":  {"title": "SEZONUN EN HARAMI", "team": "Roosters", "big": "+6,4", "unit": "puan", "sub": "..."},  # isteğe bağlı
  "notes": ["THNC 3 haftadır kaybetmiyor", "..."]               # isteğe bağlı, en fazla 3 kısa satır
}
Takım adları kısa adlarıyla yazılmalı (data/league/settings.json → short_names).
"""
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")
E = html.escape


def faces():
    out = ""
    for fam, ws in (("Oswald", (500, 600, 700)), ("Inter", (400, 500, 600, 700, 800))):
        for w in ws:
            for sub in ("latin", "latin-ext"):
                out += (f"@font-face{{font-family:'{fam}';font-weight:{w};"
                        f"src:url(file://{FONTS}/{fam.lower()}-{sub}-{w}-normal.woff2) format('woff2')}}\n")
    return out


CSS = """
*{box-sizing:border-box;white-space:nowrap} html{width:1080px;overflow:hidden}
body{margin:0;width:1080px;background:#0b1428;color:#eef0f4;font-family:Inter,sans-serif;position:relative;overflow:hidden}
.bg{position:absolute;right:-240px;top:-240px;width:640px;height:640px;border-radius:50%;border:56px solid #ff6a2b;opacity:.10}
.wrap{position:relative;padding:56px 60px 56px}
.top{display:flex;align-items:center;gap:22px}
.logo{width:84px;height:84px;border-radius:50%;background:#ff6a2b;display:grid;place-items:center;flex:0 0 auto}
.logo svg{width:50px;height:50px}
.lg{font-family:Oswald;font-size:28px;font-weight:600;letter-spacing:.06em;opacity:.7}
.ttl{font-family:Oswald;font-size:76px;font-weight:700;line-height:1}
.ttl em{font-style:normal;color:#ff6a2b}
.samp{position:absolute;top:60px;right:60px;font-size:17px;font-weight:800;letter-spacing:.12em;background:#ff6a2b;color:#fff;padding:6px 14px;border-radius:6px}
h3{font-family:Oswald;font-weight:600;font-size:26px;letter-spacing:.16em;color:#ff8a4c;margin:40px 0 16px}
.mus{display:grid;grid-template-columns:1fr 1fr;gap:12px 16px}
.mu{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:12px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08);border-radius:16px;padding:14px 20px}
.mu .t{font-size:26px;font-weight:600;opacity:.5;overflow:hidden;text-overflow:ellipsis} .mu .t.w{opacity:1;font-weight:800} .mu .r{text-align:right}
.mu .s{font-family:Oswald;font-size:40px;font-weight:600;display:flex;align-items:center;gap:6px;line-height:1}
.mu .s b{font-weight:600;opacity:.45} .mu .s b.w{opacity:1;color:#ff8a4c} .mu .s i{font-style:normal;opacity:.3}
.hls{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.hl{border-radius:20px;padding:22px 22px 20px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08);min-width:0}
.hl.best{background:linear-gradient(160deg,#ff6a2b,#e0461c);border:0}
.hk{font-size:17px;font-weight:800;letter-spacing:.12em;opacity:.8}
.hn{font-family:Oswald;font-size:46px;font-weight:700;margin-top:10px;line-height:1;overflow:hidden;text-overflow:ellipsis}
.hb{font-family:Oswald;font-size:40px;font-weight:600;margin-top:8px;line-height:1} .hb small{font-size:20px;opacity:.7;font-weight:500;margin-left:6px}
.hs{font-size:19px;opacity:.75;margin-top:10px;overflow:hidden;text-overflow:ellipsis}
.tone-g{color:#46d18a} .tone-r{color:#ff7a66}
.two{display:grid;grid-template-columns:1.15fr 1fr;gap:16px;margin-top:0}
.box{border-radius:20px;padding:20px 24px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08)}
.box h4{margin:0 0 10px;font-family:Oswald;font-weight:600;font-size:20px;letter-spacing:.14em;color:#ff8a4c}
.tr{display:grid;grid-template-columns:34px 1fr auto 52px;align-items:center;gap:12px;height:44px}
.tr+.tr{border-top:1px solid rgba(255,255,255,.06)}
.tr .k{font-family:Oswald;font-size:22px;opacity:.5} .tr .n{font-size:22px;font-weight:700;overflow:hidden;text-overflow:ellipsis}
.tr .v{font-family:Oswald;font-size:26px;font-weight:600} .tr .m{font-family:Oswald;font-size:20px;text-align:right}
.tr.gap{height:18px;border:0} .tr.gap span{grid-column:1/-1;text-align:center;opacity:.35;font-size:18px;letter-spacing:.3em}
.sd .n2{font-family:Oswald;font-size:46px;font-weight:700;line-height:1;margin-top:6px}
.sd .b2{font-family:Oswald;font-size:44px;font-weight:600;line-height:1;margin-top:8px} .sd .b2 small{font-size:20px;opacity:.7;margin-left:6px}
.sd .s2{font-size:19px;opacity:.75;margin-top:10px;white-space:normal;line-height:1.35}
.notes{margin-top:16px;display:grid;gap:10px}
.note{border-left:4px solid #ff6a2b;background:rgba(255,255,255,.04);border-radius:0 14px 14px 0;padding:14px 18px;font-size:22px;font-weight:600;white-space:normal;line-height:1.35}
"""
LOGO = ('<svg viewBox="0 0 24 24" fill="none" stroke="#0b1428" stroke-width="1.8"><circle cx="12" cy="12" r="9"/>'
        '<path d="M3 12h18M12 3v18M5.6 5.6c3 2.6 3 10.2 0 12.8M18.4 5.6c-3 2.6-3 10.2 0 12.8"/></svg>')


def build(c):
    mus = "".join(
        f'<div class="mu"><span class="t {"w" if x > y else ""}">{E(a)}</span><span class="s"><b class="{"w" if x > y else ""}">{x}</b>'
        f'<i>–</i><b class="{"w" if y > x else ""}">{y}</b></span><span class="t r {"w" if y > x else ""}">{E(b)}</span></div>'
        for a, x, y, b in c["results"])
    tiles = "".join(
        f'<div class="hl {"best" if i == 0 else ""}"><div class="hk">{E(t["k"])}</div><div class="hn">{E(t["team"])}</div>'
        f'<div class="hb"><span class="tone-{t.get("tone", "")}">{E(t["big"])}</span><small>{E(t.get("unit", ""))}</small></div>'
        f'<div class="hs">{E(t.get("sub", ""))}</div></div>' for i, t in enumerate(c["tiles"]))
    lower = ""
    tb, sd = c.get("table"), c.get("side")
    if tb or sd:
        tbl = ""
        if tb:
            last = None
            for r in tb["rows"]:
                if last is not None and r["rank"] > last + 1:
                    tbl += '<div class="tr gap"><span>• • •</span></div>'
                mv = r.get("move", 0)
                mvs = f'<span class="m tone-g">▲{mv}</span>' if mv > 0 else f'<span class="m tone-r">▼{-mv}</span>' if mv < 0 else '<span class="m" style="opacity:.35">–</span>'
                tbl += f'<div class="tr"><span class="k">{r["rank"]}</span><span class="n">{E(r["team"])}</span><span class="v">{E(str(r["value"]))}</span>{mvs}</div>'
                last = r["rank"]
            tbl = f'<div class="box"><h4>{E(tb.get("title", "PUAN TABLOSU"))}</h4>{tbl}</div>'
        sds = ""
        if sd:
            sds = (f'<div class="box sd"><h4>{E(sd["title"])}</h4><div class="n2">{E(sd["team"])}</div>'
                   f'<div class="b2"><span class="tone-{sd.get("tone", "")}">{E(sd["big"])}</span><small>{E(sd.get("unit", ""))}</small></div>'
                   f'<div class="s2">{E(sd.get("sub", ""))}</div></div>')
        lower = f'<div class="two" style="margin-top:16px">{tbl}{sds}</div>'
    notes = "".join(f'<div class="note">{E(n)}</div>' for n in c.get("notes", [])[:3])
    notes = f'<div class="notes">{notes}</div>' if notes else ""
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{faces()}{CSS}</style></head><body><div class="bg"></div>'
            f'{"<div class=samp>ÖRNEK VERİ</div>" if c.get("sample") else ""}<div class="wrap">'
            f'<div class="top"><div class="logo">{LOGO}</div><div><div class="lg">{E(c.get("league", "MihriNBA"))} · {E(c["range"]).upper()}</div>'
            f'<div class="ttl">HAFTA {c["week"]} <em>RÖNTGENİ</em></div></div></div>'
            f'<h3>SONUÇLAR</h3><div class="mus">{mus}</div><h3>HAFTANIN ÖNE ÇIKANLARI</h3><div class="hls">{tiles}</div>'
            f'{lower}{notes}</div></body></html>')


def main():
    src, out = sys.argv[1], sys.argv[2]
    c = json.load(open(src))
    page = os.path.splitext(out)[0] + ".html"
    open(page, "w").write(build(c))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto("file://" + os.path.abspath(page)); pg.wait_for_timeout(800)
        h = pg.evaluate("document.body.scrollHeight"); pg.set_viewport_size({"width": 1080, "height": h})
        ok = pg.evaluate("document.fonts.check('600 20px Oswald') && document.fonts.check('700 20px Inter')")
        pg.screenshot(path=out, clip={"x": 0, "y": 0, "width": 1080, "height": h}); b.close()
    print(f"{out} ({h}px){'' if ok else ' — UYARI: font yüklenmedi'}")


if __name__ == "__main__":
    main()
