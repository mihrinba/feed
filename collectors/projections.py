"""F32 / F102: oyuncu projeksiyonu — yapay zekâsız hesap; her oyuncunun ayarını Claude yorum yazarken koyar. Gereksinimler: docs/projeksiyon.md.

Tek fonksiyon (`project`), sürüm ayarları `config/projeksiyon.json` (etkin sürüm tek satır; `--version v1` ile başka sürüm). Hafta ve sezon sonu
aynı hesabın iki tarih aralığıdır:

  oran     = dakika başı üretim. Sayma oranları (ribaund, asist, top çalma, blok, top kaybı, şut hacmi: 2'lik / 3'lük / serbest atış denemesi)
             pencerelerin (sezon / 14 gün / 7 gün) ağırlıklı ortalaması; ağırlık görüşteki `proj.w`. Sonra geçmiş sezonlara ÇEKİLİR (her kategori
             kendi gücüyle, `k_min` dakika): rol aynıysa kullanım oynamaz. Claude `w.prev`'i 0 yazdıysa (rol değişti) hacim / sayma çekilmez.
             Yüzdeler (2P, 3P, FT) bu sezonun isabet / denemesi + kariyer (son iki sezon) `k_att` deneme: 5 yıldır %90 atan, 40 atışta %78 ise
             ~%88. FG% ayrı tahmin edilmez: 2'lik ve 3'lük denemelerin dağılımından çıkar (3'lük atmaya başlayan uzunun FG'si düşer).
             Sayı = 2 × 2'lik isabet + 3 × 3'lük isabet + serbest atış isabeti. `proj.prior_off` (["ft"], ["p2"], ["p3"], ["vol"], ["all"]) çekmeyi kapatır.
  dakika   = maç maç: `proj.min` (olağan), `proj.ramp` ([18, 22, 26]: oynayacağı ilk maçlar), `proj.mate` ({"p", "min_out", "min_back"}: o takım
             arkadaşı yokken / dönünce; dönüş tarihi sakatlık verisinden), `proj.mate2` ({"p", "min_back"}: ikinci arkadaş da dönünce; K834c).
  maç      = takvim − sakat günler (görüşteki `return`, yoksa ESPN) − B2B dinlenmesi; kalan her maç bir OLASILIKLA sayılır: day-to-day kararı
             (`proj.dtd` {"call": probable / questionable / doubtful / out, "games": n}; Claude yazmadıysa ESPN day-to-day → ilk maç `dtd.default`),
             sık kısa yokluk (`proj.gp_rate`, yoksa son iki sezonun ≤ 10 maçlık yokluklarından). Beklenen maç kesirlidir (4 → 3,4).
  hafta    = Σ maç (olasılık × dakika × oran).   sezon sonu = olağan dakika × oran × beklenen kalan maç → maç başı değer ve sıra.

Çıktı: data/nba/<sezon>/proj_week.json = {"updated", "today", "pv", "weeks": {"cur", "next"}, "players": {isim: {"cur", "next", "ros", "w", "src",
  "why", "min", "b2b", "gp_rate", "adj", "shot"}}};  hafta = {"week", "from", "g" (beklenen), "g_sched", "drop", "days": [[tarih, olasılık, dakika]],
  "pg" (beklenen maç başına), "tot"};  ros = {"min", "g", "pg", "v", "rank", "rank_tot"};  adj = {"ft": [bu sezon, projeksiyon], ...} (çekmenin etkisi).
Hafta başlamadan önceki son projeksiyon `proj_hist/W<n>.json`'da saklanır (hafta başlayınca dokunulmaz); hafta bitince `tools/proj_eval.py` ölçer."""
import argparse, collections, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, ROOT)
from collectors import avail as AV  # noqa: E402
from seasons import BOX, LEAGUE, NBA, NBA_SEASON, PREV_NBA, RAW, prev_season, PREV  # noqa: E402

OUT = os.path.join(NBA_SEASON, "proj_week.json")
HIST = os.path.join(NBA_SEASON, "proj_hist")
CFG = os.path.join(ROOT, "config", "projeksiyon.json")
CNT = ["reb", "ast", "stl", "blk", "tov"]                 # sayma oranları
VOL = ["fga2", "tpa", "fta"]                              # şut hacmi (kullanım)
K = ["pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta"]
CATS = ["fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov"]
DEF_W = {"season": .5, "l14": .3, "l7": .2, "prev": 0.0}
DTD_CALLS = ("probable", "questionable", "doubtful", "out")


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def params(version=None):
    c = load(CFG, {})
    v = version or c.get("active") or "v1"
    return v, c["versions"][v]


def ymd(s):
    return dt.date(int(s[:4]), int(s[4:6]), int(s[6:8])) if "-" not in s else dt.date.fromisoformat(s[:10])


HZ = 4   # weeks ahead projected (next … next4); Serhat 19 Kas 21:29: Matchups shows further than two weeks

def calendar():
    from weeks import Calendar   # K575: Yahoo's two-week matchups (settings.json → long_weeks)
    c = Calendar.from_settings(load(os.path.join(LEAGUE, "settings.json"), {}))
    return (lambda d: max(1, c.week_of(d))), c.week_range


def read_box(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []


def agg(rows):
    """Oynanan maçların toplamı: dakika, maç, sayma + şut (2'lik / 3'lük / serbest atış ayrı)."""
    t = collections.Counter()
    for r in rows:
        t["min"] += r["min"]; t["gp"] += 1
        for k in CNT + ["fgm", "fga", "tpm", "ftm", "fta"]:
            t[k] += r.get(k) or 0
        t["tpa"] += r.get("tpa") or 0
    t["fga2"], t["fgm2"] = t["fga"] - t["tpa"], t["fgm"] - t["tpm"]
    return t


def short_absences(rows, lim, tdays):
    """Sık maç kaçıranlar: oynadığı iki maç arasında takımının oynadığı ama onun oynamadığı maçlar; ≤ lim maçlık yoklukların toplamı
    (daha uzun sakatlık sayılmaz; kutu skorunda sakat oyuncunun satırı olmayabilir, o yüzden takımın maç günlerinden sayılır). → (oynadığı, kaçırdığı)"""
    pl = sorted((r for r in rows if r.get("played") and (r.get("min") or 0) > 0), key=lambda r: r["date"])
    miss = 0
    for a, b in zip(pl, pl[1:]):
        if a["team"] != b["team"]:
            continue
        gap = sum(1 for d in tdays[a["team"]] if a["date"] < d < b["date"])
        if 0 < gap <= lim:
            miss += gap
    return len(pl), miss


def facts_b2b(rows, team_games):
    """Takımının arka arkaya gün maçlarında ilkini oynadıysa ikincisini kaç kez kaçırdı (dinlendi).
    K383 (Serhat 16 Kas): ikinciyi kaçırıp takımın sonraki maçını da kaçırdıysa o bir sakatlıktır, dinlenme değil: o B2B sayılmaz.
    Takımın sonraki maçı henüz yoksa (en son B2B) ve ikinciyi kaçırdıysa dinlenme sayılır."""
    played = {r["date"] for r in rows}
    days = sorted(team_games)
    pairs = rested = 0
    for i, (a, b) in enumerate(zip(days, days[1:])):
        if (ymd(b) - ymd(a)).days == 1 and a in played:
            nxt = days[i + 2] if i + 2 < len(days) else None
            if b not in played and nxt is not None and nxt not in played:
                continue
            pairs += 1
            rested += b not in played
    return pairs, rested


_PRIOR = {}


def priors(P):
    """Geçmiş sezonlar (son iki; ağırlık `prior_seasons`): oyuncu → toplamlar + kısa yokluklar. Sezon başına bir kez okunur."""
    key = tuple(P.get("prior_seasons") or [1.0])
    if key in _PRIOR:
        return _PRIOR[key]
    out = collections.defaultdict(lambda: {"t": collections.Counter(), "gp": 0.0, "miss": 0.0, "ns": 0, "ss": []})
    s = PREV
    for wt in key:
        rows = read_box(os.path.join(NBA, s, "box.jsonl"))
        by, td = collections.defaultdict(list), collections.defaultdict(set)
        for r in rows:
            by[r["name"]].append(r); td[r["team"]].add(r["date"])
        for n, rs in by.items():
            a = agg([r for r in rs if r.get("played") and (r.get("min") or 0) > 0])
            for k, v in a.items():
                out[n]["t"][k] += wt * v
            out[n]["ns"] += 1 if a.get("gp", 0) >= 10 else 0     # KR-33: seasons he played (the young rule)
            if a.get("min"):
                out[n]["ss"].append((wt, a))                     # K378: each season apart (its minutes per game decide how much it says)
            gp, miss = short_absences(rs, P.get("short_absence", 3), td)
            out[n]["gp"] += wt * gp; out[n]["miss"] += wt * miss
            # K383: past seasons' back-to-backs (each team stint against that team's games in it)
            pl = [r for r in rs if r.get("played") and (r.get("min") or 0) > 0]
            for t in {r["team"] for r in pl}:
                st = [r for r in pl if r["team"] == t]
                lo, hi = min(r["date"] for r in st), max(r["date"] for r in st)
                bp, br = facts_b2b(st, [d for d in td[t] if lo <= d <= hi])
                out[n]["b2b_p"] = out[n].get("b2b_p", 0.0) + wt * bp; out[n]["b2b_r"] = out[n].get("b2b_r", 0.0) + wt * br
        s = prev_season(s)
    _PRIOR[key] = out
    return out


LGPCT = {}
_PRE = {}


def PRENBA(name):
    """F215: his college season translated (collectors/prenba.translated), or None. The file is read once."""
    if "d" not in _PRE:
        try:
            import importlib.util as iu
            sp = iu.spec_from_file_location("prenba", os.path.join(os.path.dirname(os.path.abspath(__file__)), "prenba.py")); prenba = iu.module_from_spec(sp); sp.loader.exec_module(prenba)
            _PRE["d"] = json.load(open(prenba.OUT, encoding="utf-8")) if os.path.exists(prenba.OUT) else {}
            _PRE["f"] = prenba.translated
        except Exception:
            _PRE["d"], _PRE["f"] = {}, None
    return _PRE["f"](name, _PRE["d"]) if _PRE.get("f") else None
LGPOS = {}      # KR-33 / BBM check (16 Kas, Boozer TOV): a player with no past seasons is pulled toward his position's league rate per minute
POSOF = {}


def simple_rates(rows, pri, P, pj):
    """KR-33 (Serhat 16 Kas): one rule for everyone. Rate = (this period's count + past rate × k) ÷ (this period's minutes + k), k the
    category's constant (k_min). This period = the season, or the games since a written event (proj.trust.since: a trade, a teammate's injury
    that changed his role…); the season's games before it join the past. The balance moves only with a written reason, per category
    (proj.trust = {cats, since, now: k multiplier < 1 = trust this period more, why}); young players (1–2 past seasons) are pulled less."""
    tr = pj.get("trust") or {}
    since = tr.get("since") if tr.get("why") else None
    new = [r for r in rows if not since or r["date"] >= since] or rows
    old = [r for r in rows if since and r["date"] < since and r not in new]
    A, S = agg(new), agg(rows)
    PT = collections.Counter(pri["t"]) if pri else collections.Counter()
    PTp = collections.Counter(PT)        # the percentages keep their own prior (career / league average, K318): shooting does not depend on the role's minutes
    rel = 1.0
    if pri and pri.get("ss") and A["gp"]:
        # K378 (Serhat 16 Kas 21:00, Paul Reed: 10–14 garbage-time minutes a night gave 3 steals per 36): a past season counts as much as its
        # minutes per game resemble this season's (min(1, then ÷ now)); the pull's strength k shrinks with that resemblance and never exceeds
        # the minutes actually in the past (250 past minutes are not worth 700)
        mpg = A["min"] / A["gp"]
        PT = collections.Counter(); wsum = fsum = 0.0
        for wt, a in pri["ss"]:
            f = min(1.0, (a["min"] / max(a["gp"], 1)) / mpg) if mpg else 1.0
            for x in CNT + VOL + ["min"]:
                PT[x] += wt * f * a.get(x, 0)
            wsum += wt * a["min"]; fsum += wt * f * a["min"]
        rel = fsum / wsum if wsum else 1.0
    if old:
        PT.update(agg(old))
    ns = (pri or {}).get("ns", 0)
    young = (P.get("young") or {}).get(str(ns), 1.0) if pri else 1.0
    cats = set(tr.get("cats") or []) if tr.get("why") else set()
    nowm = float(tr.get("now") or 1.0) if tr.get("why") else 1.0
    off = set(pj.get("prior_off") or [])          # kept: a pull switched off with its reason (hand injury → FT, a new shot profile → p3 / vol)
    rate, adj = {}, {}
    rookie_k = 1.0
    if (pri or {}).get("t", {}).get("min", 0) < 200 and not old:      # no past (a rookie): his position's league rate, pulled less (young "0")
        L = LGPOS.get(POSOF.get(rows[-1]["name"], "")) if rows else None
        C = PRENBA(rows[-1]["name"]) if rows and not P.get("prenba_off") else None
        if C:   # F215 (Serhat 25 Kas): his last college season, translated to the NBA (collectors/prenba.py), instead of his position's average
            # K798 (Serhat 3 Ara 19:11, Lendeborg "çok geldi bana"): the translated college line is kind — 2s and FT too high, turnovers too low
            # (Lendeborg, Boozer, Queen, Wilson, Jakucionis); "rookie" in the version: {"p2": −x, "ft": −x, "tov": ×m, "k_after": [games, ×k]}
            RK = P.get("rookie") or {}
            PT = collections.Counter({x: C["rate"][x] * 1000 * (RK.get("tov", 1.0) if x == "tov" else 1.0) for x in CNT + VOL}); PT["min"] = 1000
            for p, (mk, at) in {"p2": ("fgm2", "fga2"), "p3": ("tpm", "tpa"), "ft": ("ftm", "fta")}.items():
                if p in C["pct"]:
                    PTp[mk], PTp[at] = max(0.0, C["pct"][p] + RK.get(p, 0.0)) * 100, 100
            young = (P.get("young") or {}).get("0", 1.0)
            ka = RK.get("k_after")
            if ka and A["gp"] >= ka[0]:   # his own NBA games now say more than the college season
                young *= ka[1]; rookie_k = ka[1]
        elif L and L["min"]:
            PT = collections.Counter({x: L[x] / L["min"] * 1000 for x in CNT + VOL}); PT["min"] = 1000
            young = (P.get("young") or {}).get("0", 1.0)
    for x in CNT + VOL:
        k = 0 if ("all" in off or (x in VOL and "vol" in off)) else P["k_min"][x] * young * rel * (nowm if (not cats or x in cats or (x in VOL and "vol" in cats)) else 1.0)
        k = min(k, PT["min"])
        if PT["min"] > 0 and k > 0:   # a past too short to say anything is not a prior
            rate[x] = (A[x] + (PT[x] / PT["min"]) * k) / (A["min"] + k)
        else:
            rate[x] = A[x] / A["min"] if A["min"] else 0
    pct = {}
    for p, (mk, at) in {"p2": ("fgm2", "fga2"), "p3": ("tpm", "tpa"), "ft": ("ftm", "fta")}.items():
        now = S[mk] / S[at] if S[at] else None
        k = P["k_att"][p] * (nowm if p in cats else 1.0) * rookie_k
        if p in off or "all" in off:
            pct[p] = now or 0
        elif PTp[at] >= 30 and PTp[mk]:
            pct[p] = (S[mk] + k * PTp[mk] / PTp[at]) / (S[at] + k)
        elif LGPCT.get(p):
            pct[p] = (S[mk] + k * LGPCT[p]) / (S[at] + k)
        else:
            pct[p] = now or 0
        if now is not None and S[at] >= 10 and abs(pct[p] - now) >= .02:
            adj[p] = [round(now, 3), round(pct[p], 3)]
    return rate, pct, A["min"] / max(A["gp"], 1), adj


def player_rates(rows, w, pri, P, pj, src):
    """Dakika başı oranlar + yüzdeler (çekilmiş) ve çekmenin etkisi. → (rate{reb.. fga2,tpa,fta}, pct{p2,p3,ft}, pencere dakikası, adj)"""
    if P.get("simple"):
        return simple_rates(rows, pri, P, pj)
    last = ymd(rows[-1]["date"])
    win = {"season": rows, "l14": [r for r in rows if (last - ymd(r["date"])).days < 14], "l7": [r for r in rows if (last - ymd(r["date"])).days < 7]}
    S = agg(rows)
    R, M, ws = collections.Counter(), 0.0, 0.0
    PT = pri["t"] if pri else None
    use_prev = P.get("prev_window") and PT and PT["min"] > 0
    for k, wt in w.items():
        if wt <= 0:
            continue
        if k == "prev":
            if not use_prev:
                continue
            a = PT
        else:
            if not win[k]:
                continue
            a = agg(win[k])
        if not a["min"]:
            continue
        for x in CNT + VOL + ["fgm2", "tpm", "ftm"]:
            R[x] += wt * a[x] / a["min"]
        M += wt * a["min"] / a["gp"]
        ws += wt
    if not ws:
        return None
    rate = {x: R[x] / ws for x in CNT + VOL}
    raw_pct = {"p2": (R["fgm2"] / R["fga2"]) if R["fga2"] else 0, "p3": (R["tpm"] / R["tpa"]) if R["tpa"] else 0, "ft": (R["ftm"] / R["fta"]) if R["fta"] else 0}
    adj = {}
    if not P.get("shrink"):
        return rate, raw_pct, M / ws, adj
    off = set(pj.get("prior_off") or [])
    allp = "all" in off
    # sayma + hacim: geçmiş sezonun dakika başı oranına, k_min dakika gücüyle; Claude `prev` ağırlığını 0 yazdıysa (rol değişti) çekilmez
    mult = 1.0 if src != "claude" else min(2.0, float(w.get("prev") or 0) / (P.get("prev_nominal") or .25))
    if PT and PT["min"] > 200 and not allp:
        for x in CNT + VOL:
            if x in VOL and "vol" in off:
                continue
            k = P["k_min"][x] * mult
            if k > 0:
                rate[x] = (rate[x] * S["min"] + (PT[x] / PT["min"]) * k) / (S["min"] + k)
    # yüzdeler: bu sezonun isabet / denemesi + kariyer × k_att deneme
    pct = {}
    for p, (mk, at) in {"p2": ("fgm2", "fga2"), "p3": ("tpm", "tpa"), "ft": ("ftm", "fta")}.items():
        now = S[mk] / S[at] if S[at] else None
        if PT and PT[at] >= 30 and p not in off and not allp:
            k = P["k_att"][p]
            pct[p] = (S[mk] + k * PT[mk] / PT[at]) / (S[at] + k)
        elif LGPCT.get(p) and p not in off and not allp:
            # K318 (Serhat 15 Kas, Allen vs Meleek Thomas): a rookie / no-history player was not pulled at all — his hot shooting stood as it was
            # while a veteran's was pulled to his career. Now the league average is his prior, with the same strength.
            k = P["k_att"][p]
            pct[p] = (S[mk] + k * LGPCT[p]) / (S[at] + k)
        else:
            pct[p] = raw_pct[p] if raw_pct[p] else (now or 0)
        if now is not None and S[at] >= 10 and abs(pct[p] - now) >= .02:
            adj[p] = [round(now, 3), round(pct[p], 3)]
    return rate, pct, M / ws, adj


def usg_boost(L, u):
    """Serhat 15 Kas (Powell / Wilson): while a high-usage teammate is out the player takes more shots — shot volume (and the points from it) × u."""
    if not u or abs(u - 1) < 1e-6:
        return L
    return {**L, **{x: L[x] * u for x in ("pts", "tpm", "fgm", "fga", "ftm", "fta")}}


def mate_usg(box, mate, team):
    """Shot-volume factor while `mate` is out: Claude's proj.mate.usg, else half of a proportional share-out of his shots
    (1 + ½ · M / (T − M); M = his FGA a game, T = the team's) — the other half goes to whoever takes his minutes."""
    if mate.get("usg"):
        return float(mate["usg"])
    mr = [r for r in box if r["name"] == mate["p"] and r.get("played") and (r.get("min") or 0) > 0]
    tr = [r for r in box if r["team"] == team]
    if len(mr) < 3 or not tr:
        return 1.0
    M = sum(r["fga"] or 0 for r in mr) / len(mr)
    T = sum(r["fga"] or 0 for r in tr) / max(1, len({r["gid"] for r in tr}))
    return round(min(1.2, 1 + .5 * M / max(1, T - M)), 3) if T > M else 1.0


def mate_present(rows, mrows, team, w):
    """K902: the weighted share (the rate windows' weights: season / l14 / l7; last season counts as with him) of the player's games
    in which the teammate also played for the same team."""
    if not rows:
        return 1.0
    with_ = {r["date"] for r in mrows if r.get("team") == team}
    last = ymd(rows[-1]["date"])
    win = {"season": rows, "l14": [r for r in rows if (last - ymd(r["date"])).days < 14], "l7": [r for r in rows if (last - ymd(r["date"])).days < 7]}
    num = den = 0.0
    for k, wt in (w or {}).items():
        if wt <= 0:
            continue
        if k == "prev":
            num += wt; den += wt
            continue
        L = win.get(k) or []
        if not L:
            continue
        num += wt * sum(1 for r in L if r["date"] in with_) / len(L); den += wt
    return num / den if den else 1.0


def line(rate, pct, mins):
    """Bir maçın beklenen satırı (dakika × oran); FG şut dağılımından."""
    fga2, tpa, fta = rate["fga2"] * mins, rate["tpa"] * mins, rate["fta"] * mins
    fgm2, tpm, ftm = fga2 * pct["p2"], tpa * pct["p3"], fta * pct["ft"]
    return {"pts": 2 * fgm2 + 3 * tpm + ftm, "reb": rate["reb"] * mins, "ast": rate["ast"] * mins, "stl": rate["stl"] * mins, "blk": rate["blk"] * mins,
            "tpm": tpm, "tov": rate["tov"] * mins, "fgm": fgm2 + tpm, "fga": fga2 + tpa, "ftm": ftm, "fta": fta}


CALL_RE = re.compile(r"\b(questionable|doubtful|probable|available|game-time decision|out)\b", re.I)


def inj_call(i):
    """ESPN injury entry → today's call: out / doubtful / questionable / probable / None (K301: 'available' counts as probable)."""
    if not i:
        return None
    if i.get("status") == "Out":
        return "out"
    m = CALL_RE.search(i.get("short") or "")
    c = (m.group(1).lower() if m else "") or ""
    return {"available": "probable", "game-time decision": "questionable"}.get(c, c) or ("questionable" if i.get("status") == "Day-To-Day" else None)


def q_rates(box_rows, base=None, k=6):
    """F111 (Serhat 15 Kas: "questionable ihtimali oyuncuya ve duruma göre"): how often a player listed questionable in the news then played.
    news_log/*.jsonl ("<name> (...) is questionable for <day>'s game") × box (played that US day or the next). Per player, shrunk to the
    team rate and that to the league rate (k pseudo-games). → {"league": p, "teams": {t: p}, "players": {n: [p, n]}}"""
    import glob
    played = collections.defaultdict(set)
    team, tdays = {}, collections.defaultdict(set)
    for r in box_rows:
        tdays[r.get("team")].add(r["date"])
        if (r.get("min") or 0) > 0:
            played[r["name"]].add(r["date"])
            team[r["name"]] = r.get("team")
    WD = {w: i for i, w in enumerate(("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"))}
    seen, obs = set(), []
    for f in sorted(glob.glob(os.path.join(NBA_SEASON, "news_log", "*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            try:
                x = json.loads(l)
            except Exception:
                continue
            if not re.search(r"\bquestionable\b", x.get("t") or "", re.I) or not x.get("player"):
                continue
            d = (dt.datetime.strptime(x["at"][:19], "%Y-%m-%dT%H:%M:%S") - dt.timedelta(hours=5)).date()
            # Serhat 15 Kas (Powell .26, Reaves .20 — too low): the game the note is about (its weekday: "questionable for Monday's game",
            # else the team's next game), and only games already in the box score. Before, tonight's not-yet-played games and notes
            # written days ahead counted as "did not play", which pulled the league rate down to ~.49.
            t = team.get(x["player"])
            m = re.search(r"\bfor (monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", x.get("t") or "", re.I)
            if m:
                g = d + dt.timedelta(days=(WD[m.group(1).lower()] - d.weekday()) % 7)
            else:
                g = next((d + dt.timedelta(days=i) for i in range(3) if (d + dt.timedelta(days=i)).isoformat() in tdays.get(t, ())), None)
            if not g or g.isoformat() not in tdays.get(t, ()):
                continue                                    # not played yet / no game that day
            key = (x["player"], g)
            if key in seen:
                continue
            seen.add(key)
            obs.append((x["player"], t, g.isoformat() in played[x["player"]]))
    if not obs:
        return {"league": base or .5, "teams": {}, "players": {}}
    lg = sum(o[2] for o in obs) / len(obs)
    tm = collections.defaultdict(list)
    pl = collections.defaultdict(list)
    for n, t, ok in obs:
        tm[t].append(ok)
        pl[n].append(ok)
    teams = {t: round((sum(v) + k * lg) / (len(v) + k), 3) for t, v in tm.items() if t}
    # 15 Kas: a player's rate is shrunk to the LEAGUE rate (a team has only a handful of notes; its rate swung .25–.75 and dragged
    # Powell / Reaves to .26 / .20). k = 6 pseudo-games: three misses in three notes still leave him near .40.
    players = {n: [round((sum(v) + k * lg) / (len(v) + k), 3), len(v)] for n, v in pl.items()}
    return {"league": round(lg, 3), "n": len(obs), "teams": teams, "players": players}


ABS_REASONS = ("injury", "trade", "personal", "suspension", "retired", "rest", "coach")
ABS_OPEN_DAYS = 14
ABS_GONE = ("trade", "retired", "personal")


def team_absences(teams, today):
    """F129 (Serhat 17 Kas: Murray's trade request was modeled as an ankle back Nov 20): the team file's structured absences.
    team_notes.json → teams[T].absences = [{"p", "reason", "until": "YYYY-MM-DD" | null, "sure": bool, "note"}].
    Returns {name: {"team", "reason", "back": date, "sure", "open"}}; no date → out for at least the next ABS_OPEN_DAYS days (a later
    written / ESPN date wins) and never sure;
    a date already passed → dropped (the entry is stale; check_takes warns)."""
    out = {}
    for tm, x in (teams or {}).items():
        for a in (x or {}).get("absences") or []:
            if not isinstance(a, dict) or not a.get("p"):
                continue
            back, sure = None, bool(a.get("sure"))
            if a.get("until"):
                try:
                    back = dt.date.fromisoformat(str(a["until"])[:10])
                except ValueError:
                    back = None
            open_ = back is None
            if open_:
                back, sure = today + dt.timedelta(days=ABS_OPEN_DAYS), False
            elif back <= today:
                continue
            out[a["p"]] = {"team": tm, "reason": a.get("reason") or "injury", "back": back, "sure": sure, "open": open_}
    return out


def project(today=None, version=None, asof=False, inputs=None):
    TEAMOF = {}
    """asof=True (geriye dönük ölçüm): yalnız `today`'den önceki maçlar, sakatlık / Claude ayarı yok (o günkü hâli saklı değil).
    inputs (K784, tools/proj_replay.py): o günün girdileri git geçmişinden {"pst", "inj", "teams"} — yalnız `today`'den önceki maçlar,
    o günkü sakatlık raporu ve Claude ayarıyla tam yeniden oynatma; dosya yazılmaz."""
    today = today or (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=10)).date()   # the NBA (US) day
    pv, P = params(version)
    wk, rng = calendar()
    cur = wk(today)
    # Serhat 28 Kas 17:41 ("W11 ve sonrası projeksiyon yok, Matchups'ta hepsi olsun"): every week up to the last playoff week
    global HZ
    HZ = max(4, max((load(os.path.join(LEAGUE, "settings.json"), {}) or {}).get("playoff_weeks") or [cur + 4]) - cur)
    box = read_box(BOX)
    if asof or inputs is not None:
        box = [r for r in box if r["date"] < today.isoformat()]
    _L = agg([r for r in box if r.get("played") and (r.get("min") or 0) > 0])
    LGPCT.update({"p2": _L["fgm2"] / _L["fga2"] if _L["fga2"] else None, "p3": _L["tpm"] / _L["tpa"] if _L["tpa"] else None, "ft": _L["ftm"] / _L["fta"] if _L["fta"] else None})
    if not POSOF:
        POSOF.update({x["name"]: str(x.get("pos") or "")[:1] for x in (load(os.path.join(NBA, "players.json"), {}) or {}).get("players") or [] if x.get("pos")})
    _bp = collections.defaultdict(list)
    for r in box:
        if r.get("played") and (r.get("min") or 0) > 0 and POSOF.get(r["name"]):
            _bp[POSOF[r["name"]]].append(r)
    LGPOS.clear(); LGPOS.update({k: agg(v) for k, v in _bp.items()})
    by, allrows = collections.defaultdict(list), collections.defaultdict(list)
    for r in sorted(box, key=lambda r: r["date"]):
        allrows[r["name"]].append(r)
        if r.get("played") and (r.get("min") or 0) > 0:
            by[r["name"]].append(r)
    team_days = collections.defaultdict(set)
    for r in box:
        team_days[r["team"]].add(r["date"])
    sched = load(os.path.join(RAW, "espn_schedule_cache.json"), {})
    games = collections.defaultdict(list)            # team → [date]
    for d, gs in sched.items():
        for g in gs or []:
            for t in (g.get("home"), g.get("away")):
                if t:
                    games[t].append(ymd(d))
    PST = {} if asof else load(os.path.join(NBA_SEASON, "player_state.json"), {}).get("players") or {}
    INJ = {} if asof else {i["name"]: i for i in load(os.path.join(RAW, "espn_injuries.json"), []) if isinstance(i, dict)}
    ABS = {} if asof else team_absences(load(os.path.join(NBA_SEASON, "team_notes.json"), {}).get("teams") or {}, today)
    if inputs is not None:
        PST = inputs.get("pst") or {}
        INJ = {i["name"]: i for i in inputs.get("inj") or [] if isinstance(i, dict)}
        ABS = team_absences(inputs.get("teams") or {}, today)
    QR = {} if asof else q_rates(box)
    if QR and inputs is None:
        json.dump(QR, open(os.path.join(NBA_SEASON, "q_rates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    PRI = priors(P) if (P.get("shrink") or P.get("prev_window") or P.get("gp_rate")) else {}

    def back_of(n):
        st = PST.get(n) or {}
        if n in ABS:                      # F129: the team file's absence (trade / personal / …) comes before ESPN's injury date
            a, o = ABS[n], st.get("return") or (INJ.get(n) or {}).get("return")
            if a["open"] and o and dt.date.fromisoformat(o[:10]) > a["back"]:
                return dt.date.fromisoformat(o[:10])
            return a["back"]
        out_now = (INJ.get(n) or {}).get("status") == "Out"
        b = st.get("return") or ((INJ.get(n) or {}).get("return") if out_now else None)
        # K901 (Serhat 29 Ara, Murray-Boyles: Barnes back Dec 30 in the projection, ESPN Jan 5): ESPN's later date while he is still Out wins
        # over an older date in the view (the view is rewritten only on review; ESPN moves every report)
        ie = str((INJ.get(n) or {}).get("return") or "")[:10]
        if out_now and b and ie and ie > str(b)[:10]:
            b = ie
        if b:
            b = dt.date.fromisoformat(b[:10])
            # K439 (Serhat 19 Kas, Grimes / Reaves): a return date that has passed while ESPN still lists him Out is not a return —
            # he stays out a little longer (2 days, looked at again every run), so his teammates' dated windows do not close on the old date
            # K569 (Serhat 22 Kas 18:47, D. White): a return date of today is today — he may play (the site's live tag decides tonight's chance)
            return max(b, today + dt.timedelta(days=2)) if out_now and b < today else b
        return today + dt.timedelta(days=7) if out_now else None      # Out, dönüş tarihi yok: önümüzdeki 7 gün oynamaz sayılır (her çalışmada yeniden bakılır)

    # K502 (Serhat 22 Kas 13:45, BBM 21 Kas: Butler, Ingram, Raynaud, Nurkic, T. Harris, Lively, Barlow missing): a player with fewer than 2 games
    # this season who is on a league roster or ESPN's injury list and played 20+ games before is projected from his past seasons (the same
    # KR-33 rule with an empty "this period"); minutes = the view's proj.min or his past minutes per game; games after ESPN's return date
    extra = {}
    if not asof:
        try:
            rost = {(p["name"] if isinstance(p, dict) else p) for pl in (load(os.path.join(LEAGUE, "rosters.json"), {}) or {}).get("teams", {}).values() for p in (pl.get("players") if isinstance(pl, dict) else pl) or []}
        except Exception:
            rost = set()
        TN = (load(os.path.join(NBA_SEASON, "team_notes.json"), {}) or {}).get("teams") or {}
        nbat = {x["name"]: x.get("nba") for x in (load(os.path.join(NBA, "players.json"), {}) or {}).get("players") or []}
        # K878 (Serhat 26 Ara 04:17, DiVincenzo dropped out the morning after his debut: one game, off the report): one game this season counts too
        for n in rost | set(INJ) | {m for m in by if len(by[m]) == 1}:
            if len(by.get(n, [])) >= 2 or not PRI.get(n) or PRI[n]["t"].get("gp", 0) < 20:
                continue
            tm = (allrows[n][-1]["team"] if allrows.get(n) else None) or nbat.get(n) or next((t for t, x in TN.items() if n in json.dumps(x.get("rotation") or "")), None)
            if tm:
                extra[n] = tm
    out = {}
    for n in [m for m in list(by) if len(by[m]) >= 2] + sorted(extra):
        rows = by.get(n, [])
        team = rows[-1]["team"] if rows else extra[n]
        st = PST.get(n) or {}
        pj = st.get("proj") or {}
        pri = PRI.get(n) if n in PRI else None
        if pj.get("w"):
            w, src = {k: float(pj["w"].get(k) or 0) for k in DEF_W}, "claude"
        else:
            w, src = dict(DEF_W), "default"
            if P.get("prev_window") and len(rows) < 8 and pri and pri["t"]["gp"] >= 20:   # v1: early season, last season counts a little
                w = {"season": .45, "l14": .2, "l7": .1, "prev": .25}
        pr = player_rates(rows, w, pri, P, pj, src)
        if not pr:
            continue
        rate, pct, wmin, adj = pr
        if not wmin and pri and pri["t"].get("gp"):
            wmin = pri["t"]["min"] / pri["t"]["gp"]        # K502: no games this season — his past minutes per game
        base = float(pj.get("min") or wmin)
        # K928 (Serhat 2 Oca 11:58, Queta 27 ↔ Outlook 19–26): a minutes note older than the player's view and outside the view's minutes
        # range (deps.min), with no teammate scenario to explain it, is clipped into the range — the view is the newer call
        _dm = next((d for d in (st.get("deps") or []) if isinstance(d, dict) and d.get("k") == "min"), None)
        if P.get("min_in_view_range") and _dm and pj.get("min") and not any(isinstance(pj.get(k), dict) for k in ("mate", "mate2", "fill")) \
                and str(pj.get("at") or "") < str(st.get("at") or "") and pj.get("at"):
            _lo, _hi = float(_dm.get("lo") or 0), float(_dm.get("hi") or 48)
            if base > _hi + 1 or base < _lo - 1:
                base = min(max(base, _lo), _hi)
        pairs, rested = facts_b2b(rows, team_days[team])
        brate = rested / pairs if pairs else None
        # K383 (Serhat 16 Kas, R. Williams 77% on the second night): not plays / rests any more but a chance — this season's back-to-backs
        # + past seasons' + the league's, balanced like the rates (KR-33). Claude's proj.b2b ("rests" / "plays") still decides when written.
        r0, k0 = P.get("b2b_prior", [0.08, 6])
        pp, prr = (pri.get("b2b_p", 0.0), pri.get("b2b_r", 0.0)) if pri else (0.0, 0.0)
        b2r = (rested + prr + r0 * k0) / (pairs + pp + k0)
        b2b = pj.get("b2b") or "chance"
        back = back_of(n)
        # sık kısa yokluk → her maçın oynanma olasılığı
        gpr = 1.0
        if P.get("gp_rate"):
            if isinstance(pj.get("gp_rate"), (int, float)):
                gpr = float(pj["gp_rate"])
            else:
                gp, miss = short_absences(allrows[n], P.get("short_absence", 3), team_days)
                cw = P.get("gp_rate_cur_w", 1)    # KR-67 (Serhat 28 Kas 00:43, Collins 17 / 17 but 0.84): this season's games count cw times past ones
                gp, miss = gp * cw, miss * cw
                if pri:
                    gp += pri["gp"]; miss += pri["miss"]
                p0, k0 = P.get("gp_rate_prior", [.95, 40])
                gpr = (gp + p0 * k0) / (gp + miss + k0)
            lo, hi = P.get("gp_rate_clip", [.5, 1])
            gpr = max(lo, min(hi, gpr))
        # day-to-day kararı: sıradaki n maçın olasılığı
        dtd = pj.get("dtd") if isinstance(pj.get("dtd"), dict) else None
        icall = inj_call(INJ.get(n))
        qr = (QR["players"].get(n) or [QR["league"]])[0] if QR else P["dtd"]["questionable"]
        if dtd and dtd.get("call") in DTD_CALLS:
            dp = float(dtd["p"]) if isinstance(dtd.get("p"), (int, float)) else (qr if dtd["call"] == "questionable" else P["dtd"][dtd["call"]])
            dn, dfrom = int(dtd.get("games") or 1), "claude"
            # K845 (Serhat 8 Ara, Caleb Martin out 10 and 14 Dec while ESPN and the view said back 10 Dec): "games" counts from the day the
            # call was written, not from today — the team's games played since then are used up; and a dated return (back) already
            # covers an "out" call, so the call adds no games past it
            since = str(dtd.get("at") or pj.get("at") or "")[:10]
            if since:
                dn = max(0, dn - sum(1 for g in games.get(team, []) if since <= g.isoformat() < today.isoformat()))
            if dtd["call"] == "out" and back and back > today:
                dn = 0
            # Serhat 27 Ara 18:44 (Allen: the view written Sunday 05:01 said "out Saturday at Atlanta, games 1" and Sunday was zeroed): an out
            # call whose reason names only weekdays already played is spent
            wds = [AV.DAYS[x.lower()] for x in re.findall(r"\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", str(dtd.get("why") or ""), re.I)]
            if dn and dtd["call"] == "out" and wds:
                # the named games played before the view was written were already over when the call's "games" was counted
                sd = dt.date.fromisoformat(since) if since else today
                dn = max(0, dn - sum(1 for g in games.get(team, []) if g < sd and (sd - g).days <= 3 and g.weekday() in wds))
        elif icall in ("questionable", "doubtful"):            # F111: the player's own questionable rate (team / league when few)
            dp, dn, dfrom = (qr if icall == "questionable" else P["dtd"]["doubtful"]), 1, "data"
        else:
            dp, dn, dfrom = 1.0, 0, ""
        # K876 (Serhat 26 Ara 03:23 / 03:26): the short window after an injury listing — the type (concussion / illness / rest / soft
        # tissue / joint) and the course (day-to-day, day-by-day Out, Q → Out, several games announced) set the chance of his next 3 games,
        # from this season's reports and box scores (config/avail.json). Long injuries (ESPN date 8+ days away) keep ESPN's date; a call
        # Claude wrote (proj.dtd) still decides. K875: the games the comment names ("out for Saturday's game") are out.
        av_st, av_kind, av_f, av_out = None, None, [], []
        if P.get("avail") and not asof and not (dfrom == "claude" and dn > 0) and INJ.get(n):   # a call Claude wrote decides its own games only
            av_out = AV.out_days(INJ[n], games.get(team, []), today)
            _pl = {r["date"] for r in by.get(n, [])}
            _ms = 0                                  # team games missed in a row so far, + those before the window starts
            for g in sorted((x for x in team_days.get(team, ()) if x < today.isoformat()), reverse=True):
                if g in _pl:
                    break
                _ms += 1
            # 2 Oca 2027: `upcoming` was read here before this player's own line set it (line below) — the previous player's schedule, and a
            # crash when the first player in the loop was listed (projections silently stopped on 1 Jan 18:25); his own team's games now
            _up = sorted(d for d in games.get(team, []) if d >= today)
            _ws = next((g for g in _up if g not in av_out and not (back and g < back)), None)
            _ms += sum(1 for g in _up if _ws and g < _ws)
            _rows = by.get(n, [])
            _mpg = sum(r["min"] for r in _rows) / len(_rows) if len(_rows) >= 5 else None
            av_st, av_kind, av_f = AV.factors(INJ[n], (INJ[n].get("prev") or None), today, _ms, _mpg)
            if av_st == "out_far":
                av_st, av_f = None, []
            if av_st:
                dn = 0                     # the table replaces the questionable / doubtful discount and its tail
                if av_st == "dtd" and icall == "questionable" and QR and QR["players"].get(n):
                    av_f = [round(qr, 3)] + av_f[1:]     # F111: his own questionable rate for the next game, the table after it
        mate = pj.get("mate") if isinstance(pj.get("mate"), dict) and pj["mate"].get("p") else None
        if not mate:                      # K296 (14 Kas, McDaniels): the outlook's `mate_out` fact counts even when proj.mate was not written
            dm = next((d for d in (st.get("deps") or []) if isinstance(d, dict) and d.get("k") == "mate_out" and d.get("p")), None)
            if dm:
                mate = {"p": dm["p"], "from": "deps"}
        mback, msure = None, True
        if mate:
            mi = INJ.get(mate["p"]) or {}
            mout = mi.get("status") == "Out" or (PST.get(mate["p"]) or {}).get("role") == "out" or mate["p"] in ABS
            mback = back_of(mate["p"]) if mout else today   # not out now → already back
            # K380 (Serhat 16 Kas, Hayes / Nurkic): a return date that is a guess ("re-evaluated on…", or no date at all) is not a return:
            # proj.mate.back_sure false, or no written / ESPN date → the week after the guessed date is half out, half back
            mst = PST.get(mate["p"]) or {}
            msure = (not mout) or (mate.get("back_sure") is not False and bool(mst.get("return") or mi.get("return")))
            if mate["p"] in ABS:          # F129: one date and one certainty for every teammate (17 Kas: Hayes and Bamba had two for Nurkic)
                msure = ABS[mate["p"]]["sure"]
                mate = {**mate, "reason": ABS[mate["p"]]["reason"]}
                if ABS[mate["p"]]["open"] and ABS[mate["p"]]["reason"] in ABS_GONE:
                    mback = None          # a trade request / leaving basketball with no date: for his teammates he does not come back
                                          # (the role they play now is the one to project; a written date brings the return back)
        # K834(c) (Serhat 6 Ara 15:37, Hield: Powell ~10 Ara, Wilson ~13 Ara): a second teammate whose return takes minutes too —
        # proj.mate2 {"p", "min_back"}: his minutes once both are back (mate.min_back = only the first one back)
        mate2 = pj.get("mate2") if mate and isinstance(pj.get("mate2"), dict) and pj["mate2"].get("p") and pj["mate2"].get("min_back") is not None else None
        m2back, m2sure = None, True
        if mate2:
            mi2 = INJ.get(mate2["p"]) or {}
            m2out = mi2.get("status") == "Out" or (PST.get(mate2["p"]) or {}).get("role") == "out" or mate2["p"] in ABS
            m2back = back_of(mate2["p"]) if m2out else today
            m2sure = (not m2out) or (mate2.get("back_sure") is not False and bool((PST.get(mate2["p"]) or {}).get("return") or mi2.get("return")))
            if mate2["p"] in ABS:
                m2sure = ABS[mate2["p"]]["sure"]
                if ABS[mate2["p"]]["open"] and ABS[mate2["p"]]["reason"] in ABS_GONE:
                    m2back = None
        ramp = [float(x) for x in (pj.get("ramp") or []) if isinstance(x, (int, float))][:6]
        mu = mate_usg(box, mate, team) if mate and (mback is None or mback > today) else 1.0
        # K902 (Serhat 29 Ara, BBM: SGA 33.9 against 30.7 / 28.3, Markkanen 22.5 against 18.5 / 19.6): the shot-volume boost is only for the
        # part of his rate built from games WITH the teammate — games without him already carry the extra shots (J. Williams out since
        # November: the last 14 days are all without him). Boost × the weighted share of his window games in which the teammate played.
        if mate and mu != 1.0 and rows:
            mu = round(1 + (mu - 1) * mate_present(rows, by.get(mate["p"], []), team, w), 3)
        if mate and mu != 1.0:
            mate = {**mate, "usg": mu}

        # K344 (Serhat 15 Kas, Spencer / Jerome): a short absence (day-to-day or Out with a near date) of a teammate whose minutes he takes:
        # proj.fill {"p", "min"} — those minutes for the games before the teammate's return (ESPN date; DTD without a date → the next game only)
        fill = pj.get("fill") if isinstance(pj.get("fill"), dict) and pj["fill"].get("p") and pj["fill"].get("min") else None
        fback = None
        if fill:
            fi = INJ.get(fill["p"]) or {}
            if fill["p"] in ABS:
                fback = ABS[fill["p"]]["back"]
            elif fi.get("status") == "Out" and fi.get("return"):
                try:
                    fback = dt.date.fromisoformat(fi["return"][:10])
                except ValueError:
                    fback = None
            elif fi.get("status") not in ("Out", "Day-To-Day"):
                fill = None
            # day-to-day (ESPN's date is only "the next game") or Out without a date: the team's next game only

        def minutes(d, i):
            """i = oynayacağı kaçıncı maç (0'dan)."""
            if i < len(ramp):
                return ramp[i]
            if fill and (d < fback if fback else bool(upcoming) and d == upcoming[0]):
                return float(fill["min"])
            if mate:
                mo, mb = float(mate.get("min_out") or base), float(mate.get("min_back") or base)
                # each returning teammate takes his own share of the minutes (mate: min_out − min_back; mate2: min_back − mate2.min_back)
                steps = [(mback, msure, mo - mb)] + ([(m2back, m2sure, mb - float(mate2["min_back"]))] if mate2 else [])
                m = mo
                for b, sure, share in steps:
                    if b is None or d < b:
                        continue
                    # K380: the returning teammate plays limited minutes at first — his first 3 games step the share in (1/4, 2/4, 3/4)
                    k = sum(1 for x in upcoming if b <= x < d)
                    f = (k + 1) / 4 if k < 3 else 1.0
                    # K838 (Serhat 6 Ara 15:37, Hield 28 / 27 / 26 after Powell's guessed return): an uncertain date is half a return on its
                    # first game and fades out by his 4th (½, ⅓, ⅙) — it was half for a full week, so the step-down barely showed
                    if not sure and k < 3:
                        f *= 1 - .5 * (3 - k) / 3
                    m -= share * f
                return round(m, 1)
            return base

        upcoming = sorted(d for d in games.get(team, []) if d >= today)
        # K784 (Serhat 2 Ara): ESPN's own return date (no date in the view, no team absence) slips often — the games in the first
        # `ret_slip` [factor, days] after it count with that factor (Mathurin, Boozer, GG Jackson: dated back in the week, still out)
        slip = P.get("ret_slip")
        espn_back = back if (slip and back and not st.get("return") and n not in ABS and (INJ.get(n) or {}).get("return")) else None
        plan, keep, i = {}, [], 0                 # date → (p, min, drop reason)
        tg = set(games.get(team, []))
        aj = 0                                    # K876: index in the window (first game on / after ESPN's date, past the named out games)
        for d in upcoming:
            if (back and d < back) or d in av_out:
                plan[d] = (0.0, 0.0, "out"); continue
            if b2b == "rests" and keep and (d - keep[-1]).days == 1:
                plan[d] = (0.0, 0.0, "b2b"); continue
            p = gpr
            why = ""
            if b2b == "chance" and (d - dt.timedelta(days=1)) in tg:      # K383: the second night of a back-to-back (yesterday's game counts too)
                p, why = gpr * (1 - b2r), "b2b2"
            if d == today and not asof and icall in (None, "probable"):    # K301 (Serhat 15 Kas): game day, not on the report or available → he plays
                p = 1.0
            if i < dn:
                p, why = dp * (gpr if dp >= 1 else 1.0), ("dtd" if dp < 1 else "")
            elif dfrom == "data" and P.get("dtd_tail") and i - dn < len(P["dtd_tail"]):
                # K760 (iyileştirme turu 1 Ara: day-to-day players played ~0.3 games a week fewer than expected): ESPN's day-to-day often lasts
                # past the next game — the games after it get a falling discount ("dtd_tail": [p for the 2nd game, 3rd, …])
                p, why = p * P["dtd_tail"][i - dn], "dtd"
            if av_f and aj < len(av_f):
                p, why = round(min(p, av_f[aj]), 3), "avail"
                aj += 1
            if espn_back and (d - espn_back).days < slip[1]:
                p, why = p * slip[0], "slip"
            plan[d] = (round(p, 3), minutes(d, i), why)
            keep.append(d); i += 1
        S_ = agg(rows)
        shot = lambda t: {"tpa": round(t["tpa"] / t["gp"], 1), "p3": round(t["tpm"] / t["tpa"], 3) if t["tpa"] else None, "share": round(t["tpa"] / t["fga"], 2) if t["fga"] else None,
                          "p2": round(t["fgm2"] / t["fga2"], 3) if t["fga2"] else None} if t and t["gp"] else None
        res = {"w": w, "src": src, "why": pj.get("why", ""), "min": round(base, 1), "gp_rate": round(gpr, 2), "adj": adj,
               # şut dağılımı (Serhat 13 Kas: 3PA / 3P% tutulsun; FG düşüşünü ya da sayı artışını açıklar): bu sezon / geçmiş sezonlar
               "shot": {"now": shot(S_), "prev": shot(pri["t"]) if pri and pri["t"]["gp"] else None},
               "b2b": {"pairs": pairs, "rested": rested, "rate": None if brate is None else round(brate, 2), "rule": b2b, "p_rest": round(b2r, 2),
                       "prev": [round(pp, 1), round(prr, 1)], "from": "claude" if pj.get("b2b") else "data"},
               **({"dtd": {"call": dtd["call"] if dfrom == "claude" else "day-to-day", "p": dp, "games": dn, "from": dfrom}} if dn else {}),
               **({"avail": {"state": av_st, "kind": av_kind, "f": av_f, **({"out": [x.isoformat() for x in av_out]} if av_out else {})}} if av_st or av_out else {}),
               **({"ramp": ramp} if ramp else {}), **({"mate": {**mate, "back": mback.isoformat() if mback else None, **({} if msure else {"back_sure": False})}} if mate else {}),
               **({"mate2": {**mate2, "back": m2back.isoformat() if m2back else None, **({} if m2sure else {"back_sure": False})}} if mate2 else {})}
        # K921 (Serhat 30 Ara 01:33): a per-game value outside the range of his own recent lines (season, last 14 days, last 5 games; games cut short
        # by injury / a limit — under 60% of his median minutes — left out) keeps only a share k of the overshoot; pts moves with the shot volume
        RC = P.get("range_clamp")
        rc_rg = None
        if RC:
            _pl = [r for r in rows if r.get("played", True) and (r.get("min") or 0) > 0]
            if len(_pl) >= 8:
                _md = sorted(r["min"] for r in _pl)[len(_pl) // 2]
                _sf = [r for r in _pl if r["min"] >= RC.get("short", .6) * _md]
                _a14 = (today - dt.timedelta(days=RC.get("days", 14))).isoformat()
                _l = [r for r in _sf if str(r["date"]) >= _a14]
                if len(_l) >= 3:
                    _mean = lambda X, c: sum(r[c] for r in X) / len(X)
                    rc_rg = {c: [_mean(X, c) for X in (_sf, _l, _sf[-RC.get("last", 5):])] for c in RC.get("cats", ["pts", "reb", "ast"])}

        def rc_fix(pg, tot):
            if not rc_rg:
                return {}
            fx = {}
            for c, rg in rc_rg.items():
                v, hi, lo = pg.get(c) or 0, max(rg), min(rg)
                t = hi + RC["k"] * (v - hi) if v > hi else lo + RC["k"] * (v - lo) if v < lo else v
                if v > 0 and abs(t - v) > 1e-9:
                    f = t / v; fx[c] = round(f, 3)
                    for x in (["pts", "fgm", "fga", "ftm", "fta", "tpm"] if c == "pts" else [c]):
                        pg[x] = pg.get(x, 0) * f
                        if x in tot:
                            tot[x] *= f
            return fx

        for key, wno in [("cur", cur), ("next", cur + 1)] + [(f"next{k}", cur + k) for k in range(2, HZ + 1)]:   # F117: W+2; Serhat 19 Kas 21:29: up to W+4 for Matchups
            a, e = rng(wno)
            a = max(a, today) if key == "cur" else a
            ds = [d for d in upcoming if a <= d <= e]
            tot, g = collections.Counter(), 0.0
            for d in ds:
                p, m, _ = plan[d]
                if p <= 0:
                    continue
                for x, v in usg_boost(line(rate, pct, m), mu if (mate and (mback is None or d < mback)) else 1.0).items():
                    tot[x] += p * v
                tot["min"] += p * m
                g += p
            pg = {x: (tot[x] / g if g else 0) for x in K + ["min"]}
            if not g:
                # Serhat 27 Ara 18:44 (Allen / Diabaté 0.5 and 0.3 GP on the site, every stat 0.0): the morning's 0 can be lifted by the live
                # report, so the per-game line is his line at the planned minutes even when the morning expects no game
                mm = next((plan[d][1] for d in ds if plan[d][1] > 0), 0) or base
                if mm:
                    pg = {**line(rate, pct, mm), "min": mm}
            rcx = rc_fix(pg, tot)
            res[key] = {"week": wno, **({"rc": rcx} if rcx else {}), "from": a.isoformat(), "g": round(g, 2), "g_sched": len(ds),
                        "drop": [[d.isoformat(), plan[d][2]] for d in ds if plan[d][2] in ("out", "b2b")],
                        "days": [[d.isoformat(), plan[d][0], round(plan[d][1], 1)] for d in ds],
                        "pg": {**{x: round(pg[x], 2) for x in ("pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta")}, "min": round(pg["min"], 1),   # K679: attempts too
                               "fg": round(pg["fgm"] / pg["fga"], 3) if pg["fga"] else None, "ft": round(pg["ftm"] / pg["fta"], 3) if pg["fta"] else None},
                        "tot": {x: round(tot[x], 1) for x in K}}
        # sezon sonu: olağan dakika (takım arkadaşına bağlıysa kalan maçlardaki payıyla) × oran × beklenen kalan maç — maç maç toplanmaz
        tg = len(team_days[team])
        left_all = max(0, 82 - tg)
        seen = upcoming
        dens = len(seen) / max(1, (seen[-1] - today).days) if seen else .47        # takımın gün başına maçı

        def before(day):                  # `day`'den önce kalan maç (takvim önbelleğinin ötesi yoğunluktan)
            if not day or not seen:
                return 0
            return min(left_all, sum(1 for d in seen if d < day) if day <= seen[-1] else round((day - today).days * dens))
        gl = max(0.0, (left_all - before(back)) * gpr)
        rmin, rmate = base, None
        L = line(rate, pct, rmin)
        if mate and (mback is None or mback > today):
            # K296: until the teammate is back today's rates; after it the earlier role (prior seasons' rates and minutes when there are any,
            # else today's rates at `min_back`), weighted by the games in each stretch. No return date → the whole rest of the season as now.
            # K380: the 3 step-down games after his return count as half out (1.5 games), an uncertain date adds half a week more
            ext = 1.5 + (0 if msure else 0.5 * 7 * dens)
            sh = 1.0 if mback is None else min(1.0, (max(0, before(mback) - before(back)) + ext) / max(1, left_all - before(back)))
            mo = float(mate.get("min_out") or base)
            # K834(c): with a second teammate (proj.mate2) the role after both are back is his min_back
            mb2 = float(mate2["min_back"]) if mate2 and m2back is not None else None
            La = usg_boost(line(rate, pct, mo), mu)
            PT = pri["t"] if pri else None
            # K923 (Serhat 30 Ara 21:47; reports/eval/k923_donus.py, 421 returns): the role after the return from this season's games WITH him —
            # minutes from those games (error 4.0 → 3.3 a game against past seasons), rates w × those games + (1 − w) × past seasons
            # (those games alone are too few: worse than past seasons; the mix is best, points 2.20 → 1.99 in December's returns)
            AS = P.get("after_season")
            WT = None
            if AS:
                _md = {r["date"] for r in by.get(mate["p"], []) if r["team"] == team}
                _wr = [r for r in rows if r["team"] == team and r["date"] in _md]
                if len(_wr) >= AS.get("n", 6):
                    WT = agg(_wr)
            if WT:
                w = AS.get("w", .35)
                prw = {x: WT[x] / WT["min"] for x in CNT + VOL}
                ppw = {"p2": WT["fgm2"] / WT["fga2"] if WT["fga2"] else pct["p2"], "p3": WT["tpm"] / WT["tpa"] if WT["tpa"] else pct["p3"], "ft": WT["ftm"] / WT["fta"] if WT["fta"] else pct["ft"]}
                if PT and PT["min"] > 0 and PT["gp"] >= 10:
                    prp = {x: PT[x] / PT["min"] for x in CNT + VOL}
                    ppp = {"p2": PT["fgm2"] / PT["fga2"] if PT["fga2"] else pct["p2"], "p3": PT["tpm"] / PT["tpa"] if PT["tpa"] else pct["p3"], "ft": PT["ftm"] / PT["fta"] if PT["fta"] else pct["ft"]}
                else:
                    prp, ppp = rate, pct
                pr = {x: w * prw[x] + (1 - w) * prp[x] for x in CNT + VOL}
                pp = {x: w * ppw[x] + (1 - w) * ppp[x] for x in ppw}
                mb = float(mb2 if mb2 is not None else mate.get("min_back") or WT["min"] / WT["gp"])
                if mb > mo and not mate.get("min_back"):
                    mb = mo                                   # K878
                Lb = line(pr, pp, mb)
            elif PT and PT["min"] > 0 and PT["gp"] >= 10:
                pr = {x: PT[x] / PT["min"] for x in CNT + VOL}
                pp = {"p2": PT["fgm2"] / PT["fga2"] if PT["fga2"] else pct["p2"], "p3": PT["tpm"] / PT["tpa"] if PT["tpa"] else pct["p3"], "ft": PT["ftm"] / PT["fta"] if PT["fta"] else pct["ft"]}
                mb = float(mb2 if mb2 is not None else mate.get("min_back") or PT["min"] / PT["gp"])
                # K878 (Serhat 26 Ara 04:17, DiVincenzo 20 → 29 minutes "once Shannon is back"): a teammate's return never adds minutes — the
                # 20 was his own ramp, the 29 last season's; with no written min_back the role after the return is at most today's
                if mb > mo and not mate.get("min_back"):
                    mb = mo
                Lb = line(pr, pp, mb)
            else:
                mb = float(mb2 if mb2 is not None else mate.get("min_back") or base)
                if mb > mo and not mate.get("min_back"):
                    mb = mo                                   # K878
                Lb = line(rate, pct, mb)
            L = {k: sh * La[k] + (1 - sh) * Lb[k] for k in La}
            rmin = sh * mo + (1 - sh) * mb
            rmate = {"p": mate["p"], "back": mback.isoformat() if mback else None, "share": round(sh, 2), "min_out": round(mo, 1), "min_back": round(mb, 1), **({"usg": mu} if mu != 1.0 else {})}
            # Serhat 15 Kas ("kısa vadede ne olacak net değil"): the two stretches separately, each with its own rank (rank_ros)
            pgl = lambda X: {**{x: round(X[x], 2) for x in ("pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta")},
                             "fg": round(X["fgm"] / X["fga"], 3) if X["fga"] else None, "ft": round(X["ftm"] / X["fta"], 3) if X["fta"] else None}
            rmate["now"], rmate["after"] = pgl(La), pgl(Lb)
        if n in ABS:
            res["absence"] = {"reason": ABS[n]["reason"], "back": ABS[n]["back"].isoformat(), "sure": ABS[n]["sure"]}
        res["ros"] = {"min": round(rmin, 1), "g": round(gl, 1), **({"mate": rmate} if rmate else {}),
                      "pg": {**{x: round(L[x], 2) for x in ("pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta")},
                             "fg": round(L["fgm"] / L["fga"], 3) if L["fga"] else None, "ft": round(L["ftm"] / L["fta"], 3) if L["fta"] else None}}
        out[n] = res
        TEAMOF[n] = team
    if P.get("team_min"):
        team_minutes(out, TEAMOF, P["team_min"])
    rank_ros(out)
    return {"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "today": today.isoformat(), "pv": pv, "weeks": {"cur": cur, "next": cur + 1, **{f"next{k}": cur + k for k in range(2, HZ + 1)}},
            "players": out}


def team_minutes(out, teamof, clip):
    """K749 / K787 (Serhat 29 Kas, analiz; replay 2 Ara: points +0.41 a game): a team's projected minutes add up to far more than 240 a game
    (PHI 294, NOP 297) or less (MIN 193), so counting stats run high. Each team's minutes per game (week: Σ p·min over its games; rest of
    season: Σ min·g / team games) are scaled to 240 within `clip` [lo, hi]; counts follow the minutes, percentages do not change."""
    lo, hi = clip
    KS = ("pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta")
    by = collections.defaultdict(list)
    for n, t in teamof.items():
        if n in out:
            by[t].append(n)
    for t, ns in by.items():
        for key in [k for k in out[ns[0]] if k == "cur" or k.startswith("next")]:
            gs = max((out[n][key]["g_sched"] for n in ns if isinstance(out[n].get(key), dict)), default=0)
            tm = sum(out[n][key]["pg"]["min"] * out[n][key]["g"] for n in ns if isinstance(out[n].get(key), dict))
            if not gs or not tm:
                continue
            f = max(lo, min(hi, 240.0 * gs / tm))
            for n in ns:
                x = out[n].get(key)
                if not isinstance(x, dict):
                    continue
                for k in KS:
                    x["tot"][k] = round(x["tot"].get(k, 0) * f, 1) if k in x["tot"] else x["tot"].get(k)
                    x["pg"][k] = round(x["pg"][k] * f, 2)
                x["pg"]["min"] = round(x["pg"]["min"] * f, 1); x["tmf"] = round(f, 3)
        G = max((out[n]["ros"]["g"] for n in ns), default=0)
        tm = sum(out[n]["ros"]["min"] * out[n]["ros"]["g"] for n in ns)
        tg = max(1.0, max((out[n]["ros"]["g"] / max(out[n].get("gp_rate") or 1, .01) for n in ns), default=1.0))
        if G and tm:
            f = max(lo, min(hi, 240.0 * tg / tm))
            for n in ns:
                r = out[n]["ros"]
                for k in KS:
                    r["pg"][k] = round(r["pg"][k] * f, 2)
                r["min"] = round(r["min"] * f, 1); r["tmf"] = round(f, 3)


def rank_ros(out, pool_n=168):
    """Sezon sonu maç başı değeri (9 kategori z toplamı; yüzdeler deneme ağırlıklı etki) ve sırası. Havuz: değeri en yüksek 168 (14 × 12), iki geçiş.
    Takım arkadaşı yokken / dönünce ayrı satırı olanlara (ros.mate.now / after) aynı havuzda o satırın sırası: mate.rank_now, mate.rank_after."""
    names = [n for n, v in out.items() if v["ros"]["min"] >= 10]
    if len(names) < 30:
        return
    v, rk = _rank(out, names, {n: out[n]["ros"]["pg"] for n in names}, pool_n)
    rep = v[sorted(names, key=lambda n: -v[n])[min(len(names), pool_n) - 1]]
    tot = sorted(names, key=lambda n: -(v[n] - rep) * out[n]["ros"]["g"])
    rt = {n: i + 1 for i, n in enumerate(tot)}
    for n in names:
        out[n]["ros"].update({"v": round(v[n], 2), "rank": rk[n], "rank_tot": rt[n]})
    for side in ("now", "after"):
        M = [n for n in names if (out[n]["ros"].get("mate") or {}).get(side)]
        if not M:
            continue
        pg = {n: ((out[n]["ros"].get("mate") or {}).get(side) or out[n]["ros"]["pg"]) if side == "now" else out[n]["ros"]["pg"] for n in names}
        pool_s = sorted(names, key=lambda m: -v[m])[:pool_n]; st_s = _stats(pg, pool_s); base_s = {m: _one(pg[m], st_s) for m in names}
        for n in M:                     # only this player's line changes; the rest of the league as in ROS
            r_, v_ = _rank_with(names, pg, pool_s, n, out[n]["ros"]["mate"][side], base_s, st_s)
            out[n]["ros"]["mate"]["rank_" + side] = r_
            out[n]["ros"]["mate"]["v_" + side] = round(v_, 2)
    # K410 (Serhat 17 Kas 22:26, Klay: Next wk said only "projected"): each week's line ranked the same way — this player's per-game line
    # for that week (totals ÷ expected games) against the league's season-to-go lines
    pg0 = {n: out[n]["ros"]["pg"] for n in names}
    pool0 = sorted(names, key=lambda m: -v[m])[:pool_n]
    pset = set(pool0); st0 = _stats(pg0, pool0); base0 = {m: _one(pg0[m], st0) for m in names}
    for n in names:
        for wk in ["cur", "next"] + [f"next{k}" for k in range(2, HZ + 1)]:
            x = out[n].get(wk)
            if not isinstance(x, dict) or not x.get("tot") or not x.get("g") or x["g"] < .5:
                continue
            g = x["g"]
            line = {c: (x["tot"].get(c) or 0) / g for c in ("pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta")}
            x["rank"] = _rank_with(names, pg0, pset, n, line, base0, st0)[0]


def _stats(pg, pool):
    """K818 (hat süresi): the pool's numbers once — shooting rates, per category mean and spread, usage per minute. Plain float sums
    (statistics.mean / pstdev worked in exact fractions: 56 of the step's 60 s)."""
    fgp = sum(pg[n]["fgm"] for n in pool) / max(1e-9, sum(pg[n]["fga"] for n in pool))
    ftp = sum(pg[n]["ftm"] for n in pool) / max(1e-9, sum(pg[n]["fta"] for n in pool))
    def val(q, c):
        return q["fgm"] - fgp * q["fga"] if c == "fg" else q["ftm"] - ftp * q["fta"] if c == "ft" else q[c]
    ms = {}
    for c in CATS:
        xs = [val(pg[n], c) for n in pool]; m = sum(xs) / len(xs)
        sd = (sum((x - m) ** 2 for x in xs) / len(xs)) ** .5
        ms[c] = (m, sd or 1.0)
    us = [u for u in (_use(pg[n]) for n in pool) if u]
    return val, ms, (sum(us) / len(us) if us else None)


def _use(q):
    return (q.get("fga", 0) + .44 * q.get("fta", 0) + q.get("tov", 0)) / q["min"] if q.get("min") else None


def _one(q, st):
    val, ms, ul = st
    z = {c: (val(q, c) - ms[c][0]) / ms[c][1] * (-1 if c == "tov" else 1) for c in CATS}
    # K485 (Serhat 22 Kas 13:55, Sam Hauser): a turnover bonus counts only as far as he handles the ball — × min(1, usage per minute ÷ the pool's)
    u = _use(q); tf = 1.0 if not ul or not u else min(1.0, u / ul)
    return sum(z[c] * ((0.5 * (tf if z[c] > 0 else 1)) if c == "tov" else 1) for c in z)   # KR-23: turnovers count half


def _score(names, pg, pool):
    st = _stats(pg, pool)
    return {n: _one(pg[n], st) for n in names}


def _rank_with(names, pg, pool, n, line, base, st):
    """K818: rank of player n with `line` against everyone else's lines in pg. If n is not in the pool the pool's numbers do not move:
    only his score is new (the others' are `base`); in the pool, everything is worked out again."""
    if n not in pool:
        vn = _one(line, st)
        return 1 + sum(1 for m in names if m != n and base[m] > vn), vn
    pg2 = dict(pg); pg2[n] = line
    vs = _score(names, pg2, pool)
    return 1 + sum(1 for m in names if m != n and vs[m] > vs[n]), vs[n]


def _rank(out, names, pg, pool_n):
    pool = sorted(names, key=lambda n: -out[n]["ros"]["min"])[:pool_n]
    for _ in range(2):
        v = _score(names, pg, pool)
        pool = sorted(names, key=lambda n: -v[n])[:pool_n]
    v = _score(names, pg, pool)
    return v, {n: i + 1 for i, n in enumerate(sorted(names, key=lambda n: -v[n]))}


def snapshot(P):
    """Hafta başlamadan önceki son projeksiyon (proj_hist/W<n>.json): gelecek haftanın oyuncu toplamları + o anki dizilişlerle takım toplamları.
    Hafta başlayınca (cur olunca) dosyaya dokunulmaz → hafta bitince ölçülen budur. Ölçüm için diğer sürümlerin toplamları da yanına yazılır."""
    os.makedirs(HIST, exist_ok=True)
    nw = P["weeks"]["next"]
    nx = load(os.path.join(LEAGUE, "sources", "yahoo_next.json"), {}) or {}
    lu = nx.get("lineups") if nx.get("week") == nw else None
    others = {}
    cfg = load(CFG, {})
    for v in cfg.get("versions", {}):
        if v != P["pv"]:
            try:
                o = project(dt.date.fromisoformat(P["today"]), v)
                others[v] = {n: {"g": x["next"]["g"], "tot": x["next"]["tot"]} for n, x in o["players"].items() if x["next"]["g_sched"]}
            except Exception as e:   # bir sürümün hatası etkin projeksiyonu durdurmaz
                others[v] = {"error": str(e)[:200]}
    snap = {"week": nw, "made": P["updated"], "today": P["today"], "pv": P["pv"],
            "players": {n: {"g": x["next"]["g"], "g_sched": x["next"]["g_sched"], "min": x["next"]["pg"]["min"], "tot": x["next"]["tot"], "src": x["src"],
                            **({"dtd": x["dtd"]["call"]} if x.get("dtd") else {}), **({"mate": x["mate"]["p"]} if x.get("mate") else {}), **({"ramp": 1} if x.get("ramp") else {})}
                        for n, x in P["players"].items() if x["next"]["g_sched"]},
            "lineups": {t: [s["player"] for s in sl if s.get("starter")] for t, sl in (lu or {}).items()}, "others": others}
    json.dump(snap, open(os.path.join(HIST, f"W{nw}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--version"); ap.add_argument("--today"); ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    P = project(dt.date.fromisoformat(a.today) if a.today else None, a.version)
    n = P["players"]
    print(f"projeksiyon {P['pv']}: {len(n)} oyuncu · W{P['weeks']['cur']} / W{P['weeks']['next']} · Claude ayarı {sum(1 for v in n.values() if v['src'] == 'claude')}"
          f" · B2B dinlenen {sum(1 for v in n.values() if v['b2b']['rule'] == 'rests')} · day-to-day {sum(1 for v in n.values() if v.get('dtd'))}"
          f" · yüzdesi çekilen {sum(1 for v in n.values() if v['adj'])}")
    if a.dry or a.version:
        return
    json.dump(P, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    snapshot(P)
    try:                                   # biten haftanın ölçümü (rapor yoksa yazar); hata projeksiyonu durdurmaz
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import proj_eval
        proj_eval.auto()
    except Exception as e:
        print("proj_eval atlandı:", str(e)[:200])


if __name__ == "__main__":
    main()
