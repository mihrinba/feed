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
Takım adları kısa adlarıyla yazılmalı (data/league/<sezon>/settings.json → short_names).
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
body{margin:0;width:1080px;background:#eceff5;color:#15171d;font-family:Inter,sans-serif;position:relative;overflow:hidden}
.hd{background:#1b2740;color:#fff;padding:52px 60px 46px;position:relative}
.top{display:flex;align-items:center;gap:24px}
.logo{width:88px;height:88px;border-radius:50%;background:#ff6a2b;display:grid;place-items:center;flex:0 0 auto}
.logo svg{width:52px;height:52px}
.lg{font-family:Oswald;font-size:26px;font-weight:600;letter-spacing:.14em;color:#aab4c8}
.ttl{font-family:Oswald;font-size:92px;font-weight:700;line-height:1.02;letter-spacing:.01em}
.samp{position:absolute;top:56px;right:60px;font-size:17px;font-weight:800;letter-spacing:.12em;background:#ff6a2b;color:#fff;padding:6px 14px;border-radius:6px}
.wrap{padding:44px 60px 52px}
h3{font-family:Oswald;font-weight:700;font-size:34px;letter-spacing:.08em;color:#1b2740;margin:0 0 14px 4px;display:flex;align-items:center;gap:14px}
h3::after{content:"";flex:1;height:3px;border-radius:2px;background:#1b2740;opacity:.12}
.cols{display:grid;grid-template-columns:minmax(0,1fr) 372px;gap:16px;align-items:stretch}
.mus{background:#ffffff;border-radius:24px;padding:6px 24px;display:flex;flex-direction:column;justify-content:space-between}
.mu{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:14px;flex:1;padding:8px 0}
.mu+.mu{border-top:1px solid #e6eaf2}
.mu .t{font-size:25px;font-weight:600;color:#7a7f8a;overflow:hidden;text-overflow:ellipsis;line-height:1.1} .mu .t.w{color:#15171d;font-weight:800} .mu .r{text-align:right}
.mu .t small{display:block;font-size:15px;font-weight:600;color:#9aa0ab;margin-top:3px}
.mu .s{font-family:Oswald;font-size:42px;font-weight:600;display:flex;align-items:center;gap:8px;line-height:1}
.mu .s b{font-weight:600;color:#a9afbb} .mu .s b.w{color:#15171d} .mu .s i{font-style:normal;color:#b9c1d0;font-size:28px}
.sec{margin-top:36px}
.hls{display:grid;grid-template-rows:repeat(3,1fr);gap:12px}
.hl{display:flex;flex-direction:column}
.hl .sp{flex:1}
.r2{margin-top:14px;padding-top:12px;border-top:1px solid rgba(21,23,29,.12);display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-size:19px;font-weight:600;color:#7a7f8a}

.r2 em{font-style:normal;color:#4d5360;font-weight:700;overflow:hidden;text-overflow:ellipsis}
.r2 b{font-family:Oswald;font-size:26px;font-weight:600}
.hl{border-radius:22px;padding:24px 26px 20px;background:#ffffff;min-width:0}
.hl.best{}
.hk{display:inline-block;font-size:19px;font-weight:800;letter-spacing:.1em;color:#fff;background:#1b2740;border-radius:999px;padding:7px 16px 7px}
.hl.g .hk{background:#1f8a4c} .hl.r .hk{background:#c8432f} 
.hn{font-family:Oswald;font-size:44px;font-weight:700;margin-top:10px;line-height:1.05;overflow:hidden;text-overflow:ellipsis}
.hb{font-family:Oswald;font-size:84px;font-weight:700;margin-top:4px;line-height:1.05} .hb small{font-family:Inter;font-size:21px;font-weight:700;color:#7a7f8a;margin-left:8px}
.hs{font-size:21px;font-weight:500;color:#4d5360;margin-top:10px;white-space:normal;line-height:1.3}
.tone-g{color:#1f8a4c} .tone-r{color:#c8432f}
.ct{background:#ffffff;border-radius:24px;padding:10px 22px 8px}
.cr{display:grid;grid-template-columns:1fr 58px 1fr;align-items:center;height:56px;gap:14px}
.cr+.cr{border-top:1px solid #e6eaf2}
.cr.h{height:60px} .cr.h span{font-size:19px;font-weight:800;letter-spacing:.1em;color:#fff;border-radius:999px;padding:8px 0;text-align:center}
.cr.h span:first-child{background:#1f8a4c} .cr.h span:last-child{background:#c8432f}
.cr.h span:nth-child(2){background:none}
.cr .c{font-family:Oswald;font-size:22px;font-weight:600;letter-spacing:.04em;color:#15171d;text-align:center}
.cr .x{display:flex;align-items:baseline;justify-content:space-between;gap:10px;min-width:0}
.cr .x em{font-style:normal;font-size:19px;font-weight:700;overflow:hidden;text-overflow:ellipsis}
.cr .x b{font-family:Oswald;font-size:26px;font-weight:600}
.cr .g b{color:#1f8a4c} .cr .m b{color:#c8432f} .cr .m em{color:#15171d}
.foot{margin:30px 4px 0;font-size:20px;font-weight:500;color:#7a7f8a;white-space:normal;line-height:1.45}
.foot b{color:#4d5360;font-weight:700}
"""
LOGO = ('<svg viewBox="0 0 24 24" fill="none" stroke="#1b2740" stroke-width="1.8"><circle cx="12" cy="12" r="9"/>'
        '<path d="M3 12h18M12 3v18M5.6 5.6c3 2.6 3 10.2 0 12.8M18.4 5.6c-3 2.6-3 10.2 0 12.8"/></svg>')


def build(c):
    gp = c.get("gp", {})
    sm = lambda t: f"<small>{gp[t]} maç</small>" if t in gp else ""
    mus = "".join(
        f'<div class="mu"><span class="t {"w" if x > y else ""}">{E(a)}{sm(a)}</span><span class="s"><b class="{"w" if x > y else ""}">{x}</b>'
        f'<i>–</i><b class="{"w" if y > x else ""}">{y}</b></span><span class="t r {"w" if y > x else ""}">{E(b)}{sm(b)}</span></div>'
        for a, x, y, b in c["results"])
    tiles = "".join(
        f'<div class="hl {"best" if i == 0 else ("g" if t.get("tone") == "g" else "r" if t.get("tone") == "r" else "")}"><div class="hk">{E(t["k"])}</div><div class="hn">{E(t["team"])}</div>'
        f'<div class="hb"><span class="tone-{t.get("tone", "")}">{E(t["big"])}</span><small>{E(t.get("unit", ""))}</small></div>'
        f'<div class="hs">{E(t.get("sub", ""))}</div><div class="sp"></div>'
        + (f'<div class="r2"><span>2. <em>{E(t["second"]["team"])}</em></span><b class="tone-{t["second"].get("tone", "")}">{E(t["second"]["big"])}</b></div>' if t.get("second") else "")
        + '</div>' for i, t in enumerate(c["tiles"]))
    cats = ""
    if c.get("cats"):
        rows = "".join(
            f'<div class="cr"><span class="x g"><em>{E(k["en_iyi"][0])}</em><b>{E(k["en_iyi"][1])}</b></span>'
            f'<span class="c">{E(k["kategori"])}</span>'
            f'<span class="x m"><b>{E(k["en_kotu"][1])}</b><em>{E(k["en_kotu"][0])}</em></span></div>' for k in c["cats"])
        cats = (f'<div class="sec"><h3>KATEGORİ LİDERLERİ</h3><div class="ct"><div class="cr h"><span>EN İYİ</span><span></span>'
                f'<span>EN KÖTÜ</span></div>{rows}</div></div>')
    foot = f'<div class="foot">{c["foot"]}</div>' if c.get("foot") else ""
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{faces()}{CSS}</style></head><body>'
            f'<div class="hd">{"<div class=samp>ÖRNEK VERİ</div>" if c.get("sample") else ""}'
            f'<div class="top"><div class="logo">{LOGO}</div><div><div class="lg">{E(c.get("league", "MihriNBA"))} · {E(c["range"].replace("i", "İ").upper())}</div>'
            f'<div class="ttl">HAFTA {c["week"]}</div></div></div></div>'
            f'<div class="wrap"><div class="cols"><div><h3>SONUÇLAR</h3><div class="mus">{mus}</div>{cats}</div>'
            f'<div style="display:flex;flex-direction:column"><h3>ÖNE ÇIKANLAR</h3><div class="hls" style="flex:1">{tiles}</div></div></div>'
            f'{foot}</div></body></html>')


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
