"""F22 · olay tespiti (yapay zekâ yok, bedava): oyuncu olaylarını bulur, her olaya şablon not yazar ve Claude'un
yorumlayacaklarını seçer.
Olaylar:
  game    — son biten maç gecesinde kayda değer maç: dakika ±5 (ortalamaya göre), ortalamadan çok iyi / kötü gece,
            ilk 5'e girdi / düştü, kaçırdığı maçlardan döndü (sezona geç başlayanın ilk maçları dahil, 3 Kas düzeltmesi).
            Ligdeki kadrolar + öne çıkan FA'lar (20+ dk ya da ESPN'de %3+). Sakin maç Claude'a gitmez.
  injury  — ESPN sakatlık listesinde yeni "Out" olan oyuncu + etkilenen takım arkadaşları (o yokken dakikası 4+ artanlar).
  trade   — ESPN kadrosunda NBA takımı değişen oyuncu.
  review  — görüşü yok, 7 günden eski, eski kural sürümüyle yazılmış (herkes; pilot önce) ya da dönemi bitmiş
            (Rental / Stream / Stash: dönem tarihi geçti, adı geçen takım arkadaşı ya da oyuncunun kendisi yeniden oynadı).
Şablon not katmanı (auto_takes.json) 3 Kas'ta kaldırıldı: sitede gösterilmiyordu.
Çıktı:
  events.json     — Claude'un yazacağı olaylar (`must: true` = görüş değişmese de yorum yazılır: takım arkadaşı yokken artan dakika,
                    ilk 5'e girme / çıkma, sakatlıktan dönüş, yeni sakatlık, takas) (en çok CLAUDE_MAX, öncelik puanına göre; sakin maçlar da "steady" olarak; bir gecenin seçimi bir kez yapılır,
                    events_state.json'da saklanır) + takım bağlamı bir kez (`teams`) + aynı eksikten etkilenen gruplar (`groups`).
Durum:  data/nba/<sezon>/events_state.json; advice.json'daki id'ler işlenmiş sayılır.
Hata olursa eski dosyalar kalır; hattı durdurmaz."""
import collections, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, NBA_SEASON, RAW, BOX, SEASON as SEASON_  # noqa: E402
import tiers as TR  # noqa: E402
import expected as EXP  # noqa: E402

OUT = os.path.join(NBA_SEASON, "events.json")
STATE = os.path.join(NBA_SEASON, "events_state.json")
KEYS = ["min", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta"]
CLAUDE_MAX = 150     # Claude'un bir çalıştırmada yazacağı en çok olay (Serhat 2 Kas: hepsini Claude yazsın, deneme); budget.json küçültür
MIN_DELTA, VAL_DELTA, WO_DELTA = 5, 10, 3
GAME_MIN, TIER2_MIN, BLOWOUT = 10, 20, 20
LONG_WORDS = ("progress", "practice", "cleared", "re-evaluat", "timeline", "weeks", "surgery", "season debut", "indefinitely",
              "setback", "ramp", "contact", "return")
LAST_TOP = 175      # 4 Kas: news / injury updates also for players who ranked inside this last season (long injuries, late debuts)   # 4 Kas: note for everyone with 10+ min (followed players always); tier 2 = 20+ min outside the top 100
REVIEW_MAX = 40      # F37: players whose view (player_state.json) is missing, older than REVIEW_DAYS, under older rules or past its window get a "review" event, this many per run
MISS_MUST = 2        # "back after missing games" is a must-comment only after 2+ missed team games (one rest day is not news)
LAB_DIR = os.path.join(NBA_SEASON, "lab")   # weekly frozen context of a fixed player set (collectors/lab.py: replay + backtest)
LAB_N = 30
REFRESH = "--refresh" in sys.argv     # 4 Kas: every covered player whose view is missing or under older rules, no cap (one-off, parallel agents)
BASELINE = "--baseline" in sys.argv   # every covered player gets a fresh review (3 Kas başlangıç noktası)
# 6 Kas: --rewrite "A,B,C" (ya da --rewrite all) → sadece bu oyuncular için review olayı (kural eki sonrası yeniden yazım; önce 10 oyuncu)
REWRITE = sys.argv[sys.argv.index("--rewrite") + 1] if "--rewrite" in sys.argv else None
REVIEW_DAYS = 7
SHORT_DAYS = 3       # an absence with an ESPN return within this many days is short: template note only, no Claude take (F37 2.4)
STATE_F = os.path.join(NBA_SEASON, "player_state.json")
PILOT_F = os.path.join(NBA_SEASON, "pilot.json")   # F41: {"fa": 10, "extra": [names]} (optional)
PILOT_FA = 10        # F41 (Serhat 3 Kas): while the comment rules change, Claude writes only for a small set: my team + the best free agents
RULES_F = os.path.join(ROOT, "docs", "claude_yorum.md")
FA_REVIEW = 40       # free agents in weekly review coverage: the best FA by season per-game rank (neutral list; never the advisor's candidates, G12)


def rules_version():
    """F41: "Kural sürümü: N" line in docs/claude_yorum.md; a view written under an older version is re-reviewed (pilot only)."""
    import re
    try:
        m = re.search(r"Kural sürümü:\s*(\d+)", open(RULES_F, encoding="utf-8").read())
        return int(m.group(1)) if m else 0
    except Exception:
        return 0
K9 = ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def fval(r):   # rough fantasy value of one game line (9-cat feel), only to spot unusual nights
    return r["pts"] + 1.2 * r["reb"] + 1.5 * r["ast"] + 3 * r["stl"] + 3 * r["blk"] + r["tpm"] - r["tov"]



_SEN805 = []


def sen805():
    """tools/senaryo.py, imported on first use with sys.path restored after (it puts collectors/ first, which shadows advisor/checks.py)"""
    if not _SEN805:
        keep = list(sys.path)
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        try:
            import senaryo
        finally:
            sys.path[:] = keep
        _SEN805.append(senaryo)
    return _SEN805[0]


def avg(rs):
    n = len(rs)
    return {k: round(sum(r[k] for r in rs) / n, 1) for k in KEYS} if n else {}


def last_name(n):
    p = n.split()
    return " ".join(p[1:]) if len(p) > 1 and p[-1] not in ("Jr.", "Sr.", "II", "III", "IV") else (p[-2] if len(p) > 2 else n)


def ranks(rows, lo, hi, top_n=168):
    """9-cat per-game rank of every player who played between lo and hi (inclusive), the site's method (build.py league_norms +
    template zScores): pool = top_n by totals value (two passes), z per game against the pool's per-game spread, rank by the average z."""
    import math
    tot = {}
    for r in rows:
        if lo <= r["date"] <= hi:
            o = tot.setdefault(r["name"], {"gp": 0, **{k: 0 for k in KEYS}})
            o["gp"] += 1
            for k in KEYS:
                o[k] += r[k] or 0
    return ranks_tot(tot, top_n)


def ranks_tot(tot, top_n=168, z=False):
    """Same ranking from totals {name: {gp, min, pts, …, fga, fta}} (K52: older seasons from career.json; K51: adjusted lines)."""
    import math
    if not tot:
        return {}

    def raw(t, lg, pg):
        k = 1 / t["gp"] if pg else 1
        d = {"fg": t["fgm"] - lg["fg"] * t["fga"], "ft": t["ftm"] - lg["ft"] * t["fta"], "tov": -t["tov"]}
        for c in ("tpm", "pts", "reb", "ast", "stl", "blk"):
            d[c] = t[c]
        return {c: v * k for c, v in d.items()}

    def norms(pool, pg):
        lg = {"fg": sum(t["fgm"] for t in pool) / max(1, sum(t["fga"] for t in pool)),
              "ft": sum(t["ftm"] for t in pool) / max(1, sum(t["fta"] for t in pool))}
        R = [raw(t, lg, pg) for t in pool]
        us = [u for u in (use(t) for t in pool) if u]
        ent = {"lg": lg, "u": sum(us) / len(us) if us else None}
        for c in K9:
            v = [x[c] for x in R]
            m = sum(v) / max(1, len(v))
            ent[c] = (m, math.sqrt(sum((x - m) ** 2 for x in v) / max(1, len(v))) or 1)
        return ent

    # KR-68 (Serhat 28 Kas 00:44, Graves: "Top 150 ancak, o da TO sayesinde"): turnovers count half, and a turnover bonus only as far as he
    # handles the ball (× min(1, his usage per minute ÷ the pool's)) — the site's and the projection's rule (KR-23 / K485), here too
    use = lambda t: (t["fga"] + .44 * t["fta"] + t["tov"]) / t["min"] if t.get("min") else None

    def val(t, ent, pg):
        r = raw(t, ent["lg"], pg)
        s = 0.0
        for c in K9:
            zc = (r[c] - ent[c][0]) / ent[c][1]
            if c == "tov":
                u = use(t)
                zc = 0.5 * (zc * (min(1.0, u / ent["u"]) if u and ent.get("u") and zc > 0 else 1))
            s += zc
        return s / len(K9)
    allp = list(tot.values()); pool = allp
    for _ in range(2):
        ent = norms(pool, False)
        pool = sorted(allp, key=lambda t: -val(t, ent, False))[:top_n]
    pg = norms(pool, True)
    order = sorted(tot, key=lambda n: -val(tot[n], pg, True))
    if z:
        zz = lambda t: (lambda r: {c: round((r[c] - pg[c][0]) / pg[c][1], 2) for c in K9})(raw(t, pg["lg"], True))
        return {n: {"rank": i + 1, "v": round(val(tot[n], pg, True), 2), "gp": tot[n]["gp"], "z": zz(tot[n])} for i, n in enumerate(order)}
    return {n: {"rank": i + 1, "v": round(val(tot[n], pg, True), 2), "gp": tot[n]["gp"]} for i, n in enumerate(order)}


PRIOR = {"fg": 25, "ft": 40, "tpm": 15, "stl": 15, "blk": 15}   # K51: games of "career" mixed into this season's rate (FT% settles slowest)


def adjusted(rows, car, lo, hi):
    """K51 (Serhat 3 Kas, Powell / Herro): luck-adjusted rank. For each player this season: FG%, FT% and 3PM / STL / BLK per minute
    are pulled toward his last seasons (career.json, games-weighted) by PRIOR games; minutes, usage, pts-from-volume stay his own.
    Both ways: a cold FT% comes up, a hot 3PT streak comes down. Returns {name: {rank, v, moves: {cat: [now, adj]}}}."""
    tot = {}
    for r in rows:
        if lo <= r["date"] <= hi:
            o = tot.setdefault(r["name"], {"gp": 0, **{k: 0 for k in KEYS}})
            o["gp"] += 1
            for k in KEYS:
                o[k] += r[k] or 0
    out_m = {}
    for n, t in tot.items():
        c = car.get(n) or {}
        G = sum((v.get("g") or 0) for v in c.values())
        if G < 40 or not t["min"]:
            continue
        cs = {k: sum((v.get(k) or 0) * (v.get("g") or 0) for v in c.values()) for k in ("fgm", "fga", "ftm", "fta", "tpm", "stl", "blk", "min")}
        g, mv = t["gp"], {}
        w = lambda k: g / (g + PRIOR[k])
        for k in ("tpm", "stl", "blk"):              # per minute, then back to his current minutes
            if cs["min"]:
                now = t[k] / t["min"]; car_r = cs[k] / cs["min"]
                new = (w(k) * now + (1 - w(k)) * car_r) * t["min"]
                d = new - t[k]
                if k == "tpm":
                    t["pts"] += 3 * d; t["fgm"] += d; t["fga"] += d / .36   # a three made / missed changes points and shots
                t[k] = new
                if abs(d / g) >= .15:
                    mv[k] = [round((new - d) / g, 1), round(new / g, 1)]
        for m, a, k in (("fgm", "fga", "fg"), ("ftm", "fta", "ft")):
            if t[a] and cs[a]:
                now = t[m] / t[a]; car_r = cs[m] / cs[a]
                new = w(k) * now + (1 - w(k)) * car_r
                d = new * t[a] - t[m]
                t["pts"] += (2 if k == "fg" else 1) * d; t[m] += d
                if abs(new - now) >= .015:
                    mv[k] = [round(now, 3), round(new, 3)]
        out_m[n] = mv
    R = ranks_tot(tot)
    return {n: {"rank": q["rank"], "v": q["v"], "moves": out_m.get(n, {})} for n, q in R.items()}


def shooting(fgm, fga, ftm, fta):
    return {"fg": round(fgm / fga, 3) if fga else None, "ft": round(ftm / fta, 3) if fta else None}


MON = {m: i for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"), 1)}


def start_streak(rs):
    """K232: son maçlardan geriye ilk 5 / yedek serisi: ["S" | "B", n, ilk maçın tarihi] (oynanan maçlar, box.jsonl starter)."""
    if not rs:
        return None
    want, n = rs[-1].get("starter"), 0
    for r in reversed(rs):
        if bool(r.get("starter")) != bool(want):
            break
        n += 1
    return ["S" if want else "B", n, rs[-n]["date"]]


def last5(rs):
    """OD35 #3: son 5 maçın ortalama dakikası ve kullanımı (36 dakikada; FGA + .44 FTA + TOV); senaryo eşiği bununla ölçülür."""
    x = rs[-5:]
    if not x:
        return None
    m = sum(r["min"] for r in x)
    return {"games": len(x), "min": round(m / len(x), 1),
            "usage36": round(sum(r["fga"] + .44 * r["fta"] + r["tov"] for r in x) / max(1, m) * 36, 1)}


def window_date(w, ref):
    """"until Poeltl returns (ESPN ~Nov 4)" / "from his return ~Jan 2" → date (season-aware year), else None."""
    import re
    m = re.search(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2})\b", w or "")
    if not m:
        return None
    mo, d = MON[m.group(1)], int(m.group(2))
    y = ref.year + (1 if mo < 7 <= ref.month else 0) - (1 if mo >= 7 > ref.month else 0)
    try:
        return dt.date(y, mo, d)
    except ValueError:
        return None


def window_due(n, v, by, today):
    """A view whose window is over needs a fresh look (3 Kas: "until Poeltl returns ~Nov 4" stayed on the card after Nov 4).
    Returns the reason or None. Rental: window date passed or a teammate named in the window played again;
    Stash: the player himself played again; Stream: the week it was for is over."""
    import re
    tag = TR.legacy_tag(v)      # v9: role borrowed / out → the old Rental / Stash rules
    if not v or not tag or not v.get("at"):
        return None
    w, at = v.get("window") or "", v["at"][:10]
    rs = by.get(n) or []
    if tag == "Stash":
        back = [r for r in rs if r["date"] >= at]
        return f"window over: back on the court {back[0]['date'][5:]}" if back else None
    if tag == "Stream":
        a = dt.date.fromisoformat(at)
        from weeks import next_week   # K575
        st_, end = next_week(a)
        return f"window over: the {st_:%b %d} week ended" if today > end else None
    if tag == "Rental":
        d = window_date(w, today)
        if d and d <= today:
            return f"window over: {w} (date passed)"
        team = rs[-1]["team"] if rs else ""
        for nm in re.findall(r"([A-Z][\w.'’-]+(?: [A-Z][\w.'’-]+)*)", re.sub(r"^until ", "", w)):
            last_ = nm.split()[-1]
            if last_ in ("ESPN", "OKC", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr") or len(last_) < 3:
                continue
            for m, mr in by.items():
                if m != n and last_ in m.split() and mr and mr[-1]["team"] == team and any(r["date"] >= at for r in mr):
                    return f"window over: {m} played again"
    return None


_PJW = None


def proj_ctx(name):
    """F102 (docs/projeksiyon.md D2): what the projection engine says for this player, for the writer of his view. Read from proj_week.json
    (collectors/projections.py runs just before this in the pipeline). `ros.rank` = projected per-game rank the rest of the season; the tier
    should sit within one tier of it, or `proj.gap` says why."""
    global _PJW
    if _PJW is None:
        _PJW = load(os.path.join(NBA_SEASON, "proj_week.json"), {}) or {}
    x = (_PJW.get("players") or {}).get(name)
    if not x:
        return {}
    wk = lambda k: {"week": x[k]["week"], "games": x[k]["g"], "scheduled": x[k]["g_sched"], "per_game": x[k]["pg"], "dropped": x[k]["drop"]} if x.get(k) else None
    return {"projection": {"version": _PJW.get("pv"), "this_week_rest": wk("cur"), "next_week": wk("next"), "minutes": x.get("min"), "gp_rate": x.get("gp_rate"),
                           "pulled_to_career": x.get("adj"), **({"dtd": x["dtd"]} if x.get("dtd") else {}),
                           "ros": {k: x["ros"].get(k) for k in ("rank", "rank_tot", "g", "min", "pg")}}}


OUTLOOK_DAYS = 10  # KR-71 (Serhat 28 Kas 20:42, replaces KR-43 (c) 5 days): age alone queues a rewrite only after 10 days; a real reason (minutes, role, teammate, return date, band) rewrites at once
OUTLOOK_F = os.path.join(NBA_SEASON, "outlook_stale.json")
BAND_DAYS, BAND_SLACK, BAND_AGE = 7, 10, 3     # K695 (Serhat 25 Kas 10:44, Rollins #223 with ROS Top 100–150): rank out of the band for 7+ days → review
BAND_LIM = {"Top 10": 10, "Top 20": 20, "Top 35": 35, "Top 60": 60, "Top 100": 100, "Top 150": 150, "150+": 10 ** 6}


def band_due(n, v, rk_now, rk_then, today):
    """K695: the view's band (now_range during a dated window, else ros_range) and his season rank today and BAND_DAYS ago are both out of it
    on the same side (BAND_SLACK places of slack) and the view is BAND_AGE+ days old → why, else None. Out players and short seasons skip;
    a view rewritten that keeps its band waits BAND_AGE days before it is asked again (it must say why in the outlook)."""
    if not v or v.get("role") == "out" or not rk_now or not rk_then or rk_now.get("gp", 0) < 8:
        return None
    win = v.get("window_end") and str(v["window_end"])[:10] >= today.isoformat() and v.get("now_range")
    rg = v.get("now_range") if win else v.get("ros_range")
    if not rg or len(rg) != 2 or rg[0] not in BAND_LIM or rg[1] not in BAND_LIM or (v.get("at") or "")[:10] > (today - dt.timedelta(days=BAND_AGE)).isoformat():
        return None
    order = list(BAND_LIM)
    hi = BAND_LIM[rg[1]]
    lo = ([0] + [BAND_LIM[t] for t in order])[order.index(rg[0])]
    a, b = rk_now["rank"], rk_then["rank"]
    side = "below" if a > hi + BAND_SLACK and b > hi + BAND_SLACK else "above" if a <= lo - BAND_SLACK and b <= lo - BAND_SLACK else ""
    if not side:
        return None
    return (f"k695: season rank #{a} (#{b} {BAND_DAYS} days ago) has stayed {side} the view's {'now' if win else 'ROS'} band "
            f"{rg[0]}–{rg[1]}; rewrite the band from his minutes and line, or say in the outlook why it holds")


KR32_PER_RUN = 8                              # old views refreshed per run (KR-32)


def outlook_check(n, v, by, I, ros, today):
    """F100 (Serhat 13 Kas: "durum metni outdated kalınca problem çıkmıştı"): the outlook text of a view rests on facts the writer
    declared in `deps`; every run tests them against fresh data. Returns (reason in English for the site, hide) or None.
    hide=True: a fact broke → the site hides the text at once and a must review rewrites it. hide=False: only old (rewrite, keep showing).
    deps: {"k": "mate_out", "p": name} (holds while he has not played since) · {"k": "out"} (the player himself; holds until he plays)
          · {"k": "starter", "v": bool} (breaks after two straight games the other way) · {"k": "min", "lo": a, "hi": b} (breaks when the
          last three games average more than 3 minutes outside) · {"k": "team", "v": "DET"} (breaks on a trade).
    Without an "out" dep: a new Out report (dated after the text) breaks it."""
    if not v or not v.get("outlook"):
        return None
    at = (v.get("outlook_at") or v.get("at") or "")[:10]     # outlook_at: the text was written apart from the view (13 Kas, first batch)
    if not at:
        return None
    md = lambda d: f"{dt.date.fromisoformat(d[:10]):%b} {int(d[8:10])}"
    rs = [r for r in by.get(n) or [] if r["date"] >= at and r.get("played", True) and (r.get("min") or 0) > 0]
    deps = [d for d in v.get("deps") or [] if isinstance(d, dict)]
    for d in deps:
        k = d.get("k")
        if k == "mate_out":
            mr = [r for r in by.get(d.get("p") or "", []) if r["date"] >= at and r.get("played", True) and (r.get("min") or 0) > 0]
            if mr:
                return f"{d['p']} returned on {md(mr[0]['date'])}", True
        elif k == "out" and rs:
            return f"back on the court on {md(rs[0]['date'])}", True
        elif k == "starter" and len(rs) >= 2 and all(bool(r.get("starter")) != bool(d.get("v")) for r in rs[-2:]):
            return ("came off the bench in his last two games" if d.get("v") else "started his last two games"), True
        elif k == "min" and len(rs) >= 3 and isinstance(d.get("lo"), (int, float)) and isinstance(d.get("hi"), (int, float)):
            m = sum(r["min"] for r in rs[-3:]) / 3
            if m < d["lo"] - 3 or m > d["hi"] + 3:
                return f"{m:.0f} minutes a game over his last three (the outlook assumed {d['lo']:.0f}–{d['hi']:.0f})", True
        elif k == "team" and d.get("v") and (ros.get(n) or {}).get("team") not in (None, "", d["v"]):
            return f"now with {(ros.get(n) or {}).get('team')}", True
    # K344 (Serhat 15 Kas, Spencer: the outlook said "backup at 20 minutes", the next game he started for Jerome and played 34; the note left the
    # view unchanged and the outlook stood as current): ONE game that breaks the declared role is enough to rewrite — he started while the
    # outlook says bench, or played 8+ minutes above its range. The text stays, faded, under the reason (KR-22) until the rewrite.
    if rs:
        g = rs[-1]
        st_d = next((d for d in deps if d.get("k") == "starter"), None)
        mn_d = next((d for d in deps if d.get("k") == "min" and isinstance(d.get("hi"), (int, float))), None)
        if st_d and not st_d.get("v") and g.get("starter"):
            return f"started on {md(g['date'])} ({g['min']:.0f} minutes)", True
        if mn_d and g["min"] > mn_d["hi"] + 8:
            return f"{g['min']:.0f} minutes on {md(g['date'])} (the outlook assumed {mn_d['lo']:.0f}–{mn_d['hi']:.0f})", True
    i = I.get(n) or {}
    if not any(d.get("k") == "out" for d in deps) and i.get("status") == "Out" and (i.get("date") or "") > at:
        return f"listed out on {md(i['date'])}", True
    if (today - dt.date.fromisoformat(at)).days > OUTLOOK_DAYS:
        return f"outlook from {md(at)}", False
    return None


CLAIM_CAT = {"points": "pts", "rebounds": "reb", "assists": "ast", "steals": "stl", "blocks": "blk", "threes": "tpm", "free throws": "ft"}
CLAIM_MIN = {"pts": 5, "reb": 2, "ast": 1.5, "stl": .6, "blk": .5, "tpm": .8}


def claim_check(n, v, by, hist, today):
    """K786 / v13.2-17 (Serhat 2 Ara, Dan karşılaştırması: White "blocks hold" at 0.55 against 1.3, Missi "efficient finishing" at 42%):
    the outlook's category claims are tested against his games — "X, Y and Z hold" (this season's per-game against last season's),
    "efficient finishing" (FG%), "free throws / threes above his past seasons" (last 14 days against last season). → reason or None."""
    t = str(v.get("outlook") or "")
    # K791 (Serhat 2 Ara, Poole "above the 20 the view assumed"): our notebook words in the outlook → rewrite (K766 checks notes, this the outlook)
    m = re.search(r"\b(?:the|our) view (?:assumed|expected|set|wanted|had)\b|\bthe \d+(?:\.\d+)? we set\b|\bwatch(?:es)? (?:is |are |was |were )?(?:met|hit|missed)\b", t, re.I)
    if m:
        return f"the outlook uses our notebook words (\"{m.group(0)}\")"
    rs = [r for r in by.get(n) or [] if r.get("played", True) and (r.get("min") or 0) > 0]
    if len(rs) < 6:
        return None
    last = (((hist.get(n) or {}).get("seasons") or {}).get("2025-26") or {}).get("line") or {}
    pg = lambda k, xs: sum(r.get(k) or 0 for r in xs) / len(xs)
    pct = lambda m, a, xs: (sum(r.get(m) or 0 for r in xs) / sum(r.get(a) or 0 for r in xs)) if sum(r.get(a) or 0 for r in xs) else None
    m = re.search(r"((?:(?:points|rebounds|assists|steals|blocks|threes|free throws)(?:,\s*|\s+and\s+))*(?:points|rebounds|assists|steals|blocks|threes|free throws))\s+(?:all\s+)?(?:hold|holds|stay|stays|are steady|held up)\b", t, re.I)
    if m and last:
        for w in re.findall(r"points|rebounds|assists|steals|blocks|threes|free throws", m.group(1), re.I):
            k = CLAIM_CAT[w.lower()]
            if k == "ft":
                now, was = pct("ftm", "fta", rs), last.get("ft")
                if now is not None and was and sum(r.get("fta") or 0 for r in rs) >= 20 and now < was - .06:
                    return f"free throws {now * 100:.0f}% against {was * 100:.0f}% last season (the outlook says they hold)"
            elif (last.get(k) or 0) >= CLAIM_MIN[k] and pg(k, rs) < .7 * last[k]:
                return f"{w.lower()} {pg(k, rs):.1f} a game against {last[k]:.1f} last season (the outlook says they hold)"
    if re.search(r"efficient (?:finishing|finisher|shooting|scorer)|high field-goal percentage", t, re.I):
        fg = pct("fgm", "fga", rs)
        d14 = (today - dt.timedelta(days=14)).isoformat()
        r14 = [r for r in rs if r["date"] >= d14]
        fg14 = pct("fgm", "fga", r14) if len(r14) >= 4 else None
        if fg is not None and sum(r.get("fga") or 0 for r in rs) >= 40 and (fg < .47 or (fg14 is not None and fg14 < .42)):
            return f"{fg * 100:.0f}% from the field this season{f', {fg14 * 100:.0f}% over the last two weeks' if fg14 is not None else ''} (the outlook calls it efficient)"
    m = re.search(r"((?:free throws|free-throw|threes|three-point)(?:[^.]{0,30}?(?:free throws|free-throw|threes|three-point))?)[^.]{0,30}\babove (?:his|last) (?:past seasons|last season|season|career)", t, re.I)
    if m and last:
        # K858 (Serhat 18 Ara 12:14, Grayson Allen: "his 89% free-throw mark sits above last season" — the season, true — was judged on the last
        # 14 days (78%) and flagged at birth): judge the window the sentence speaks of — the last two weeks only when it says so, else the season
        s0, s1 = max(0, m.start() - 80), min(len(t), m.end() + 40)
        recent = re.search(r"\b(lately|recently|of late|last (?:two|2|three|3) weeks|last \d+ games|past (?:two|2) weeks|this month)\b", t[s0:s1], re.I)
        d14 = (today - dt.timedelta(days=14)).isoformat()
        win = [r for r in rs if r["date"] >= d14] if recent else rs
        for w in sorted({("ft" if x.lower().startswith("free") else "tp") for x in re.findall(r"free throws|free-throw|threes|three-point", m.group(1), re.I)}):
            now = pct("ftm", "fta", win) if w == "ft" else pct("tpm", "tpa", win)
            was = last.get(w)
            att = sum(r.get("fta" if w == "ft" else "tpa") or 0 for r in win)
            need = (10 if w == "ft" else 15) if recent else (20 if w == "ft" else 30)
            if now is not None and was and att >= need and now < was - .02:
                return (f"{'free throws' if w == 'ft' else 'threes'} {now * 100:.0f}% {'over the last two weeks' if recent else 'this season'} "
                        f"against {was * 100:.0f}% last season (the outlook says above)")
    return None



def long_out(I, PST, by, today, days=14, mpg=26):
    """K293 (14 Kas, Caleb Wilson → Norman Powell): a team's long absences that change roles. team → [(name, return or '')]:
    status Out, back in `days`+ days (or no date), and he played `mpg`+ minutes or his view is Top 100 or better."""
    out = {}
    tg = {}                                   # team → its game dates this season
    for rows in by.values():
        for x in rows:
            tg.setdefault(x.get("team"), set()).add(x["date"])
    for n, i in I.items():
        if (i or {}).get("status") != "Out" or not by.get(n):
            continue
        r = (i.get("return") or (PST.get(n) or {}).get("return") or "")[:10]
        pl = [x["date"] for x in by[n] if (x.get("min") or 0) > 0]
        missed = sum(1 for d in tg.get(by[n][-1]["team"], ()) if d > (pl[-1] if pl else ""))
        try:                                  # back soon AND not gone long already (Banchero, Leonard, Duren: weeks out, back in ten days) → not a long absence
            if r and (dt.date.fromisoformat(r) - today).days < days and missed < 5:
                continue
        except ValueError:
            pass
        rs = [x for x in by[n] if (x.get("min") or 0) > 0][-10:]
        m = sum(x["min"] for x in rs) / len(rs) if rs else 0
        if m >= mpg or (PST.get(n) or {}).get("ros") in ("Top 10", "Top 20", "Top 35", "Top 60", "Top 100"):
            out.setdefault(by[n][-1]["team"], []).append((n, r))
    return out


def mate_missing(n, v, team, LO):
    """→ the long-absent teammates the player's outlook does not name (text or `mate_out`)."""
    if not v or not v.get("outlook"):
        return []
    txt = v["outlook"]
    deps = {d.get("p") for d in v.get("deps") or [] if isinstance(d, dict)}
    last = lambda p: [w for w in p.split() if w.rstrip(".") not in ("Jr", "Sr", "II", "III", "IV")][-1]      # "Jimmy Butler III" → Butler
    return [(p, r) for p, r in LO.get(team) or [] if p != n and p not in deps and last(p) not in txt]


INJ_WORDS = ("day-to-day", "questionable", "doubtful", "out with", "sprain", "strain", "sidelined")


def state_stale(n, v, by, I, today):
    """A view's injury facts against today's data. (1) `return` date passed, he has not played since the view and ESPN still lists
    him Out → the date is stale. (2) `now_why` speaks of an injury, but he played after the view was written and is off the report."""
    if not v or not v.get("at"):
        return None
    at = v["at"][:10]
    md = lambda d: f"{dt.date.fromisoformat(d[:10]):%b} {int(d[8:10])}"
    rs = [r for r in by.get(n) or [] if r["date"] > at and r.get("played", True) and (r.get("min") or 0) > 0]
    i = I.get(n) or {}
    r = (v.get("return") or "")[:10]
    try:
        past = bool(r) and dt.date.fromisoformat(r) < today
    except ValueError:
        past = False
    if past and not rs and i.get("status") == "Out":
        return f"return date {md(r)} passed, still out" + (f" (ESPN return estimate {md(i['return'])})" if i.get("return") else "")
    nw = (v.get("now_why") or "").lower()
    if rs and not i and any(w in nw for w in INJ_WORDS):
        return f"now_why still names an injury, but he played on {md(rs[-1]['date'])} and is off the injury report"
    return None


RETURN_SHIFT_DAYS = 7
WATCH_SILENT_RANK = 200
MATE_HURT_MPG = 24



def star_view(v):
    """K860 (Serhat 18 Ara 23:14/23:32, "düzelt ama genel"): a Top 20 player's role does not hang on a teammate's absence — no forced
    "teammate is out, say how his role changes" review for him (unless his own deps / proj.mate name that teammate)."""
    v = v or {}
    return v.get("tier") in ("Top 10", "Top 20") or (isinstance(v.get("rank_now"), (int, float)) and v["rank_now"] <= 20)


def self_hurt(n, v, I):
    """K860: the player himself is out or on the report — his own injury is the story, not a teammate's."""
    return (v or {}).get("role") == "out" or ((I.get(n) or {}).get("status") or "") in ("Out", "Doubtful", "Questionable", "Day-To-Day", "Suspension")
K748_PER_RUN = 8
K730_PER_RUN = 6                              # K730 / K732 (KR-72): reviews opened per run each, rostered first


def return_shift(v, i, today):
    """K745 (Serhat 29 Kas 10:31: 7 of 40 notes said only "ESPN moved the date two days, the view stands"): an out player, still Out on
    ESPN, whose estimate moved by at most a week and still lies ahead → the date is updated here without Claude. A status change
    (Out → Day-To-Day), news and a longer move still make a review. Returns (old, new) or None."""
    if not v or v.get("role") != "out" or not v.get("return") or (i or {}).get("status") != "Out" or not i.get("return"):
        return None
    old, new = str(v["return"])[:10], str(i["return"])[:10]
    try:
        o, w = dt.date.fromisoformat(old), dt.date.fromisoformat(new)
    except ValueError:
        return None
    if o == w or w < today or abs((w - o).days) >= RETURN_SHIFT_DAYS:
        return None
    return old, new


def apply_return_shift(v, old, new, today):
    import re
    md = lambda d: f"{dt.date.fromisoformat(d):%b} {int(d[8:10])}"
    v["return"] = new
    if str(v.get("window_end") or "")[:10] == old:
        v["window_end"] = new
    if v.get("window"):
        v["window"] = re.sub(re.escape(md(old)) + r"\b", md(new), v["window"])
    v["return_auto"] = {"from": old, "on": today.isoformat()}


WATCH_METRICS = ("min", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fg", "ft", "starts", "gp")


_WM = {"fg": "FG%", "ft": "FT%", "min": "minutes a game", "pts": "points a game", "reb": "rebounds a game", "ast": "assists a game",
       "stl": "steals a game", "blk": "blocks a game", "tpm": "threes a game", "tov": "turnovers a game", "starts": "starts", "gp": "games played"}


def watch_fact(w, stt, x, gp_, rs):
    """K774 (Serhat 1 Ara 14:09: "ana kaynağı değiştirmemiz gerekmiyor mu?" — the notes said "the watch is met" because our input did):
    the result of an open question, said as the fact a reader can use, with the instruction to write it that way."""
    m, n = w.get("metric"), int(w.get("games") or 3)
    if x is None:
        fact = f"only {gp_} games played since {w.get('since')} ({w.get('text', '')} could not be judged)"
    else:
        v = f"{x * 100:.0f}%" if m in ("fg", "ft") else (f"{int(x)} of his last {n} games" if m in ("starts", "gp") else f"{x}")
        g = [r for r in rs if r["date"] < (w.get("since") or "")]
        if m in ("fg", "ft"):
            a_ = sum(r[m + "a"] for r in g)
            before = f"{sum(r[m + 'm'] for r in g) / a_ * 100:.0f}%" if a_ else None
        elif m in ("starts", "gp"):
            before = None
        else:
            pl = [r for r in g if r.get("played", True)]
            before = f"{sum(r[m] or 0 for r in pl) / len(pl):.1f}" if pl else None
        bar = f"{w.get('value') * 100:.0f}%" if m in ("fg", "ft") and isinstance(w.get("value"), (int, float)) else f"{w.get('value')}"
        fact = (f"{_WM.get(m, m)}: {v}" if m in ("starts", "gp") else f"{_WM.get(m, m)}: {v} over his last {n} games") + \
               (f" (before that: {before})" if before else "") + ("; the bar was " if stt == "hit" else "; short of the bar of ") + \
               ("at least " if w.get("op", ">=") == ">=" else "at most ") + bar
    return (f"open question answered ({'yes' if stt == 'hit' else 'no' if stt == 'miss' else 'not enough games'}): " + fact +
            " — write the fact and what it means for his line (e.g. \"92% from the line over eight games, back to his career level\"); "
            "never the words watch / condition / met / hit / trigger / 'we wanted'")


def fold_events(ev, FOLD):
    """KR-64 / K785: one event per player per run; the others ride on it as `fold` (FOLD: host id → folded ids)."""
    HOST = ("game", "injury", "status", "review")
    gm = {}
    for e in ev:
        k = e.get("kind")
        if k in HOST:
            h = gm.get(e.get("player"))
            if h is None or HOST.index(k) < HOST.index(h.get("kind")):
                gm[e["player"]] = e
    keep_ev = []
    for e in ev:
        g = gm.get(e.get("player"))
        if g is not None and e is not g and e.get("kind") in ("review", "watch", "news", "status", "injury"):
            g.setdefault("fold", []).append({"id": e["id"], "kind": e["kind"], "why": e.get("why") or []})
            g["must"] = g.get("must") or e.get("must", False)
            FOLD.setdefault(g["id"], [])
            if e["id"] not in FOLD[g["id"]]:
                FOLD[g["id"]].append(e["id"])
            continue
        keep_ev.append(e)
    return keep_ev


def watch_status(w, rs, today):
    """A machine-checkable watch item (player_notes → watch_rules) against the player's games since `since`.
    {"id", "text", "metric": min|pts|…|fg|ft|starts|gp, "op": ">="|"<=", "value", "games": N, "since": date, "expires": date}
    → ("hit" | "miss" | "expired" | None, measured value, games). Decided once N games are played since `since` (averages; fg / ft over the
    window; starts / gp counts); "expired" when the expiry date passes first. None = still open."""
    m, op, val = w.get("metric"), w.get("op", ">="), w.get("value")
    if m not in WATCH_METRICS or val is None or not w.get("since"):
        return None, None, 0
    g = [r for r in rs if r["date"] >= w["since"]][: int(w.get("games") or 3)]
    need = int(w.get("games") or 3)
    if len(g) < need:
        if w.get("expires") and today.isoformat() > w["expires"]:
            return "expired", None, len(g)
        return None, None, len(g)
    if m in ("fg", "ft"):
        a = sum(r[m + "a"] for r in g)
        x = round(sum(r[m + "m"] for r in g) / a, 3) if a else 0
    elif m == "starts":
        x = sum(1 for r in g if r.get("starter"))
    elif m == "gp":
        x = len(g)
    else:
        x = round(sum(r[m] or 0 for r in g) / len(g), 1)
    ok = x >= val if op == ">=" else x <= val
    return ("hit" if ok else "miss"), x, len(g)


TIERS = ["Top 25", "Top 50", "Top 75", "Top 100", "Top 125", "Top 150", "Below 150"]
EXPERT_DAYS = 4
EXPERT_TRIGGER = False   # 5 Kas (Serhat): dış kaynaklar sadece kontrol (Take Tracker karşılaştırması); yeniden bakış tetiklemez


def expert_due(PST, by, today):
    """{player: reason} from outside sources (experts/) of the last EXPERT_DAYS days that are newer than our view and
    either cover a player we have no view of or disagree with our tier by 2+ steps. Players without games are skipped.
    The reason never names the source's tier or direction, so our rewrite stays independent and the source comparison fair."""
    try:
        import takestore
        xs = takestore.load_experts()
    except Exception:
        return {}
    since = (today - dt.timedelta(days=EXPERT_DAYS)).isoformat()
    out = {}
    for x in xs:
        n, d = x.get("player"), (x.get("date") or "")[:10]
        if not n or d < since or not by.get(n):
            continue
        v = PST.get(n) or {}
        if v.get("at", "")[:10] >= d:     # 5 Kas (Ware: 3 yorum 24 saatte): aynı gün yazılmış görüş kaynağı zaten görmüştür
            continue
        if not v:
            out[n] = f"outside sources ({d}) cover him and we have no view yet"
        elif TR.is_tier(x.get("tier")) and TR.is_tier(v.get("ros") or v.get("tier")) and \
                abs(TR.idx(x["tier"], 8) - TR.idx(v.get("ros") or v["tier"], v.get("rv") or 8)) >= 2:   # outside sources speak rest of season
            out[n] = f"an outside source ({d}) is 2+ tiers away from our view: recheck it from the data alone"   # no tier / direction: keeps the head-to-head blind
    return out


def lab_snapshot(today, last, PILOT, PST, owner, RK, fa_rank, by, ctx, teams, team_ctx, RV):
    """Freeze this week's context of a fixed, stratified player set (pilot + every tag + rostered + FA) → lab/snap_<YYYY>W<ww>_<date>.json.
    collectors/lab.py replays rule versions on it and, once games have been played since, backtests the tiers."""
    os.makedirs(LAB_DIR, exist_ok=True)
    pick = [n for n in sorted(PILOT) if by.get(n)]
    by_tag = {}
    for n, v in PST.items():
        if by.get(n) and n not in pick:
            by_tag.setdefault(v.get("tag") or "-", []).append(n)
    for tg in sorted(by_tag, key=lambda t: len(by_tag[t])):            # at least two of every tag (rarest first)
        for n in sorted(by_tag[tg], key=lambda n: (RK.get(n) or {}).get("rank", 999))[:2]:
            if len(pick) < LAB_N:
                pick.append(n)
    rest = [n for n in sorted(owner, key=lambda n: (RK.get(n) or {}).get("rank", 999)) if by.get(n) and n not in pick]
    pick += rest[::max(1, len(rest) // max(1, LAB_N - len(pick)))][:max(0, LAB_N - len(pick))]   # spread across the ranks
    players = {n: {"ctx": ctx(n), "prod_view": PST.get(n)} for n in pick}
    tms = {t: teams[t] for t in sorted({p["ctx"]["team"] for p in players.values()}) if t in teams}
    iso = today.isocalendar()
    f = os.path.join(LAB_DIR, f"snap_{iso[0]}W{iso[1]:02d}_{today.isoformat()}.json")
    json.dump({"date": today.isoformat(), "through": last, "rules": RV, "teams": tms, "players": players},
              open(f, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("lab snapshot:", os.path.basename(f), len(players), "oyuncu")


def main():
    rows = [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()]
    dnps = [r for r in rows if not r.get("played")]     # 4 Kas: rest nights (team sat its regulars) are read from the DNP rows
    rows = [r for r in rows if r.get("played")]
    inj = load(os.path.join(RAW, "espn_injuries.json"), [])
    ros = load(os.path.join(RAW, "espn_rosters.json"), {})
    own = load(os.path.join(RAW, "espn_ownership.json"), {})
    news = load(os.path.join(RAW, "news.json"), {}).get("players", {})
    NEWSLOG = {}
    _nl = os.path.join(NBA_SEASON, "news_log")
    for _f in sorted(os.listdir(_nl)) if os.path.isdir(_nl) else []:
        for _l in open(os.path.join(_nl, _f), encoding="utf-8"):
            try:
                _x = json.loads(_l); NEWSLOG.setdefault(_x["player"], []).append([_x["at"][:10], _x["t"][:200]])
            except Exception:
                pass
    sched = load(os.path.join(RAW, "espn_schedule_cache.json"), {})
    lg = load(os.path.join(LEAGUE, "rosters.json"), {})
    owner = {n: t for t, pl in (lg.get("teams") or {}).items() for n in pl}
    for t, pl in (lg.get("il") or {}).items():
        for n in pl:
            owner[n] = t
    st = load(STATE, {"inj": {}, "team": {}, "done": []})
    PREV_INJT = dict(st.get("inj_t") or {})        # K742: last run's ESPN blurbs (st["inj_t"] is overwritten during this run)
    adv = load(os.path.join(NBA_SEASON, "advice.json"), {}).get("players", {})
    done = set(st.get("done") or []) | {x.get("id") for v in adv.values() for x in v}   # already written by Claude
    # KR-64 (Serhat 27 Kas 22:01): events folded into a game note are done once that note is written
    FOLD = dict(st.get("folded") or {})
    done |= {f for g, fs in FOLD.items() if g in done for f in fs}
    pct = lambda n: (own.get(n) or {}).get("pct") or 0
    # K600 (Serhat 23 Kas 10:22–10:23): a player whose newest note (last 7 days) says Watch is followed game by game — a short night or a
    # coach's-decision DNP is an event too: the note says why (fouls, blowout, injury, out of the rotation) and renews the call
    _lim = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M")
    WATCHED = set()
    for n, xs in adv.items():
        ys = [x for x in xs or [] if x.get("verdict") in ("Add", "Spec add", "Stream", "Watch", "Nobody") and (x.get("at") or "") >= _lim]
        if ys and max(ys, key=lambda x: x.get("at") or "")["verdict"] == "Watch":
            WATCHED.add(n)
    # F37: ranks (season and last 14 days, the site's per-game method), game margins, last season, career shooting, Claude's saved view
    last_d = max((r["date"] for r in rows), default="")
    lo14 = (dt.date.fromisoformat(last_d) - dt.timedelta(days=13)).isoformat() if last_d else ""
    RK = ranks(rows, "0000", last_d) if last_d else {}
    RK14 = ranks(rows, lo14, last_d) if last_d else {}
    RK7 = ranks(rows, "0000", (dt.date.fromisoformat(last_d) - dt.timedelta(days=BAND_DAYS)).isoformat()) if last_d else {}   # K695
    RKL7 = ranks(rows, (dt.date.fromisoformat(last_d) - dt.timedelta(days=6)).isoformat(), last_d) if last_d else {}   # K894: the last 7 days
    pts_g = {}
    for r in rows:
        pts_g.setdefault(r["gid"], {}).setdefault(r["team"], 0)
        pts_g[r["gid"]][r["team"]] += r["pts"] or 0
    margin = lambda r: int(pts_g.get(r["gid"], {}).get(r["team"], 0) - pts_g.get(r["gid"], {}).get(r["opp"], 0))
    PREV = load(os.path.join(os.path.dirname(NBA_SEASON), "2025-26", "season.json"), {}).get("players") or {}
    CAR = load(os.path.join(os.path.dirname(NBA_SEASON), "career.json"), {})
    PST = load(STATE_F, {}).get("players") or {}
    RKA = adjusted(rows, CAR, "0000", last_d) if last_d else {}   # K51
    CR = load(os.path.join(os.path.dirname(NBA_SEASON), "career_ranks.json"), {})       # K52
    NOTES = load(os.path.join(NBA_SEASON, "player_notes.json"), {}).get("players") or {}   # F40
    FACTS = load(os.path.join(NBA_SEASON, "player_facts.json"), {}).get("players") or {}   # F40 v8: months, opportunity, blowouts, DNP (player_facts.py)
    HJ = load(os.path.join(os.path.dirname(NBA_SEASON), "player_history.json"), {}) or {}
    HIST, HTIERS = HJ.get("players") or {}, HJ.get("tiers") or {}   # 5 Kas: geçen sezon maç maç + görüş geçmişi (player_history.py)
    # OD4 / OD5 (6 Kas): takım dosyası (team_context.py, veriden) + Claude'un takım notları (team_notes.json, yorum görevi yazar)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from team_context import player_view  # noqa: E402
    TC = load(os.path.join(NBA_SEASON, "team_context.json"), {}).get("teams") or {}
    TNOTES = load(os.path.join(NBA_SEASON, "team_notes.json"), {}).get("teams") or {}
    # 28 Kas aday kuralı "son notlar olay bilgisinde" (KR-74; iyileştirme turu 22 Ara'ya kadar bekledi çünkü alan yoktu): oyuncunun son 3 notu
    # (tarih, tür, metin ilk 600 harf, soru) — yeni not bunlarla çelişmesin, aynı cümleyi tekrar etmesin, önceki koşul tuttu mu söylesin
    RECENT = {}
    try:
        import takestore
        for t in sorted(takestore.load_takes().values(), key=lambda t: str(t.get("at") or "")):
            if t.get("player") and t.get("text"):
                RECENT.setdefault(t["player"], []).append({"date": t.get("date") or str(t.get("at") or "")[:10], "kind": t.get("kind"),
                                                          "text": str(t["text"])[:600], **({"question": t["question"]} if t.get("question") else {})})
        RECENT = {n: xs[-3:][::-1] for n, xs in RECENT.items()}
    except Exception:
        RECENT = {}
    MPG = {}
    for n_, h_ in HIST.items():                     # dönen oyuncunun rolü: bu sezon (3+ maç) yoksa geçen sezon dakikası
        ss_ = h_.get("seasons") or {}
        cur_, prv_ = ss_.get(SEASON_) or {}, ss_.get("2025-26") or {}
        MPG[n_] = cur_.get("min") if (cur_.get("gp") or 0) >= 3 else prv_.get("min")

    def hist_ctx(n):
        """ctx.history: 2024-25'in ay ay satırları çıkarılır (token); geçen sezon ve bu sezon tam."""
        h = HIST.get(n)
        if not h:
            return None
        ss = {k: ({kk: vv for kk, vv in v.items() if kk not in ("months", "cats")} if k < "2025-26" else v) for k, v in (h.get("seasons") or {}).items()}
        return {**h, "seasons": ss}

    # 6 Kas (sıra kaynağı tek): box'ı olan sezonlarda sıra = box'tan, bu sezonun ctx.rank.season'ıyla aynı yöntem (9 kategori maç başı);
    # BBM'in sırası (season.json / career_ranks) sadece box'ı olmayan eski sezonlarda ve "rank_bbm" olarak bilgi için
    BOXRK = lambda n, s: (((HIST.get(n) or {}).get("seasons") or {}).get(s) or {}).get("rank")

    def seasons_of(n):
        c, r = CAR.get(n) or {}, CR.get(n) or {}
        out = []
        for y, v in sorted(c.items(), reverse=True):
            if not v.get("g"):
                continue
            s_ = f"{int(y) - 1}-{y[2:]}"
            b = BOXRK(n, s_)
            out.append([s_, int(v.get("g") or 0), round(v.get("min") or 0, 1), b if b else (r.get(y) or {}).get("rank")])
        return out

    def last_season(n):
        q = PREV.get(n)
        if not q:
            return None
        g = q.get("g") or 0
        use = lambda x: round((x["fga"] + .44 * x["fta"] + x["tov"]) / x["min"] * 36, 1) if x.get("min") else None   # shots + trips + turnovers per 36: a usage proxy
        b = BOXRK(n, "2025-26")
        return {"gp": g, "min": round(q["min"], 1), "rank": b or q.get("rank"), **({"rank_bbm": q.get("rank")} if b and q.get("rank") else {}), "usage36": use(q), **shooting(q["fgm"], q["fga"], q["ftm"], q["fta"]),
                "stl": round(q["stl"], 1), "blk": round(q["blk"], 1), "tov": round(q["tov"], 1)}

    def career_shoot(n):
        c = CAR.get(n) or {}
        g = sum(v.get("g") or 0 for v in c.values())
        if g < 60:
            return None
        t = {k: sum((v.get(k) or 0) * (v.get("g") or 0) for v in c.values()) for k in ("fgm", "fga", "ftm", "fta")}
        return {"games": int(g), **shooting(t["fgm"], t["fga"], t["ftm"], t["fta"])}

    by = {}
    for r in rows:
        by.setdefault(r["name"], []).append(r)
    for v in by.values():
        v.sort(key=lambda r: r["date"])
    team_dates = {}
    for r in rows:
        team_dates.setdefault(r["team"], set()).add(r["date"])
    by_game = {}
    for r in rows:
        by_game.setdefault((r["team"], r["date"]), []).append(r)
    I = {i["name"]: i for i in inj}
    _team_pl = {}
    for r in rows:
        _team_pl.setdefault(r["team"], set()).add(r["name"])

    def absent_tonight(team, date, name):
        """K770 (Serhat 1 Ara 12:15, Collins / Reed): the team's rotation players (15+ min a game over 3+ games before this night, on this team)
        who did not play this game — [name, their minutes a game, injury status]; the first thing a note on an odd night must look at."""
        here = {r["name"] for r in by_game.get((team, date), []) if (r.get("min") or 0) > 0}
        out = []
        for p in _team_pl.get(team, ()):
            if p == name or p in here:
                continue
            pm = [r["min"] for r in by.get(p, []) if r["date"] < date and r["team"] == team and (r.get("min") or 0) > 0]
            last_team = next((r["team"] for r in reversed(by.get(p, [])) if r["date"] <= date), team)
            if len(pm) >= 3 and sum(pm) / len(pm) >= 15 and last_team == team:
                out.append([p, round(sum(pm) / len(pm), 1), (I.get(p) or {}).get("status", "")])
        return sorted(out, key=lambda x: -x[1])

    def week_games(team, start):
        a = dt.date.fromisoformat(start); out = []
        for k in range(7):
            d = (a + dt.timedelta(days=k)).isoformat(); key = d.replace("-", "")
            for g in sched.get(key, []):
                if team in (g.get("home"), g.get("away")):
                    out.append(d[5:] + (" vs " + g["away"] if g["home"] == team else " @ " + g["home"]))
        return out

    today = dt.date.today()
    from weeks import next_week
    nxt = next_week(today)[0]   # next fantasy week (K575: two-week matchups)
    teams = {}   # team context once (not repeated per player)

    def team_ctx(team):
        if team and team not in teams:
            # K834 (Serhat 6 Ara 04:35, Hield: Powell out since Nov 20 read as a one-game absence): ESPN rolls the return date forward a game at
            # a time (Dec 1 → Dec 3 → Dec 10), so each day's report looks short. How long he has really been gone: the team's games he has
            # missed in a row and his last game; 4+ in a row is a long absence (proj.mate), whatever today's return date says
            def streak(n):
                td = sorted(d for d in team_dates.get(team, set()) if d <= today.isoformat())
                pl = {r["date"] for r in by.get(n, []) if (r.get("min") or 0) > 0}
                last = max(pl, default="")
                miss = sum(1 for d in td if d > last)
                return miss, last
            teams[team] = {"injuries": [{"name": i["name"], "status": i["status"], "return": i.get("return", ""),
                                         "note": i.get("short", "")[:160],
                                         **(lambda m: {"missed_in_row": m[0], "last_game": m[1], **({"long_absence": True} if m[0] >= 4 else {})})(streak(i["name"]))}
                                        for i in inj if (ros.get(i["name"]) or {}).get("team") == team],
                           "next_week": week_games(team, nxt.isoformat())}
        return teams.get(team, {"injuries": [], "next_week": []})

    def with_without(name, team, rs):
        wo = []
        for i in team_ctx(team)["injuries"]:
            if i["name"] == name:
                continue
            mate = {r["date"] for r in by.get(i["name"], [])}
            dates = team_dates.get(team, set())
            w = [r["min"] for r in rs if r["date"] in mate]
            x = [r["min"] for r in rs if r["date"] in dates - mate]
            if w and x:
                # K819 (Serhat 5 Ara 16:58, Caruso: "Mitchell'siz 28 dk" were Nov 11 / 13, read as the last games): the games without him by date,
                # and how many of his last 4 the teammate sat — a season split is not a statement about tonight
                last4 = [r["date"] for r in rs[-4:]]
                wo.append({"teammate": i["name"], "with": round(sum(w) / len(w), 1), "without": round(sum(x) / len(x), 1),
                           "games_with": len(w), "games_without": len(x),
                           "without_dates": [r["date"][5:] for r in rs if r["date"] in dates - mate][-6:],
                           "missed_of_last4": sum(1 for d in last4 if d in dates - mate)})
        return wo

    def ctx(name):
        rs = by.get(name, [])
        team = rs[-1]["team"] if rs else (ros.get(name) or {}).get("team", "")
        team_ctx(team)
        wo = [w for w in with_without(name, team, rs) if abs(w["without"] - w["with"]) >= WO_DELTA]
        tt = {k: sum(r[k] for r in rs) for k in ("fgm", "fga", "ftm", "fta")}
        use = round(sum(r["fga"] + .44 * r["fta"] + r["tov"] for r in rs) / max(1, sum(r["min"] for r in rs)) * 36, 1) if rs else None
        return {"team": team, "pos": (ros.get(name) or {}).get("pos", ""), "fantasy_team": owner.get(name, "FA"), "gp": len(rs), "season": avg(rs), "last3": avg(rs[-3:]),
                "rank": {"season": (RK.get(name) or {}).get("rank"), "last14": (RK14.get(name) or {}).get("rank"),
                         "v": (RK.get(name) or {}).get("v"), "of": len(RK),
                         **({"adjusted": (RKA.get(name) or {}).get("rank"), "luck": RKA[name]["moves"]} if (RKA.get(name) or {}).get("moves") else {})},
                **proj_ctx(name),      # F102: this week's / next week's projection and the rest-of-season projection rank (the tier's anchor)
                "shooting": shooting(**tt), "usage36": use, "last_season": last_season(name), "career": career_shoot(name),
                "minutes": [[r["date"][5:], int(r["min"]), r["opp"], "S" if r["starter"] else "B", margin(r), int(r.get("pf") or 0)] for r in rs[-6:]],
                "starts": sum(1 for r in rs if r["starter"]), "injury": I.get(name, {}).get("status", ""),
                # K232 (9 Kas): seri sayısı ctx'ten (box.jsonl starter), oyuncu dosyasından değil: ["S" | "B", kaç maç, ilk tarihi]
                "start_streak": start_streak(rs),
                # OD35 #3 (9 Kas, Collins): senaryo tetiği tek maçla değil son 5 maçın ortalamasıyla ölçülür
                "last5": last5(rs),
                "with_without": wo,
                # K925 (Serhat 31 Ara 12:01, Herro): a news line from before his last game is history, not today's status — dated and marked
                "news": [(("[OLD, before his last game " + rs[-1]["date"][5:] + "] ") if rs and str(x.get("at") or "")[:10] and str(x.get("at") or "")[:10] < rs[-1]["date"] else "")
                         + str(x.get("at") or "")[:10] + " " + x["t"][:160] for x in (news.get(name) or [])[:2]],
                "news_log": (NEWSLOG.get(name) or [])[-12:],
                "espn_rostered_pct": (own.get(name) or {}).get("pct"), "view": PST.get(name),
                "seasons": seasons_of(name), "notes": NOTES.get(name), "recent_notes": RECENT.get(name) or [],
                "facts": {k: v for k, v in (FACTS.get(name) or {}).items() if k in ("teams", "months", "opportunity", "blowouts", "dnp", "shots", "zones", "fouls")},
                "history": hist_ctx(name), "expected": EXP.expected(HIST.get(name), SEASON_),   # OD15: üç sezon + yaş eğrisi
                "team_ctx": player_view(TC, team, name, MPG), "team_notes": TNOTES.get(team)}

    # F41 pilot: my team (+ IL) + the best free agents by season per-game rank (neutral list, G12) + extra names; only they go to Claude
    pc = load(PILOT_F, {})
    fa_rank = [n for n in sorted(RK, key=lambda n: RK[n]["rank"]) if n not in owner and RK[n]["gp"] >= 3]
    # Serhat 26 Ara 19:04 ("bana özel bir şey olmasın"): my team no longer joins the pilot set (it set the review order: Underwood's players
    # first); the pilot is the best free agents by season rank (neutral) + extra names; every rostered player is in `owner` alike (KR-82)
    PILOT = set(fa_rank[:pc.get("fa", PILOT_FA)]) | set(pc.get("extra") or [])
    RV = rules_version()

    cand = []   # (score, event) for Claude
    # 1) games: the latest night in the box file
    # 4 Kas (Serhat): every player who played gets a note, except a few garbage minutes; three tiers decide the order:
    #   tier 1 (must) = the night touches our view or is unusual: minutes / start change, return, big or bad night (explain it:
    #                   role or just efficiency, blowout, opponent missing players, one-off);
    #   tier 2 = outside the top 100 (FA or deep roster) with a real role (>= TIER2_MIN): is the role real, is he an add?
    #   tier 3 = top 100 / players we follow on a normal night: one or two sentences, "nothing changes" is a valid note.
    last = max((r["date"] for r in rows), default="")
    usage = lambda r: round((r["fga"] + .44 * r["fta"] + r["tov"]) / max(1, r["min"]) * 36, 1)
    tsp = lambda rs: (lambda p, a: round(p / (2 * a), 3) if a else None)(sum(r["pts"] for r in rs), sum(r["fga"] + .44 * r["fta"] for r in rs))
    # rest nights: a team that sat 3+ of its regulars (season 20+ min) for rest / coach's decision: minutes jumps are not roles
    rested = {}
    for r in dnps:
        if r["date"] == last and any(w in (r.get("dnp") or "").upper() for w in ("REST", "COACH")):
            prev = [x for x in by.get(r["name"], []) if x["date"] < last]
            if prev and sum(x["min"] for x in prev) / len(prev) >= 20:
                rested.setdefault(r["team"], []).append(r["name"])
    rested = {t: v for t, v in rested.items() if len(v) >= 3}
    for name, rs in by.items():
        g = rs[-1]
        if g["date"] != last or not g.get("played", True) or g["min"] <= 0:
            continue
        prev = rs[:-1]
        rostered = name in owner
        view = PST.get(name)
        rk = (RK.get(name) or {}).get("rank") or 999
        # team games he missed right before this one (his previous game, or the team's first game if this is his first)
        tdates = sorted(d for d in team_dates.get(g["team"], set()) if d < g["date"])
        p_last = prev[-1]["date"] if prev else ""
        missed = sum(1 for d in tdates if d > p_last)
        why = []
        expl_ = False
        if len(prev) < 3:
            # short sample (late start / long absence): no average to compare with; only the return itself is news (3 Kas: Strus, C. Johnson were skipped)
            if missed >= 1:
                why.append("back after missing games" if prev else "season debut after missing games")
        else:
            a = avg(prev)
            # K747 (Serhat 29 Kas 10:31: 12 notes ended "view unchanged" after blowouts / normal nights): minutes the game itself explains are
            # no trigger — fewer minutes in a blowout or with 5+ fouls, more minutes off the bench in a blowout (garbage time). Such a night
            # falls back to "normal / big / bad night" and KR-70 drops it unless something else rides on it.
            blow_ = abs(margin(g)) >= BLOWOUT
            expl_ = (g["min"] < a["min"] and (blow_ or (g.get("pf") or 0) >= 5)) or (g["min"] > a["min"] and blow_ and not g.get("starter"))
            if abs(g["min"] - a["min"]) >= MIN_DELTA and not expl_:
                why.append(f"minutes {int(g['min'])} vs {a['min']} avg")
            fv, fa = fval(g), sum(fval(r) for r in prev) / len(prev)
            if fv - fa >= VAL_DELTA:
                why.append("big night")
            elif fa - fv >= VAL_DELTA:
                why.append("bad night")
            if missed >= 1:
                why.append("back after missing games")
            s_prev = sum(1 for r in prev if r["starter"]) / len(prev)
            if g["starter"] and s_prev < .5:
                why.append("moved into the starting five")
                if ((view or {}).get("ros") or "150+") in ("150+", "Top 150") and not any((x or {}).get("dir") == "up" for x in (view or {}).get("scenarios") or []):
                    # KR-91 (21 Ara, Bassey: a one-off start while Green and Melton sat became "Top 35 if he keeps starting"): not a mandate —
                    # Claude judges whether the start lasts and, only then, the tier; tools/senaryo.py is a reference that scales bench rates linearly
                    why.append(f"K804/KR-91: first start — judge whether it lasts (who sat, when they are back, the coach); if it can last beyond a week, add an up "
                               f"scenario with the tier YOU expect at the minutes you expect (tools/senaryo.py at {int(g['min'])} minutes is only a linear "
                               f"reference); if the starters he replaced are back within days, no scenario")
            elif not g["starter"] and s_prev >= .5:
                why.append("came off the bench")
        rest = g["team"] in rested
        watched = name in WATCHED and name not in owner
        if not watched and g["min"] < GAME_MIN and not view:   # KR-82 / KR-85: a player with a view is always checked (a 4-minute night is news too); without one, under 10 minutes cannot reach the Top 150
            continue                                     # a few garbage minutes of a player nobody follows: no note
        if watched and g["min"] < GAME_MIN:              # K600: a Watch player's short night is a must — why, and is the Watch still on
            why.append(f"on Watch but only {int(g['min'])} minutes: say why (fouls, blowout, injury, out of the rotation) and renew the call (Watch or Nobody)")
        # KR-63 (Serhat 27 Kas 22:01, kota): a free agent we see as 150+ (or unviewed and outside the Top 150) gets a game note only for a real
        # change — moved into the starting five, back from missing games, or a minutes jump to 20+ — or when he is on Watch; a normal night is
        # just his stat line (17–23 Kas: 281 of 513 free-agent game notes were 150+ players under 20 minutes); K801: also a 20+ minute run
        fa_change = False
        # K805 / KR-82 (Serhat 3 Ara 23:07: "son maçında oynadığı dakika bir adamı potaya sokacaksa ona yorum yapmalıyız"; Maluach 26, Bones 25,
        # Wagler 29, Hield 17): his own line at tonight's minutes (tools/senaryo.py, the projection's ranking) — into the Top 150 while the view
        # says 150+, or out of it while the view says Top 150 (not a rest / foul / blowout night) — is a note, whoever owns him
        # KR-85 (Serhat 4 Ara 13:33: "bir adam bir maçta bir sebepten daha çok dakika aldıysa … radarımıza girmiyor"): no minutes thresholds —
        # every game is checked: his line at tonight's minutes (tools/senaryo.py) against the range the view gives for now (now_range in a
        # window, else ros_range, else the tier; no view: 150+). Outside the range → a note. Only a foul-out or a blowout explains a low
        # night by itself (those minutes say nothing about his role).
        rr = [x for x in ((view or {}).get("now_range") or (view or {}).get("ros_range") or [((view or {}).get("tier") or (view or {}).get("ros") or "150+")] * 2) if x in BAND_LIM]
        vt = rr[0] if rr else None
        pool_r = None
        if rr and not rest and (g.get("min") or 0) > 0:
            try:
                pool_r = sen805().scenario(name, float(g["min"]))
            except Exception:
                pool_r = None
        T2_ = list(BAND_LIM)
        lo_, hi_ = (sorted((T2_.index(rr[0]), T2_.index(rr[-1]))) if rr else (0, 0))
        tt_ = next((k for k, t in enumerate(T2_) if pool_r and pool_r[0] <= BAND_LIM[t]), None)
        pool_in = tt_ is not None and tt_ < lo_ and not (abs(margin(g)) >= BLOWOUT and not g.get("starter"))   # K747: garbage time is no role
        pool_out = tt_ is not None and tt_ > hi_ and (g.get("pf") or 0) < 6 and abs(margin(g)) < BLOWOUT
        # K820 (Serhat 6 Ara 02:40, Ejiofor #305: 20 minutes against 13.5, a note; at 20 minutes his line is still #229): a minutes jump or a
        # run of 20-minute games is news only when tonight's minutes move him out of the view's range — the line at those minutes decides (KR-85)
        in_rng = pool_r is not None and not (pool_in or pool_out)
        if in_rng:
            why[:] = [w for w in why if not w.startswith("minutes ")]
        if pool_in or pool_out:
            why.append(f"at tonight's {int(g['min'])} minutes his line ranks #{pool_r[0]} ({T2_[tt_]}), {'above' if pool_in else 'below'} the view's range "
                       f"({rr[0]} – {rr[-1]}): say why the minutes moved and whether it lasts; one game changes the view only with a cause that lasts (KR-85)")
        if not watched and not (pool_in or pool_out) and (((view or {}).get("ros") or (view or {}).get("tier")) == "150+" or (not view and rk > 150)):
            jump = len(prev) >= 3 and g["min"] >= 20 and g["min"] - avg(prev)["min"] >= MIN_DELTA
            # K801 (Serhat 3 Ara 21:49, Bones Hyland: 28 / 24 / 22 / 25 minutes with LaMelo Ball out, against about 16 before): a run of 20+
            # minute games is a new role even when tonight's minutes are no jump over an average the run itself has lifted
            older = [r for r in prev[:-2] if r.get("played", True)]
            streak = len(prev) >= 5 and all((r.get("min") or 0) >= 20 for r in [g] + prev[-2:]) and bool(older) \
                and sum(r["min"] for r in older) / len(older) <= g["min"] - MIN_DELTA
            # K803 (Serhat 3 Ara 23:01, Hield 1 Ara: started, 17 minutes after 27–40 while Powell was out, Giddey back): in a borrowed role a
            # minutes drop is the role ending — a note, not an ordinary night
            role_drop = (view or {}).get("role") == "borrowed" and len(prev) >= 3 and g["min"] <= avg(prev)["min"] - 8 and not rest
            if role_drop:
                why.append(f"minutes {int(g['min'])} against {avg(prev)['min']} in the role borrowed from {(view or {}).get('window') or 'a teammate'}: is the role over? (K803)")
            if in_rng:
                jump = streak = False   # K820
            if not (jump or streak or role_drop or any(w in why for w in ("moved into the starting five", "back after missing games", "season debut after missing games"))):
                continue
            # K801: only a role change survives the 30-minute bar below; a return at 13 minutes (Jaden Bradley) stays an ordinary night
            fa_change = jump or streak or role_drop or "moved into the starting five" in why
            if streak and not jump:
                why.append(f"third straight game at 20+ minutes ({', '.join(str(int(r['min'])) for r in prev[-2:] + [g])}) against {sum(r['min'] for r in older) / len(older):.1f} before: a new role, say whose absence opened it and how long it lasts")
        # K878 / K879 (Serhat 26 Ara 18:13, DiVincenzo's Achilles return, 24 minutes, got no note — K754 dropped it): a return after 5+ missed
        # team games (or a season debut after them) is a role change for everyone, as K801's comment always said
        ret_ = missed >= 5 and any(w in why for w in ("back after missing games", "season debut after missing games"))
        fa_change = fa_change or pool_in or pool_out or ret_
        if watched and g["min"] < GAME_MIN:
            tier = 1
        elif why and (g["min"] >= GAME_MIN or view):   # KR-82
            tier = 1
        elif rk > 100 and g["min"] >= TIER2_MIN:
            tier = 2
        elif rk <= 100 or (view and g["min"] >= GAME_MIN):
            tier = 3
        else:
            continue
        if rest and tier == 1 and not any(w.startswith("back") or w.endswith("bad night") for w in why):
            tier = 2                                     # a rest night inflates bench minutes: still a note, not a must
        # K795 (Serhat 3 Ara 14:48 / 14:53, Maluach: first start at 26 minutes, the note waited for the evening run behind routine "big night"
        # notes — "waiver'da hızlı davranmak için kritik"; "Underwood'a özel kural olmasın"): a role change — into / out of the starting
        # five, or minutes 8+ off his average — is written first, for everyone alike; a big / bad night alone is no longer a must
        role_change = any(w in why for w in ("moved into the starting five", "came off the bench")) or \
            (len(prev) >= 3 and abs(g["min"] - avg(prev)["min"]) >= 8 and not rest and not (len(prev) >= 3 and expl_))
        if tier == 1 and not role_change and not watched and why and set(why) <= {"big night", "bad night"}:
            tier = 2
        eid = f"game:{name}:{g['date']}"
        if eid in done:
            continue
        if not why:
            why = ["normal night: short note, say whether anything changes"]
        if rest:
            why.append(f"{g['team']} rested {len(rested[g['team']])} regulars ({', '.join(last_name(x) for x in rested[g['team']])}): minutes are not a role change")
        wo = with_without(name, g["team"], rs)
        absent = absent_tonight(g["team"], g["date"], name)
        prv0 = [r for r in prev if r.get("played", True)]
        mavg = sum(r["min"] for r in prv0) / len(prv0) if prv0 else None
        odd = (mavg is not None and abs(g["min"] - mavg) >= 4) or "big night" in why
        # K821 (Serhat 6 Ara, Ejiofor: "the box score does not say why the big-man minutes opened" — Landale 4 min against 15, Dort 4 against 25):
        # rotation players who played far below their minutes tonight (left early: injury, fouls, ejection) are a cause too
        left = []
        for r_ in by_game.get((g["team"], g["date"]), []):
            if r_["name"] == name or not (r_.get("min") or 0) > 0:
                continue
            pm_ = [x["min"] for x in by.get(r_["name"], []) if x["date"] < g["date"] and (x.get("min") or 0) > 0][-10:]
            if len(pm_) >= 3 and sum(pm_) / len(pm_) >= 12 and r_["min"] <= .4 * sum(pm_) / len(pm_):
                left.append([r_["name"], int(r_["min"]), round(sum(pm_) / len(pm_), 1), int(r_.get("pf") or 0), bool(r_.get("ejected"))])
        if left and odd and not abs(margin(g)) >= BLOWOUT:
            why.append("left early tonight: " + ", ".join(f"{x[0]} ({x[1]} min against {x[2]:.0f}{', ' + str(x[3]) + ' fouls' if x[3] >= 5 else ''}{', ejected' if x[4] else ''})" for x in left[:3])
                       + " — check the news (injury?) and say it was their minutes he took (K821)")
        if absent and odd:     # K770: the cause first — who was missing tonight
            why.append("absent tonight: " + ", ".join(f"{a_[0]} ({a_[1]:.0f} min{', ' + a_[2] if a_[2] else ''})" for a_ in absent[:4])
                       + " — open the note with the cause (whose minutes / shots he took) and whether it lasts")
        e = {"id": eid, "kind": "game", "tier": tier, "date": g["date"], "player": name, "team": g["team"], **({"role_change": True} if role_change else {}), **({"fa_change": True} if fa_change else {})}
        # KR-70 (Serhat 28 Kas 12:21, "ayrımsız"; 27 Kas gecesi: 152 maç notundan 10'unda görüş değişti): for everyone alike, a game is no note
        # of its own when nothing changed — a normal night, one big / bad night without a minutes or role change, or a return under 20
        # minutes. Such an event is dropped at the end unless something else rides on it (a folded watch / review / news, an outlook refresh).
        core = [w for w in why if not w.startswith(f"{g['team']} rested") and not w.startswith("absent tonight:")]
        back = any("missing games" in w for w in core)
        if not watched and not (absent and odd) and (core == ["normal night: short note, say whether anything changes"] or (core and set(core) <= {"big night", "bad night"})
                            or (back and g["min"] < 20 and set(core) <= {"back after missing games", "season debut after missing games", "big night", "bad night"})):
            e["quiet"] = True
        explained = any(w["without"] - w["with"] >= 4 for w in wo
                        if (I.get(w["teammate"]) or {}).get("status") in ("Out", "Day-To-Day", "Suspension"))
        score = {1: 300, 2: 200, 3: 100}[tier] + (1000 if role_change else 0) + (2 if view else 0) \
            + (2 if any(w in why for w in ("moved into the starting five", "came off the bench")) else 0) \
            + (2 if explained else 0) + (1 if any(w in why for w in ("big night", "bad night")) else 0) \
            + (2 if missed >= MISS_MUST and any("missing games" in w for w in why) else 0) \
            + (g["min"] / 10 if tier == 2 else 0) + (max(0, 200 - rk) / 50 if tier == 3 else 0) + min(pct(name), 100) / 50
        if missed >= 1:
            why = [w if "missing games" not in w else f"{w} ({missed} team game{'s' if missed > 1 else ''} missed)" for w in why]
        prv = [r for r in prev if r.get("played", True)]
        # OD17 / K185 (7 Kas, Ware–Turner): aynı maçın takım arkadaşları: [ad, dk, önceki ort. dk, faul, top kaybı, ilk 5];
        # olağandışı dakikanın sebebi (faul, fark, eksik) ve "normal dakikası" iddiası bununla okunur
        game_box = []
        for r in sorted((r for r in by_game.get((g["team"], g["date"]), []) if r["name"] != name), key=lambda r: -r["min"]):
            pm = [x["min"] for x in by.get(r["name"], []) if x["date"] < g["date"]]
            avg_m = round(sum(pm) / len(pm), 1) if pm else None
            if r["min"] >= 10 or (avg_m or 0) >= 15:
                game_box.append([r["name"], int(r["min"]), avg_m, int(r.get("pf") or 0), int(r.get("tov") or 0), "S" if r["starter"] else "B"])
        game = {"team_box": game_box, "absent_tonight": absent, **({"left_early": left} if left else {}),
                "min_avg_before": round(sum(r["min"] for r in prv) / len(prv), 1) if prv else None, "margin": margin(g), "blowout": abs(margin(g)) >= BLOWOUT, "usage36": usage(g),
                "season_usage36": round(sum(usage(r) * r["min"] for r in prv) / max(1, sum(r["min"] for r in prv)), 1) if prv else None,
                "ts": tsp([g]), "season_ts": tsp(prv), "rest_night": rest}
        cand.append((score, dict(e, why=why, must=tier == 1, game=game,
                                 line={**{k: g[k] for k in KEYS + ["starter", "opp"]}, "pf": int(g.get("pf") or 0), "margin": margin(g)}, ctx=ctx(name))))

    # K600: a Watch player's coach's-decision DNP on the last night → status event (must): the call is renewed (usually Nobody)
    for r in dnps:
        n = r["name"]
        if r["date"] != last or n not in WATCHED or n in owner or "COACH" not in str(r.get("dnp") or "").upper():
            continue
        eid = f"status:{n}:dnp:{r['date']}"
        if eid in done:
            continue
        cand.append((300, {"id": eid, "kind": "status", "must": True, "date": r["date"], "player": n, "team": r.get("team", ""),
                           "why": [f"on Watch, did not play (coach's decision) on {r['date']}: renew the call — Nobody unless a named, current reason says otherwise"],
                           "ctx": ctx(n)}))

    # 2) injuries: newly Out → the player + teammates whose minutes rise without him
    prev_inj = st.get("inj") or {}
    first = not prev_inj      # first run: just remember who is out, no flood of "new" injuries

    # K357 (Serhat 16 Kas 12:59: "Ousmane Dieng bile var; doğru dürüst oynamayan, fantazi ile alakası olmayan adamları yazmamalıyız"):
    # relevant = rostered, or the projection has him inside the Top 200, or 20+ minutes over his last 2 weeks (ESPN ownership no longer counts)
    try:
        PRK = {k: (v.get("ros") or {}).get("rank") or 999 for k, v in (json.load(open(os.path.join(NBA_SEASON, "proj_week.json"), encoding="utf-8")).get("players") or {}).items()}
    except Exception:
        PRK = {}
    def relevant(n):
        rs = [r for r in by.get(n, []) if r["date"] >= (today - dt.timedelta(days=14)).isoformat()]
        return n in owner or PRK.get(n, 999) <= 200 or (rs and sum(r["min"] for r in rs) / len(rs) >= 20)
    for i in ([] if first else inj):
        n = i["name"]
        if i.get("status") != "Out" or prev_inj.get(n) == "Out":
            continue
        team = (ros.get(n) or {}).get("team", "")
        eid = f"injury:{n}:{i.get('date', '')}"
        mates = []
        mate_dates = {r["date"] for r in by.get(n, [])}
        for m, rs in by.items():
            if m == n or not rs or rs[-1]["team"] != team:
                continue
            w = [r["min"] for r in rs if r["date"] in mate_dates]
            x = [r["min"] for r in rs if r["date"] not in mate_dates]
            # a teammate counts when the absence lifts him to a real role: 22+ minutes without him (the time-share case: three centres at ~15 each,
            # one goes, the others reach 22–25) — not "11 minutes instead of 7"
            if w and x and sum(x) / len(x) - sum(w) / len(w) >= 4 and sum(x) / len(x) >= 22 and (relevant(m) or sum(x) / len(x) >= 24):
                mates.append({"player": m, "with": round(sum(w) / len(w), 1), "without": round(sum(x) / len(x), 1)})
        if not (relevant(n) or mates):
            continue
        r = i.get("return", "")
        short = bool(r) and (dt.date.fromisoformat(r[:10]) - today).days <= SHORT_DAYS
        if eid in done or short:   # a rest day / one-game absence: no Claude take (F37 2.4)
            continue
        team_ctx(team)
        cand.append((100, {"id": eid, "kind": "injury", "must": True, "date": i.get("date", ""), "player": n, "team": team,
                           "why": [f"Out: {i.get('short', '')[:160]}", f"ESPN return estimate {r}"],
                           "affected": mates, "ctx": ctx(n)}))
    # 3) trades: NBA team changed
    prev_team = st.get("team") or {}
    for n, v in ros.items():
        t0, t1 = prev_team.get(n), v.get("team")
        if t0 and t1 and t0 != t1:
            eid = f"trade:{n}:{t0}>{t1}"
            if eid not in done:
                team_ctx(t1)
                cand.append((100, {"id": eid, "kind": "trade", "must": True, "date": today.isoformat(), "player": n, "team": t1,
                                   "why": [f"moved {t0} → {t1}"], "ctx": ctx(n)}))

    # 4 Kas (Serhat: "Aldama questionable oldu, hemen bir take atmalıydık"; "Butler ilerleme gösterdiyse yorum yapmalıyız"):
    # news between games. Universe = rosters + our views + the FA pool + anyone who ranked inside the top LAST_TOP last season
    # (long injuries, late debuts: Aldama, Butler) + players an outside source mentioned. Two triggers:
    #   status: the injury report text of such a player changed (questionable / cleared / progress / new timeline / out);
    #   news:   a new headline about role (start, bench, rotation, minutes limit, trade, signing, suspension).
    CR = load(os.path.join(os.path.dirname(NBA_SEASON), "career_ranks.json"), {})
    last_rank = lambda n: min([(v or {}).get("rank") or 999 for y, v in (CR.get(n) or {}).items() if y >= str(today.year - 2)] or [999])
    xmen = set()
    try:
        import takestore
        if EXPERT_TRIGGER:   # 5 Kas: dış kaynakların andığı oyuncu da kendiliğinden takibe girmez
            xmen = {x.get("player") for x in takestore.load_experts() if (x.get("date") or "") >= (today - dt.timedelta(days=14)).isoformat()}
    except Exception:
        pass
    fa_pool = set(fa_rank[:int(load(os.path.join(NBA_SEASON, "budget.json"), {}).get("fa_pool", FA_REVIEW))])
    def follow(n):
        return n in owner or n in PST or n in fa_pool or n in xmen or last_rank(n) <= LAST_TOP
    def mate_events(x, team, txt, ret):
        """K280 (Serhat 12 Kas, Duren → Collins / Reed; Diabate → Kalkbrenner): a regular's long absence (new timeline, or a return
        pushed back) is news for the teammates who play more without him. Each of them gets a must event the same run: minutes with /
        without him this season, his return date — the view gets a dated window to that return (v12-L) and the comment names him."""
        if (MPG.get(x) or 0) < 18 or not team:
            return
        dates = sorted({r["date"] for rs in by.values() for r in rs if r["team"] == team and r.get("played")})
        with_ = {r["date"] for r in by.get(x, []) if r.get("played") and r["team"] == team}
        wo = [d for d in dates if d not in with_]
        # K793 (Serhat 3 Ara 14:40, Herro ← Cormac Ryan, who had not played for Milwaukee this season): a teammate who has not been in the
        # rotation this season (under 5 games with this team at 15+ minutes) changes nobody's role by being out — no event
        if not wo or sum(1 for r in by.get(x, []) if r.get("played") and r["team"] == team and (r.get("min") or 0) >= 15) < 5:
            return
        found = []
        for m, rs in by.items():
            if m == x or m in have or not rs or rs[-1]["team"] != team or not (follow(m) or m in owner):
                continue
            a = [r["min"] or 0 for r in rs if r.get("played") and r["team"] == team and r["date"] in wo]
            b = [r["min"] or 0 for r in rs if r.get("played") and r["team"] == team and r["date"] in with_]
            if not a:
                continue
            ma, mb = sum(a) / len(a), (sum(b) / len(b) if b else 0)
            if ma >= 18 and (ma - mb >= 5 or not b):
                found.append((ma - mb, m, ma, mb, len(a), len(b)))
        for _, m, ma, mb, na, nb in sorted(found, reverse=True)[:3]:     # the three who gain most
            eid = f"news:{m}:mate:{last_name(x)}:{today.isoformat()}"
            if eid in done:
                continue
            cand.append((94, {"id": eid, "kind": "news", "must": True, "date": today.isoformat(), "player": m, "team": team,
                              "why": [f"teammate {x} out: {txt[:160]}", f"ESPN return estimate for {x}: {ret or 'none'}"]
                                     # v13.2-14 (2 Ara, Jenkins: Duren Nov 30 → Dec 2 → Dec 13 in three notes, none said it moved)
                                     + ([f"estimate moved from {wv} to {ret[:10]}: say it in the first sentence (the reader saw {wv} before)"]
                                        if (wv := str((PST.get(m) or {}).get("window_end") or "")[:10]) and ret and wv != ret[:10] else []) + [
                                      f"{m}: {ma:.0f} min in the {na} game(s) without {x}" + (f", {mb:.0f} min in the {nb} with him" if nb else ", no game with him this season"),
                                      f"v12-L: how long {x} is out decides the view — a dated window to his return (now_range / window / window_end), "
                                      f"not a last-5 average; name {x} and say what changes when he is back"],
                              "ctx": ctx(m)}))
            have.add(m)

    since1 = (today - dt.timedelta(days=1)).isoformat()
    prev_txt = st.get("inj_t") or {i["name"]: (i.get("short") or "").strip() for i in inj if (i.get("date") or "") < since1}   # first run: last day's updates count
    have = {e["player"] for s_, e in cand if e["kind"] in ("injury", "trade")}
    for i in inj:
        n = i["name"]
        txt = (i.get("short") or "").strip()
        if not txt or prev_txt.get(n) == txt or n in have or not follow(n):
            continue                                  # first run only remembers; same text = nothing new
        # a single-game questionable / probable / rest note is a short absence (no take, F37 2.4); news are a player we do not
        # cover yet (no view, ranked inside LAST_TOP last season: Aldama, Knueppel) or a long absence moving (progress, timeline)
        r = i.get("return", "")
        long_ = bool(r) and (dt.date.fromisoformat(r[:10]) - today).days > SHORT_DAYS or not by.get(n)
        moving = any(w in (txt + " " + (i.get("long") or "")).lower() for w in LONG_WORDS)
        # K253 (Serhat 10 Kas, Knueppel): a player WITH a view whose report brings a new timeline ("re-evaluated in four
        # weeks", "out at least a month", surgery) is news even when ESPN has no return date yet: the view is out of date
        timeline = PST.get(n) and any(w in txt.lower() for w in ("re-evaluat", "weeks", "month", "surgery", "indefinitely", "season-ending", "at least"))
        if not ((not PST.get(n) and last_rank(n) <= LAST_TOP) or (long_ and moving) or timeline):
            continue
        eid = f"status:{n}:{i.get('date', '')}:{abs(hash(txt)) % 10**6}"
        if eid in done:
            continue
        team = (ros.get(n) or {}).get("team", "") or (by[n][-1]["team"] if by.get(n) else "")
        if team:
            team_ctx(team)
        big = n in owner or (PST.get(n) or {}).get("tier") not in (None, "Below 150", "160+", "150+") or last_rank(n) <= 150 or n in fa_pool
        cand.append((95 if big else 70, {"id": eid, "kind": "status", "must": big, "date": today.isoformat(), "player": n, "team": team,
                                         "why": [f"injury report: {txt[:200]}", (i.get("long") or "")[:300], f"ESPN return estimate {i.get('return', '')}",
                                                 f"last season rank {last_rank(n) if last_rank(n) < 999 else '-'}; no view yet" if not PST.get(n) else "view exists: does this change it?"],
                                         "ctx": ctx(n)}))
        have.add(n)
        if long_ or timeline:
            mate_events(n, team, txt, i.get("return", ""))
    # 5 Kas (Serhat, Davis'in ayak bileği): a player hurt during a game (left, did not return, sprain, MRI) gets a status event the
    # same night / next morning, before the injury report catches up; same words as the site's Quick catch-up "Injuries tonight"
    import re as _re
    HURT = _re.compile(r"(won't return|will not return|did not return|exited|left (the|tuesday|wednesday|thursday|friday|saturday|sunday|monday)"
                       r"|left .{0,30}(game|contest)|carted|helped off|sprain|strain|fracture|torn|tear\b|mri|x-rays?|concussion|undergo|surgery"
                       r"|hyperextend|dislocat)", _re.I)
    seen0 = st.get("news_seen") or {}
    for n, L in (news.items() if isinstance(news, dict) else []):
        if n in have or not (follow(n) or n in owner):
            continue
        hurt = [x for x in L if (x.get("at") or "") > seen0.get(n, since1) and HURT.search(x.get("t") or "")]
        if not hurt:
            continue
        eid = f"status:{n}:ingame:{hurt[0].get('at', '')[:16]}"
        if eid in done:
            continue
        team = (ros.get(n) or {}).get("team", "") or (by[n][-1]["team"] if by.get(n) else "")
        if team:
            team_ctx(team)
        cand.append((96, {"id": eid, "kind": "status", "must": True, "date": today.isoformat(), "player": n, "team": team,
                          "why": ["hurt in a game: " + (x.get("t") or "")[:200] for x in hurt[:2]]
                                 + ["no injury report yet: say what is known, how long similar injuries kept him out (ctx.history absences), who gains"],
                          "ctx": ctx(n)}))
        have.add(n)
    # pre-game lineup notes ("will start Monday") are covered by the game note after the game; these are the role news between games
    ROLE = ("out of the rotation", "minutes restriction", "minutes limit", "traded", "acquired", "waived", "signed", "suspended",
            "g league", "assigned", "recalled", "cleared", "season debut", "will return", "expected to return", "re-evaluated")
    seen = st.get("news_seen") or {}
    seen_new = dict(seen)
    for n, L in (news.items() if isinstance(news, dict) else []):
        latest = max((x.get("at") or "" for x in L), default="")
        if latest:
            seen_new[n] = max(latest, seen.get(n, ""))
        if n in have or not follow(n):
            continue
        fresh = [x for x in L if (x.get("at") or "") > seen.get(n, since1) and any(w in (x.get("t") or "").lower() for w in ROLE)]
        if not fresh:
            continue
        eid = f"news:{n}:{fresh[0].get('at', '')[:16]}"
        if eid in done:
            continue
        team = (ros.get(n) or {}).get("team", "") or (by[n][-1]["team"] if by.get(n) else "")
        if team:
            team_ctx(team)
        big = n in owner or (PST.get(n) or {}).get("tier") not in (None, "Below 150", "160+", "150+") or n in fa_pool
        cand.append((80 if big else 60, {"id": eid, "kind": "news", "must": big, "date": today.isoformat(), "player": n, "team": team,
                                         "why": ["news: " + (x.get("t") or "")[:200] for x in fresh[:3]], "ctx": ctx(n)}))
        have.add(n)
    # K279 (12 Kas: Markkanen'in "at least one month" olayı bir hat çalışmasında üretildi, yorum görevi o arada yazmadı, sonraki hat
    # olayı sildi): yazılmamış status / news olayları 3 gün boyunca bir sonraki events.json'a taşınır (bağlamı yenilenir)
    lim = (today - dt.timedelta(days=3)).isoformat()
    for e in ((load(OUT, {}) or {}).get("events") or []):
        if e.get("kind") in ("status", "news") and e.get("id") not in done and e.get("player") not in have and (e.get("date") or "") >= lim:
            if e.get("team"):
                team_ctx(e["team"])
            cand.append((95 if e.get("must") else 60, {**e, "ctx": ctx(e["player"])}))
            have.add(e["player"])
    st["inj_t"] = {i["name"]: (i.get("short") or "").strip() for i in inj}
    st["news_seen"] = seen_new

    # 4 Kas (Serhat: "watch / monitor diye yazdıklarımızda beklediğimiz olmuş mu"): decided watch items are must events
    # K861 (Serhat 19 Ara 22:43/22:55, Queta: a game note at 06:10 and two "our take" notes at 10:56 from two watch items): a player's watch
    # results of one run are ONE event / one note (id "watch:<n>:<wid>=<stt>+…:all"; done ids are expanded back to the single items), and a
    # player who already got a note today gets none from a watch result — it waits for the next run (at most one watch note a day)
    for d in list(done):
        if str(d).startswith("watch:") and str(d).endswith(":all"):
            n_, toks = str(d)[6:-4].rsplit(":", 1)
            for tk in toks.split("+"):
                if "=" in tk:
                    wid_, stt_ = tk.rsplit("=", 1)
                    done.add(f"watch:{n_}:{wid_}:{stt_}")
    tday = today.isoformat()
    noted_today = {n for n, v in adv.items() for x in v if str(x.get("at") or "")[:10] == tday}
    WH = {}
    for n, nt in NOTES.items():
        for w in (nt.get("watch_rules") or []):
            stt, x, gp_ = watch_status(w, by.get(n, []), today)
            if not stt:
                continue
            eid = f"watch:{n}:{w.get('id', w.get('text', '')[:20])}:{stt}"
            if eid in done or not by.get(n):
                continue
            # K746 (Serhat 29 Kas 10:31: 9 watch results on free agents ranked 220–436, all "150+ stands"): a free agent outside the
            # season's top 200 gets no note for a watch result; the result is kept (events_state watch_silent, take_eval) and the event closed
            # K785 (Serhat 2 Ara 16:44, LaVine "bu our take neyin nesi … herhangi bir faydası yok"): a condition that ran out of time
            # before enough games ("expired") and a games-played condition ("plays 6 of the next 6": the injury report already answers it)
            # close silently — kept for the report card (watch_silent), no note
            # K926 (Serhat 31 Ara 12:03, Herro: a result decided on 10 Dec written on 31 Dec as "his last six games", beside an Outlook
            # rewritten two hours before): a result decided more than 3 days ago, or one for a player whose view was rewritten today, closes
            # silently (kept for the report card) — the Outlook already carries the current call
            _g = [r for r in by.get(n, []) if r["date"] >= (w.get("since") or "")][: int(w.get("games") or 3)]
            _dd = _g[-1]["date"] if _g else tday
            _old = (today - dt.date.fromisoformat(_dd)).days > 3
            _fresh = str((PST.get(n) or {}).get("at") or "")[:10] == tday
            if stt == "expired" or _old or _fresh or w.get("metric") in ("gp", "starts") or \
                    (n not in owner and ((RK.get(n) or {}).get("rank") or 999) > WATCH_SILENT_RANK):
                st.setdefault("watch_silent", []).append({"id": eid, "player": n, "date": today.isoformat(), "watch": w,
                                                          "result": {"status": stt, "value": x, "games": gp_}})
                st["watch_silent"] = st["watch_silent"][-300:]
                st.setdefault("done", []).append(eid)
                done.add(eid)
                continue
            WH.setdefault(n, []).append((eid, w, stt, x, gp_))
    for n, items in WH.items():
        if n in noted_today:          # K861: one note a day; the result waits (not done) for the next run
            continue
        if len(items) == 1:
            eid, w, stt, x, gp_ = items[0]
            cand.append((90, {"id": eid, "kind": "watch", "must": True, "date": tday, "player": n, "team": by[n][-1]["team"],
                              "why": [watch_fact(w, stt, x, gp_, by.get(n, []))],
                              "watch": w, "result": {"status": stt, "value": x, "games": gp_}, "ctx": ctx(n)}))
        else:
            mid = f"watch:{n}:" + "+".join(f"{w.get('id', w.get('text', '')[:20])}={stt}" for eid, w, stt, x, gp_ in items) + ":all"
            cand.append((90, {"id": mid, "kind": "watch", "must": True, "date": tday, "player": n, "team": by[n][-1]["team"],
                              "why": [watch_fact(w, stt, x, gp_, by.get(n, [])) for eid, w, stt, x, gp_ in items]
                                     + ["these results come together: ONE note that tells them in one or two sentences, not one note each (K861)"],
                              "watch": [w for eid, w, stt, x, gp_ in items],
                              "result": [{"status": stt, "value": x, "games": gp_} for eid, w, stt, x, gp_ in items], "ctx": ctx(n)}))

    # Claude's pick: game events are chosen once per night (so the evening run does not pick the next batch)
    picked = st.get("picked") or {}
    # 4 Kas (Serhat: kota): data/nba/<sezon>/budget.json → {"max_games": N, "max_reviews": M}; must events always first
    BUD = load(os.path.join(NBA_SEASON, "budget.json"), {})
    cmax = int(BUD.get("max_games", CLAUDE_MAX))
    rmax = int(BUD.get("max_reviews", REVIEW_MAX))
    # KR-63 genişletme (Serhat 28 Kas 10:13, Konan Niederhauser: "lüzumsuz değil mi"): a free agent we see as 150+ (or unviewed and outside
    # the projection's Top 150) gets no status / news event of his own — his injury or role news matters only through who gains (the
    # ":mate:" news about the teammate stays) or when he is on Watch
    def fa150(n):
        v = PST.get(n) or {}
        return n not in owner and n not in WATCHED and ((v.get("ros") or v.get("tier")) == "150+" or (not v and PRK.get(n, 999) > 150))
    cand = [c for c in cand if not (c[1].get("kind") in ("status", "news") and ":mate:" not in str(c[1].get("id")) and fa150(c[1].get("player")))]
    cand.sort(key=lambda x: (not x[1].get("must"), -x[0]))
    # a night's pick only grows: games that end later (west coast) join the earlier pick until the budget is full (4 Kas: night runs)
    old_pick = picked.get(last, [])
    if last:
        add = [e["id"] for s, e in cand if e["kind"] == "game" and e["id"] not in old_pick]
        picked = {last: old_pick + add[:max(0, cmax - len(old_pick))]}
    keep = set(picked.get(last, []))
    ev = [e for s, e in cand if e["kind"] != "game" or e["id"] in keep][:max(cmax, sum(1 for s, e in cand if e["kind"] != "game"))]
    skipped = 0   # F41 (Serhat 3 Kas, düzeltme): günlük çalıştırma geniş kalır; pilot set sadece kural değişince yeniden yazılır

    old_rules = lambda n: bool(PST.get(n)) and (PST[n].get("rv") or 0) < RV
    # F37 coverage: every rostered player and the best free agents (neutral: season per-game rank) get a fresh view at least weekly
    in_ev = {e["player"] for e in ev}
    # Serhat 15 Kas 22:26 (v13, KR-32): a player who played last night and whose view is under older rules gets the whole view rewritten
    # with his game note (§3b), not only the note — the rule change reaches those who played first
    for e in ev:
        if e.get("kind") == "game" and PST.get(e["player"]) and (PST[e["player"]].get("rv") or 0) < RV:
            e["must"] = True
            e["why"] = list(e.get("why") or []) + [f"rules v{RV}: rewrite the whole view with this note (yorum.md §3b: minutes, structural rates, your tier with tools/senaryo.py as a reference, outlook)"]
    # 3 Kas: every view written under older rules is rewritten (pilot first, then rostered, then FA); 72% of the views were still v1
    stale = lambda n: not PST.get(n) or (PST[n].get("at", "")[:10] < (today - dt.timedelta(days=REVIEW_DAYS)).isoformat())
    fa_top = [n for n in fa_rank][:int(load(os.path.join(NBA_SEASON, "budget.json"), {}).get("fa_pool", FA_REVIEW))]
    pool = {n for n in owner} | set(fa_top) | PILOT
    # OD3 (6 Kas, podcast karşılaştırması: Monk, Strus, Niederhauser, Okogie görüşsüzdü): 14 gün içinde dönen rotasyon oyuncusu
    # (bu sezon ya da geçen sezon 18+ dk) ve son 3 günde 25+ dk oynayan herkes havuza girer
    soon = (today + dt.timedelta(days=14)).isoformat()
    RET = {i["name"] for i in inj if i.get("return") and i["return"] <= soon and (MPG.get(i["name"]) or 0) >= 18}
    d3 = (today - dt.timedelta(days=3)).isoformat()
    BIG = {r["name"] for r in rows if r["date"] >= d3 and ((r.get("min") or 0) >= 25 or r.get("starter"))}   # K197: ilk beş de
    # sakatlıktan yeni dönen (bu sezon 3 maçtan az, son 3 günde oynadı, geçen sezon 18+ dk: Strus)
    BIG |= {r["name"] for r in rows if r["date"] >= d3 and len(by.get(r["name"], [])) < 3
            and ((((HIST.get(r["name"]) or {}).get("seasons") or {}).get("2025-26") or {}).get("min") or 0) >= 18}
    # K200 (8 Kas: 26 görüş eski ölçekte, v10): eski ölçekle (v11 öncesi kademe adları) yazılmış her görüş havuza girer,
    # bu sezon maçı olmasa da (Porzingis, Devin Carter); yoksa kadroda / ilk 100 boştakinde olmayanlar hiç yeniden yazılmıyordu
    OLD_SCALE = {n for n, v in PST.items() if (v.get("rv") or 0) < TR.V11}
    pool |= RET | BIG | OLD_SCALE
    team_of = lambda n: by[n][-1]["team"] if by.get(n) else (ros.get(n) or {}).get("team", "")
    DUE = {n: why_ for n in pool if (why_ := window_due(n, PST.get(n), by, today))}
    # F100: outlook texts whose declared facts broke (or that are older than 14 days) → must review; the broken ones are hidden on the site
    # until rewritten (outlook_stale.json, read by site/build.py). "since" survives runs while the same reason holds.
    old_st = (load(OUTLOOK_F, {}) or {}).get("players") or {}
    OST = {}
    for n, v in PST.items():
        oc = outlook_check(n, v, by, I, ros, today)
        if not oc:
            cc = claim_check(n, v, by, HIST, today)      # K786: a category claim the games contradict
            oc = (cc, True) if cc else None
        if not oc:
            continue
        DUE.setdefault(n, "outlook: " + oc[0])
        pool.add(n)
        prev = old_st.get(n) or {}
        # KR-43: a broken fact hides / fades the text (hide); an old text keeps showing with an "outdated" mark (hide False)
        OST[n] = {"why": oc[0], "hide": bool(oc[1]), "since": prev["since"] if prev.get("why") == oc[0] and prev.get("since") else dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        # K858: no game since the outlook was written → the data was already there; the site must not say "written before that"
        oat = str(v.get("outlook_at") or v.get("at") or "")[:10]
        if oat and not any(r["date"] > oat for r in by.get(n) or [] if r.get("played", True) and (r.get("min") or 0) > 0):
            OST[n]["pre"] = True
    # 14 Kas (rapor hataları: Tobias Harris return=11 Kas geçti, ESPN 19 Kas; Ware "day-to-day" yazıyor ama oynadı ve listede yok):
    # a view whose injury facts went stale → must review
    # K745: a small move of ESPN's estimate is applied to the view here (no review, no Claude); saved to player_state.json at the end
    SHIFTED = {}
    for n, v in PST.items():
        sh = return_shift(v, I.get(n) or {}, today)
        if sh:
            apply_return_shift(v, *sh, today)
            SHIFTED[n] = sh
    for n, v in PST.items():
        why_ = state_stale(n, v, by, I, today)
        if why_:
            DUE.setdefault(n, why_)
            pool.add(n)
    # K879 (Serhat 26 Ara 18:08): facts that end a free agent's ROSTER / BUBBLE / STREAM / WATCH / STASH call after the view was written
    # (out for the season / stepping away / Out 8+ days on a report newer than the view; the teammate whose absence made the role has
    # played since) → review, so the new view drops or rewrites the label (site/build.py withholds it meanwhile)
    from collectors import label_guard as LG
    _PJ_ALL = (load(os.path.join(NBA_SEASON, "proj_week.json"), {}) or {}).get("players") or {}   # K914
    _sch = load(os.path.join(RAW, "espn_schedule_cache.json"), {}) or {}
    _end = max((dt.datetime.strptime(re.sub(r"\D", "", k)[:8], "%Y%m%d").date() for k, g in _sch.items() if g), default=None)
    for n, v in PST.items():
        if not v or not v.get("at"):
            continue
        i, at = I.get(n) or {}, v["at"][:10]
        _id = str(i.get("date") or "")
        # the report entry is newer than the view (same-day news counts). K924 (Serhat 30 Ara 21:47, Ajay Mitchell: ESPN "2026-12-19" against
        # a view at 2026-12-19T05:10 compared as older, so a season-ending tear never reopened the view): a date-only entry counts on its day
        newer = (_id[:10] >= at) if len(_id) <= 10 else (_id[:16] > v["at"][:16])
        why_ = None
        if owner.get(n):
            # K924: a rostered player's season ending also rewrites his view (only this case; the rest of K879 is about free agents' labels)
            if newer and LG.gone(i, _end) and v.get("role") != "out":
                DUE.setdefault(n, "k924: out for the season since the view (ESPN) — the view still describes his role")
                pool.add(n)
            continue
        if newer and LG.gone(i, _end):
            why_ = "out for the season or stepping away since the view (ESPN) — a free agent's call has to change"
        elif newer and LG.long_out(i, today) and v.get("role") != "out":
            why_ = f"ESPN has him Out until {i.get('return', '')[:10]} since the view — a now call (ROSTER / WATCH) does not hold"
        else:
            m = LG.role_ended(n, v, by)
            if m:
                why_ = f"{m} has played since the view; the role that rested on his absence is over or smaller"
            elif v.get("role") == "borrowed" and LG.short_hurt(n, v, i, _PJ_ALL.get(n), by, today):
                # K914 (Serhat 29 Ara, Hyland): hurt himself with a short borrowed window — the ROSTER call is rewritten as WATCH + trigger
                why_ = (f"hurt himself and the borrowed role ends {((_PJ_ALL.get(n) or {}).get('ros') or {}).get('mate', {}).get('back', '')}: "
                        f"under {LG.SHORT_MIN_GAMES} usable games from the next lock — a ROSTER call becomes WATCH with a return trigger")
        if why_:
            DUE.setdefault(n, "k879: " + why_)
            pool.add(n)
    # K927 (Serhat 2 Oca 10:31, Murray-Boyles): a view whose Outlook names a teammate's return with no mate_out link → review (rostered or
    # projection Top 150), so the rewrite records the link and the projection can model the return (K923)
    try:
        from collectors import check_takes as _CT
        _prk = {k: ((x.get("ros") or {}).get("rank_tot") or 999) for k, x in _PJ_ALL.items()}
        for n, v in PST.items():
            if not v or n in DUE or not (owner.get(n) or _prk.get(n, 999) <= 150):
                continue
            if _CT.check_k927(n, {**v, "at": max(str(v.get("at") or ""), "2027-01-02")}):
                DUE.setdefault(n, "k927: the Outlook names a teammate's return but the view has no mate_out link — record it (role borrowed + mate_out)")
                pool.add(n)
    except Exception as e:   # the checker must never stop the event run
        print("K927 atlandı:", e)
    # KR-32 / K344 kr32 review (tier forced from the formula) KALKTI — KR-91 (21 Ara 2026): the tier is Claude's judgment; a view that drifts
    # from his own games is caught by K730 (band and, since K866, ros against season and last-14 rank)
    # K695 (Serhat 25 Kas): a band his rank has left for a week → review (rostered and pool players; the reason goes into the event)
    for n, v in PST.items():
        why_ = band_due(n, v, RK.get(n), RK7.get(n), today)
        if why_:
            DUE.setdefault(n, why_)
            pool.add(n)
    # K730 (KR-72 a, 28 Kas): the value a view claims is tested against his own games — season and last-14 rank both two tiers or more
    # away from the view's band on the same side → review at once (K695 waits a week for one tier); rostered / Top 200 / watched only
    T2 = list(BAND_LIM)
    def tier_of(r):
        return next(i for i, t in enumerate(T2) if r <= BAND_LIM[t])
    c730 = []
    for n, v in PST.items():
        if n in DUE or v.get("role") in ("out",) or not (n in owner or PRK.get(n, 999) <= 200 or n in WATCHED):
            continue
        a, b = (RK.get(n) or {}), (RK14.get(n) or {})
        if a.get("gp", 0) < 8 or not a.get("rank") or not b.get("rank") or (v.get("at") or "")[:10] > (today - dt.timedelta(days=BAND_AGE)).isoformat():
            continue
        win = v.get("window_end") and str(v["window_end"])[:10] >= today.isoformat() and v.get("now_range")
        rg = v.get("now_range") if win else v.get("ros_range")
        if not rg or len(rg) != 2 or rg[0] not in BAND_LIM or rg[1] not in BAND_LIM:
            continue
        i0, i1 = T2.index(rg[0]), T2.index(rg[1])
        ta, tb = tier_of(a["rank"]), tier_of(b["rank"])
        gap = min(ta - i1, tb - i1) if ta > i1 and tb > i1 else min(i0 - ta, i0 - tb) if ta < i0 and tb < i0 else 0
        # K866 (Serhat 21 Ara, Diabaté: season #57, ros Top 150 → BUBBLE): the most likely tier (ros) itself 2+ tiers from both ranks → review,
        # even when the band's best end still reaches him
        ro = v.get("ros")
        if gap < 2 and ro in BAND_LIM and not win:
            ir = T2.index(ro)
            gr = min(ir - ta, ir - tb) if ta < ir and tb < ir else min(ta - ir, tb - ir) if ta > ir and tb > ir else 0
            if gr >= 2:
                c730.append((n not in owner, -gr, n, f"k866: season #{a['rank']} and last 14 days #{b['rank']} are {gr} tiers {'above' if ta < ir else 'below'} "
                                                     f"the view's most likely tier {ro}; rebuild ros from his games in this role, or name the reason in the outlook"))
                continue
        if gap >= 2:
            side = "below" if ta > i1 else "above"
            c730.append((n not in owner, -gap, n, f"k730: season #{a['rank']} and last 14 days #{b['rank']} are {gap} tiers {side} the view's band "
                                                   f"{rg[0]}–{rg[1]}; rebuild the band from his games in this role, or name the reason (usage, role, structural) in the outlook"))
    for _, _, n, why_ in sorted(c730)[:K730_PER_RUN]:
        DUE[n] = why_
    # K894 (Serhat 27 Ara 23:21 / 29 Ara 12:43, Allen Graves "WATCH · Top 150 next weeks" while #324 last 7 days and #321 last 14): a free
    # agent's NOW call (Top 150 or better for the coming weeks) whose last 7 AND last 14 days, 4+ games after the view, are both 2+ tiers
    # below it → review at once; exempt from the Top 200 projection filter (his ROS rank is what keeps him out of every other review)
    for n, v in PST.items():
        if n in DUE or owner.get(n) or v.get("role") in ("out",) or not v.get("at"):
            continue
        nr = v.get("now_range") if v.get("window_end") and str(v["window_end"])[:10] >= today.isoformat() else None
        best = (nr or v.get("ros_range") or [v.get("ros") or v.get("tier")])[0]
        if best not in BAND_LIM or BAND_LIM[best] > 150:
            continue
        gp_since = sum(1 for r in by.get(n, []) if r["date"] > v["at"][:10] and r.get("played", True) and (r.get("min") or 0) > 0)
        a, b = (RKL7.get(n) or {}).get("rank"), (RK14.get(n) or {}).get("rank")
        if gp_since < 4 or not a or not b:
            continue
        ib = T2.index(best)
        if min(tier_of(a), tier_of(b)) - ib >= 2:
            DUE[n] = (f"k894: the view says {best} for now, but the last 7 days are #{a} and the last 14 #{b} over {gp_since} games since it — "
                      f"rebuild the call from these games (a WATCH / ROSTER that no longer holds becomes 150+ or DROP)")
            pool.add(n)
        pool.add(n)
    # K733 (KR-72 e, 28 Kas; Serhat 3 Ara 21:56 "yap"): a scenario the view wrote ("↑ Top 60 if he starts") has come true when his last-14-day
    # rank has reached its tier (up) or fallen into it (down) → review: the scenario is now the view, or the outlook says why not
    c733 = []
    for n, v in PST.items():
        if n in DUE or v.get("role") == "out" or not v.get("scenarios") or not (n in owner or PRK.get(n, 999) <= 200 or n in WATCHED):
            continue
        b = RK14.get(n) or {}
        if not b.get("rank") or (b.get("gp") or 0) < 4 or (v.get("at") or "")[:10] > (today - dt.timedelta(days=3)).isoformat():
            continue
        tb = tier_of(b["rank"])
        for sc in v.get("scenarios") or []:
            t = (sc or {}).get("tier")
            if t not in BAND_LIM:
                continue
            up, it = (sc.get("dir") == "up"), T2.index(t)
            if (up and tb <= it) or (not up and tb >= it):
                c733.append((n not in owner, b["rank"] if up else -b["rank"], n,
                             f"k733: scenario {'↑' if up else '↓'} {t} ({sc.get('if') or 'no trigger'}) has come true: last 14 days #{b['rank']}; "
                             f"make it the view if the trigger is real, or say in the outlook why it does not last"))
                break
    for _, _, n, why_ in sorted(c733)[:K730_PER_RUN]:
        DUE[n] = why_
        pool.add(n)
    # K834 (Serhat 6 Ara 04:35, Hield: "bir oyuncuyu düzeltmek saçma, hatanın kaynağını bul"): a view that wrote a teammate's absence as a
    # short fill (proj.fill: "the games he also sits") while that teammate has now missed 4+ of his team's games in a row is out of date by
    # construction — ESPN rolls a long absence forward one game at a time. Review it: the absence is a dated window (proj.mate + window_end)
    for n, v in PST.items():
        f = (v.get("proj") or {}).get("fill") or {}
        if n in DUE or not f.get("p") or v.get("role") == "out":
            continue
        tm = next((d.get("v") for d in v.get("deps") or [] if isinstance(d, dict) and d.get("k") == "team"), None) or ((by.get(n) or [{}])[-1].get("team"))
        lastp = max((r["date"] for r in by.get(f["p"], []) if (r.get("min") or 0) > 0), default="")
        miss = sum(1 for d in team_dates.get(tm, ()) if d > lastp)
        if miss >= 4 and (I.get(f["p"]) or {}).get("status") in ("Out", "Day-To-Day"):
            DUE[n] = (f"k834: the view counts {f['p']}'s absence as a short fill (games he also sits), but he has missed {miss} straight games "
                      f"(last {lastp[5:] or 'none'}; ESPN now ~{str((I.get(f['p']) or {}).get('return') or '?')[5:10]}): write it as a dated window — "
                      f"proj.mate with min_out / min_back, now_range and window_end — and the tier for that window")
            pool.add(n)
    # K802 / KR-84 / KR-85 (Serhat 4 Ara 13:11–13:33: no hard limits): the label comes from the view; the code opens a review when his games
    # SINCE THE VIEW WAS WRITTEN rank outside the range the view gives for now (now_range in a window, else ros_range, else the tier). No
    # 14-day window, no game minimum beyond "more than one game" (one game is the game note's job, KR-85), no per-run cap (KR-81).
    by_day = collections.defaultdict(list)
    for n, v in PST.items():
        if n in DUE or v.get("role") == "out" or not v.get("at"):
            continue
        by_day[str(v["at"])[:10]].append(n)
    c802 = []
    for d0, names in by_day.items():
        try:
            d1 = (dt.date.fromisoformat(d0) + dt.timedelta(days=1)).isoformat()
        except ValueError:
            continue
        if not last_d or d1 > last_d:
            continue
        RS = ranks(rows, d1, last_d)
        for n in names:
            v = PST[n]
            rr = [x for x in (v.get("now_range") or v.get("ros_range") or [v.get("tier") or v.get("ros")] * 2) if x in BAND_LIM]
            b = RS.get(n) or {}
            if len(rr) < 2 or not b.get("rank") or (b.get("gp") or 0) < 2:
                continue
            lo, hi = sorted((T2.index(rr[0]), T2.index(rr[-1])))
            tb = tier_of(b["rank"])
            if (tb < lo or tb > hi) and (b.get("gp") or 0) < 5:
                # K824 (Serhat 6 Ara 02:57 / 03:32, Reaves: 3 games #105 on 35% shooting at his usual 38 minutes — "görüş açmaya gerek var mı, bunu
                # maç sonrası yorumu ile söylesek"): the same minutes and the same starting role → only the shooting moved; the game notes say it,
                # no review (from 5 games on it is reviewed anyway)
                gs = [r for r in rows if r["name"] == n and d1 <= r["date"] <= last_d and (r.get("min") or 0) > 0]
                dm = next((d for d in (v.get("deps") or []) if isinstance(d, dict) and d.get("k") == "min"), None)
                st_ = next((d.get("v") for d in (v.get("deps") or []) if isinstance(d, dict) and d.get("k") == "starter"), None)
                pm = ((v.get("proj") or {}).get("min"))
                am = sum(r["min"] for r in gs) / len(gs) if gs else None
                same_min = am is not None and ((dm and dm.get("lo") is not None and dm["lo"] - 2 <= am <= (dm.get("hi") or 99) + 2) or (pm and abs(am - pm) <= 3))
                same_role = st_ is None or sum(1 for r in gs if bool(r.get("starter")) == bool(st_)) >= len(gs) - 0
                if same_min and same_role:
                    continue
            if tb < lo or tb > hi:
                up = tb < lo
                c802.append((-(lo - tb) if up else -(tb - hi), n,
                             f"k802: since the view ({d0}) his {b['gp']} games rank #{b['rank']} ({T2[tb]}), {'above' if up else 'below'} the view's range for now "
                             f"({rr[0]} – {rr[-1]}): if a teammate's absence or a new role explains it, write that window's tier (now_range + window_end); "
                             f"if it is heat or a slump, say which number turns and keep the range"))
    for _, n, why_ in sorted(c802):
        DUE[n] = why_
        pool.add(n)
    # K732 (KR-72 b, 28 Kas): the view's minutes (proj.min) against his last 8 games — 4+ apart, and the last 14 days agree (it lasts) → review
    c732 = []
    for n, v in PST.items():
        pm = (v.get("proj") or {}).get("min")
        if n in DUE or not pm or v.get("role") in ("out", "borrowed") or not (n in owner or PRK.get(n, 999) <= 200 or n in WATCHED):
            continue
        if (v.get("at") or "")[:10] > (today - dt.timedelta(days=7)).isoformat():
            continue
        g = [r for r in by.get(n) or [] if r.get("played", True) and (r.get("min") or 0) > 0 and abs(r.get("margin") or 0) < 25]
        last8 = g[-8:]
        g14 = [r for r in g if r["date"] >= (today - dt.timedelta(days=14)).isoformat()]
        if len(last8) < 6 or len(g14) < 4:
            continue
        m8 = sum(r["min"] for r in last8) / len(last8); m14 = sum(r["min"] for r in g14) / len(g14)
        if abs(m8 - float(pm)) >= 4 and (m14 - float(pm)) * (m8 - float(pm)) > 0 and abs(m14 - float(pm)) >= 3:
            c732.append((n not in owner, -abs(m8 - float(pm)), n, f"k732: the view assumes {float(pm):g} minutes, his last 8 games average {m8:.1f} "
                                                                  f"(last 14 days {m14:.1f}); rewrite the minutes and the tier from them, or say why they return"))
    for _, _, n, why_ in sorted(c732)[:K730_PER_RUN]:
        DUE[n] = why_
        pool.add(n)
    # K692 (Serhat 25 Kas 11:05, Jalen Smith): a view whose return minutes (proj.mate.min_back) are 4+ below his last 5 games with that
    # teammate (blowouts out) → review, old views too (check_takes.check_k500 checked only views written after 22 Nov)
    try:
        import check_takes as CK
        for n, v in PST.items():
            if n in DUE:
                continue
            for lvl, code, msg in CK.check_k500(n, v):
                if code == "k500_min_back":
                    DUE[n] = "k692: " + msg.split(": ", 1)[-1]
                    pool.add(n)
    except Exception as e:                    # the check must never stop the event run
        print("k692 check skipped:", e)
    # K748 (Serhat 29 Kas, Jenkins): role own while the projection hangs on a teammate who is still Out → review, a few a run, rostered first
    try:
        c748 = []
        for n, v in PST.items():
            if n in DUE:
                continue
            for lvl, code, msg in CK.check_k748(n, v, I):
                c748.append((n not in owner, (RK.get(n) or {}).get("rank") or 999, n, "k748: " + msg))
        for _, _, n, why_ in sorted(c748)[:K748_PER_RUN]:
            DUE[n] = why_
            pool.add(n)
    except Exception as e:                    # the check must never stop the event run
        print("k748 check skipped:", e)
    # K712 (Serhat 27 Kas, D. Robinson: chip "OUT · ~Nov 27", Outlook "until Dec 1"): an out player whose view's return is 2+ days from ESPN's
    # current estimate → review (only players that matter: rostered or in the pool), so the card does not show two different dates for long
    for n, v in PST.items():
        if n in DUE or v.get("role") != "out" or not v.get("return") or n not in pool:
            continue
        er = (I.get(n) or {}).get("return")
        try:
            gap = abs((dt.date.fromisoformat(str(v["return"])[:10]) - dt.date.fromisoformat(str(er)[:10])).days) if er else 0
        except ValueError:
            gap = 0
        if gap >= 2:
            DUE[n] = f"k712: the view says back {str(v['return'])[:10]}, ESPN now {str(er)[:10]}: rewrite the return and the window from the newest report"
    # K293 (14 Kas): a long absence of a high-usage teammate the outlook does not speak of → must review ("say whether his role changes")
    LO = long_out(I, PST, by, today)
    for n, v in PST.items():
        rs = [x for x in by.get(n) or [] if (x.get("min") or 0) > 0][-5:]
        if not rs or sum(x["min"] for x in rs) / len(rs) < 18:
            continue
        if star_view(v) or self_hurt(n, v, I):     # K860
            continue
        mm = mate_missing(n, v, rs[-1]["team"], LO)
        if mm:
            DUE.setdefault(n, "outlook: teammate " + ", ".join(f"{p} is out" + (f" to about {dt.date.fromisoformat(r):%b} {int(r[8:10])}" if r else "") for p, r in mm)
                           + ": say how his role, minutes or shots change, or that they do not, and name him")
            pool.add(n)
    # K742 / K750 (Serhat 29 Kas, Turner left with a knee injury after 15 minutes, Ware scored 30, Ware's note never named it): a rotation
    # player newly on the injury report (or worse than last run) → the teammates linked to him are reviewed in the same run: ESPN's report
    # names them, their view / outlook / deps name him, or his view names them. The reason carries the injury, so both notes tell the same night.
    prev_inj = st.get("inj") or {}
    worse = {"Day-To-Day": 1, "Questionable": 1, "Doubtful": 2, "Out": 3, "Suspension": 3}
    for t_, i_ in I.items():
        s_ = (i_ or {}).get("status") or ""
        newer = worse.get(s_, 0) > worse.get(prev_inj.get(t_, ""), 0)
        blurb = (i_ or {}).get("short", "").strip() != PREV_INJT.get(t_, (i_ or {}).get("short", "").strip())       # a new ESPN blurb on him since last run
        if not by.get(t_) or not worse.get(s_) or not (newer or blurb):
            continue
        # K860 (Serhat 18 Ara: Green questionable for one game → a forced note on Curry): a one-game Day-To-Day / Questionable tag is no
        # teammate story; only Doubtful / Out / Suspension, or 2+ team games missed in a row
        lastp = max((x["date"] for x in by[t_] if (x.get("min") or 0) > 0), default="")
        miss = sum(1 for d in team_dates.get(by[t_][-1]["team"], ()) if d > lastp)
        if worse.get(s_, 0) < 2 and miss < 2:
            continue
        rs_ = [x for x in by[t_] if (x.get("min") or 0) > 0][-10:]
        if not rs_ or sum(x["min"] for x in rs_) / len(rs_) < MATE_HURT_MPG:
            continue
        team_ = by[t_][-1]["team"]
        lt = [w for w in t_.split() if w.rstrip(".") not in ("Jr", "Sr", "II", "III", "IV")][-1]
        txt_t = " ".join(str((i_ or {}).get(k) or "") for k in ("short", "long")) + " " + str((PST.get(t_) or {}).get("outlook") or "")
        when = f", ESPN back ~{dt.date.fromisoformat(i_['return'][:10]):%b} {int(i_['return'][8:10])}" if (i_ or {}).get("return") else ""
        for n, v in PST.items():
            if n == t_ or n in DUE or not by.get(n) or by[n][-1]["team"] != team_:
                continue
            ln = [w for w in n.split() if w.rstrip(".") not in ("Jr", "Sr", "II", "III", "IV")][-1]
            # K860: the link is the player's role (deps / proj.mate / a window naming him), not a passing mention in the outlook — an outlook
            # line "X's absence has not changed his minutes" made every new tag on X force another note (Curry / Green loop)
            dep_txt = json.dumps(v.get("deps") or []) + " " + json.dumps((v.get("proj") or {}).get("mate") or {}) + " " + str(v.get("window") or "")
            if self_hurt(n, v, I) or (star_view(v) and lt not in dep_txt):
                continue
            mine = dep_txt
            if (newer and (lt in mine or ln in txt_t)) or (blurb and ln in " ".join(str((i_ or {}).get(k) or "") for k in ("short", "long"))):
                DUE[n] = (f"teammate {t_} hurt ({s_}{when}): say how {n}'s minutes and role change while he is out and name him; "
                          f"{t_}'s own note this run says the same")
                pool.add(n)
    # 4 Kas (Serhat: Dan / BBM / Yahoo karşılaştırması): an outside source newer than our view that covers a player we have
    # no view of, or sits 2+ tiers away from ours, makes a must review (once: after the review our view is newer than the source)
    for n, why_ in (expert_due(PST, by, today).items() if EXPERT_TRIGGER else []):   # 5 Kas (Serhat): BBM / Dan sadece kontrol, girdi değil
        DUE.setdefault(n, why_)
        pool.add(n)
    # OD3: görüşü hiç olmayan (dönen / rolü sıçrayan) bayatlamış görüşten önce gelir
    # K197 / K200 (9 Kas): sıra = dönemi biten → görüşü hiç olmayan → eski ölçek (v10) → eski kural (en eski rv önce) → bayat.
    # Eskiden eski kural görüşü olmayandan önce geliyordu: v12'de 335 görüş eski kuraldaydı, günde 20 review ile görüşsüz oyuncu sıra bulamıyordu.
    # Serhat 15 Kas 22:26 (KR-32, v13): after a major rule change everyone is rewritten, those who played last night first
    played_last = {r["name"] for r in rows if r["date"] == last_d and (r.get("min") or 0) > 0}
    prio = lambda n: (0 if n in DUE else 1 if not PST.get(n) else 2 if n in OLD_SCALE else 3 if old_rules(n) else 4,
                      (PST.get(n) or {}).get("rv") or 0, n not in played_last, n not in PILOT, n not in owner, (RK.get(n) or {}).get("rank", 999))
    # K536: a due player who also has a game event this run gets no review; the game note refreshes his view and Outlook
    for e in ev:
        if e.get("kind") == "game" and e["player"] in DUE:
            e["must"] = True
            e["why"] = list(e.get("why") or []) + [f"{DUE[e['player']]}: refresh the view and Outlook with this note; no separate review (K536)"]
    rev = []
    if BASELINE or REFRESH:            # 3 Kas: fresh start, one review per covered player, no game / injury events (the review covers them)
        ev = []
        in_ev = set()
    if REWRITE:
        names = sorted(pool, key=prio) if REWRITE == "all" else [x.strip() for x in REWRITE.split(",") if x.strip()]
        ev = [{"id": f"review:{n}:{today.isoformat()}:v{RV}od", "kind": "review", "must": True, "date": today.isoformat(), "player": n,
               "team": team_of(n), "why": ["rewrite: rules 10–12 + new player-file data (6 Kas)"], "ctx": ctx(n)}
              for n in names if by.get(n) or n in owner or n in RET or n in ros]
        rev, in_ev = [], set()
        pool = set()
    for n in sorted(pool, key=prio):
        if REFRESH:   # 5 Kas: kadrodaki ama bu sezon hiç oynamamış (sakat) oyuncu da yazılır
            if not (by.get(n) or n in owner or n in RET) or not (not PST.get(n) or old_rules(n)):
                continue
            rev.append({"id": f"review:{n}:{today.isoformat()}:v{RV}", "kind": "review", "must": True, "date": today.isoformat(), "player": n,
                        "team": by[n][-1]["team"] if by.get(n) else (ros.get(n) or {}).get("team", ""), "why": ["no view yet" if not PST.get(n) else f"rules v{RV} (view written under v{PST[n].get('rv') or 0})"],
                        "ctx": ctx(n)})
            continue
        if BASELINE:
            if not by.get(n):
                continue
            rev.append({"id": f"review:{n}:{today.isoformat()}:base", "kind": "review", "must": True, "date": today.isoformat(), "player": n,
                        "team": by[n][-1]["team"], "why": ["baseline: fresh view for every covered player"], "ctx": ctx(n)})
            continue
        reason = DUE.get(n) or (f"rules v{RV} (view written under v{PST[n].get('rv') or 0})" if old_rules(n) else
                                "no view yet" if not PST.get(n) else f"view from {PST[n].get('at', '')[:10]}" if stale(n) else
                                "no outlook text yet (F100)" if n in owner and not PST[n].get("outlook") else None)
        no_ol = reason == "no outlook text yet (F100)"     # K294 (14 Kas, Davion Mitchell): a game note that leaves the view alone must not keep the outlook empty for ever
        if not reason or (n in in_ev and not no_ol) or not (by.get(n) or n in RET or n in OLD_SCALE):
            continue
        # K262 (Serhat 10 Kas, John Collins): a note written in the last 24 hours under the current rules already brings the
        # view up to date; a rules rewrite / weekly review 40 minutes after the game note only repeats it without the game
        # K538 (Serhat 22 Kas 12:41, J. Williams / C. Wallace, out to March: "no update since surgery" every week): a player out 4+ weeks
        # with no ESPN news since his view gets no weekly review — the view stands until news, a date change or his return
        li = I.get(n) or {}
        if (PST.get(n) and not old_rules(n) and n not in OLD_SCALE and not no_ol and li.get("status") == "Out"
                and (li.get("return") or "")[:10] > today.isoformat()   # K900 (Serhat 28 Ara, Holmgren): every future return, not only 4+ weeks out
                and (li.get("date") or "")[:10] <= (PST[n].get("at") or "")[:10] and (li.get("return") or "")[:10] == ((PST[n].get("return") or "")[:10] or (li.get("return") or "")[:10])):
            continue
        # K900 (Serhat 28 Ara 23:44, Holmgren: weekly reviews on Dec 26, 27 and 28 with the same text): age alone (view / outlook date)
        # never queues a review for a player who got one in the last 3 days
        if (str(reason).startswith(("view from", "outlook: outlook from"))
                and any(x.get("kind") == "review" and (x.get("at") or "") >= (dt.datetime.utcnow() - dt.timedelta(days=3)).strftime("%Y-%m-%dT%H:%M") for x in adv.get(n, []))):
            continue
        recent = any((x.get("rv") or 0) >= RV and (x.get("at") or "") >= (dt.datetime.utcnow() - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M") for x in adv.get(n, []))
        if n not in DUE and not no_ol and recent:
            continue
        # K754 (Serhat 30 Kas 12:30, şef analizi: 30 review'ın 14'ü sırası 250–370 boştaki oyunculara — Dieng, Sims, Nance, Kent, Maluach…):
        # a review is written only for a rostered player, one inside the projection's Top 200 or one Serhat watches; a
        # no-outlook first view (F100) is still written so the card is never empty
        if not no_ol and not (PRK.get(n, 999) <= 200 or n in WATCHED or str(DUE.get(n) or "").startswith(("k802", "k733", "window over", "k879", "k894", "k924", "k927"))):   # KR-82: not ownership; K802: the form is the reason
            continue
        # K536 (Serhat 22 Kas 12:35, Queta / Herro): a due view whose player got a game note in the last 24 hours is refreshed
        # without a note — the game note already told the game; the review rewrites only the view and the Outlook
        quiet = n in DUE and any(x.get("kind") == "game" and (x.get("at") or "") >= (dt.datetime.utcnow() - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M") for x in adv.get(n, []))
        eid = f"review:{n}:{today.isoformat()}" + (":due" if n in DUE else f":v{RV}" if old_rules(n) else "")   # F41: a rules rewrite is a new event
        if eid in done:
            continue
        rev.append({"id": eid, "kind": "review", "date": today.isoformat(), "player": n, "team": team_of(n),
                    **({"must": True} if n in DUE else {}), **({"no_note": True} if quiet else {}),
                    "why": [reason] + (["game note in the last 24 hours: refresh the view and Outlook only, write no note (K536)"] if quiet else []), "ctx": ctx(n)})
        if len(rev) >= rmax:
            break
    ev += rev
    if BASELINE or REFRESH:
        ev = rev
    if REWRITE:
        for e in ev:
            team_ctx(e["team"])

    # groups: players of the same team whose minutes rose with the same teammate(s) out (one shared team note)
    groups = {}
    for e in ev:
        if e["kind"] != "game":
            continue
        out = sorted(w["teammate"] for w in e["ctx"]["with_without"] if w["without"] - w["with"] >= 4
                     and (I.get(w["teammate"]) or {}).get("status") in ("Out", "Day-To-Day", "Suspension"))
        if out:
            groups.setdefault((e["team"], tuple(out)), []).append(e["player"])
    grp = [{"id": f"team:{t}:{last}:" + "+".join(last_name(x) for x in o), "team": t, "absent": list(o), "players": p}
           for (t, o), p in groups.items() if len(p) >= 2]

    # KR-64 (Serhat 27 Kas 22:01, kota: 17–23 Kas'ta aynı gün aynı oyuncuya 330 fazladan yazı): a player with a game note and other events
    # in the same run gets ONE event — the game note — carrying the others ("fold": their id, kind, why); one call answers all of them and
    # updates the view / outlook once. The folded ids count as done when the game note is written (state "folded").
    # K785 (LaVine 2 Ara: the watch note was written at 10:55, the due review that refreshes the Outlook after "listed out" waited for a
    # later run): with no game note the host is the player's injury / status / review event, so one call answers all and the Outlook
    # is refreshed in the same note
    ev = fold_events(ev, FOLD)
    # KR-70: a quiet game note goes unless something rides on it
    RIDE = ("outlook", "k6", "k7", "rules v", "on Watch")
    # K753 (Nurkić's view kept "questionable to make his season debut" two games after it): a review held back because the player has a game
    # note (in_ev) rides on that note — a quiet note of a player with a due view is kept, else the due review is lost with it
    ev = [e for e in ev if not (e.get("kind") == "game" and e.get("quiet") and not e.get("fold") and e["player"] not in DUE
                                and not any(str(w).startswith(RIDE) for w in (e.get("why") or [])))]
    # K754 (Serhat 30 Kas 12:30: 81 game notes, 27 of them free agents ranked past 150 — Lovering 13 min, Ejiofor 21, Mashack 19 …):
    # a free agent outside the projection's Top 150 gets a game note only for a real role that night (30+ minutes) or when Serhat watches him
    def game_min(e):
        return next((r.get("min") or 0 for r in by.get(e["player"], []) if r["date"] == e.get("date")), 0)
    # K801 (Serhat 3 Ara 21:49, Wagler 29 min / Bones 25 min: picked as KR-63 real changes, then dropped here): the 30-minute bar is for
    # ordinary nights only; a real change (into the starting five, a minutes jump to 20+, a 20+ minute run, a return) keeps its note
    ev = [e for e in ev if not (e.get("kind") == "game" and e["player"] not in WATCHED   # KR-82: ownership in our league no longer matters
                                and PRK.get(e["player"], 999) > 150 and game_min(e) < 30 and not e.get("fa_change"))]
    st["folded"] = {k: v for k, v in FOLD.items() if k.rsplit(":", 1)[-1] >= (today - dt.timedelta(days=21)).isoformat()}

    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # compact (Claude reads this file: fewer tokens); one team / group / event per line
    J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    tms = {t: teams[t] for t in sorted({e["team"] for e in ev}) if t in teams}
    out_p = OUT
    if REWRITE:   # yeniden yazım girdisi canlı events.json'u ve durum dosyasını bozmaz
        out_p = os.path.join(LAB_DIR, "rewrite_od", "events.json")
        os.makedirs(os.path.dirname(out_p), exist_ok=True)
    with open(out_p, "w", encoding="utf-8") as f:
        f.write('{"updated":%s,"rules":%d,"pilot":%s,"last_night":%s,"value_tiers":%s,\n"teams":{%s},\n"groups":[%s],\n"events":[%s]}\n' % (
            J(now), RV, J(sorted(PILOT)), J(last), J(HTIERS), ",\n".join(J(t) + ":" + J(v) for t, v in tms.items()),
            ",\n".join(J(g) for g in grp), ",\n".join(J(e) for e in ev)))

    if REWRITE:
        print("yeniden yazım olayları:", len(ev), "→", out_p)
        return
    # lab (F: değerlendirme laboratuvarı): one frozen context per ISO week for a fixed, stratified player set
    if "--snapshot" in sys.argv or not any(f.startswith("snap_" + today.isocalendar()[0].__str__() + "W" + f"{today.isocalendar()[1]:02d}")
                                           for f in (os.listdir(LAB_DIR) if os.path.isdir(LAB_DIR) else [])):
        try:
            lab_snapshot(today, last, PILOT, PST, owner, RK, fa_rank, by, ctx, teams, team_ctx, RV)
        except Exception as ex:   # never stop the pipeline
            print("lab snapshot atlandı:", ex)

    json.dump({"updated": now, "players": OST}, open(OUTLOOK_F, "w", encoding="utf-8"), ensure_ascii=False, indent=1)   # F100
    st["inj"] = {i["name"]: i.get("status", "") for i in inj}
    st["team"] = {n: v.get("team") for n, v in ros.items()}
    st["picked"] = picked
    json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if SHIFTED:                                   # K745: write the moved return dates into the views (only those fields changed)
        full = load(STATE_F, {})
        for n, (old, new) in SHIFTED.items():
            if n in (full.get("players") or {}):
                apply_return_shift(full["players"][n], old, new, today)
        json.dump(full, open(STATE_F, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("dönüş tarihi kendiliğinden güncellendi (K745):", ", ".join(f"{n} {o[5:]}→{w[5:]}" for n, (o, w) in SHIFTED.items()))
    print("olaylar:", len(ev), "·", ", ".join(f"{k}={sum(1 for e in ev if e['kind'] == k)}" for k in ("game", "injury", "trade", "review")),
          "· gruplar:", len(grp), f"· dönemi biten: {len(DUE)} · pilot {len(PILOT)} oyuncu · kural v{RV} (eski kuralla yazılmış görüş: {sum(1 for n in PST if (PST[n].get('rv') or 0) < RV)}, bu tur: {sum(1 for e in rev if e['id'].endswith(f':v{RV}'))})")


if __name__ == "__main__":
    main()
