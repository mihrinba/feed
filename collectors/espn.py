"""ESPN toplayıcıları: takvim, box score'lar, sakatlıklar, takım kadroları (pozisyon), fantasy sahiplik trendi.
Her fonksiyon data/nba/<sezon>/raw/ veya data/nba/<sezon>/ (box.jsonl, snapshots) altına normalize JSON yazar ve sonucu döndürür."""
import datetime as dt, json, os, time

from core import BOX, DATA, HIST, RAW, http_json, load_json, save_json

SITE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
ABBR = {"GS": "GSW", "NY": "NYK", "SA": "SAS", "NO": "NOP", "UTAH": "UTA", "WSH": "WAS", "PHO": "PHX"}
BOX_FILE = BOX


def tri(a):
    return ABBR.get(a, a)


# K290 (Serhat 14 Kas): NBA Cup week (7–13 Dec). ESPN lists only the 12–13 Dec games plus "TBD v TBD"; every team's two Cup-week games are
# announced when the group stage ends (late Nov). Until then each team gets placeholder games ("TBD" opponent, tbd=True) up to CUP["n"] games in
# the 8–11 Dec window, so weekly game counts (Matchups, the card's coming weeks, projections) say 3, not 1. Real games replace them as ESPN lists them.
CUP = {"from": "20261208", "to": "20261211", "days": ["20261208", "20261210"], "n": 2, "season": 82, "final": "20261211"}


def cup_fill(cache, today=None):
    today = (today or dt.date.today()).strftime("%Y%m%d")
    for k in list(cache):
        if CUP["from"] <= k <= CUP["to"]:
            cache[k] = [e for e in cache[k] if not (isinstance(e, dict) and e.get("tbd"))]
    # K846 (Serhat 10 Ara 21:51 "NBA Cup finali fantezide sayılıyor mu?"): the Cup championship (11 Dec, BOS–SAS) is an extra game outside the
    # 82 — it counts for no standings or stats, and Yahoo does not score it. ESPN lists it like any game, so its two teams showed 83 games,
    # Queta 3 games in W7-2 instead of 2 and Underwood 51 GP. The final's day: a game whose two teams would both go past 82 is dropped
    # (the fetch re-adds it, this drops it again; no box score is pulled for it)
    if CUP.get("final") in cache:
        cnt = {}
        for v in cache.values():
            for e in v:
                if isinstance(e, dict) and not e.get("tbd"):
                    for t in (e.get("home"), e.get("away")):
                        cnt[t] = cnt.get(t, 0) + 1
        cache[CUP["final"]] = [e for e in cache[CUP["final"]] if not (isinstance(e, dict) and not e.get("tbd")
                               and cnt.get(e.get("home"), 0) > CUP["season"] and cnt.get(e.get("away"), 0) > CUP["season"])]
    if today > CUP["to"]:
        return cache
    teams = {t for v in cache.values() for e in v if isinstance(e, dict) for t in (e.get("home"), e.get("away")) if t and t != "TBD"}
    for t in sorted(teams):
        real = sum(1 for k, v in cache.items() if CUP["from"] <= k <= CUP["to"] for e in v
                   if isinstance(e, dict) and t in (e.get("home"), e.get("away")))
        # K751 (Serhat 29 Kas, BBM grid): once ESPN lists the Cup-week games, the window rule over-filled every team to 83 games.
        # A team never gets more placeholders than its season is short of 82 (ESPN's "TBD v TBD" knockout games carry no team).
        season = sum(1 for v in cache.values() for e in v if isinstance(e, dict) and t in (e.get("home"), e.get("away")))
        busy = {k for k, v in cache.items() for e in v if isinstance(e, dict) and t in (e.get("home"), e.get("away"))}
        free = [d for d in CUP["days"] + ["20261209", "20261211"] if d >= today and d not in busy]   # never two games on one day
        for d in free[:max(0, min(CUP["n"] - real, CUP["season"] - season))]:
            cache.setdefault(d, []).append({"id": f"tbd-{t}-{d}", "home": t, "away": "TBD", "done": False, "at": "", "tbd": True})
    return cache


def schedule(cal, today_et, through, far=None):
    """Sezon başından `through` tarihine kadar tüm maçlar. Geçmiş günler önbellekten.
    far: `through`'dan sonra bu tarihe kadar olan günler sadece önbelleğe yazılır (yoksa bir kez çekilir, sonra yenilenmez),
    döndürülmez: ileri haftaların maç sayısı için (Serhat 2 Kas: W6'dan sonra '0 GP')."""
    cache_p = os.path.join(RAW, "espn_schedule_cache.json")
    cache = load_json(cache_p, {})
    games, d = [], cal.season_start
    while d <= through:
        key = d.strftime("%Y%m%d")
        evs = cache.get(key) if (key in cache and d < today_et - dt.timedelta(days=1)) else None
        if evs is None:
            j = http_json(f"{SITE}/scoreboard?dates={key}&limit=50")
            if j is None:
                raise RuntimeError(f"ESPN takvim alınamadı: {key}")
            evs = []
            for e in j.get("events", []):
                c = e["competitions"][0]
                tm = {x["homeAway"]: tri(x["team"]["abbreviation"]) for x in c["competitors"]}
                evs.append({"id": e["id"], "home": tm.get("home"), "away": tm.get("away"),
                            "done": bool(e.get("status", {}).get("type", {}).get("completed")), "at": e.get("date")})   # tip-off, UTC (Serhat 15 Kas)
            cache[key] = evs
            time.sleep(0.15)
        games += [dict(e, date=d.isoformat()) for e in evs]
        d += dt.timedelta(days=1)
    while far and d <= far:
        key = d.strftime("%Y%m%d")
        if key not in cache or any(isinstance(x, dict) and (not x.get("at") or "TBD" in (x.get("home"), x.get("away"))) for x in cache[key]):   # K290: Cup days refreshed until ESPN names the games   # tip-off times (15 Kas): older cache rows lack them
            j = http_json(f"{SITE}/scoreboard?dates={key}&limit=50")
            if j is not None:
                cache[key] = [{"id": e["id"], "home": tri({x["homeAway"]: x["team"]["abbreviation"] for x in e["competitions"][0]["competitors"]}.get("home")),
                               "away": tri({x["homeAway"]: x["team"]["abbreviation"] for x in e["competitions"][0]["competitors"]}.get("away")), "done": False, "at": e.get("date")}
                              for e in j.get("events", [])]
                time.sleep(0.15)
        d += dt.timedelta(days=1)
    cup_fill(cache, today_et)
    games = [g for g in games if not (CUP["from"] <= g["date"].replace("-", "") <= CUP["to"])] + \
            [dict(e, date=f"{k[:4]}-{k[4:6]}-{k[6:]}") for k in sorted(cache) if CUP["from"] <= k <= CUP["to"] and k <= through.strftime("%Y%m%d") for e in cache[k]]
    save_json(cache_p, cache)
    return games


# İstatistik düzeltmeleri: her maç, oynandığı günden en az 1 gün sonra BİR KEZ daha çekilir (ESPN de sonradan düzeltiyor).


FROZEN = ("played", "dnp", "min", "pts", "reb", "ast", "stl", "blk", "tov", "tpm", "fgm", "fga", "ftm", "fta", "starter")
BACKFILL = 60      # OD1: run başına en çok bu kadar eski maç yeniden çekilir


def shot_zones(plays):
    """OD1 (6 Kas, podcast karşılaştırması: "8 ft içinde %91, sürmez"): ESPN play-by-play'den oyuncu başına şut bölgeleri.
    Dönen: {athlete_id: {"rim": [isabet, deneme], "mid": [..], "three": [..]}}. rim = 0–4 ft (turnike / smaç / tip dahil),
    mid = 5 ft – üçlük çizgisi. Mesafe metinden ("makes 18-foot jumper"); yoksa şut türünden (layup / dunk / tip → rim).
    Serbest atış sayılmaz. Bilinmeyen 2'lik (mesafe ve tür yok) hiçbir bölgeye yazılmaz."""
    import re
    out = {}
    for p in plays:
        if not p.get("shootingPlay"):
            continue
        typ = ((p.get("type") or {}).get("text") or "").lower()
        txt = (p.get("text") or "").lower()
        if "free throw" in typ or "free throw" in txt:
            continue
        parts = p.get("participants") or []
        if not parts:
            continue
        aid = str(((parts[0] or {}).get("athlete") or {}).get("id") or "")
        if not aid:
            continue
        made = bool(p.get("scoringPlay")) or " makes " in f" {txt} "
        if "three point" in txt or "three point" in typ or p.get("scoreValue") == 3:
            z = "three"
        else:
            m = re.search(r"(\d+)-foot", txt)
            if m:
                z = "rim" if int(m.group(1)) <= 4 else "mid"
            elif any(w in typ or w in txt for w in ("layup", "dunk", "tip", "alley oop", "putback", "finger roll")):
                z = "rim"
            else:
                continue
        a = out.setdefault(aid, {"rim": [0, 0], "mid": [0, 0], "three": [0, 0]})
        a[z][1] += 1
        a[z][0] += 1 if made else 0
    return out


def boxscores(games):
    """Tamamlanmış maçların oyuncu satırlarını history'ye yazar; son RECHECK_DAYS günün maçlarını yeniden çekip günceller."""
    rows = []
    if os.path.exists(BOX_FILE):
        with open(BOX_FILE) as f:
            rows = [json.loads(l) for l in f if l.strip()]
    have = {r["gid"] for r in rows}
    yday = (dt.date.today() - dt.timedelta(days=1)).isoformat()
    checked = {r["gid"] for r in rows if r.get("rechecked")}
    redo = {g["id"] for g in games if g["done"] and g["id"] in have and g["id"] not in checked and g["date"] <= yday}
    # OD1 (6 Kas): 3PA + şut bölgeleri sonradan eklendi; eski satırları olan maçlar parça parça yeniden çekilir (hat 10 dk sınırı)
    old = sorted({r["gid"] for r in rows if r.get("played") and "tpa" not in r} - redo)
    backfill = set(old[:BACKFILL])
    redo |= backfill
    new = []
    for g in games:
        if not g["done"] or (g["id"] in have and g["id"] not in redo):
            continue
        b = http_json(f"{SITE}/summary?event={g['id']}")
        if not b:
            continue
        try:
            zones = shot_zones(b.get("plays") or [])
        except Exception:      # play-by-play biçimi değişirse box satırları yine yazılır
            zones = {}
        for tb in b.get("boxscore", {}).get("players", []):
            team = tri(tb["team"]["abbreviation"])
            opp = g["away"] if team == g["home"] else g["home"]
            st = (tb.get("statistics") or [{}])[0]
            lab = [x.upper() for x in (st.get("labels") or [])]

            def col(s, n):
                return s[lab.index(n)] if n in lab and lab.index(n) < len(s) else "0"

            def num(v):
                try:
                    return float(v)
                except (TypeError, ValueError):
                    return 0.0

            def pair(v):
                try:
                    m, a = str(v).split("-")
                    return int(m), int(a)
                except ValueError:
                    return 0, 0

            for ath in st.get("athletes", []):
                s = ath.get("stats") or []
                fgm, fga = pair(col(s, "FG")); tpm, tpa = pair(col(s, "3PT")); ftm, fta = pair(col(s, "FT"))
                mins = num(col(s, "MIN"))
                played = bool(s) and not ath.get("didNotPlay") and mins > 0
                new.append({"gid": g["id"], "date": g["date"], "team": team, "opp": opp,
                            "name": ath["athlete"]["displayName"], "starter": bool(ath.get("starter")),
                            "played": played,
                            "dnp": "" if played else (ath.get("reason") or "DNP"), "min": mins,
                            "pf": num(col(s, "PF")), "ejected": bool(ath.get("ejected")),
                            "pts": num(col(s, "PTS")), "reb": num(col(s, "REB")), "ast": num(col(s, "AST")),
                            "stl": num(col(s, "STL")), "blk": num(col(s, "BLK")), "tpm": tpm, "tpa": tpa,
                            "fgm": fgm, "fga": fga, "ftm": ftm, "fta": fta, "tov": num(col(s, "TO")),
                            "home": team == g["home"], "pm": num(col(s, "+/-")),
                            **({"zones": zones[str(ath["athlete"].get("id"))]} if str(ath["athlete"].get("id")) in zones else {})})
        time.sleep(0.25)
    for r in new:
        if r["gid"] in redo:
            r["rechecked"] = True
    # OD1 geri doldurması sadece yeni alanları (3PA, bölgeler, +/-) ekler; sayıları DEĞİŞTİRMEZ (Serhat 6 Kas): ESPN'in sonradan
    # yaptığı istatistik düzeltmeleri eski haftalara yazılınca Yahoo hafta toplamlarıyla 32 fark çıktı (checks.json). Sayılar
    # maçın ertesi günkü tek yeniden kontrolde (rechecked) kesinleşir; sonra dokunulmaz.
    keep = {(r["gid"], r["name"]): r for r in rows if r["gid"] in backfill}
    for r in new:
        o = keep.get((r["gid"], r["name"]))
        if o:
            for k in FROZEN:
                if k in o:
                    r[k] = o[k]
    fetched = {r["gid"] for r in new}
    rows = [r for r in rows if r["gid"] not in fetched]          # yeniden çekilen maçların eski satırları atılır
    if new:
        os.makedirs(HIST, exist_ok=True)
        with open(BOX_FILE, "w") as f:
            for r in rows + new:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return rows + new, len([g for g in fetched if g not in have])


def injuries():
    j = http_json(f"{SITE}/injuries")
    out = []
    for tm in (j or {}).get("injuries", []):
        for it in tm.get("injuries", []):
            ath = it.get("athlete", {})
            out.append({"name": ath.get("displayName", ""), "status": it.get("status", ""),
                        "short": it.get("shortComment", ""), "long": it.get("longComment", ""),
                        "date": (it.get("date") or "")[:10],
                        "return": ((it.get("details") or {}).get("returnDate") or "")[:10]})
    if out:
        cleared(out)
        course(out)
    save_json(os.path.join(RAW, "espn_injuries.json"), out)
    return out


def course(out):
    """K876 (Serhat 26 Ara 03:23: "out'tan sonra q olup out olan farklı"): each entry carries `prev` — the player's previous state on the
    report ({status, short, at}) when it changed in the last 2 days (Q → Out is a downgrade; Out → Q nearly back) — and `since`, the first
    day of this stay on the report. collectors/avail.py reads both."""
    try:
        old = {i["name"]: i for i in json.load(open(os.path.join(RAW, "espn_injuries.json"), encoding="utf-8")) or [] if i.get("name")}
    except Exception:
        old = {}
    today = dt.datetime.now(dt.timezone.utc).date()
    for i in out:
        o = old.get(i["name"])
        if not o:
            i["since"] = today.isoformat()
            continue
        i["since"] = o.get("since") or today.isoformat()
        # K343: collectors/inj_news.py may have put a newer headline over ESPN's entry; ESPN's own values (`espn`) are what changed or not.
        # ESPN unchanged → the headline keeps standing (inj_news reapplies it); ESPN moved → ESPN's new entry wins.
        oe = o.get("espn") or o
        if (oe.get("status"), oe.get("short")) != (i.get("status"), i.get("short")):
            i["prev"] = {"status": o.get("status", ""), "short": o.get("short", ""), "at": today.isoformat()}
        elif o.get("prev") and (today - dt.date.fromisoformat(o["prev"].get("at", "2000-01-01"))).days <= 2:
            i["prev"] = o["prev"]


def cleared(out):
    """K788 (Serhat 2 Ara 20:39, Thybulle: "questionable" stayed the newest note after he was made available): a player who was on the
    previous report and is not on this one gets a news_log line "… is no longer on the injury report." (src "report"), so the card's
    notes say it; build.news() shows it beside the headlines."""
    try:
        old = json.load(open(os.path.join(RAW, "espn_injuries.json"), encoding="utf-8")) or []
    except Exception:
        return
    now_n = {i["name"] for i in out if i.get("name")}
    gone = sorted({i["name"] for i in old if i.get("name") and i["name"] not in now_n})
    if not gone or len(gone) > 60:            # a broken / partial report would "clear" half the league
        return
    at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    d = os.path.join(os.path.dirname(RAW), "news_log")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{at[:7]}.jsonl"), "a", encoding="utf-8") as fh:
        for n in gone:
            fh.write(json.dumps({"player": n, "t": f"{n} is no longer on the injury report.", "at": at, "src": "report", "url": ""},
                                ensure_ascii=False, separators=(",", ":")) + "\n")


def team_rosters():
    """Oyuncu -> {team, pos}. Pozisyonlar ESPN'in (G/F/C) — Yahoo uygunluğu için yaklaşık."""
    out = {}
    tl = http_json(f"{SITE}/teams")
    if not tl:
        return load_json(os.path.join(RAW, "espn_rosters.json"), {})
    for t in tl["sports"][0]["leagues"][0]["teams"]:
        t = t["team"]
        rj = http_json(f"{SITE}/teams/{t['id']}/roster")
        for a in (rj or {}).get("athletes", []):
            out[a.get("displayName")] = {"team": tri(t["abbreviation"]),
                                         "pos": (a.get("position") or {}).get("abbreviation", ""),
                                         "id": a.get("id", ""),   # ESPN athlete id → headshot on the player card
                                         # OD7 (6 Kas): yaş ve NBA deneyimi (çaylak duvarı, veteran düşüşü)
                                         **({"age": a["age"]} if a.get("age") else {}),
                                         **({"born": a["dateOfBirth"][:10]} if a.get("dateOfBirth") else {}),
                                         "exp": (a.get("experience") or {}).get("years")}
        time.sleep(0.1)
    save_json(os.path.join(RAW, "espn_rosters.json"), out)
    return out


def ownership(season_year):
    """ESPN fantasy genel lig sahiplik % ve haftalık değişim (piyasa sinyali). Başarısız olursa {}."""
    url = (f"https://lm-api-reads.fantasy.espn.com/apis/v3/games/fba/seasons/{season_year}"
           f"/segments/0/leaguedefaults/3?view=kona_player_info")
    filt = {"players": {"limit": 400, "sortPercOwned": {"sortAsc": False, "sortPriority": 1},
                        "filterStatsForTopScoringPeriodIds": {"value": 1}}}
    j = http_json(url, headers={"X-Fantasy-Filter": json.dumps(filt)})
    out = {}
    for p in (j or {}).get("players", []):
        pl = p.get("player", {})
        own = pl.get("ownership", {})
        if pl.get("fullName"):
            out[pl["fullName"]] = {"pct": round(own.get("percentOwned", 0), 1),
                                   "chg": round(own.get("percentChange", 0), 1)}
    if out:
        save_json(os.path.join(RAW, "espn_ownership.json"), out)
        # F23: our own daily snapshot (ESPN's percentChange period is not documented) → the site shows the change over N days
        hp = os.path.join(RAW, "espn_ownership_hist.json")
        hist = load_json(hp, {})
        hist[dt.date.today().isoformat()] = {n: v["pct"] for n, v in out.items()}
        save_json(hp, {d: hist[d] for d in sorted(hist)[-21:]})
    return out
