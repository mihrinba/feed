"""Rapor kontrolü: docs/tavsiye.md'deki gereksinimlerin otomatik kontrol edilebilen kısmı.

Her çalışmada decide() çıktısı üzerinde koşar; bozulan kural raporun sonuna "Kontrol" bölümüne yazılır
(ve brief.json → checks). Yeni bir kural docs/tavsiye.md'ye eklenince kontrol edilebiliyorsa buraya da ekle.
Her kontrol: (kod, kısa açıklama, ihlal listesi).
"""
import datetime as dt

from core import NameIndex, norm

STRONG = {"sayı", "ribaund", "üçlük", "FT%", "blok", "FG%"}


def _long_out(ctx, i):
    if i["status"].lower() not in ("out", "doubtful"):
        return False
    try:
        r = dt.date.fromisoformat(i["return"]) if i.get("return") else None
    except ValueError:
        r = None
    txt = (i.get("short") or "").lower()
    return (r is not None and r >= ctx.today + dt.timedelta(days=14)) or any(
        w in txt for w in ("torn", "surgery", "fracture", "weeks", "months", "season", "indefinitely"))


def run(ctx, D, signals):
    me = ctx.cfg["my_team"]
    P = ctx.players
    out = []

    def add(code, text, bad):
        out.append({"code": code, "text": text, "bad": bad})

    # 1) önerilen her alım gerçekten boşta (hiçbir takımda, IL dahil)
    il_all = {norm(n) for v in (getattr(ctx, "il", {}) or {}).values() for n in v}
    bad = [m["add"]["name"] for m in D["moves"]
           if m["add"]["owner"] != "FA" or norm(m["add"]["name"]) in il_all]
    add("alim_bosta", "Önerilen her alım boşta (hiçbir takımda / IL'de değil)", bad)

    # 2) bırakılan oyuncu benim aktif kadromda, IL'de değil
    on_il = {p["name"] for p in D.get("on_il", [])}
    bad = [m["drop"]["name"] for m in D["moves"] if m["drop"] and (m["drop"]["owner"] != me or m["drop"]["name"] in on_il)]
    add("birakma_kadroda", "Bırakılan oyuncu aktif kadromda (IL'deki bırakılmaz)", bad)

    # 3) IL ile yer açılabiliyorsa önce o önerilmeli
    bad = []
    if D.get("il_tips") and D["moves"] and D["moves"][0]["drop"]:
        bad = [f"{D['il_tips'][0]['name']} IL'e konabilirken {D['moves'][0]['drop']['name']} bırakılıyor"]
    add("il_once", "IL yeri boşken ve Out oyuncu varken önce IL önerilir", bad)

    # 4) AL kararında güçlü kategorilerden en az birinde kazanç
    bad = []
    for m in D["moves"]:
        txt = m.get("text", "")
        gains = txt.split("kazandırdığı:")[1].split(";")[0].split(".")[0] if "kazandırdığı:" in txt else ""
        if gains and not any(s in gains for s in STRONG):
            bad.append(m["add"]["name"])
    add("al_kazanc", "AL kararı güçlü kategorilerimizden en az birinde kazanç getiriyor", bad)

    # 5) bırakma sırasının başı sadece gün gün sakatlık / maç içi sakatlık yüzünden orada değil
    inj = NameIndex({i["name"]: i for i in ctx.injuries})
    bad = []
    for p in D["worst"][:1]:
        i = inj.get(p["name"])
        if p.get("inj_exit") or (i and i["status"].lower() in ("day-to-day", "questionable", "probable")
                                 and (p.get("val") or 0) > 0):
            bad.append(f"{p['name']} ({'maç içi sakatlık' if p.get('inj_exit') else 'gün gün'})")
    add("birakma_sakatlik", "Bırakma sırasının başı kısa süreli sakatlık yüzünden orada değil", bad)

    # 6) Pazartesi sabahı lineup bu haftanın
    bad = []
    ams = ((getattr(ctx, "now", None) or dt.datetime.now(dt.timezone.utc)) + dt.timedelta(hours=1)).date()
    _c = getattr(ctx, "cal", None)
    if (_c.week_range(ctx.cur_week)[0] == ams if _c else ams.weekday() == 0) and D["next"]["week"] != ctx.cur_week:
        bad = [f"Pazartesi ama lineup H{D['next']['week']} için"]
    add("lineup_haftasi", "Pazartesi sabahı önerilen lineup o haftanın", bad)

    # 7) önemli sakatlık haberleri (26+ dk, uzun süre yok) yeni/değiştiyse raporda
    diff = getattr(ctx, "diff", {}) or {}
    fresh = set(diff.get("inj_new", [])) | set(diff.get("inj_changed", [])) | set(diff.get("inj_updated", []))
    shown = {n["name"] for n in D["news"]}
    bad = []
    for i in ctx.injuries:
        if i["name"] not in fresh or i["name"] in shown or not _long_out(ctx, i):
            continue
        pl = next((q for q in P.values() if q["name"] == i["name"]), None)
        mins = ((pl or {}).get("season") or {}).get("min") or ((pl or {}).get("proj") or {}).get("min") or 0
        if mins >= 26:
            bad.append(i["name"])
    add("onemli_sakatlik", "Önemli sakatlık haberleri (26+ dk, uzun süre yok) raporda", bad)

    # 8) uzun fırsatı olan boştaki oyuncu radarda
    import re
    rad = {r["p"]["name"] for r in D.get("radar_all", D["radar"])}     # değerlendirilip ALMA sınırıyla elenen de sayılır
    prev = (diff.get("prev_radar") or {}) if isinstance(diff.get("prev_radar"), dict) else {}
    bad = []
    for k, evs in signals.items():
        p = P.get(k)
        if not p or p["owner"] != "FA" or any("injury" in e.tags for e in evs) or p["name"] in rad:
            continue
        last_g = p["rows"][-1]["date"] if p["rows"] else None
        if p["name"] in prev and (last_g is None or last_g <= (prev[p["name"]] or "")):
            continue                      # dün de radardaydı ve o zamandan beri oynamadı: bilerek tekrarlanmıyor
        for e in evs:
            m = re.search(r"yokken (\d+)dk", e.text)
            if e.signal == "opportunity" and "long" in e.tags and "ends_before_lineup" not in e.tags and m and int(m.group(1)) >= 20:
                bad.append(p["name"]); break
    add("uzun_firsat_radarda", "Uzun süreli açığı olan boştaki oyuncu radarda", bad[:5])

    # 8b) K235 (9 Kas, da Silva): görüşe göre en iyi 5 boştaki aday taslakta (hamle ya da havuz satırı) ve hamle değilse nedeni yazılı
    shown = {m["add"]["name"] for m in D["moves"]} | {p["name"] for p in D.get("pool", [])} | {p["name"] for p in D.get("stash", [])}
    bad = [p["name"] for p in D.get("all_pool", [])[:5]
           if p["name"] not in shown and not (p.get("vw") or {}).get("role") == "out"]
    bad += [f"{p['name']} (neden yok)" for p in D.get("pool", [])[:5] if not p.get("pool_note")]
    add("ust_aday_taslakta", "Görüşe göre en iyi 5 boştaki aday taslakta, hamle değilse nedeniyle", bad)

    # 8c) K222: hamle sayısı bu haftanın kalan ekleme hakkını aşmaz
    left = (D.get("adds") or {}).get("left")
    bad = [f"{len(D['moves'])} hamle, kalan hak {left}"] if left is not None and len(D["moves"]) > left else []
    add("hak_siniri", "Hamle sayısı kalan ekleme hakkını aşmıyor", bad)

    # 8d) F15: bırakılan oyuncu CORE (ROS Top 60 ve üstü) değil; alınan oyuncunun güncel görüşü var
    bad = [m["drop"]["name"] for m in D["moves"] if m["drop"] and (m["drop"].get("vw") or {}).get("ros", 9) <= 3]
    bad += [f"{m['add']['name']} (görüş yok)" for m in D["moves"] if not m["add"].get("vw")]
    add("gorus_uyumu", "Bırakılan CORE değil, alınanın görüşü var", bad)

    # 9) lineup'ta IL'deki oyuncu yok
    bad = [p["name"] for p in ((D.get("lineup") or {}).get("start", []) + (D.get("lineup") or {}).get("bench", []))
           if p["name"] in on_il]
    add("lineup_il", "Lineup'ta IL'deki oyuncu yok", bad)

    # 10) ilk 10'da haftayı tamamen kaçıracak oyuncu yok (yedekte maçı olan varken) (2 Kas: Toppin vakası)
    from decide import avail_games
    lu = D.get("lineup") or {}
    wk = D["next"]["week"]
    bad = []
    if any(avail_games(ctx, p, wk) >= 1 for p in lu.get("bench", [])):
        bad = [p["name"] for p in lu.get("start", []) if avail_games(ctx, p, wk) < 0.5]
    add("lineup_musait", "İlk 10'da haftayı kaçırması beklenen oyuncu yok", bad)
    return out
