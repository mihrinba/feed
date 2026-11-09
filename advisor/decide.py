"""Karar motoru: sinyalleri toplar → boştakiler için 'alma skoru', kadrom için 'tutma skoru';
hamleleri, takip listesini, kadro uyarılarını, haftalık lineup önerisini ve eşleşme durumunu üretir."""
import itertools

from core import STATS, cat_z, Evidence
from model import games_in

CATS = ["pts", "reb", "ast", "stl", "blk", "tpm", "fg", "ft", "tov"]
CAT_TR = {"pts": "PTS", "reb": "REB", "ast": "AST", "stl": "STL", "blk": "BLK", "tpm": "3PM", "fg": "FG%", "ft": "FT%", "tov": "TO"}


def total(evs):
    return round(sum(e.score for e in evs), 2)


def reasons(evs, n=2, positive=True):
    """Skoru en çok etkileyen gerekçeler (form satırı hariç; o ayrı gösterilir)."""
    pool = [e for e in evs if e.signal not in ("form", "schedule") and ((e.score > 0) == positive)]
    return [e.text for e in sorted(pool, key=lambda e: -abs(e.score))[:n]]


def ev_text(evs, sig):
    return next((e.text for e in evs if e.signal == sig), "")


def has_tag(evs, tag):
    return any(tag in e.tags for e in evs)


def lineup_ok(players):
    """10 kişi 3G/3F/1C/3UTIL'e yerleşebilir mi (pozisyon uygunluğu yaklaşık)."""
    for c in [p for p in players if "C" in p["pos"]]:
        rest = [p for p in players if p is not c]
        gs = [p for p in rest if "G" in p["pos"]]
        for g3 in itertools.combinations(gs, min(3, len(gs))):
            if len(g3) < 3:
                break
            fs = [p for p in rest if p not in g3 and "F" in p["pos"]]
            if len(fs) >= 3:
                return True
    return False


MU_SD = {"fg": 0.022, "ft": 0.035}           # haftalık yüzde kategorilerinde tipik oynaklık


def avail_games(ctx, p, week):
    """Beklenen maç sayısı: Out → dönüşten sonraki maçlar; Day-To-Day ve son 2 takım maçını kaçırmış → yarısı;
    sadece Day-To-Day → %85. (2 Kas: belinden 2 maç kaçıran Toppin kilitli lineup'a 3 tam maçla girdi.)"""
    import datetime as _d
    if not p["team"]:
        return 0
    days = ctx.week_games.get(week, {}).get(p["team"], [])
    i = next((i for i in ctx.injuries if i["name"] == p["name"]), None)
    if not i:
        return len(days)
    st = i["status"].lower()
    try:
        ret = _d.date.fromisoformat(i["return"]) if i.get("return") else None
    except ValueError:
        ret = None
    if st in ("out", "doubtful", "suspension"):
        return 0.8 * sum(1 for d in days if d >= ret) if ret else 0.3 * len(days)
    missed = p.get("missed_team_dates") or []
    tds = sorted({d for d in missed} | {r["date"] for r in p.get("rows", [])})[-2:]
    if tds and all(d in missed for d in tds):
        return 0.5 * len(days)
    return 0.85 * len(days)


def week_proj(ctx, players, week):
    """Oyuncuların harmanlanmış maç başı çizgisi × o haftaki (beklenen) maç sayısı → kategori toplamları."""
    T = {c: 0.0 for c in STATS}; gp = 0
    for p in players:
        g = avail_games(ctx, p, week)
        if not p.get("line") or not g:
            continue
        for c in STATS:
            T[c] += p["line"][c] * g
        gp += g
    T["fg"] = T["fgm"] / T["fga"] if T["fga"] else 0
    T["ft"] = T["ftm"] / T["fta"] if T["fta"] else 0
    T["gp"] = gp
    return T


def win_prob(a, b, c):
    """Kategoriyi kazanma olasılığı (normal yaklaşım)."""
    import math
    if c in MU_SD:
        z = (a[c] - b[c]) / MU_SD[c]
    else:
        z = (a[c] - b[c]) / (1.6 * math.sqrt(max(a[c] + b[c], 1)))
        if c == "tov":
            z = -z
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def mu_weights(cfg):
    """Eşleşmede her kategori 1 sayılır; sadece punt edilen (ağırlığı 0) kategori hesaba katılmaz."""
    return {c: (0.0 if cfg["category_weights"].get(c, 1) == 0 else 1.0) for c in CATS}


def returning_boost(ctx, signals):
    """K19 (6 Kas, Aldama): bu sezon hiç oynamamış, 2 gün içinde dönen boştaki oyuncunun sinyali yoktu (form / rol satırdan gelir)
    ve Out cezası (-1.5) onu adaylar listesinin dibine itiyordu. Dönüşü yakınsa Out cezası kalkar; projeksiyonu waiver seviyesinin
    (değer -1.5) üstündeyse bu fark kadar (en çok 2.5) "dönüyor" kanıtı eklenir."""
    import datetime as _d
    from core import norm as _n
    back = {_n(i.get("name", "")): i.get("return") for i in (getattr(ctx, "injuries", None) or []) if i.get("return")}
    lim = (ctx.today + _d.timedelta(days=2)).isoformat()
    for k, p in ctx.players.items():
        b = back.get(_n(p["name"]))
        pr = p.get("proj") or {}
        if p.get("owner") != "FA" or p.get("rows") or not b or b > lim or pr.get("min", 0) < 16:
            continue
        evs = [e for e in signals.get(k, []) if e.signal != "injury"]   # uzun sakatlıktan dönüyor olsa da (Aldama: Mart'taki diz ameliyatı) dönüş 2 gün içinde
        vp = p.get("val_proj")
        sc = max(0.0, min(2.5, ((vp if vp is not None else -1.5) + 1.5) / 1.5))
        evs.append(Evidence("role", round(sc, 2), f"sakatlıktan dönüyor (~{b[5:]}), sezonun ilk maçı; projeksiyon {pr.get('min', 0):.0f} dk (ilk maçlarda dakika sınırı olabilir)", ["returning"]))
        signals[k] = evs


def punt_damp(ctx, signals):
    """K20 (6 Kas, Tre Jones): rol / piyasa / fırsat sinyalleri bir artışı ödüllendirir ama artışın hangi kategoriden geldiğine bakmaz;
    punt edilen kategoriden (ağırlığı 0, bizde AST) gelen üretim bize bir şey katmaz. Oyuncunun son maçlardaki (yoksa sezon)
    pozitif z'sinin ne kadarı punt kategorilerinden geliyorsa bu sinyallerin pozitif puanı o oranda küçülür."""
    from core import cat_z, avg
    w = ctx.cfg["category_weights"]
    punt = {c for c, x in w.items() if x == 0}
    if not punt:
        return
    for k, evs in signals.items():
        p = ctx.players.get(k)
        if not p or not any(e.signal in ("role", "market", "opportunity") and e.score > 0 for e in evs):
            continue
        line = p.get("l3") or (avg(p["rows"]) if p.get("rows") else None)
        if not line:
            continue
        z = cat_z(line)
        pos = sum(max(0.0, v) for v in z.values())
        share = sum(max(0.0, z.get(c, 0)) for c in punt) / pos if pos > 0 else 0
        if share < .15:
            continue
        for i, e in enumerate(evs):
            if e.signal in ("role", "market", "opportunity") and e.score > 0:
                evs[i] = type(e)(e.signal, round(e.score * (1 - share), 2), e.text + f" (değerinin %{share * 100:.0f}'i punt kategoriden)", e.tags + ["punt_heavy"])


def decide(ctx, signals):
    cfg = ctx.cfg
    me = cfg["my_team"]
    P = ctx.players
    returning_boost(ctx, signals)
    punt_damp(ctx, signals)
    score = {k: total(v) for k, v in signals.items()}
    mine_all = [P[k] for k in P if P[k]["owner"] == me]
    from core import norm as _n
    il_names = {_n(n) for n in (getattr(ctx, "il", {}) or {}).get(me, [])}
    on_il = [p for p in mine_all if _n(p["name"]) in il_names]
    mine = [p for p in mine_all if p not in on_il]          # aktif kadro (IL'dekiler hariç)
    for p in mine:
        p["keep"] = round(sum(e.score for e in signals.get(p["key"], []) if e.signal != "schedule"), 2) \
            if p["key"] in signals else -5

    # ---- boştaki adaylar ----
    mn = cfg["decision"]["min_minutes_candidate"]
    INJ_NAMES = {_n(i.get("name", "")) for i in (getattr(ctx, "injuries", None) or [])}
    INJ_BACK = {_n(i.get("name", "")): i.get("return") for i in (getattr(ctx, "injuries", None) or []) if i.get("return")}
    import datetime as _dt
    cands = []
    for k, p in P.items():
        if p["owner"] != "FA" or not p["team"]:
            continue
        evs = signals.get(k, [])
        back = INJ_BACK.get(_n(p["name"]))
        soon = bool(back) and back <= (ctx.today + _dt.timedelta(days=2)).isoformat()   # K19: ESPN hâlâ Out ama dönüş yarın / öbür gün (Aldama: "probable")
        if has_tag(evs, "injury_long") or (has_tag(evs, "injury") and not soon):
            continue
        recent_min = (p["l3"] or {}).get("min", 0)
        if not p["rows"]:
            # K19 (6 Kas, Santi Aldama): bu sezon henüz oynamamış, sakatlıktan dönen oyuncu (raporda Probable / Questionable / DTD;
            # Out ve Doubtful yukarıda elendi) gerçek bir rotasyon dakikası projeksiyonuyla (16+) aday. Eskiden 26+ dk ya da Dan'in
            # board'u şarttı; Dan girdi değil (EXPERT_INPUT) ve 26 dk eşiği mütevazı rotasyon oyuncularını hiç göstermiyordu.
            returning = has_tag(evs, "injury_minor") or _n(p["name"]) in INJ_NAMES or has_tag(evs, "opportunity")
            if not returning or (p["proj"] or {}).get("min", 0) < 16:
                continue
        elif recent_min < mn and not has_tag(evs, "opportunity"):
            continue
        p["pickup"] = score.get(k, -5)
        cands.append(p)
    cands.sort(key=lambda p: -p["pickup"])

    # ---- hamleler (karar: explain.verdict) ----
    import datetime as _dt
    import explain
    explain._SIG = signals
    report_wd = ((getattr(ctx, "now", None) or _dt.datetime.now(_dt.timezone.utc)) + _dt.timedelta(hours=2)).weekday()
    moves, used = [], set()
    # ---- IL: boş IL yeri + Out oyuncu → IL'e koy, kimseyi bırakmadan ekleme yap (bırakma kararı ertelenir) ----
    lg = getattr(ctx, "league", {}) or {}
    il_free = lg.get("il_slots", 1) - len(on_il)
    def _out(p):
        return any(e.signal == "injury" and ("injury" in e.tags) for e in signals.get(p["key"], []))
    il_tips = sorted([p for p in mine if _out(p)], key=lambda p: -p["keep"])[:max(0, il_free)]
    il_back = [p for p in on_il if not _out(p)]               # IL'deki oyuncu artık Out değil → aktif etmek için yer lazım
    open_spots = lg.get("roster", {}).get("size", 12) - (len(mine) - len(il_tips))
    drops = sorted([p for p in mine if p not in il_tips], key=lambda p: p["keep"])
    verdicts = {}
    for fa in cands:
        evs = signals.get(fa["key"], [])
        why, context = explain.why_radar(ctx, fa, evs)
        free = [d for d in drops if d["key"] not in used]
        if not free:
            break
        d = free[0]
        kind, text = explain.verdict(ctx, fa, d, evs, why, context, report_wd)
        verdicts[fa["key"]] = (kind, text, why, context, d)
        if kind not in ("AL", "SPEKÜLATİF AL") or len(moves) >= cfg["decision"]["max_moves"]:
            continue
        new10 = sorted([p for p in mine if p is not d] + [fa], key=lambda p: -p.get("keep", p.get("pickup", 0)))[:10]
        if not lineup_ok(new10) and lineup_ok(sorted(mine, key=lambda p: -p["keep"])[:10]):
            verdicts[fa["key"]] = ("ALMA", "pozisyon dengesini bozuyor (yeterli G/F/C kalmıyor).", why, context, d)
            continue
        margin = fa["pickup"] - d["keep"]
        bid = 1 if margin < 2 else (3 if margin < 4 else 6)
        drop_for = d
        if open_spots > 0:                       # boş kadro yeri (IL hamlesiyle açılan dahil): kimseyi bırakma
            open_spots -= 1
            drop_for = None
        if has_tag(evs, "urgent"):
            bid += 3
        moves.append({"add": fa, "drop": drop_for, "kind": kind, "text": text, "why": why, "context": context,
                      "bid": min(bid, 15), "margin": round(margin, 1),
                      "add_form": ev_text(evs, "form"), "add_sched": ev_text(evs, "schedule"),
                      "drop_form": ev_text(signals.get(d["key"], []), "form") if drop_for else "",
                      "drop_reasons": reasons(signals.get(d["key"], []), positive=False) if drop_for else [],
                      "add_reasons": reasons(evs)})
        if drop_for:
            used.add(d["key"])

    # ---- takip listesi ----
    picked = {m["add"]["key"] for m in moves}
    watch = []
    for fa in cands:
        if fa["key"] in picked or len(watch) >= cfg["decision"]["watchlist_size"]:
            continue
        evs = signals.get(fa["key"], [])
        r = reasons(evs, 1)
        if not r and fa["pickup"] < (drops[0]["keep"] if drops else 0):
            continue
        gp = (fa["season"] or {}).get("gp", 0)
        why = r[0] if r else ev_text(evs, "form")
        trigger = "bir maç daha bu dakikayı alırsa" if gp < 3 else "rolü sürerse"
        watch.append({"p": fa, "why": why, "trigger": trigger, "sched": ev_text(evs, "schedule")})

    # ---- kadro uyarıları (sadece dikkat gerektirenler) ----
    alerts = []
    for p in sorted(mine, key=lambda p: p["keep"]):
        evs = signals.get(p["key"], [])
        bad = [e for e in evs if e.signal in ("injury", "role") and e.score < 0]
        mkt = [e for e in evs if e.signal == "market" and e.score < 0]
        foul = [e for e in evs if "foul" in e.tags]
        if bad and mkt:
            bad += mkt                                   # piyasa tek başına alarm değil, sadece eşlik ederse
        if foul:
            bad += foul                                  # açıklayıcı not
        if bad:
            alerts.append({"p": p, "texts": [e.text for e in sorted(bad, key=lambda e: e.score)[:2]]})

    # ---- lineup (ilk 10 + 2 yedek): Pazartesi kilidinden önce kurulacak hafta ----
    nw = ctx.cur_week + 1                          # bugün alınan oyuncunun oynayacağı hafta
    lw = ctx.lineup_week or nw
    def lu_score(p):                               # takvim etkisi tek kez (tutma skorunda yok)
        return p["keep"] + 0.8 * (avail_games(ctx, p, lw) - 3.3) if p["team"] else p["keep"]
    # rakibin muhtemel ilk 10'u (skora göre) → kategori bazında kazanma olasılığını en çok artıran lineup
    lopp = cfg["opponents"].get(str(lw))
    opp_il = {_n(n) for n in (getattr(ctx, "il", {}) or {}).get(lopp, [])}
    opp_ten = sorted([p for p in P.values() if p["owner"] == lopp and p["team"] and _n(p["name"]) not in opp_il],
                     key=lambda p: -score.get(p["key"], -5))[:10] if lopp in ctx.rosters else []
    O = week_proj(ctx, opp_ten, lw) if opp_ten else None
    mw = mu_weights(cfg)
    best = None
    for bench in itertools.combinations(mine, max(0, len(mine) - 10)):
        ten = [p for p in mine if p not in bench]
        if not lineup_ok(ten):
            continue
        base = sum(lu_score(p) for p in ten)
        if O:
            # lineup hafta boyu kilitli: bir oyuncu haftayı kaçırırsa yerine kimse giremez.
            # Bu yüzden 'normal hafta' ile 'ilk 10'dan biri tamamen yok' senaryolarının karışımıyla değerlendir
            # → ince farkla önde olunan kategoriler için yastık ister.
            def cats_won(players):
                A = week_proj(ctx, players, lw)
                return sum(mw[c] * win_prob(A, O, c) for c in CATS)
            risk = cfg["decision"].get("lineup_risk", 0.4)
            miss = sum(cats_won([q for q in ten if q is not x]) for x in ten) / len(ten)
            s = (1 - risk) * cats_won(ten) + risk * miss + 0.01 * base     # beraberlikte genel değer
        else:
            s = base
        if best is None or s > best[0]:
            best = (s, ten, list(bench))
    lineup = {"start": best[1], "bench": best[2]} if best else None
    mu_proj = None
    if lineup and O:
        A = week_proj(ctx, lineup["start"], lw)
        mu_proj = {"opp": lopp, "week": lw,
                   "cats": {CAT_TR[c]: round(win_prob(A, O, c), 2) for c in CATS},
                   "punt": [CAT_TR[c] for c in CATS if mw[c] == 0]}
        # her yedek için: ilk 10'daki en uygun kişiyle değişse ne olurdu
        alts = []
        for bp in lineup["bench"]:
            for sp in lineup["start"]:
                ten = [p for p in lineup["start"] if p is not sp] + [bp]
                if not lineup_ok(ten):
                    continue
                B = week_proj(ctx, ten, lw)
                d = {CAT_TR[c]: round(win_prob(B, O, c) - win_prob(A, O, c), 2) for c in CATS if mw[c]}
                tot_ = sum(d.values())
                alts.append((tot_, bp["name"], sp["name"], d))
        alts.sort(key=lambda t: -t[0])
        mu_proj["closest_swap"] = alts[0] if alts else None

    # ---- eşleşme: bu hafta şimdiye kadar (12'şer kişi, yaklaşık) ----
    def week_tot(team, week):
        s, e = ctx.cal.week_range(week)
        lu = {_n(x) for x in (getattr(ctx, "week_lineups", {}) or {}).get(team, [])}
        # kilitli ilk 10 varsa sadece onlar (30 Eki: şu anki 12 kişilik kadroyla hesaplanınca PTS/FG% ters çıktı); yoksa kadro
        rows = [r for k, p in P.items() if (_n(p["name"]) in lu if lu else p["owner"] == team)
                for r in p["all_rows"] if r["played"] and s.isoformat() <= r["date"] <= e.isoformat()]   # gerçek skor: sakatlıkla yarıda kalan maç da sayılır
        t = {c: sum(r[c] for r in rows) for c in STATS}; t["gp"] = len(rows)
        return t
    def left(team):
        """Kilitli ilk 10'un bu haftaki kalan maçı (bugünden itibaren, ABD tarihi) — 30 Eki: 'oynanan maç' tek başına yanıltıyordu."""
        s, e = ctx.cal.week_range(ctx.cur_week)
        names = (getattr(ctx, "week_lineups", {}) or {}).get(team) or [p["name"] for p in P.values() if p["owner"] == team]
        n = 0
        for nm_ in names:
            p = next((q for q in P.values() if _n(q["name"]) == _n(nm_)), None)
            if p and p["team"]:
                n += sum(1 for d in ctx.week_games.get(ctx.cur_week, {}).get(p["team"], []) if d > ctx.today - __import__("datetime").timedelta(days=1) and d >= s and d <= e and d.isoformat() > (ctx.last_game_date or ""))
        return n
    opp = cfg["opponents"].get(str(ctx.cur_week))
    matchup = None
    if opp:
        a, b = week_tot(me, ctx.cur_week), week_tot(opp, ctx.cur_week)
        if a["gp"] and b["gp"]:
            def cv(t, c):
                return {"fg": t["fgm"] / t["fga"] if t["fga"] else 0, "ft": t["ftm"] / t["fta"] if t["fta"] else 0}.get(c, t.get(c, 0))
            lead = [c for c in CATS if (cv(a, c) < cv(b, c) if c == "tov" else cv(a, c) > cv(b, c))]
            trail = [c for c in CATS if c not in lead and cv(a, c) != cv(b, c)]
            matchup = {"opp": opp, "lead": [CAT_TR[c] for c in lead], "trail": [CAT_TR[c] for c in trail],
                       "gp": (a["gp"], b["gp"]), "left": (left(me), left(opp))}
    nopp = cfg["opponents"].get(str(lw))
    starters = lineup["start"] if lineup else sorted(mine, key=lambda p: -p["keep"])[:10]
    my_next = sum(games_in(ctx, p["team"], lw) for p in starters if p["team"])
    opp_next = None
    if nopp in ctx.rosters:
        op = sorted([p for p in P.values() if p["owner"] == nopp], key=lambda p: -score.get(p["key"], -5))[:10]
        opp_next = sum(games_in(ctx, p["team"], lw) for p in op if p["team"])
    # ---- radar: ilgi çekici bir şey olan boştakiler + neden alıyoruz/almıyoruz ----
    INTEREST = ("role", "opportunity", "market", "expert", "night")
    worst = drops[0] if drops else None
    thr = cfg["decision"]["move_margin"]
    diff = getattr(ctx, "diff", {}) or {}
    newsy = set(diff.get("inj_new", [])) | set(diff.get("inj_changed", []))
    if not diff.get("since"):                 # ilk gün: karşılaştıracak dün yok → mevcut listenin tamamı
        newsy = {i["name"] for i in ctx.injuries}
    radar = []
    for k, p in P.items():
        if p["owner"] != "FA" or not p["team"]:
            continue
        evs = signals.get(k, [])
        why, context = explain.why_radar(ctx, p, evs)
        if not explain.visible(why):
            continue
        if {t for w, t in why if w} <= {"market"}:
            continue                      # sadece sahiplik artışı, kendi verisi yok → radara alma
        p.setdefault("pickup", score.get(k, -5))
        if k in verdicts:
            kind, text, _, _, d = verdicts[k]
        elif worst:
            kind, text = explain.verdict(ctx, p, worst, evs, why, context, report_wd)
        else:
            kind, text = "?", ""
        if k in picked:
            kind = "AL (hamlede)"
        prev = diff.get("prev_radar", {})
        if isinstance(prev, list):                     # eski kayıt biçimi
            prev = {n: ctx.last_game_date for n in prev}
        last_g = p["rows"][-1]["date"] if p["rows"] else None
        if p["name"] in prev and (last_g is None or last_g <= (prev[p["name"]] or "")) and k not in picked:
            continue                      # dün de radardaydı ve o zamandan beri oynamadı → tekrar etme
        hz = explain.horizon(p, why, context)
        radar.append({"p": p, "score": p["pickup"], "why": explain.visible(why), "context": context,
                      "form": ev_text(evs, "form"), "sched": ev_text(evs, "schedule"),
                      "kind": kind, "verdict": text, "horizon": hz[0]})
    def _priority(r):
        # sezonluk/uzun bir açığın sahibi olan oyuncu (ör. yıldız takım arkadaşı aylarca yok) her zaman radara girsin
        evs = signals.get(r["p"]["key"], [])
        import re as _r
        def _mins(e):
            m = _r.search(r"yokken (\d+)dk", e.text)
            return int(m.group(1)) if m else 0
        # 20+ dk alan (28 Eki: 4–8 dk'lık yedekler "uzun açık" diye radarın başına geçiyordu)
        return not any("injury" in e.tags for e in evs) and \
            any(e.signal == "opportunity" and "long" in e.tags and "ends_before_lineup" not in e.tags
                and (_mins(e) >= 20 or "expected" in e.tags) for e in evs)
    for r in radar:
        r["priority"] = _priority(r)
    radar.sort(key=lambda r: (not r["priority"], -r["score"]))
    radar_all = list(radar)                    # kısaltmadan önce (kontrol için: değerlendirildi ama 'ALMA en fazla 2' ile elendi)
    keep_kinds = [r for r in radar if not r["kind"].startswith("ALMA")]
    top5 = {p["key"] for p in cands[:5]}
    al_all = [r for r in radar if r["kind"].startswith("ALMA")]
    # en yüksek skorlu 5 adaydan ALMA olanlar sınıra takılmaz: Claude/Serhat nedenini görsün (28 Eki: Eason)
    almas = [r for r in al_all if r["p"]["key"] in top5] + [r for r in al_all if r["p"]["key"] not in top5][:2]      # "almıyoruz" diyeceğimiz en fazla 2 kişi
    radar = keep_kinds + almas

    # ---- sakatlık haberleri: yeni/değişen, ligimizle ilgili olanlar ----
    from core import NameIndex
    inj_ix = NameIndex({i["name"]: i for i in ctx.injuries})
    news = []
    import datetime as _d2
    def _long_news(i):
        try:
            r = _d2.date.fromisoformat(i["return"]) if i.get("return") else None
        except ValueError:
            r = None
        if i["status"].lower() not in ("out", "doubtful"):
            return False                  # gün gün olan önemli haber değildir
        txt = (i.get("short") or "").lower()   # uzun metin genel geçmiş anlatır ("weeks" vb.), sadece son haber
        return (r is not None and r >= ctx.today + _d2.timedelta(days=14)) or any(
            w in txt for w in ("torn", "surgery", "fracture", "weeks", "months", "season", "indefinitely"))
    near = {"G": {"G", "F"}, "F": {"G", "F", "C"}, "C": {"C"}}   # saf pivot sadece pivot açığından pay alır (1 Kas: Edwards → Beringer)
    upd = set(diff.get("inj_updated", []))
    for name in list(newsy | upd):
        i = inj_ix.get(name)
        pl = next((q for q in P.values() if q["name"] == name), None)
        if not i or not pl:
            continue
        mins = (pl["season"] or {}).get("min") or (pl["proj"] or {}).get("min") or 0
        if pl["owner"] == "FA" and mins < 24:
            continue                                  # önemsiz yedek
        benef = sorted([q for q in P.values() if q["owner"] == "FA" and q["team"] == pl["team"] and q is not pl
                        and (q["season"] or {}).get("min", 0) >= 12 and any(near[a] & pl["pos"] for a in q["pos"])],
                       key=lambda q: -(q["season"] or {}).get("min", 0))
        benef = [q["name"] for q in benef][:3]
        is_mine = pl["owner"] == me
        # önemli haber: rotasyonun önemli oyuncusu (26+ dk) uzun süre yok — kimin olursa olsun (rakip, dakika açılan takım)
        important = mins >= 26 and _long_news(i)
        changed_only = name not in diff.get("inj_new", []) and (name in diff.get("inj_changed", []) or name in upd)
        if name in upd and name not in diff.get("inj_changed", []) and not important and not is_mine:
            continue                      # sadece metin güncellemesi, önemsiz
        if not is_mine and not important and i["status"].lower() not in ("out", "doubtful"):
            continue                      # başkasının oyuncusu gün gün / probable: dakika açmaz, gürültü
        if not is_mine and not important and (changed_only or not benef):
            continue                      # başkasının oyuncusu: sadece boştakilere dakika açıyorsa ve yeniyse
        news.append({"name": name, "team": pl["team"], "owner": pl["owner"], "status": i["status"],
                     "text": (i["short"] or i["long"])[:160], "new": name in diff.get("inj_new", []) or name in upd,
                     "important": important,
                     "beneficiaries": benef if mins >= 24 else []})
    news.sort(key=lambda n: (n["owner"] != me, not n.get("important"), n["owner"] == "FA"))

    # ---- Dan'in board'u: hepsi, sahibiyle ve bizim kararımızla ----
    dan_rows = []
    import re as _re
    from core import norm as _norm
    for b in (ctx.dan or {}).get("board", []):
        names = [n.strip() for n in _re.split(r",|/|&| and ", b["name"]) if n.strip()] or [b["name"]]
        parts = []
        for nm in names:
            pl = next((q for q in P.values() if _norm(q["name"]) == _norm(nm)), None)
            own = pl["owner"] if pl else ctx.owner.get(nm, "FA")
            rr = next((r for r in radar if pl and r["p"] is pl), None)
            parts.append({"name": nm, "owner": own, "pl": pl,
                          "verdict": rr["verdict"] if rr else ("ligimizde sahipli" if own != "FA" else "veri yok"),
                          "form": ev_text(signals.get(pl["key"], []), "form") if pl else ""})
        one = len(parts) == 1
        dan_rows.append({"b": b, "parts": parts,
                         "owner": parts[0]["owner"] if one else "; ".join(f"{x['name']}: {x['owner']}" for x in parts),
                         "any_fa": any(x["owner"] == "FA" for x in parts),
                         "new": b["name"] in diff.get("dan_new", []) or b["name"] in diff.get("dan_moved", []),
                         "verdict": parts[0]["verdict"] if one else "; ".join(f"{x['name']}: {x['verdict']}" for x in parts if x["owner"] == "FA") or "ligimizde sahipli",
                         "form": parts[0]["form"] if one else ""})

    radar = sorted(radar, key=lambda r: r["p"]["key"] not in top5)[:9] if len(radar) > 9 else radar   # ilk 5 aday kesilmez (sıralama korunur)
    return {"radar": radar, "news": news[:10], "dan": dan_rows, "diff": diff, "worst": drops[:3],
            "threshold": thr, "moves": moves, "watch": watch, "alerts": alerts, "lineup": lineup, "matchup": matchup,
            "radar_all": radar_all, "il_tips": il_tips, "il_back": il_back, "on_il": on_il, "mu_proj": mu_proj, "next": {"week": lw, "opp": nopp, "mine": my_next, "theirs": opp_next, "this_week": lw == ctx.cur_week}, "cands": cands[:25],
            "mine": sorted(mine, key=lambda p: -p["keep"])}
