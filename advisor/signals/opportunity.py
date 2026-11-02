"""Fırsat: takım arkadaşı (önemli oyuncu) sakat → bu oyuncuya dakika açılıyor mu? 'Yıldız yokken' ayrımıyla ölçülür."""
import datetime as dt

from core import Evidence, NameIndex, avg, value


def _is_long(inj, horizon):
    txt = (inj.get("long", "") + " " + inj.get("short", "")).lower()
    if inj.get("return"):
        try:
            return dt.date.fromisoformat(inj["return"]) > horizon
        except ValueError:
            pass
    return any(w in txt for w in ("weeks", "month", "indefinitely", "season", "surgery", "re-evaluated in"))


def _return(inj):
    try:
        return dt.date.fromisoformat(inj["return"]) if inj.get("return") else None
    except ValueError:
        return None


def compute(ctx):
    out = {}
    inj_ix = NameIndex({i["name"]: i for i in ctx.injuries})
    horizon = ctx.cal.week_range(ctx.cur_week + 1)[1]
    this_week_end = ctx.cal.week_range(ctx.cur_week)[1] + dt.timedelta(days=2)   # gelecek haftanın ilk 2 gününe kadar dönüyorsa
    season_end = dt.date(ctx.cal.season_start.year + 1, 4, 15)
    by_team = {}
    for k, p in ctx.players.items():
        if p["team"]:
            by_team.setdefault(p["team"], []).append(p)
    for team, roster in by_team.items():
        # önemli oyuncular: projeksiyon ya da sezon dakikası 26+
        stars = []
        for s in roster:
            mins = (s["season"] or {}).get("min") or (s["proj"] or {}).get("min") or 0
            inj = inj_ix.get(s["name"])
            if mins >= 26 and inj and inj["status"].lower() in ("out", "doubtful"):
                stars.append((s, inj))
        for s, inj in stars:
            missed = set(s["missed_team_dates"])
            long_ = _is_long(inj, horizon)
            ret = _return(inj)
            ends_now = ret is not None and ret <= this_week_end       # gelecek hafta başlamadan dönüyor
            if ret and ret >= season_end:
                dur = "sezonu kapattı"
            elif ret:
                dur = f"dönüşü ~{ret.day}.{ret.month} bekleniyor" + (" (gelecek haftadan önce)" if ends_now else "")
            else:
                dur = "uzun süre yok" if long_ else "kısa süreli olabilir"
            # Uzun süre yok ama henüz onsuz maç oynanmadı: dakika açılacak boştakileri ÖNCEDEN işaretle
            # (28 Eki: Edwards'ın ameliyat haberi geldi, Shannon Jr. 'yokken' verisi olmadığı için radara girmedi; GTD $12'ye aldı)
            if long_ and not any(r["date"] in missed for c in roster if c is not s for r in c["rows"]):
                near0 = {"G": {"G", "F"}, "F": {"G", "F", "C"}, "C": {"C"}}   # saf pivot sadece pivot açığından pay alır (1 Kas: Edwards → Beringer)
                pool = [c for c in roster if c is not s and c["owner"] == "FA" and c["rows"]
                        and (c["l3"] or {}).get("min", 0) >= 15 and any(near0[a] & s["pos"] for a in c["pos"])]
                for c in sorted(pool, key=lambda c: -(c["l3"] or {}).get("min", 0))[:2]:
                    out.setdefault(c["key"], []).append(Evidence(
                        "opportunity", 1.0,
                        f"{s['name']} {dur}; henüz onsuz maç yok — {(c['l3'] or {}).get('min', 0):.0f} dk oynayan bu oyuncunun dakikası artabilir",
                        ["opportunity", "long", "expected"]))
            for c in roster:
                if c is s or not c["rows"]:
                    continue
                # G↔F ve F↔C dakikaları birbirine geçer; sadece G ile C ayrı kabul edilir
                near = {"G": {"G", "F"}, "F": {"G", "F", "C"}, "C": {"C"}}   # saf pivot sadece pivot açığından pay alır (1 Kas: Edwards → Beringer)
                if not any(near[a] & s["pos"] for a in c["pos"]):
                    continue
                with_ = avg([r for r in c["rows"] if r["date"] not in missed])
                without = avg([r for r in c["rows"] if r["date"] in missed])
                if without and without["gp"] >= 1:
                    ref = with_["min"] if with_ else (c["proj"] or {}).get("min")
                    if ref is None:          # normal dakikasını bilmiyoruz → "fırsat" diyemeyiz
                        continue
                    up = without["min"] - ref
                    # o maçlarda yakın pozisyonda, gelecek haftadan önce dönen başka bir rotasyon oyuncusu da yok muydu?
                    # (27–28 Eki: Bamba'nın 29 dk'sı Jackson Jr.'dan değil, Hayes'in omuz sakatlığından geliyordu)
                    wo_dates = [r["date"] for r in c["rows"] if r["date"] in missed]
                    conf = set()
                    for q in roster:
                        if q is c or q is s or (q.get("exp_min") or 0) < 18 or not any(near[a] & q["pos"] for a in c["pos"]):
                            continue
                        qi = inj_ix.get(q["name"]); qr = _return(qi) if qi else None
                        if qr and qr <= this_week_end and all(d in set(q["missed_team_dates"]) for d in wo_dates):
                            conf.add(q["name"])
                    if up >= 4 and conf:
                        out.setdefault(c["key"], []).append(Evidence(
                            "opportunity", 0.3,
                            f"{s['name']} yokken {without['min']:.0f}dk (normalde {ref:.0f}) ama o maçlarda {', '.join(sorted(conf))} da yoktu ve yakında dönüyor",
                            ["opportunity", "ends_before_lineup", "confounded"]))
                        continue
                    if up >= 4:
                        sc = 0.7
                        if long_:
                            # uzun açık: oyuncuyu YENİ dakikasıyla değerlendir (maç başı çizgisi dakika başına ölçeklenir)
                            # yeni dakikasındaki üretimi ortalamanın altındaysa bonus küçük (2 Kas: Kenrich Williams 21 dk'da 7 sayı, AL çıkıyordu)
                            w8_ = ctx.cfg["category_weights"]
                            v_wo = value(without, w8_)
                            sc = 1.5 if v_wo > 0 else 0.3
                            ln = c.get("line")
                            if ln and ln.get("min") and ref >= 15:      # sadece rotasyonun oturmuş oyuncusu için ölçekle
                                r = without["min"] / ln["min"]
                                new = {k2: v * r for k2, v in ln.items() if k2 != "gp"}
                                for k2 in ("fgm", "fga", "ftm", "fta"):
                                    new[k2] = ln[k2] * r
                                v_new = value(new, w8_)
                                sc = 0.3 if v_new < 0 else max(0.5, min(4.0, v_new - c["val"]))
                        out.setdefault(c["key"], []).append(Evidence(
                            "opportunity", round(sc, 2),
                            f"{s['name']} yokken {without['min']:.0f}dk (normalde {ref:.0f}); {s['name']} {dur}",
                            ["opportunity"] + (["long"] if long_ else []) + (["ends_before_lineup"] if ends_now else [])))
    return out
