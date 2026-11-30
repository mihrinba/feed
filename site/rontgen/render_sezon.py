"""Sezon ara raporu (Serhat 30 Kas 2026: "6 haftalık takım, menajer değerlendirmeleri, takaslar, playoff umutları, ligdeki bölünme").

    python3 site/rontgen/render_sezon.py kopus|playoff|karne|takas content.json cikti.png

content.json (Claude yazar; sayılar yahoo_results, facts_v2, draft_value ve playoff simülasyonundan):
{
  "title": "6 HAFTA RAPORU", "through": "1–6. hafta",
  "kopus": {"headline": "…", "deck": "…", "teams": [["The Monk", 35.5], ...], "tiers": [{"name": "ZİRVE", "from": 0, "to": 2, "tone": "g"}, ...],
            "gaps": [{"after": 2, "pts": "4,5"}], "facts": [{"big": "%84", "line": "…"}, ...]},
  "playoff": {"headline": "…", "deck": "…", "rows": [{"team": "Wonderkid", "pct": 100, "now": 3, "pts": "33,5"}], "spots": 8,
              "notes": [{"tone": "g|r|b", "k": "…", "line": "…"}], "foot": "…"},
  "karne": {"headline": "…", "rows": [{"grade": "A", "team": "Wonderkid", "rec": "5–1", "ap": "%84", "draft": 1, "waiver": 1, "trade": "kazandı",
            "line": "…"}], "foot": "…"},
  "takas": {"headline": "…", "rows": [{"date": "10 Kas", "a": "UC", "a_got": [["F. Wagner", "maç başı #10 · 9 maç"], ...], "b": "The Monk",
            "b_got": [...], "a_val": "", "b_val": "", "winner": "a|b|ww|=" (ww = kazan-kazan), "verdict": "…"}], "foot": "…"}
  Sakat oyuncuyla yapılan takasta sakat dönmediyse kazanan / kaybeden yazılmaz (winner "=", Serhat 30 Kas 18:06).
}
Tasarım render_v2 ile aynı (dikey 1080 px, lacivert + turuncu, yeşil iyi / kırmızı kötü).
"""
import html, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import LOGO, faces  # noqa: E402
from brosur import shot  # noqa: E402
from render_v2 import CSS as CSS2, NAVY, ORANGE, GREEN, RED, BLUE  # noqa: E402

E = html.escape
CSS = CSS2 + f"""
.wl{{white-space:normal}}
.lad{{position:relative;padding:26px 30px 26px 26px}}
.lr{{display:grid;grid-template-columns:96px minmax(0,1fr) 110px;align-items:center;height:52px}}
.lr .pt{{font-family:Oswald;font-size:34px;font-weight:700;color:{NAVY};text-align:right;padding-right:22px}}
.lr .bar{{height:38px;border-radius:12px;background:var(--c);display:flex;align-items:center;padding-left:16px;color:#fff;font-weight:800;font-size:24px;overflow:hidden}}
.lr .pc{{font-family:Oswald;font-size:26px;font-weight:600;color:#8a909b;text-align:right}}
.gap{{display:flex;align-items:center;gap:14px;margin:6px 0 6px 96px;color:{ORANGE};font-family:Oswald;font-size:28px;font-weight:700;letter-spacing:.04em}}
.gap::before,.gap::after{{content:"";flex:1;border-top:4px dashed {ORANGE};opacity:.55}}
.tl{{font-size:17px;font-weight:800;letter-spacing:.14em;color:var(--c);margin:16px 0 6px 96px}}
.fx{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-top:26px}}
.fx .a .bg{{font-size:62px}} .fx .a .ln{{font-size:20px}}
.po{{padding:14px 26px 18px}}
.pr{{display:grid;grid-template-columns:290px minmax(0,1fr) 92px;align-items:center;gap:16px;height:54px}}
.pr .tm{{font-family:Oswald;font-size:30px;font-weight:700;overflow:hidden;text-overflow:ellipsis}} .pr .tm small{{font-family:Inter;font-size:16px;font-weight:700;color:#9aa0ab;margin-left:8px}}
.pr .tr{{height:30px;border-radius:10px;background:#edf0f5;position:relative;overflow:hidden}} .pr .tr i{{position:absolute;left:0;top:0;bottom:0;border-radius:10px;background:var(--c)}}
.pr .v{{font-family:Oswald;font-size:36px;font-weight:700;text-align:right;color:var(--c)}}
.cut{{border-top:4px dashed {RED};margin:8px 0;position:relative}} .cut span{{position:absolute;right:0;top:-15px;background:#fff;padding:0 0 0 12px;font-size:16px;font-weight:800;letter-spacing:.12em;color:{RED}}}
.nt{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:26px}}
.kr{{display:grid;grid-template-columns:96px minmax(0,1fr);gap:0 20px;padding:18px 26px 18px 18px;align-items:start}}
.kr+.kr{{border-top:1px solid #edf0f5}}
.gr{{font-family:Oswald;font-size:64px;font-weight:700;line-height:1;text-align:center;color:#fff;background:var(--c);border-radius:20px;padding:10px 0 12px}}
.kr .tm{{font-family:Oswald;font-size:34px;font-weight:700;line-height:1.1}} .kr .tm small{{font-family:Inter;font-size:18px;font-weight:700;color:#8a909b;margin-left:10px}}
.kr .sb{{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 6px}}
.kr .sb span{{font-size:16px;font-weight:800;letter-spacing:.04em;background:#f2f4f8;color:#4d5360;border-radius:999px;padding:5px 12px}}
.kr .sb span b{{color:{NAVY}}} .kr .sb span.gd{{background:#e5f5ec;color:{GREEN}}} .kr .sb span.bd{{background:#fbe8e5;color:{RED}}}
.kr .ln{{font-size:21px;color:#3d4350;white-space:normal;line-height:1.35}} .kr .ln b{{color:#15171d}}
.tk{{background:#fff;border-radius:26px;padding:22px 26px 24px;margin-bottom:16px}}
.tk .dt{{font-size:17px;font-weight:800;letter-spacing:.12em;color:#9aa0ab}}
.tk .sd{{display:grid;grid-template-columns:minmax(0,1fr) 54px minmax(0,1fr);align-items:stretch;gap:12px;margin-top:10px}}
.tk .s{{border-radius:18px;padding:14px 18px;background:#f4f6fa;border:3px solid transparent}} .tk .s.w{{background:#e9f7ef;border-color:{GREEN}}} .tk .s.l{{background:#fbefed}}
.tk .s .t{{font-family:Oswald;font-size:30px;font-weight:700}} .tk .s .g{{font-size:19px;color:#3d4350;white-space:normal;line-height:1.3;margin-top:4px}} .tk .s .g b{{color:#15171d}}
.tk .s .v{{font-family:Oswald;font-size:24px;font-weight:600;color:{NAVY};margin-top:8px}} .tk .s.w .v{{color:{GREEN}}}
.tk .pl{{display:flex;justify-content:space-between;gap:10px;font-size:19px;line-height:1.5}} .tk .pl b{{color:#15171d;overflow:hidden;text-overflow:ellipsis}} .tk .pl span{{font-family:Oswald;font-size:21px;font-weight:600;color:{NAVY};flex:0 0 auto}} .tk .s.w .pl span{{color:{GREEN}}} .tk .pl span.inj{{font-family:Inter;font-size:16px;font-weight:700;color:{RED} !important}}
.tk .dt .ww{{color:{GREEN}}}
.tk .x{{display:grid;place-items:center;font-family:Oswald;font-size:34px;color:{ORANGE}}}
.tk .vd{{font-size:21px;color:#3d4350;white-space:normal;line-height:1.35;margin-top:14px}} .tk .vd b{{color:#15171d}}
"""
TONE = {"g": GREEN, "r": RED, "b": BLUE, "o": ORANGE, "n": "#8a909b"}


def head(c, hl, dk):
    return (f'<div class="hd"><div class="top"><div class="logo">{LOGO}</div><div class="lg">MİHRİNBA · <b>{E(c["title"])}</b> · {E(c["through"])}</div></div>'
            f'<div class="hl">{E(hl)}</div>' + (f'<div class="dk">{E(dk)}</div>' if dk else '') + '</div>')


def doc(body):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{faces()}{CSS}</style></head><body>{body}</body></html>'


def kopus(c):
    k = c["kopus"]; T = k["teams"]; mx = T[0][1]; mn = min(p for _, p in T) - 4
    tone_of = {}
    for t in k["tiers"]:
        for i in range(t["from"], t["to"] + 1):
            tone_of[i] = t
    gaps = {g["after"]: g["pts"] for g in k["gaps"]}
    rows = []
    for i, (tm, p) in enumerate(T):
        t = tone_of[i]
        if i == t["from"]:
            rows.append(f'<div class="tl" style="--c:{TONE[t["tone"]]}">{E(t["name"])}</div>')
        w = 30 + 70 * (p - mn) / (mx - mn)
        rows.append(f'<div class="lr" style="--c:{TONE[t["tone"]]}"><div class="pt">{str(p).replace(".", ",")}</div>'
                    f'<div><div class="bar" style="width:{w:.1f}%">{E(tm)}</div></div><div class="pc">{i + 1}.</div></div>')
        if i in gaps:
            rows.append(f'<div class="gap">{E(gaps[i])} PUAN BOŞLUK</div>')
    fx = ''.join(f'<div class="a {f.get("tone", "o")}"><div class="k">{E(f["k"])}</div><div class="bg">{E(f["big"])}</div><div class="ln">{f["line"]}</div></div>' for f in k["facts"])
    body = head(c, k["headline"], k["deck"]) + f'<div class="wrap"><h3>PUAN TABLOSU · 6 HAFTA</h3><div class="card lad">{"".join(rows)}</div><div class="fx">{fx}</div><div class="foot">{k["foot"]}</div></div>'
    return doc(body)


def playoff(c):
    k = c["playoff"]; rows = []
    for i, r in enumerate(k["rows"]):
        col = GREEN if r["pct"] >= 85 else BLUE if r["pct"] >= 50 else ORANGE if r["pct"] >= 20 else RED
        if i == k["spots"]:
            rows.append('<div class="cut"><span>PLAYOFF ÇİZGİSİ</span></div>')
        rows.append(f'<div class="pr" style="--c:{col}"><div class="tm">{E(r["team"])}<small>şu an {r["now"]}.</small></div>'
                    f'<div class="tr"><i style="width:{max(2, r["pct"])}%"></i></div><div class="v">%{r["pct"]}</div></div>')
    nt = ''.join(f'<div class="a {n["tone"]}"><div class="k">{E(n["k"])}</div><div class="ln">{n["line"]}</div></div>' for n in k["notes"])
    body = head(c, k["headline"], k["deck"]) + f'<div class="wrap"><h3>PLAYOFF İHTİMALİ</h3><div class="card po">{"".join(rows)}</div><div class="nt">{nt}</div><div class="foot">{k["foot"]}</div></div>'
    return doc(body)


def karne(c):
    k = c["karne"]
    gc = lambda g: GREEN if g.startswith("A") else BLUE if g.startswith("B") else ORANGE if g.startswith("C") else RED
    def chip(lbl, v):
        cls = "gd" if isinstance(v, int) and v <= 3 else "bd" if isinstance(v, int) and v >= 12 else ""
        return f'<span class="{cls}">{lbl} <b>{v}{"." if isinstance(v, int) else ""}</b></span>'
    def tr_chip(r):
        if not r.get("trade"):
            return ""
        cls = {"kazandı": "gd", "kazan-kazan": "gd", "kaybetti": "bd"}.get(r["trade"], "")
        return f'<span class="{cls}">Takas <b>{E(r["trade"])}</b></span>'
    rows = ''.join(f'<div class="kr"><div class="gr" style="--c:{gc(r["grade"])}">{E(r["grade"])}</div><div><div class="tm">{E(r["team"])}<small>herkesle {E(r["ap"])} · eşleşme {E(r["rec"])}</small></div>'
                   f'<div class="sb">{chip("Draft", r["draft"])}{chip("Waiver", r["waiver"])}{tr_chip(r)}</div>'
                   f'<div class="ln">{r["line"]}</div></div></div>' for r in k["rows"])
    body = head(c, k["headline"], k.get("deck")) + f'<div class="wrap"><h3>MENAJER KARNESİ</h3><div class="card">{rows}</div><div class="foot">{k["foot"]}</div></div>'
    return doc(body)


def takas(c):
    k = c["takas"]
    def side(t, g, v, st):
        # g: [[oyuncu, "maç başı #10 · 9 maç"], ...] — takastan beri maç başı sıra; sakat dönmediyse sıra yok (Serhat 30 Kas 18:06)
        ps = ''.join(f'<div class="pl"><b>{E(n)}</b><span class="{"inj" if "sakat" in i else ""}">{E(i)}</span></div>' for n, i in g)
        return f'<div class="s {st}"><div class="t">{E(t)}</div><div class="g">{ps}</div></div>'
    cards = ''.join(f'<div class="tk"><div class="dt">{E(r["date"])}{' · <span class="ww">KAZAN-KAZAN</span>' if r["winner"] == "ww" else ""}</div><div class="sd">'
                    f'{side(r["a"], r["a_got"], r.get("a_val", ""), "w" if r["winner"] in ("a", "ww") else "l" if r["winner"] == "b" else "")}<div class="x">⇄</div>'
                    f'{side(r["b"], r["b_got"], r.get("b_val", ""), "w" if r["winner"] in ("b", "ww") else "l" if r["winner"] == "a" else "")}</div><div class="vd">{r["verdict"]}</div></div>' for r in k["rows"])
    body = head(c, k["headline"], k.get("deck")) + f'<div class="wrap"><h3>TAKAS KARNESİ</h3>{cards}<div class="foot">{k["foot"]}</div></div>'
    return doc(body)


if __name__ == "__main__":
    kind, cj, out = sys.argv[1:4]
    c = json.load(open(cj, encoding="utf-8"))
    shot({"kopus": kopus, "playoff": playoff, "karne": karne, "takas": takas}[kind](c), out)
