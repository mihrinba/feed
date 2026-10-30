"""Oyuncular broşürü: her kategoride haftanın en iyi oyuncuları (TO'da en kötüler). FG%/FT% yok.

    python3 site/rontgen/render_players.py facts.json cikti.png

facts.json = facts.py çıktısı (oyuncu_liderleri, week, range, sample). Aynı tema/render.py CSS'i.
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import CSS, LOGO, faces  # noqa: E402

E = html.escape
CATS = [("PTS", "SAYI", False), ("REB", "RİBAUND", False), ("AST", "ASİST", False), ("3PT", "3'LÜK", False),
        ("ST", "TOP ÇALMA", False), ("BLK", "BLOK", False), ("TO", "TOP KAYBI · EN ÇOK", True)]

EXTRA = """
.pl-pod{display:grid;grid-template-columns:repeat(3,1fr);gap:0}
.pod{padding:6px 24px 6px;min-width:0} .pod+.pod{border-left:1px solid #e6eaf2}
.pod .rk{font-family:Oswald;font-size:22px;font-weight:600;color:#9aa0ab}
.pod .nm{font-family:Oswald;font-size:40px;font-weight:700;line-height:1.1;margin-top:2px;overflow:hidden;text-overflow:ellipsis}
.pod .sb{font-size:20px;font-weight:600;color:#7a7f8a;margin-top:2px}
.pod .vl{font-family:Oswald;font-size:84px;font-weight:700;line-height:1.05;margin-top:6px;color:#1f8a4c}
.pod.first .vl{color:#1b2740}
.pl-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:16px}
.pc{background:#fff;border-radius:24px;padding:20px 24px 12px;min-width:0}
.pill{display:inline-block;font-size:18px;font-weight:800;letter-spacing:.1em;color:#fff;background:#1b2740;border-radius:999px;padding:7px 16px}
.pc.bad .pill{background:#c8432f}
.pr{display:grid;grid-template-columns:30px minmax(0,1fr) auto;align-items:center;gap:10px;height:68px}
.pr+.pr{border-top:1px solid #e6eaf2}
.pr .k{font-family:Oswald;font-size:22px;font-weight:600;color:#9aa0ab}
.pr .n{font-size:24px;font-weight:800;overflow:hidden;text-overflow:ellipsis;line-height:1.15}
.pr .n small{display:block;font-size:16px;font-weight:600;color:#7a7f8a;margin-top:2px}
.pr .v{font-family:Oswald;font-size:40px;font-weight:700;color:#1f8a4c}
.pc.bad .pr .v{color:#c8432f}
.pc .pillrow{margin-bottom:4px}
"""


def nm(x):
    n = x.get("orta") or x["oyuncu"]
    return n if len(n) <= 17 else (x.get("kisa") or n)


def ranks(lst):
    out, prev, rk = [], None, 0
    for i, x in enumerate(lst):
        if x["deger"] != prev: rk = i + 1; prev = x["deger"]
        out.append(rk)
    return out


def build(f):
    L = f["oyuncu_liderleri"]
    pod = "".join(
        f'<div class="pod {"first" if i == 0 else ""}"><div class="rk">{rk}.</div><div class="nm">{E(nm(x))}</div>'
        f'<div class="sb">{E(x["takim"])} · {x["mac"]} maç</div><div class="vl">{x["deger"]}</div></div>'
        for i, (x, rk) in enumerate(zip(L["PTS"][:3], ranks(L["PTS"][:3]))))
    cards = ""
    for key, title, bad in CATS[1:]:
        rows = "".join(
            f'<div class="pr"><span class="k">{rk}</span><span class="n">{E(nm(x))}<small>{E(x["takim"])} · {x["mac"]} maç</small></span>'
            f'<span class="v">{x["deger"]}</span></div>' for x, rk in zip(L[key][:3], ranks(L[key][:3])))
        cards += f'<div class="pc {"bad" if bad else ""}"><div class="pillrow"><span class="pill">{title}</span></div>{rows}</div>'
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{faces()}{CSS}{EXTRA}</style></head><body>'
            f'<div class="hd">{"<div class=samp>ÖRNEK VERİ</div>" if f.get("sample") else ""}'
            f'<div class="top"><div class="logo">{LOGO}</div><div><div class="lg">MihriNBA · {E(f["range"].replace("i", "İ").upper())}</div>'
            f'<div class="ttl">HAFTA {f["week"]} · OYUNCULAR</div></div></div></div>'
            f'<div class="wrap"><h3>SAYI</h3><div class="pc" style="padding:20px 0 16px"><div class="pl-pod">{pod}</div></div>'
            f'<div class="pl-grid">{cards}</div>'
            f'<div class="foot">Sadece kilitli ilk-10 kadrosundaki oyuncuların haftalık toplamı. Takım adı = oyuncunun sahibi.</div></div></body></html>')


def main():
    f = json.load(open(sys.argv[1])); out = sys.argv[2]
    page = os.path.splitext(out)[0] + ".html"
    open(page, "w").write(build(f))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto("file://" + os.path.abspath(page)); pg.wait_for_timeout(800)
        h = pg.evaluate("document.body.scrollHeight"); pg.set_viewport_size({"width": 1080, "height": h})
        pg.screenshot(path=out, clip={"x": 0, "y": 0, "width": 1080, "height": h}); b.close()
    print(f"{out} ({h}px)")


if __name__ == "__main__":
    main()
