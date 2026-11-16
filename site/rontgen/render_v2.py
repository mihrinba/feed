"""Hafta röntgeni v2 (9 Kas 2026, Serhat: "etkileşimi artır, WhatsApp'ta muhabbet açsın").

    python3 site/rontgen/render_v2.py kapak content.json cikti.png   # manşet + sonuçlar + 4 ödül + rekorlar + haftanın maçı
    python3 site/rontgen/render_v2.py guc   content.json cikti.png   # güç sıralaması (herkesle oynasa), takım başına tek satır
    python3 site/rontgen/render_v2.py kulis content.json cikti.png   # waiver'ın altınları + revir (kaçan maçlar)
    python3 site/rontgen/render_v2.py draft content.json cikti.png   # takım bazında draft karnesi (T13)

content.json (Claude yazar; her sayı facts.py / haram.season'dan):
{
  "week": 3, "range": "2–8 Kas",
  "headline": "Ligin en iyi iki takımı çarpıştı", "deck": "Kazanan da kaybeden de mağdur çıktı.",
  "results": [["Roosters", 6, 2, "THNC"], ...],                       # kazanan solda (kısa adlar)
  "awards": [{"k": "HAFTANIN TAKIMI", "icon": "★", "tone": "o|g|r|b", "team": "Wonderkid",
              "big": "7,0", "unit": "/ 9", "line": "tek cümle, hikâye"}, ... 4 tane],
  "records": [["Wonderkid", "707", "PTS", 1], ...],                   # tek hafta rekorları; 4. alan 1 = bu hafta kırıldı (YENİ)
  "records_note": "…",
  "next": {"a": "Nevermind", "b": "Roosters", "line": "Lider Roosters, sayı ve asist kralına karşı"},
  "power": [{"rank": 1, "move": 0, "team": "Wonderkid", "rec": "3–0", "ap": "33–6", "line": "…"}, ...]
}
Tasarım: dikey 1080 px, telefonda zoom'suz; lacivert + turuncu marka, yeşil = haram / iyi, kırmızı = mağdur / kötü.
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import LOGO, faces  # noqa: E402
from brosur import shot  # noqa: E402

E = html.escape
NAVY, ORANGE, GREEN, RED, BLUE = "#16213a", "#ff6a2b", "#1f9d55", "#d64531", "#3b6fd8"

CSS = f"""
*{{box-sizing:border-box;white-space:nowrap}} html,body{{margin:0;width:1080px;overflow:hidden}}
body{{background:#eef1f6;color:#15171d;font-family:Inter,sans-serif}}
.hd{{background:radial-gradient(1200px 500px at 85% -10%,#2c4170 0%,{NAVY} 60%);color:#fff;padding:46px 60px 50px;position:relative;overflow:hidden}}
.hd::after{{content:"";position:absolute;right:-120px;top:-120px;width:420px;height:420px;border-radius:50%;border:56px solid rgba(255,106,43,.14)}}
.top{{display:flex;align-items:center;gap:20px;position:relative;z-index:1}}
.logo{{width:66px;height:66px;border-radius:50%;background:{ORANGE};display:grid;place-items:center}} .logo svg{{width:40px;height:40px}}
.lg{{font-family:Oswald;font-size:24px;font-weight:600;letter-spacing:.16em;color:#aab6cf}}
.lg b{{color:{ORANGE};font-weight:700}}
.hl{{font-family:Oswald;font-size:76px;font-weight:700;line-height:1.04;margin-top:30px;white-space:normal;position:relative;z-index:1;letter-spacing:.005em}}
.dk{{font-size:30px;font-weight:600;color:#ffd2bd;margin-top:14px;white-space:normal;position:relative;z-index:1}}
.ttl{{font-family:Oswald;font-size:84px;font-weight:700;line-height:1.02;margin-top:10px;position:relative;z-index:1}}
.wrap{{padding:34px 48px 40px}}
h3{{font-family:Oswald;font-weight:700;font-size:28px;letter-spacing:.12em;color:{NAVY};margin:0 0 12px 6px;display:flex;align-items:center;gap:14px}}
h3::after{{content:"";flex:1;height:3px;border-radius:2px;background:{NAVY};opacity:.1}}
.card{{background:#fff;border-radius:26px;box-shadow:0 2px 0 rgba(22,33,58,.05)}}
.res{{padding:8px 26px}}
.mu{{display:grid;grid-template-columns:minmax(0,1fr) 150px minmax(0,1fr);align-items:center;height:66px}}
.mu+.mu{{border-top:1px solid #edf0f5}}
.mu .t{{font-size:27px;font-weight:600;color:#8a909b;overflow:hidden;text-overflow:ellipsis}} .mu .t.w{{color:#15171d;font-weight:800}} .mu .r{{text-align:right}}
.mu .s{{font-family:Oswald;font-size:44px;font-weight:600;text-align:center;color:#b3bac7}} .mu .s b{{color:#15171d;font-weight:700}}
.aw{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:30px}}
.a{{background:#fff;border-radius:26px;padding:22px 26px 24px;position:relative;overflow:hidden;min-width:0}}
.a::before{{content:"";position:absolute;left:0;top:0;bottom:0;width:10px;background:var(--c)}}
.a .k{{font-size:19px;font-weight:800;letter-spacing:.12em;color:var(--c)}}
.a .tm{{font-family:Oswald;font-size:46px;font-weight:700;margin-top:6px;line-height:1.05;overflow:hidden;text-overflow:ellipsis}}
.a .bg{{font-family:Oswald;font-size:78px;font-weight:700;line-height:1;margin-top:4px;color:var(--c)}} .a .bg small{{font-family:Inter;font-size:22px;font-weight:700;color:#8a909b;margin-left:8px}}
.a .ln{{font-size:22px;font-weight:500;color:#3d4350;margin-top:12px;white-space:normal;line-height:1.32}}
.a .ln b{{color:#15171d;font-weight:700}}
.o{{--c:{ORANGE}}} .g{{--c:{GREEN}}} .r{{--c:{RED}}} .b{{--c:{BLUE}}}
.rec{{display:flex;flex-wrap:wrap;gap:10px;padding:20px 22px}}
.chip{{display:flex;align-items:baseline;gap:10px;background:#fff4ee;border:2px solid #ffd9c7;border-radius:999px;padding:10px 18px;font-size:21px;font-weight:700}}
.chip b{{font-family:Oswald;font-size:28px;color:{ORANGE}}} .chip i{{font-style:normal;font-size:13px;font-weight:800;letter-spacing:.08em;color:#fff;background:{ORANGE};border-radius:999px;padding:3px 8px;align-self:center}} .chip.old{{background:#f4f6fa;border-color:#e3e7ee}} .chip.old b{{color:{NAVY}}} .chip em{{font-style:normal;color:#8a909b;font-size:18px;font-weight:800;letter-spacing:.06em}}
.nx{{background:{NAVY};color:#fff;border-radius:26px;padding:26px 30px;margin-top:30px;display:grid;grid-template-columns:auto 1fr;gap:6px 22px;align-items:center}}
.nx .q{{grid-row:1/3;font-family:Oswald;font-size:30px;font-weight:700;color:{NAVY};background:{ORANGE};border-radius:18px;padding:12px 18px;line-height:1.1;text-align:center}}
.nx .vs{{font-family:Oswald;font-size:46px;font-weight:700}} .nx .vs i{{font-style:normal;color:{ORANGE};margin:0 14px;font-size:34px}}
.nx .l{{font-size:22px;color:#c3cbe0;white-space:normal}}
.foot{{margin:24px 6px 0;font-size:18px;color:#8a909b;white-space:normal;line-height:1.45}} .foot b{{color:#4d5360}}
/* güç sıralaması */
.pw{{padding:6px 0}}
.p{{display:grid;grid-template-columns:70px 64px minmax(0,1fr) 128px;align-items:center;gap:0 14px;padding:14px 26px 14px 18px;position:relative}}
.p+.p{{border-top:1px solid #edf0f5}}
.p .n{{font-family:Oswald;font-size:46px;font-weight:700;text-align:center;color:{NAVY}}}
.p .mv{{font-size:20px;font-weight:800;text-align:center}} .p .mv span{{display:block;font-family:Oswald;font-size:30px;font-weight:700;line-height:1}} .p .mv small{{display:block;font-size:13px;font-weight:800;letter-spacing:.1em;color:#9aa0ab;margin-top:4px}} .eq2{{color:{NAVY}}} .up{{color:{GREEN}}} .dn{{color:{RED}}} .eq{{color:#b3bac7}}
.p .tm{{font-family:Oswald;font-size:34px;font-weight:700;line-height:1.1;overflow:hidden;text-overflow:ellipsis}}
.p .tm small{{font-family:Inter;font-size:19px;font-weight:700;color:#8a909b;margin-left:10px}}
.p .ln{{font-size:21px;color:#3d4350;margin-top:3px;white-space:normal;line-height:1.3}}
.p .ap{{text-align:right;font-family:Oswald;font-size:30px;font-weight:600;color:{NAVY}}} .p .ap small{{display:block;font-family:Inter;font-size:15px;font-weight:700;color:#9aa0ab;letter-spacing:.06em}}
.tier{{font-size:17px;font-weight:800;letter-spacing:.14em;color:#fff;padding:8px 26px;}}
.t1{{background:{GREEN}}} .t2{{background:{BLUE}}} .t3{{background:#8a909b}} .t4{{background:{RED}}}
.p.top3 .n{{color:{ORANGE}}}
""" + """
/* kulis: waiver + revir */
.wv{display:grid;grid-template-columns:1fr;gap:14px}
.w1{background:#fff;border-radius:26px;padding:22px 28px;display:grid;grid-template-columns:96px minmax(0,1fr) auto;gap:4px 22px;align-items:center;position:relative;overflow:hidden}
.w1::before{content:"";position:absolute;left:0;top:0;bottom:0;width:10px;background:var(--c)}
.w1 .rk{grid-row:1/3;font-family:Oswald;font-size:64px;font-weight:700;color:var(--c);text-align:center;line-height:1}
.w1 .rk small{display:block;font-family:Inter;font-size:14px;font-weight:800;letter-spacing:.08em;color:#9aa0ab;margin-top:6px}
.w1 .pn{font-family:Oswald;font-size:40px;font-weight:700;line-height:1.05;overflow:hidden;text-overflow:ellipsis}
.w1 .ow{font-size:20px;font-weight:700;color:#8a909b}
.w1 .ow b{color:#15171d}
.w1 .st{font-size:22px;font-weight:600;color:#3d4350;grid-column:2/4;white-space:normal}
.w1 .pr{grid-row:1/2;grid-column:3;font-family:Oswald;font-size:46px;font-weight:700;color:#15171d;text-align:right}
.w1 .pr small{display:block;font-family:Inter;font-size:14px;font-weight:800;letter-spacing:.08em;color:#9aa0ab;text-align:right}
.tag{display:inline-block;font-size:15px;font-weight:800;letter-spacing:.1em;color:#fff;background:var(--c);border-radius:999px;padding:4px 12px;margin-left:10px;vertical-align:4px}
.bad{background:#fff;border-radius:26px;padding:20px 28px;margin-top:14px;font-size:22px;color:#3d4350;white-space:normal;line-height:1.4;border:2px dashed #f0c4bb}
.bad b{color:#d64531}
.rv{background:#fff;border-radius:26px;padding:8px 28px}
.rr{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;padding:12px 0}
.rr+.rr{border-top:1px solid #edf0f5}
.rr .pn{font-size:25px;font-weight:700;overflow:hidden;text-overflow:ellipsis} .rr .pn small{display:block;font-size:19px;font-weight:600;color:#8a909b;margin-top:2px}
.rr b{font-family:Oswald;font-size:38px;font-weight:700;color:#d64531} .rr b small{font-family:Inter;font-size:15px;font-weight:800;color:#9aa0ab;margin-left:6px;letter-spacing:.08em}
.big{background:#d64531;color:#fff;border-radius:26px;padding:24px 30px;margin-bottom:14px;display:grid;grid-template-columns:auto 1fr;gap:4px 24px;align-items:center}
.big .n{grid-row:1/3;font-family:Oswald;font-size:86px;font-weight:700;line-height:1}
.big .t{font-family:Oswald;font-size:36px;font-weight:700} .big .l{font-size:22px;color:#ffe1db;white-space:normal}
/* 16 Kas: sonuçlarda maç alt satırı, kısa haberler, draft karnesi */
.mu.mu2{height:86px} .mu .t small{display:block;font-family:Inter;font-size:18px;font-weight:600;color:#9aa0ab;margin-top:2px}
.nw{padding:6px 26px} .ni{font-size:23px;line-height:1.4;color:#3d4350;white-space:normal;padding:16px 0} .ni+.ni{border-top:1px solid #edf0f5} .ni b{color:#15171d}
.dt{padding:4px 22px} .dtr{display:grid;grid-template-columns:170px repeat(3,minmax(0,1fr));gap:0 14px;align-items:center;padding:12px 0} .dtr+.dtr{border-top:1px solid #edf0f5}
.dtt{font-family:Oswald;font-size:28px;font-weight:700;overflow:hidden;text-overflow:ellipsis} .dtt small{display:block;font-family:Inter;font-size:16px;font-weight:700;color:#8a909b}
.dtc{font-size:20px;font-weight:700;overflow:hidden;text-overflow:ellipsis} .dtc small{display:block;font-size:18px;font-weight:600;color:#5b616d;margin-top:2px} .dtc small b{color:#1f9d55} .dtc small i{font-style:normal;color:#d64531;font-weight:700}
.dr{display:flex;align-items:baseline;justify-content:space-between;gap:20px} .dr .bg{margin-top:0;font-size:60px}
"""


def head(c, big):
    return (f'<div class="hd"><div class="top"><div class="logo">{LOGO}</div>'
            f'<div class="lg">MihriNBA · <b>HAFTA {c["week"]}</b> · {E(c["range"].upper())}</div></div>{big}</div>')


def doc(body):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{faces()}{CSS}</style></head><body>{body}</body></html>'


def kapak(c):
    def side(n, r, i, w):   # 16 Kas: isteğe bağlı alt satır (oynanan / kaçan maç)
        sub = f'<small>{E(r[i])}</small>' if len(r) > i else ""
        return f'<span class="t{" w" if w else ""}{" r" if i == 5 else ""}">{E(n)}{sub}</span>'
    res = "".join(
        f'<div class="mu{" mu2" if len(r) > 4 else ""}">{side(r[0], r, 4, 1)}<span class="s"><b>{r[1]}</b> – {r[2]}</span>{side(r[3], r, 5, 0)}</div>'
        for r in c["results"])
    aw = "".join(
        f'<div class="a {E(a.get("tone", "o"))}"><div class="k">{E(a.get("icon", ""))} {E(a["k"])}</div><div class="tm">{E(a["team"])}</div>'
        f'<div class="bg">{E(a["big"])}<small>{E(a.get("unit", ""))}</small></div><div class="ln">{a["line"]}</div></div>'
        for a in c["awards"])
    rec = ""
    if c.get("records"):
        rec = ('<div style="margin-top:30px"><h3>TEK HAFTA REKORLARI</h3><div class="card rec">'
               + "".join(f'<span class="chip{" old" if len(r) > 3 and not r[3] else ""}">{E(r[0])} <b>{E(r[1])}</b><em>{E(r[2])}</em>'
                         + ('<i>YENİ</i>' if len(r) > 3 and r[3] else '') + '</span>' for r in c["records"]) + '</div>'
               + (f'<div class="foot" style="margin-top:10px">{E(c["records_note"])}</div>' if c.get("records_note") else "") + '</div>')
    if c.get("news"):   # 16 Kas: kısa haberler (rekor kırıldıysa tek cümle; çip listesi yerine)
        rec += ('<div style="margin-top:30px"><h3>KISA KISA</h3><div class="card nw">'
                + "".join(f'<div class="ni">{x}</div>' for x in c["news"]) + '</div></div>')
    nx = ""
    if c.get("next"):
        n = c["next"]
        nx = (f'<div class="nx"><div class="q">HAFTA {c["week"] + 1}<br>MAÇI</div><div class="vs">{E(n["a"])}<i>vs</i>{E(n["b"])}</div>'
              f'<div class="l">{E(n["line"])}</div></div>')
    big = f'<div class="hl">{E(c["headline"])}</div>' + (f'<div class="dk">{E(c["deck"])}</div>' if c.get("deck") else "")
    foot = ('<div class="foot"><b>Hak edilen puan:</b> o hafta diğer 13 takımın her biriyle oynasaydı alacağı ortalama puan. '
            'Aldığı bundan yüksekse haram (şanslı), düşükse mağdur.</div>')
    return doc(head(c, big) + f'<div class="wrap"><h3>SONUÇLAR</h3><div class="card res">{res}</div><div class="aw">{aw}</div>{rec}{nx}{foot}</div>')


def guc(c):
    tiers = [(1, "ZİRVE"), (4, "PEŞİNDE"), (8, "ORTA SAHA"), (11, "DİP")]
    rows, cls = "", {1: "t1", 4: "t2", 8: "t3", 11: "t4"}
    for p in c["power"]:
        for st, nm in tiers:
            if p["rank"] == st:
                rows += f'<div class="tier {cls[st]}">{nm}</div>'
        if "lig" in p:   # 9 Kas: ok yerine lig (puan tablosu) sırası; güç sırasından farkı renkle
            d = p["lig"] - p["rank"]
            mv = f'<span class="{"up" if d < 0 else "dn" if d > 0 else "eq2"}">{p["lig"]}.</span><small>LİG</small>'
        else:
            m = p.get("move", 0)
            mv = f'<span class="up">▲{m}</span>' if m > 0 else (f'<span class="dn">▼{-m}</span>' if m < 0 else '<span class="eq">—</span>')
        rows += (f'<div class="p {"top3" if p["rank"] <= 3 else ""}"><div class="n">{p["rank"]}</div><div class="mv">{mv}</div>'
                 f'<div style="min-width:0"><div class="tm">{E(p["team"])}<small>{E(p["rec"])}</small></div><div class="ln">{E(p["line"])}</div></div>'
                 f'<div class="ap">{E(p["ap"])}<small>{E(p.get("aps", "HERKESLE"))}</small></div></div>')
    big = '<div class="ttl">GÜÇ SIRALAMASI</div>'
    foot = ('<div class="foot"><b>Sıra:</b> sezon boyunca her hafta 13 takımın hepsiyle oynasaydı kazanacağı maçların oranı (altında G–M). '
            'Takım adının yanındaki skor gerçek eşleşme rekoru. <b>LİG</b> = puan tablosundaki sıra (yeşil: tablo güç sırasından iyi, kırmızı: kötü). <b>#</b> = oyuncunun maç başı sırası (12+ dk), <b>$</b> = draft fiyatı (waiver alımında FAAB diye yazılı; ikisi ayrı bütçe), <b>~</b> = tahmini dönüş.</div>')
    return doc(head(c, big) + f'<div class="wrap"><div class="card pw" style="overflow:hidden">{rows}</div>{foot}</div>')


def kulis(c):
    k = c["kulis"]
    wv = "".join(
        f'<div class="w1 {E(w.get("tone", "g"))}"><div class="rk">#{w["rank"]}<small>{E(w.get("rank_label", "MAÇ BAŞI"))}</small></div>'
        f'<div style="min-width:0"><div class="pn">{E(w["player"])}{f"<span class=tag>{E(w['tag'])}</span>" if w.get("tag") else ""}</div>'
        f'<div class="ow"><b>{E(w["team"])}</b> · {E(w["when"])}</div></div>'
        f'<div class="pr">${w["faab"]}<small>FAAB</small></div><div class="st">{E(w["stats"])}</div></div>'
        for w in k["waiver"])
    bad = f'<div class="bad">{k["flop"]}</div>' if k.get("flop") else ""
    bg = k["revir_week"]
    big = f'<div class="big"><div class="n">{bg["n"]}</div><div class="t">{E(bg["team"])}</div><div class="l">{E(bg["line"])}</div></div>'
    rv = "".join(f'<div class="rr"><span class="pn">{E(n)}<small>{E(t)}</small></span><b>{m}<small>MAÇ</small></b></div>' for n, t, m in k["revir"])
    ties = f'<div class="foot" style="margin-top:12px">{E(k["revir_more"])}</div>' if k.get("revir_more") else ""
    if k.get("magdur"):   # T14 (16 Kas): sakatlık mağdurları, kaçan maç × oyuncunun değeri; {"title","lead","rows":[[takım, alt, sayı]],"unit"}
        m = k["magdur"]
        ties += (f'<div class="k" style="font-size:18px;font-weight:800;letter-spacing:.12em;color:#8a909b;margin:26px 8px 10px">{E(m["title"])}</div>'
                 f'<div class="bad" style="margin:0 0 12px">{m["lead"]}</div><div class="rv">'
                 + "".join(f'<div class="rr"><span class="pn">{E(n)}<small>{E(t)}</small></span><b>{E(str(v))}<small>{E(m.get("unit", ""))}</small></b></div>'
                           for n, t, v in m["rows"]) + '</div>')
    body = (f'<div class="wrap"><h3>{E(k.get("waiver_title", "WAIVER\'IN ALTINLARI"))}</h3>'
            + (f'<div class="foot" style="margin:-4px 8px 14px">{E(k["waiver_sub"])}</div>' if k.get("waiver_sub") else "")
            + f'<div class="wv">{wv}</div>{bad}'
            f'<h3 style="margin-top:34px">REVİR</h3>{big}<div class="k" style="font-size:18px;font-weight:800;letter-spacing:.12em;color:#8a909b;margin:4px 8px 10px">{E(k.get("revir_title", "SEZON · EN ÇOK MAÇ KAÇIRAN TAKIMLAR"))}</div><div class="rv">{rv}</div>{ties}'
            f'<div class="foot">{k["foot"]}</div></div>')
    return doc(head(c, '<div class="ttl">KULİS</div>') + body)


def draft(c):
    """16 Kas (T13): takım bazında draft karnesi. c["draft"] = {"lead", "top": [kart], "bottom": [kart], "note", "foot"};
    kart = {"team", "spent", "worth", "best", "worst"} (best / worst: tek satır, HTML)."""
    d = c["draft"]
    def card(x, tone):
        return (f'<div class="a {tone}" style="margin-top:14px"><div class="dr"><div class="tm">{E(x["team"])}</div>'
                f'<div class="bg">${x["worth"]}<small>${x["spent"]} harcadı</small></div></div>'
                f'<div class="ln">▲ {x["best"]}</div><div class="ln" style="margin-top:6px">▼ {x["worst"]}</div></div>')
    body = (f'<div class="wrap"><div class="foot" style="margin:0 6px 20px;font-size:23px;color:#3d4350">{d["lead"]}</div>'
            f'<h3>EN İYİ DRAFT</h3>' + "".join(card(x, "g") for x in d["top"])
            + (f'<h3 style="margin-top:34px">EN KÖTÜ DRAFT</h3>' + "".join(card(x, "r") for x in d["bottom"]) if d.get("bottom") else "")
            + (f'<h3 style="margin-top:34px">{E(d.get("table_title", "HERKESİN EN PAHALI 3 ALIMI"))}</h3><div class="card dt">'
               + "".join(f'<div class="dtr"><div class="dtt">{E(t)}<small>${w}</small></div>'
                         + "".join(f'<div class="dtc">{E(n)}<small>{v}</small></div>' for n, v in picks) + '</div>'
                         for t, w, picks in d["table"]) + '</div>' if d.get("table") else "")
            + (f'<div class="bad" style="margin-top:26px">{d["note"]}</div>' if d.get("note") else "")
            + f'<div class="foot">{d["foot"]}</div></div>')
    return doc(head(c, '<div class="ttl">DRAFT KARNESİ</div>' + (f'<div class="dk">{E(d["deck"])}</div>' if d.get("deck") else "")) + body)


if __name__ == "__main__":
    mode, src, out = sys.argv[1:4]
    c = json.load(open(src))
    shot({"kapak": kapak, "guc": guc, "kulis": kulis, "draft": draft}[mode](c), out)
