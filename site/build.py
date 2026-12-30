"""Lig sitesini üretir → site/out/index.html (tek dosya, veri içine gömülü).
Veri: data/league/<sezon>/sources/<kaynak>/weeks/*.json. Yoksa site/mock/weeks/ (ÖRNEK veri, sitede belirtilir).
Bu betik advisor/ klasörünü ve strategy.json'u okumaz: site herkese eşit.
"""
import datetime as dt, glob, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, PREV_LEAGUE, NBA, NBA_SEASON, PREV_NBA, RAW, BOX, SEASON  # noqa: E402  sezon klasörleri
sys.path.insert(0, HERE)
import haram  # noqa: E402
sys.path.insert(0, os.path.dirname(HERE))
from collectors import label_guard as LG  # noqa: E402  K879
from weeks import Calendar as _Cal  # noqa: E402  K575
CAL = _Cal.from_settings(json.load(open(os.path.join(LEAGUE, "settings.json"), encoding="utf-8")))


# KR-23 (Serhat 15 Kas): turnovers count half in every value sum (ranks, free-agent pool, v); the site reads the same weight from D.cw
CW = {"tov": 0.5}

def load_weeks():
    sys.path.insert(0, os.path.join(ROOT, "lib"))
    import league_source
    w, src = league_source.weeks()
    return w, src


def _wnum(p):
    return int(os.path.basename(p)[1:-5])


def short_name(n, overrides):
    """Uzun takım adlarını kısalt: elle verilen (settings.json → short_names) > 12 harfe kadar olduğu gibi > baş harfler."""
    import re
    if n in overrides:
        return overrides[n]
    if len(n) <= 12:
        return n
    words = n.split() if " " in n else re.findall(r"[A-ZÇĞİÖŞÜ][a-zçğıöşü]*", n)
    return "".join(w[0] for w in words).upper() if len(words) > 1 else n[:11] + "…"


def pending(wk):
    """Kilitli haftalık lineup ile güncel kadro (rosters.json) farkı: hafta içi bırakılan / alınan (Pazartesi geçerli)."""
    if not wk or not wk.get("lineups"):
        return {}
    _r = json.load(open(os.path.join(LEAGUE, "rosters.json")))
    ros, il = _r["teams"], _r.get("il") or {}
    out = {}
    for t, slots in wk["lineups"].items():
        locked = {s["player"] for s in slots if s.get("player")}   # K840: an empty slot (player None) is not a player
        cur = set(ros.get(t, [])) | set(il.get(t, []))          # IL players are still on the roster (not a drop)
        add, drop = sorted(cur - locked), sorted(locked - cur)
        if add or drop:
            out[t] = {"alindi": add, "birakildi": drop}
    return out


def rosters():
    """Lig kadroları (oyuncu → NBA takımı) — canlı takip için. Lig içi açık bilgi."""
    ros = json.load(open(os.path.join(LEAGUE, "rosters.json")))["teams"]
    p = os.path.join(RAW, "espn_rosters.json")
    nba = json.load(open(p)) if os.path.exists(p) else {}
    il = json.load(open(os.path.join(LEAGUE, "rosters.json"))).get("il") or {}
    return {t: [{"name": n, "nba": (nba.get(n) or {}).get("team", "")} for n in pl]
               + [{"name": n, "nba": (nba.get(n) or {}).get("team", ""), "il": True} for n in il.get(t, [])] for t, pl in ros.items()}


STATS = ("min", "pts", "reb", "ast", "stl", "blk", "tpm", "fgm", "fga", "ftm", "fta", "tov")


def _box():
    p = BOX
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


_FA = None
def fa_names(top=None):
    """Players sayfası için boştaki oyuncular: varsayılan bu sezon en az bir maç oynamış HERKES (eskiden en iyi 200 — De'Andre Hunter gibi oyuncular eksik kalıyordu); `top` verilirse 9 kategori değeri en yüksek `top` NBA oyuncusu
    (kadrodakiler dahil sayılır; kadroda olmayanlar Players'a '–' ile girer). Değer = kategori z toplamı (havuzun kendi ort./std'si)."""
    global _FA
    if _FA is not None:
        return _FA
    import math
    tot = {}
    for r in _box():
        if r.get("played"):
            o = tot.setdefault(r["name"], {"gp": 0, **{c: 0 for c in STATS}})
            o["gp"] += 1
            for c in STATS:
                o[c] += r[c] or 0
    P = [(n, t) for n, t in tot.items() if t["gp"] and t["min"] / t["gp"] >= 12]
    if not P:
        _FA = set(); return _FA
    lg = {"fg": sum(t["fgm"] for _, t in P) / max(1, sum(t["fga"] for _, t in P)), "ft": sum(t["ftm"] for _, t in P) / max(1, sum(t["fta"] for _, t in P))}
    raw = lambda t: {"fg": t["fgm"] - lg["fg"] * t["fga"], "ft": t["ftm"] - lg["ft"] * t["fta"], "tov": -t["tov"], **{c: t[c] for c in ("tpm", "pts", "reb", "ast", "stl", "blk")}}
    R = [(n, raw(t)) for n, t in P]
    val = {n: 0 for n, _ in R}
    for c in ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov"):
        v = [r[c] for _, r in R]; m = sum(v) / len(v); sd = math.sqrt(sum((x - m) ** 2 for x in v) / len(v)) or 1
        for n, r in R:
            val[n] += CW.get(c, 1) * (r[c] - m) / sd
    _FA = set(sorted(val, key=lambda n: -val[n])[:top]) if top else {n for n, t in tot.items() if t["gp"]}   # top=None: everyone who has played (Serhat: "Hunter yok")
    return _FA


def player_names(weeks):
    """Kadrolardaki oyuncular → [orta ad, kısa ad], data/nba/players.json'dan (tek kaynak). Havuzda olmayan atlanır; site kendisi kısaltır."""
    sys.path.insert(0, os.path.join(ROOT, "lib"))
    from core import norm
    path = os.path.join(NBA, "players.json")
    if not os.path.exists(path):
        return {}
    db = {norm(p["name"]): [p["mid"], p["short"]] for p in json.load(open(path, encoding="utf-8"))["players"]}
    seen = {s["player"] for w in weeks for sl in (w.get("lineups") or {}).values() for s in sl}
    _r = json.load(open(os.path.join(LEAGUE, "rosters.json")))
    seen |= {n for pl in _r["teams"].values() for n in pl} | {n for pl in (_r.get("il") or {}).values() for n in pl}
    seen |= set(((draft_prices() or {}).get("prices") or {})) | fa_names()      # Players page: every rostered / drafted player + the best free agents
    return {n: db[norm(n)] for n in sorted(seen) if norm(n) in db}


def player_lines(weeks):
    """Haftaların oyuncu satırları (sadece o haftanın kilitli lineup'ındaki oyuncular; ESPN box score).
    Biten haftalar: oyuncu başına hafta toplamı. Süren hafta: gün gün (tarayıcı bugünü canlı ekler, çift sayım olmasın diye)."""
    box = _box()
    out = {}
    _r = json.load(open(os.path.join(LEAGUE, "rosters.json")))
    rostered = {n for pl in _r["teams"].values() for n in pl} | {n for pl in (_r.get("il") or {}).values() for n in pl}
    dp = draft_prices()
    rostered |= set((dp or {}).get("prices", {})) | fa_names()          # + every drafted player + the best free agents (Players page)
    for w in weeks:
        if not w.get("lineups"):
            continue
        names = {s["player"] for sl in w["lineups"].values() for s in sl} | rostered   # + everyone on a league roster (Player Stats)
        rows = [r for r in box if w["start"] <= r["date"] <= w["end"] and r["name"] in names and r.get("played")]
        SR = w.get("seg_ranges") or {}   # K577: a two-week matchup with a second lineup — a player counts only on the days he started
        if SR:
            rows = [r for r in rows if r["name"] not in SR or any(x <= r["date"] <= y for x, y in SR[r["name"]])]
        if w.get("final"):
            tot = {}
            for r in rows:
                o = tot.setdefault(r["name"], {"gp": 0, "team": r["team"], **{c: 0 for c in STATS}})
                o["gp"] += 1
                for c in STATS:
                    o[c] += r[c]
            out[w["week"]] = {"total": tot}
        else:
            days = {}
            for r in rows:
                days.setdefault(r["date"], {})[r["name"]] = {"team": r["team"], **{c: r[c] for c in STATS}}
            out[w["week"]] = {"days": days, "through": max(days) if days else ""}
    return out

GLOG = ("min", "pts", "reb", "ast", "stl", "blk", "tpm", "fgm", "fga", "ftm", "fta", "tov")


def game_logs(weeks):
    """Oyuncu kartı için maç maç satırlar (ESPN box score): kadrodaki / draft edilen / lineup'a giren herkes.
    oyuncu → [[tarih, rakip, min, pts, reb, ast, stl, blk, tpm, fgm, fga, ftm, fta, tov], ...] (eskiden yeniye; oynamadığı maç yok)."""
    _r = json.load(open(os.path.join(LEAGUE, "rosters.json")))
    names = {n for pl in _r["teams"].values() for n in pl} | {n for pl in (_r.get("il") or {}).values() for n in pl}
    names |= set(((draft_prices() or {}).get("prices") or {}))
    names |= {s["player"] for w in weeks for sl in (w.get("lineups") or {}).values() for s in sl} | fa_names()
    out = {}
    global GTEAM
    GTEAM = {}
    for r in sorted(_box(), key=lambda r: r["date"]):
        if r["name"] in names and r.get("played"):
            out.setdefault(r["name"], []).append([r["date"], r.get("opp", "")] + [round(r[c], 1) if c == "min" else int(r[c]) for c in GLOG])
            t = GTEAM.setdefault(r["name"], [])
            if not t or t[-1][1] != r.get("team"):
                t.append([r["date"], r.get("team")])
    GTEAM = {n: t for n, t in GTEAM.items() if len(t) > 1}   # K918: only players who changed NBA team this season: [[first date, team], ...]
    return out


GTEAM = {}


_INACT = None
_OLS = None


_ADV808 = None


def _ol_stale(n, v):
    """F100: durum metninin bir olgusu bozulduysa (events.py → outlook_stale.json) ve metin o zamandan beri yeniden yazılmadıysa
    site metni gizler: {"ol_stale": {"why", "since"}}. Görüş sonradan yazıldıysa (at > since) bayat sayılmaz."""
    global _OLS
    if _OLS is None:
        _OLS = (load_json(os.path.join(NBA_SEASON, "outlook_stale.json"), {}) or {}).get("players") or {}
    x = _OLS.get(n)
    # K811 (Serhat 4 Ara 22:29, Sensabaugh: "outlook before that diyor ama today"): the view was rewritten after the flag (at 09:54 > since 07:16)
    # but outlook_at kept the old date (Dec 2) — the later of the two counts
    if not (x and v.get("outlook") and max(v.get("outlook_at") or "", v.get("at") or "") <= (x.get("since") or "9")):
        return {}
    # K808 (Serhat 4 Ara 13:07, Barlow: "Started on Dec 1 … an update is on the way", the Dec 2 note had already judged that start and kept the
    # view): a Claude note written after the flag answered it — the outlook did not need rewriting; no banner (the date dot still says how old it is)
    global _ADV808
    if _ADV808 is None:
        _ADV808 = (load_json(os.path.join(NBA_SEASON, "advice.json"), {}) or {}).get("players") or {}
    if any((t.get("at") or "") > (x.get("since") or "9") for t in _ADV808.get(n) or [] if t.get("kind") in ("game", "review", "news", "status", "injury")):
        return {"ol_old": x.get("why", "")}
    if x.get("hide", True):
        return {"ol_stale": {"why": x.get("why", ""), "since": x.get("since", ""), **({"pre": True} if x.get("pre") else {})}}
    return {"ol_old": x.get("why", "")}   # KR-43: only old — the card marks it "outdated", the text stays


def _cut(t, n):
    """K286: metni kelime ortasında kesme; n'den uzunsa son tam kelimede kes ve "…" koy."""
    t = (t or "").strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(" ,;:.") + "…"


def _inactive(team, day, have):
    """K271 (Serhat 10–12 Kas: Sabonis, Diabate, Duren missing under "Did not play"): ESPN's box score lists only the dressed players, so
    an injured regular has no row. A player counts as inactive for a finished game when the team was his at that time (nearest box row;
    no rows this season → ESPN roster), he has no row that day, and he matters: 12+ minutes a game this season, on a league roster, or on
    ESPN's injury report now. Reason: the body part from ESPN's current note when the injury is at least as old as the game, else "inactive"."""
    global _INACT
    if _INACT is None:
        rows, by = _box(), {}
        for r in rows:
            by.setdefault(r["name"], []).append(r)
        inj = {i["name"]: i for i in load_json(os.path.join(RAW, "espn_injuries.json"), [])}
        ros = load_json(os.path.join(RAW, "espn_rosters.json"), {})
        lg = load_json(os.path.join(LEAGUE, "rosters.json"), {})
        owned = {n for L in (lg.get("teams") or {}).values() for n in L} | {n for L in (lg.get("il") or {}).values() for n in L}
        _INACT = (by, inj, ros, owned)
    by, inj, ros, owned = _INACT
    import re as _re
    out = []
    for n in set(by) | {n for n, v in ros.items() if v.get("team") == team and n in inj}:
        if n in have:
            continue
        rs = by.get(n) or []
        if rs:
            near = min(rs, key=lambda r: abs((dt.date.fromisoformat(r["date"]) - dt.date.fromisoformat(day)).days))
            if near["team"] != team:
                continue
            pl = [r for r in rs if r.get("played")]
            mpg = sum(r.get("min") or 0 for r in pl) / len(pl) if pl else 0
        else:
            mpg = 0
        i = inj.get(n)
        if not (mpg >= 12 or n in owned or (i and not rs)):
            continue
        if not rs and not (i and i.get("status") == "Out" and n in owned):
            continue      # never played this season: only an owned, injured player is worth a line
        why = ""
        if i and not any(r["date"] > day and r.get("played") for r in rs):     # hasn't played since: today's ESPN note is about this absence
            sh = i.get("short") or ""
            m = _re.search(r"\(([^)]+)\)", sh) or _re.search(r"\b(?:right|left) ([a-z]+)", sh, _re.I)
            why = m.group(1).strip().lower() if m else ""
        out.append([n, "Out · " + why if why else "Out"])
    return sorted(out)


def dnp_reasons(names):
    """K70: oyuncu kartında oynamadığı maçın sebebi (ESPN box score'daki DNP gerekçesi): oyuncu → {tarih: "Coach's decision" / "Left ankle sprain" …}."""
    out = {}
    for r in _box():
        if r["name"] in names and not r.get("played") and r.get("dnp") and r["dnp"] != "DNP":
            t = r["dnp"].strip().replace("/", " / ")
            out.setdefault(r["name"], {})[r["date"]] = t[:1].upper() + t[1:].lower()
    # K259 (Serhat 10 Kas, Reaves): an inactive player has no box row at all — his team played, he did not. The reason comes from
    # the injury news of that game ("Reaves (illness) has been ruled out for Monday's game", RotoWire / ESPN report) dated around the game.
    import datetime as _dt, re as _re
    box = _box(); tdays, pdays, pteam = {}, {}, {}
    for r in sorted(box, key=lambda r: r["date"]):
        tdays.setdefault(r["team"], set()).add(r["date"])
        if r["name"] in names:
            pdays.setdefault(r["name"], set()).add(r["date"]); pteam.setdefault(r["name"], []).append((r["date"], r["team"]))
    notes = {}
    nw = load_json(os.path.join(RAW, "news.json"), {}).get("players") or {}
    for n, xs in nw.items():
        for x in xs or []:
            if x.get("t") and x.get("at"): notes.setdefault(n, []).append((x["at"][:16], x["t"]))
    for i in load_json(os.path.join(RAW, "espn_injuries.json"), []):
        if i.get("name") and i.get("short") and i.get("date"): notes.setdefault(i["name"], []).append((i["date"] + "T00:00", i["short"]))
    OUTW = _re.compile(r"\b(ruled out|(?:is|was|will be) out|won't play|will not play|not play|sidelined|inactive|out for)\b", _re.I)
    for n, ns in notes.items():
        if n not in pteam:
            continue
        for d, tm in [(d, t) for (d0, t) in pteam[n][-1:] for d in sorted(tdays.get(t, ())) if d > pteam[n][0][0] and d not in pdays[n]]:
            lo = (_dt.date.fromisoformat(d) - _dt.timedelta(days=1)).isoformat() + "T12:00"
            hi = (_dt.date.fromisoformat(d) + _dt.timedelta(days=1)).isoformat() + "T12:00"
            day = _dt.date.fromisoformat(d).strftime("%A")
            for at, t in sorted(ns, reverse=True):
                m = _re.search(r"\(([^)]{2,40})\)", t)
                wd = _re.findall(r"\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b", t)
                if lo <= at <= hi and m and OUTW.search(t) and (not wd or day in wd):
                    out.setdefault(n, {}).setdefault(d, m.group(1).strip().capitalize()); break
    # K752 (Serhat 29 Kas 21:23, N. Powell: only the latest missed game kept "Hamstring"): news.json keeps a few items per player and
    # ESPN only today's note, so a reason found once is written to dnp_log.json and never lost; and a run of missed games with no game
    # played in between is one absence — the reason known for one of them is the reason for the others
    logp = os.path.join(NBA_SEASON, "dnp_log.json")
    log = load_json(logp, {}) or {}
    changed = False
    for n, ds in out.items():
        for d, t in ds.items():
            if log.get(n, {}).get(d) != t:
                log.setdefault(n, {})[d] = t; changed = True
    for n in names:
        for d, t in (log.get(n) or {}).items():
            out.setdefault(n, {}).setdefault(d, t)
    for n in list(out):
        if n not in pteam:
            continue
        team = pteam[n][-1][1]
        games = sorted(d for d in tdays.get(team, ()) if d > pteam[n][0][0])
        missed = [d not in pdays[n] for d in games]
        known = out[n]
        for i, d in enumerate(games):
            if not missed[i] or d in known:
                continue
            j = i                                  # nearest reason inside the same run of missed games (later first: the newest news)
            while j + 1 < len(games) and missed[j + 1] and games[j + 1] not in known:
                j += 1
            r = known.get(games[j + 1]) if j + 1 < len(games) and missed[j + 1] else None
            if not r:
                k = i
                while k - 1 >= 0 and missed[k - 1] and games[k - 1] not in known:
                    k -= 1
                r = known.get(games[k - 1]) if k - 1 >= 0 and missed[k - 1] else None
            if r:
                known[d] = r
    if changed:
        json.dump(log, open(logp, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    return out


def player_pos(names):
    """Oyuncu kartı: oyuncu → pozisyon (data/nba/players.json; isim eşleşmesi core.norm ile)."""
    sys.path.insert(0, os.path.join(ROOT, "lib"))
    from core import norm
    path = os.path.join(NBA, "players.json")
    if not os.path.exists(path):
        return {}
    db = {norm(p["name"]): p.get("pos", "") for p in json.load(open(path, encoding="utf-8"))["players"]}
    return {n: db[norm(n)] for n in names if db.get(norm(n))}

def ppos_all(names):
    """Pozisyon (Games, Players, kartlar): kadro ve maç oyuncuları + ESPN kadrolarındaki herkes (serbest oyuncular da).
    Önce players.json (G/F, F/C gibi), yoksa ESPN kadrosundaki pozisyon (G / F / C)."""
    p = os.path.join(RAW, "espn_rosters.json")
    espn = json.load(open(p)) if os.path.exists(p) else {}
    out = player_pos(set(names) | set(espn))
    for n, v in espn.items():
        if n not in out and v.get("pos"):
            out[n] = v["pos"]
    return out


def draft_prices():
    """Draft fiyatı (collectors/draft.py: günlük çekilmez; draft.json yoksa 2025 yedeği).
    prices: oyuncu → ödenen $ (kadroda olan kadro yazımıyla, bırakılan box score yazımıyla); by: oyuncu → draft eden takım (lig adıyla)."""
    sys.path.insert(0, os.path.join(ROOT, "collectors")); sys.path.insert(0, os.path.join(ROOT, "lib"))
    import draft
    from core import norm
    d = draft.load()
    if not d:
        return None
    r = json.load(open(os.path.join(LEAGUE, "rosters.json")))
    names = {n for pl in r["teams"].values() for n in pl} | {n for pl in (r.get("il") or {}).values() for n in pl}
    spell = {norm(n): n for n in {b["name"] for b in _box()}}          # box score spelling for players not on a roster now
    spell.update({norm(n): n for n in names})                          # roster spelling wins
    alias = {"game time": "Game Time Decision", "thnc": "TheHouseNegroCollective", "wonderkid": "Wonderkid"}
    teams = {norm(t): t for t in r["teams"]}
    src = d.get("raw") or []
    by = {}
    for p in src:
        t = p.get("team") or ""
        by[spell.get(norm(p["name"]), p["name"])] = alias.get(t.lower(), teams.get(norm(t), t))
    prices = {spell.get(k, k): v for k, v in d["prices"].items()}
    # F9: every season's draft we have (data/league/<season>/draft.json) → player → [[season, team, $], …], newest first
    hist = {}
    lroot = os.path.dirname(LEAGUE)
    for sd in sorted(os.listdir(lroot), reverse=True):
        fp = os.path.join(lroot, sd, "draft.json")
        if not os.path.exists(fp):
            continue
        for p in (json.load(open(fp, encoding="utf-8")).get("players") or []):
            t = (p.get("team") or "").strip(". ").replace(" ", "") if (p.get("team") or "").startswith(". s") else (p.get("team") or "")
            t = alias.get(t.lower(), teams.get(norm(t), "Game Time Decision" if norm(t).startswith("game time") else t))
            hist.setdefault(spell.get(norm(p["name"]), p["name"]), []).append([sd, t, p.get("price")])
    return {"season": d["season"], "fallback": d["fallback"], "prices": prices, "by": by, "hist": hist,
            "curve": sorted(d["prices"].values(), reverse=True), "spent": sum(d["prices"].values())}   # every sale, priciest first


def transactions():
    """Kadro hareketleri (data/league/<sezon>/transactions.json → moves; eski 'adds' da okunur): oyuncu → son alımı
    {team, date, faab, from_week}. Site: oyuncu kartı ve 'Waiver' satırı (gelecek haftadan geçerli)."""
    p = os.path.join(LEAGUE, "transactions.json")
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    mv = list(d.get("moves") or []) + [{**a, "type": "add"} for a in (d.get("adds") or [])]
    out = {}
    for a in sorted(mv, key=lambda a: a.get("date", "")):
        if a.get("type") == "add":
            out[a["player"]] = {"team": a.get("team", ""), "date": a.get("date", ""), "faab": a.get("faab"), "from": a.get("from_week")}
    return out


def _jsn(s):
    """Same key as the site's nm(): accents off, lower case, letters and digits only."""
    import re, unicodedata
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower())


def starter_pos():
    """Games tab Pos column: real starting positions from NBA.com (collectors/nba_pos.py).
    by: day → {player key: PG/SG/SF/PF/C} (last 21 days); last: player key → his most recent starting position."""
    p = os.path.join(RAW, "nba_starter_pos.json")
    if not os.path.exists(p):
        return {}
    J = json.load(open(p, encoding="utf-8"))
    gs = sorted(J.get("games", {}).values(), key=lambda g: g["date"])
    depth = {_jsn(n): v for n, v in (J.get("depth") or {}).items()}
    if not gs:
        return {"by": {}, "last": {}, "depth": depth}
    lo = (dt.date.fromisoformat(gs[-1]["date"]) - dt.timedelta(days=21)).isoformat()
    by, last = {}, {}
    for g in gs:
        for n, pos in g["pos"].items():
            k = _jsn(n); last[k] = pos
            if g["date"] >= lo:
                by.setdefault(g["date"], {})[k] = pos
    return {"by": by, "last": last, "depth": depth}


def depth_charts(n_games=10):
    """F224 (Serhat 29 Kas 00:01/00:06, NBA › Standings "her takımın depth chart'ını görmek istiyorum", "direk yap"): each NBA team's depth chart
    from what was actually played — no outside chart. Players on the team now (ESPN rosters); per player over the team's last `n_games` games:
    games, average minutes, starts in his last 5 games; position = ESPN depth position (PG / SG / SF / PF / C), else his latest NBA.com starting position,
    else ESPN's G / F / C. Each position: starters first (3+ starts in the last 5), then by minutes; out players kept (with the expected return),
    a player who has not played in the window and is not out is left off. → {team: {"PG": [[name, min, starts5, gp, out, ret], …], …}}"""
    box = [r for r in _box()]
    if not box:
        return {}
    ros = load_json(os.path.join(RAW, "espn_rosters.json"), {}) or {}
    sp = starter_pos()
    inj = {i["name"]: i for i in load_json(os.path.join(RAW, "espn_injuries.json"), []) or [] if is_out(i)}
    dates = {}
    for r in box:
        dates.setdefault(r["team"], set()).add(r["date"])
    by = {}
    for r in box:
        by.setdefault(r["name"], []).append(r)
    G2 = {"G": "SG", "F": "SF", "C": "C"}
    out = {}
    for name, x in ros.items():
        t = x.get("team")
        if not t or t not in dates:
            continue
        D = sorted(dates[t])[-n_games:]
        D5 = set(D[-5:])
        gs = [r for r in by.get(name, []) if r["team"] == t and r["date"] in D and r.get("played") and (r.get("min") or 0) > 0]
        o = inj.get(name)
        if not gs and not o:
            continue
        if not gs and o and not any(r.get("played") for r in by.get(name, [])):
            continue   # out all season and never played: not part of the rotation picture
        k = _jsn(name)
        pos = (sp.get("depth") or {}).get(k) or (sp.get("last") or {}).get(k) or G2.get((x.get("pos") or "F")[:1], "SF")
        mn = round(sum(r["min"] for r in gs) / len(gs), 1) if gs else 0
        st5 = sum(1 for r in sorted(gs, key=lambda r: r["date"])[-5:] if r.get("starter"))   # his own last 5 games (a starter back from a few missed games stays a starter)
        sg = [r for r in by.get(name, []) if r["team"] == t and r.get("played") and (r.get("min") or 0) > 0]
        smin = round(sum(r["min"] for r in sg) / len(sg), 1) if sg else 0
        out.setdefault(t, {}).setdefault(pos, []).append([name, mn, st5, len(gs), 1 if o else 0, (o or {}).get("return", "")[:10] if o else "", smin])
    # S415 (Serhat 29 Kas 00:32, "daha düzenli simetrik"): three per position — starters first, then minutes; an out player counts with his
    # season minutes (a hurt starter keeps his place, a hurt deep bench player drops off)
    for t, P in out.items():
        for pos, L in P.items():
            L.sort(key=lambda z: (-(z[2] >= 3 and not z[4]), -(z[6] if z[4] else z[1])))
            P[pos] = L[:3]
    return out


def game_turns():
    """F70 (Serhat 8 Kas, Games → Claude's takes "Interesting"): bir oyuncunun maçında durumu değişti mi — rolü (ilk 5 ↔ yedek: son iki
    oynadığı maçın ikisi de öteki roldeyse) ya da sakatlıktan dönüş (son oynadığı maçtan beri takımının 2+ maçını kaçırdı; koç kararları sayılmaz,
    takas sonrası sayılmaz). days: gün → {oyuncu anahtarı (_jsn): ["st" | "bn" | ["back", N], …]} (son 21 gün);
    now: oyuncu anahtarı → [son oynadığı gün, takım, son iki maçtaki rol "SB"] — bugünün canlı maçı için sitede aynı hesap."""
    rows = sorted(_box(), key=lambda r: r["date"])
    if not rows:
        return {}
    tg, by = {}, {}
    for r in rows:
        tg.setdefault(r["team"], set()).add(r["date"])
        by.setdefault(r["name"], []).append(r)
    tg = {t: sorted(v) for t, v in tg.items()}
    lo = (dt.date.fromisoformat(rows[-1]["date"]) - dt.timedelta(days=21)).isoformat()
    days, now = {}, {}
    for n, rs in by.items():
        k, seq = _jsn(n), []
        coach = {r["date"] for r in rs if not r.get("played") and "coach" in (r.get("dnp") or "").lower()}
        for r in rs:
            if not r.get("played"):
                continue
            st, d, t = bool(r.get("starter")), r["date"], r["team"]
            out = []
            if seq and all(s != st for _, s, _ in seq[-2:]):
                out.append("st" if st else "bn")
            if seq and seq[-1][2] == t:
                miss = [x for x in tg.get(t, []) if seq[-1][0] < x < d and x not in coach]
                if len(miss) >= 2:
                    out.append(["back", len(miss)])
            if out and d >= lo:
                days.setdefault(d, {})[k] = out
            seq.append((d, st, t))
        if seq and seq[-1][0] >= lo:
            now[k] = [seq[-1][0], seq[-1][2], "".join("S" if s else "B" for _, s, _ in seq[-2:])]
    return {"days": days, "now": now}


def prev_season():
    """Player cards: last season's per-game line, z-scores and our per-game rank (data/nba/<prev>/season.json).
    Keyed like the site's nm() so names match across sources (BBM writes 'Nikola Jokic')."""
    p = os.path.join(PREV_NBA, "season.json")
    if not os.path.exists(p):
        return {}
    d = json.load(open(p, encoding="utf-8"))
    keep = ("team", "g", "min", "pts", "tpm", "reb", "ast", "stl", "blk", "tov", "fgm", "fga", "ftm", "fta", "z", "rank")
    pl = {_jsn(n): {k: v[k] for k in keep if k in v} for n, v in d["players"].items()}
    ep = os.path.join(PREV_NBA, "espn_avgs.json")        # players BBM's export left out (collectors/prev_avgs.py): line only, no z / rank
    if os.path.exists(ep):
        for n, v in json.load(open(ep, encoding="utf-8")).items():
            if v and v.get("g") and _jsn(n) not in pl:
                pl[_jsn(n)] = {k: v[k] for k in keep if k in v}
    return {"season": d["season"], "pool": d.get("pool", 168), "n": d.get("players_in_file"), "players": pl}


CAREER_K = ("g", "min", "fgm", "fga", "ftm", "fta", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")


def career():
    """F2: older seasons per player (collectors/career.py → data/nba/career.json): {nm: [[year, g, min, fgm, …, tov], …]}, newest first.
    year = ESPN season year (2025 = 2024-25). Compact arrays: the card opens them behind "More seasons"."""
    p = os.path.join(NBA, "career.json")
    if not os.path.exists(p):
        return {}
    out = {}
    for n, ys in (json.load(open(p, encoding="utf-8")) or {}).items():
        rows = [[int(y)] + [round(float(v.get(k, 0) or 0), 1) for k in CAREER_K] for y, v in sorted((ys or {}).items(), reverse=True) if v.get("g")]
        if rows:
            out[_jsn(n)] = rows
    return out


def season_facts():
    """K178 / F61: per player and season (ESPN year: 2026 = 2025-26) → [box rank, NBA team]: the rank the takes and views use
    (player_history career: our own box-score rank where we have the box, else career_ranks) and his team that season (the last one if he
    moved). The card's More seasons rows use these instead of BBM's rank (Powell: BBM 78, ours 83)."""
    if _SF:
        return _SF
    d = (load_json(os.path.join(NBA, "player_history.json"), {}) or {}).get("players") or {}
    for n, v in d.items():
        e = {}
        for c in v.get("career") or []:
            if len(c) >= 4 and c[3]:
                e.setdefault(str(int(c[0][:4]) + 1), [None, ""])[0] = c[3]
        for sz, x in (v.get("seasons") or {}).items():
            tm = (x.get("teams") or [[""]])[-1][0] if x.get("teams") else ""
            if tm:
                e.setdefault(str(int(sz[:4]) + 1), [None, ""])[1] = tm
        if e:
            _SF[_jsn(n)] = e
    return _SF


_SF = {}


def day_files(out):
    """Games tab, past days: one small file per NBA day (site/out/days/<date>.json) from our own box scores, so the browser
    reads finished days from the site instead of asking ESPN again. Today stays live from ESPN."""
    d = os.path.join(out, "days")
    os.makedirs(d, exist_ok=True)
    by = {}
    for r in _box():
        by.setdefault(r["date"], []).append(r)
    sp = os.path.join(RAW, "espn_schedule_cache.json")
    sched = json.load(open(sp)) if os.path.exists(sp) else {}
    idx = []
    for day, rows in sorted(by.items()):
        games, players, dnp = {}, {}, {}
        for r in rows:
            g = games.setdefault(r["gid"], {"id": r["gid"], "state": "post", "detail": "Final", "start": "", "teams": [], "home": "", "score": {}})
            for t in (r["team"], r.get("opp", "")):
                if t and t not in g["teams"]:
                    g["teams"].append(t)
            if not r.get("played"):
                dnp.setdefault(r["team"], []).append([r["name"], r.get("dnp") or "DNP"])     # K188: Games → "Did not play" under each team
                continue
            g["score"][r["team"]] = g["score"].get(r["team"], 0) + int(r["pts"])
            players[_jsn(r["name"])] = {"name": r["name"], "st": bool(r.get("starter")), "team": r["team"], "ej": bool(r.get("ejected")),
                                        **{c: (round(r[c]) if c == "min" else int(r[c])) for c in STATS}}
        for tm in {r["team"] for r in rows}:     # K271: injured / inactive regulars have no row in ESPN's box score at all
            have = {r["name"] for r in rows if r["team"] == tm}
            for n, why in _inactive(tm, day, have):
                dnp.setdefault(tm, []).append([n, why])
        ha = {e["id"]: e for e in sched.get(day.replace("-", ""), [])}
        for g in games.values():
            e = ha.get(g["id"])
            g["teams"] = [e["away"], e["home"]] if e else g["teams"][:2]     # away first, like ESPN
            g["home"] = e["home"] if e else ""
        json.dump({"date": day, "games": list(games.values()), "players": players, "inj": {}, "dnp": dnp}, open(os.path.join(d, f"{day}.json"), "w"), ensure_ascii=False)
        want = {e["id"] for e in sched.get(day.replace("-", ""), [])}
        if want and want <= set(games):                       # only a complete day (every scheduled game saved) is served from the site
            idx.append(day)
    return idx


def roster_check():
    """rosters.json: bir oyuncu hem aktif kadroda hem IL'de olamaz (iki ayrı bilgi: şu anki kadro / IL)."""
    r = json.load(open(os.path.join(LEAGUE, "rosters.json")))
    bad = [(t, n) for t, pl in (r.get("il") or {}).items() for n in pl if n in r["teams"].get(t, [])]
    if bad:
        raise SystemExit(f"rosters.json: hem kadroda hem IL'de: {bad}")


def _fits(slot, pos):
    """Yahoo slot (G / F / C / Util) ← player's positions ("G/F", "PG", "SF" …)."""
    if slot in ("Util", "UTIL"):
        return True
    ps = set(str(pos).replace(",", "/").split("/"))
    want = {"G": {"G", "PG", "SG"}, "F": {"F", "SF", "PF"}, "C": {"C"}}.get(slot, {slot})
    return bool(ps & want)


def _season_values(weeks):
    """Season per-game value (sum of 9-cat z, same method as the site) and latest NBA team per player, from our box scores."""
    box = [x for x in _box() if x.get("played")]
    tot, team = {}, {}
    for x in sorted(box, key=lambda x: x["date"]):
        o = tot.setdefault(x["name"], {"gp": 0, **{c: 0 for c in ("pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta")}})
        o["gp"] += 1
        for c in o:
            if c != "gp":
                o[c] += x.get(c) or 0
        team[x["name"]] = x.get("team", "")
    N = (league_norms(weeks).get(weeks[-1]["week"]) or {}).get("season", {}).get("pg")
    if not N:
        return {}, team
    K = ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")
    def v(t):
        k = 1 / t["gp"]
        d = {"fg": t["fgm"] - N["lg"]["fg"] * t["fga"], "ft": t["ftm"] - N["lg"]["ft"] * t["fta"], "tov": -t["tov"], **{c: t[c] for c in ("tpm", "pts", "reb", "ast", "stl", "blk")}}
        return sum((d[c] * k - N[c][0]) / N[c][1] for c in K)
    return {n: v(t) for n, t in tot.items()}, team


def _roster_for(k, ros, il):
    """K365 (Serhat 16 Kas): rosters.json is Yahoo's latest roster (Monday's waivers included, from_week = next week). Week k's roster =
    that, minus moves that count only from a later week (an add from W6 is not in W5; a drop from W6 still plays W5), and pending
    trades (sources/manual/pending_trades.json) in from their week. {team: (active, il)}."""
    T = load_json(os.path.join(LEAGUE, "transactions.json"), {}) or {}
    P = load_json(os.path.join(LEAGUE, "sources", "manual", "pending_trades.json"), {}) or {}
    out = {t: (list(pl), list(il.get(t, []))) for t, pl in ros.items()}
    for m in sorted(T.get("moves") or [], key=lambda m: (m.get("date", ""), m.get("time", "")), reverse=True):
        fw = m.get("from_week") or 0
        if fw <= k or m.get("team") not in out:
            continue
        pl, ilt = out[m["team"]]
        if m.get("type") == "add" and m["player"] in pl:
            pl.remove(m["player"])
        elif m.get("type") == "drop" and m["player"] not in pl and m["player"] not in ilt and not any(m["player"] in v[0] + v[1] for v in out.values()):
            pl.append(m["player"])
    for tr in P.get("trades") or []:
        # K381 (Serhat 16 Kas, "default kadrom sıçmış"): a trade Yahoo already shows (done) is in rosters.json — the weeks before its week
        # still had the old roster, so it is undone for them (else W5 got LaVine, missed Yahoo's W5 lineup and fell back to a made-up one)
        if not tr.get("week") or (tr.get("done") and tr["week"] <= k):
            continue
        for t, x in (tr.get("teams") or {}).items():
            if t not in out:
                continue
            pl, ilt = out[t]
            if tr["week"] <= k:    # in from that week (the Yahoo read may not show it yet)
                out[t] = ([p for p in pl if p not in x["out"]] + [p for p in x["in"] if p not in pl], [p for p in ilt if p not in x["out"]])
            else:                  # not yet: the old roster
                out[t] = ([p for p in pl if p not in x["in"]] + [p for p in x["out"] if p not in pl and p not in ilt], ilt)
    return out


def upcoming_weeks(weeks):
    """Weeks after the last week file, from data/league/<sezon>/schedule.json: matchups, games per NBA team, and the current
    rosters in the latest lineup's slots (a preview: managers can still change lineups)."""
    import datetime as _dt
    p = os.path.join(LEAGUE, "schedule.json")
    if not os.path.exists(p) or not weeks:
        return []
    sch = json.load(open(p, encoding="utf-8")).get("weeks", {})
    scp = os.path.join(RAW, "espn_schedule_cache.json")
    cache = json.load(open(scp)) if os.path.exists(scp) else {}
    last = weeks[-1]
    r = json.load(open(os.path.join(LEAGUE, "rosters.json")))
    ros, il = r["teams"], r.get("il") or {}
    lu = last.get("lineups") or {}
    elig = r.get("positions") or {}
    ppos = ppos_all({n for pl in ros.values() for n in pl})
    val, nba_of = _season_values(weeks)
    out = []
    for k in sorted((int(x) for x in sch), key=int):
        if k <= last["week"]:
            continue
        e = sch[str(k)]
        cs, ce = CAL.week_range(k)   # K575: Yahoo's two-week matchups (settings.json → long_weeks)
        start = e.get("start") or cs.isoformat()
        end = e.get("end") or ce.isoformat()
        games = {}
        for d, gl in cache.items():
            iso = f"{d[:4]}-{d[4:6]}-{d[6:]}"
            if start <= iso <= end:
                for g in gl:
                    for t in (g["home"], g["away"]):
                        games[t] = games.get(t, 0) + 1
        lineups = {}
        # Serhat 13 Kas ("gelecek haftaki kadromda hâlâ Markkanen ilk 10'da"): the first upcoming week shows the lineup as it is set on
        # Yahoo right now (collectors/yahoo_pages.py → sources/yahoo_next.json, read before the lock; it can still change), not this
        # week's slots carried over. A team whose saved lineup no longer matches the roster falls back to the old way.
        nx0 = load_json(os.path.join(LEAGUE, "sources", "yahoo_next.json"), {}) or {}
        nx = nx0 if nx0.get("week") == k else (nx0.get("after") or {})   # K365: Monday before the lock, W+1 comes as "after"
        nxl = (nx.get("lineups") or {}) if nx.get("week") == k else {}
        # Serhat 24 Kas 21:01: the later Mondays read from Yahoo (yahoo_next.json → "more"): a week's own Monday when nothing else has it,
        # a two-week matchup's second Monday as a segment (lib/weeks.merge_segments: "part" for players of one half only)
        mk = [g for g in nx0.get("more") or [] if g.get("week") == k]
        if not nxl:
            g0 = next((g for g in mk if g.get("date") == start), None)
            if g0:
                nxl, nx = g0["lineups"], {"week": k, "at": nx0.get("at", "")}
        segs = [g for g in mk if g.get("date", "") > start]
        lastL = {}
        rk = _roster_for(k, ros, il)
        for t, pl0 in ros.items():
            pl, ilt = rk[t]
            y = nxl.get(t) or []
            okL = lambda y: y and {sl["player"] for sl in y} == set(pl) | set(ilt) and sum(1 for sl in y if sl.get("starter")) <= 10   # K325: an empty slot on Yahoo (9 starters) is real
            if okL(y):
                sg = [g for g in segs if okL((g.get("lineups") or {}).get(t))]
                if sg:
                    from weeks import merge_segments
                    m = merge_segments({"start": start, "end": end, "lineups": {t: y}, "segments": [{"from": g["date"], "lineups": {t: g["lineups"][t]}} for g in sg]})
                    po = [sl["pos"] for sl in y if sl.get("starter")]
                    ml = [dict(sl) for sl in m["lineups"][t]]
                    st_, bn_ = [sl for sl in ml if sl.get("starter") and sl.get("pos") not in ("BN", "IL")], [sl for sl in ml if not (sl.get("starter") and sl.get("pos") not in ("BN", "IL"))]
                    st_.sort(key=lambda sl: po.index(sl["pos"]) if sl["pos"] in po else len(po))   # a one-half starter next to his slot (F among the F's)
                    lineups[t] = st_ + bn_
                    lastL[t] = [dict(sl) for sl in sg[-1]["lineups"][t]]   # the weeks after start from the latest Monday's lineup
                    continue
                lineups[t] = [dict(sl) for sl in y]
                continue
            kept = lambda sl: sl["player"] in pl or sl["player"] in ilt
            have = {sl["player"] for sl in lu.get(t, []) if kept(sl)}
            bench = [n for n in pl if n not in have]
            # K12: a starter dropped since the last lineup leaves his slot open — fill it like a manager would:
            # the best eligible bench player (season per-game value), so the preview doesn't show a false EMPTY.
            # K212 (Serhat 8 Kas): the stand-in takes the dropped player's place in the lineup (F among the F's), not the end of the starters
            slots = []
            for sl in lu.get(t, []):
                if kept(sl):
                    slots.append(dict(sl))
                    continue
                if not sl.get("starter") or sl.get("pos") == "IL":
                    continue
                ok = [n for n in bench if _fits(sl["pos"], elig.get(n) or ppos.get(n, ""))]
                if not ok:
                    continue
                b = max(ok, key=lambda n: val.get(n, -99))
                bench.remove(b)
                slots.append({"pos": sl["pos"], "player": b, "nba": nba_of.get(b, ""), "starter": True, "auto": True})
            slots += [{"pos": "BN", "player": n, "nba": nba_of.get(n, ""), "starter": False} for n in bench]
            lineups[t] = slots
        out.append({"week": k, "start": start, "end": end, "matchups": e.get("matchups", []), "games": games, "lineups": lineups,
                    **({"lineups_at": nx.get("at") or nx0.get("at", "")} if nxl else {})})
        lu = {**lineups, **lastL}   # K325 (Serhat 15 Kas: "iki hafta sonraki hâlâ eski"): the weeks after start from this week's preview (Yahoo's lineup when known)
    return out

def league_norms(weeks, top_n=None):
    """Z-score için lig geneli ortalama ve std (Basketball Monster usulü, dinamik havuz).
    Havuz = periyotta değeri en yüksek top_n NBA oyuncusu (varsayılan 14 takım x 12 kadro = 168).
    İki geçiş: önce tüm oyuncularla değer hesaplanır, ilk N seçilir, normlar o N ile yeniden hesaplanır, N yeniden seçilir.
    Her periyotta (hafta / sezon-o-haftaya-kadar) baştan seçildiği için sezonda yükselen oyuncu havuza kendiliğinden girer.
    Seçim totals değerine göre (maç sayısı önemli); 'pg' normları aynı havuzun maç başı değerleriyle hesaplanır.
    norms[hafta][week|season][tot|pg] = {kategori: [ort, std], 'lg': {fg, ft}, 'n': havuz}. FG%/FT% etki = yapılan - lig% x denenen."""
    import math
    if top_n is None:
        st = json.load(open(os.path.join(LEAGUE, "settings.json"))) if os.path.exists(os.path.join(LEAGUE, "settings.json")) else {}
        top_n = int(st.get("zpool", 168))
    box = [r for r in _box() if r.get("played")]
    stats = ["pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta"]
    K = ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")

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
        ent = {"lg": lg, "n": len(pool)}
        for c in K:
            v = [r[c] for r in R]
            m = sum(v) / max(1, len(v))
            ent[c] = [round(m, 4), round(math.sqrt(sum((x - m) ** 2 for x in v) / max(1, len(v))) or 1, 4)]
        return ent

    def value(t, ent, pg):
        r = raw(t, ent["lg"], pg)
        return sum(CW.get(c, 1) * (r[c] - ent[c][0]) / ent[c][1] for c in K)

    out = {}
    for w in weeks:
        out[w["week"]] = {}
        for scope, lo in (("week", w["start"]), ("season", weeks[0]["start"])):
            tot = {}
            for r in box:
                if lo <= r["date"] <= w["end"]:
                    o = tot.setdefault(r["name"], {"gp": 0, **{c: 0 for c in stats}})
                    o["gp"] += 1
                    for c in stats:
                        o[c] += r[c] or 0
            allp = list(tot.values())
            pool = allp
            for _ in range(2):
                if not pool:
                    break
                ent = norms(pool, False)
                pool = sorted(allp, key=lambda t: -value(t, ent, False))[:top_n]
            if pool:
                tot_n = norms(pool, False)
                tot_n["zs"] = [round(value(t, tot_n, False), 2) for t in pool]      # z sums of the pool, best first ($ curves: rank, replacement)
                tot_n["zs"].sort(reverse=True)
                out[w["week"]][scope] = {"tot": tot_n, "pg": norms(pool, True)}
            else:
                out[w["week"]][scope] = {}
    return out


def _overnight():
    try:
        import overnight
        return overnight.important(hours=72)
    except Exception as e:
        print("overnight atlandı:", str(e)[:200])
        return []


def nba_sched(weeks):
    """Player card: NBA games of the season (date → [[home, away]]): this / next week counts, the next game, and missed games in the log."""
    p = os.path.join(RAW, "espn_schedule_cache.json")
    sc = json.load(open(p)) if os.path.exists(p) else {}
    st = weeks[0]["start"] if weeks else "0000"   # whole season: the card's game log also lists the games he missed (K14)
    out = {}
    for d, games in sorted(sc.items()):
        iso = f"{d[:4]}-{d[4:6]}-{d[6:]}"
        if iso >= st:
            out[iso] = [[g["home"], g["away"]] + ([g["at"]] if g.get("at") else []) for g in games]   # [home, away, tip-off UTC] (15 Kas)
    return out


def week_schedule(weeks):
    """Süren haftanın NBA programı: tarih → o gün oynayan takımlar (kalan maç sayısı için)."""
    p = os.path.join(RAW, "espn_schedule_cache.json")
    sc = json.load(open(p)) if os.path.exists(p) else {}
    cur = next((w for w in weeks if not w.get("final")), None)
    if not cur:
        return {}
    out = {}
    for d, games in sc.items():
        iso = f"{d[:4]}-{d[4:6]}-{d[6:]}"
        if cur["start"] <= iso <= cur["end"]:
            out[iso] = sorted({t for g in games for t in (g["home"], g["away"])})
    return out


ESPN_TAG = {"Out": "O", "Day-To-Day": "DTD", "Questionable": "Q", "Doubtful": "D", "Probable": "P", "Suspension": "SUSP"}


def espn_tag(i):
    """K261 (Serhat 10 Kas, Markkanen "0 GP · O" while ESPN said "questionable for Tuesday"): one ESPN injury entry → Yahoo-like tag.
    The note decides for the next game: "questionable" → Q, "doubtful" → D, "probable" → P, "game-time decision" → GTD — also when the
    status still says Out (ESPN upgrades the note before the status). Out only when nothing in the note says he may play. The same rule
    runs in the browser (template.html → espTag)."""
    import re as _re
    st, sh = i.get("status") or "", i.get("short") or ""
    if st == "Out" and _re.search(r"\b(?:won'?t|will not|did not|didn'?t) return to\b", sh, _re.I):
        # K449 (Serhat 19 Kas, Caruso): "won't return to Wednesday's game" is an in-game exit — ESPN's Out is for that game. The long note
        # says what comes next ("questionable for Friday"); without one he is day-to-day, not out.
        lg = i.get("long") or ""
        for pat, t in ((r"\bquestionable\b", "Q"), (r"\bdoubtful\b", "D"), (r"\bprobable\b", "P"), (r"\bgame-time decision\b", "GTD"), (r"\b(?:ruled out|will miss|out for)\b", "O")):
            if _re.search(pat, lg, _re.I):
                return t
        return "DTD"
    if st == "Day-To-Day" or (st == "Out" and not _re.search(r"\b(ruled out|out for|will miss|won't play|will not play|sidelined)\b", sh, _re.I)):
        for pat, t in ((r"\bquestionable\b", "Q"), (r"\bdoubtful\b", "D"), (r"\bprobable\b", "P"), (r"\bgame-time decision\b", "GTD")):
            if _re.search(pat, sh, _re.I):
                return t
    return ESPN_TAG.get(st, st[:4].upper())


_OUTN = None


_PRR = None


def _proj_ros_rank():
    """K884: each player's rest-of-season projection rank (proj_week.json)."""
    global _PRR
    if _PRR is None:
        P = (load_json(os.path.join(NBA_SEASON, "proj_week.json"), {}) or {}).get("players") or {}
        _PRR = {n: (x.get("ros") or {}).get("rank") for n, x in P.items() if (x.get("ros") or {}).get("rank")}
    return _PRR


_LGC = None


def _lg_ctx():
    """K879: ESPN entries, box rows by player and the season's last scheduled day for collectors/label_guard."""
    global _LGC
    if _LGC is None:
        I = {i["name"]: i for i in load_json(os.path.join(RAW, "espn_injuries.json"), []) or [] if i.get("name")}
        by = {}
        try:
            for ln in open(BOX, encoding="utf-8"):
                r = json.loads(ln)
                by.setdefault(r["name"], []).append(r)
        except OSError:
            pass
        days = sorted(re.sub(r"\D", "", d) for d, g in (load_json(os.path.join(RAW, "espn_schedule_cache.json"), {}) or {}).items() if g)
        _LGC = (I, by, dt.datetime.strptime(days[-1][:8], "%Y%m%d").date() if days else None)
    return _LGC


def _label_guard(name, v, lb):
    """K879 (Serhat 26 Ara 18:08): a ROSTER / BUBBLE / STREAM / WATCH / STASH label the facts have overtaken is withheld until Claude's
    review (events.py opens it): out for the season / stepping away (all five), Out 8+ more days (the four 'now' labels), or the teammate
    whose absence made the role has played since the view (the four 'now' labels)."""
    if not lb:
        return lb
    import tiers as TR
    head = TR.label_parts(lb)[0]
    if head not in LG.NOW_LABELS + ("STASH",):
        return lb
    I, by, end = _lg_ctx()
    i, today = I.get(name), dt.date.today()
    if LG.gone(i, end) or (head != "STASH" and (LG.long_out(i, today) or LG.role_ended(name, v, by))):
        return TR.SEP.join(TR.label_parts(lb)[1:]) or None
    # K914 (Serhat 29 Ara 12:36, Hyland): hurt himself, borrowed role, under 6 usable games before the teammate returns → WATCH, not ROSTER
    if head in ("ROSTER", "BUBBLE") and LG.short_hurt(name, v, i, (_PJW().get("players") or {}).get(name), by, today):
        return TR.SEP.join(["WATCH"] + TR.label_parts(lb)[1:])
    return lb


def _out_now():
    """K848: players ESPN lists as out right now."""
    global _OUTN
    if _OUTN is None:
        _OUTN = {i["name"] for i in load_json(os.path.join(RAW, "espn_injuries.json"), []) or [] if is_out(i)}
    return _OUTN


def is_out(i):
    """K261: really out (remaining games not counted) — ESPN Out and its note doesn't say he may play."""
    return espn_tag(i) == "O"


def _nba_today():
    """The NBA day (US Eastern date) — a game is listed under it."""
    return (dt.datetime.utcnow() - dt.timedelta(hours=5)).date().isoformat()


def out_now(i):
    """K871 (Serhat 23 Ara, Caruso "bugün out mu, 0 maç görünüyor"): ESPN keeps "Out" after the game it was given for ("ruled out for
    Tuesday's game") until the next report; once its return date is today or past, he is day-to-day for today, not out."""
    r = str(i.get("return") or "")[:10]
    return is_out(i) and not (r and r <= _nba_today())


def na_list(weeks):
    """Yahoo NA (manual week file `inactive`) of unfinished weeks — K870 (Serhat 23 Ara, Kevin Porter Jr. 0 GP): a player with a box-score game
    in the week (or in the last 7 days) is not NA, whatever an old list carried forward says."""
    played = {r["name"] for r in _box() if r.get("played") and r["date"] >= (dt.date.today() - dt.timedelta(days=7)).isoformat()}
    out = set()
    for w in weeks:
        if w.get("final"):
            continue
        a, e = w.get("start") or "", w.get("end") or ""
        inweek = {r["name"] for r in _box() if r.get("played") and a <= r["date"] <= e}
        out |= {n for n in (w.get("inactive") or []) if n not in played and n not in inweek}
    return sorted(out)


def injured_out(weeks):
    """Lineup players ESPN lists as Out: like Yahoo, their remaining games are not counted (K261: questionable / day-to-day are not out)."""
    p = os.path.join(RAW, "espn_injuries.json")
    inj = json.load(open(p)) if os.path.exists(p) else []
    names = {s["player"] for w in weeks for sl in (w.get("lineups") or {}).values() for s in sl}
    return sorted({i["name"] for i in inj if out_now(i) and i["name"] in names} | set(na_list(weeks)))


def injury_status(weeks):
    """Every player on ESPN's injury report → short tag like Yahoo (O = out, DTD = day-to-day, Q = questionable; K261: espn_tag)."""
    p = os.path.join(RAW, "espn_injuries.json")
    inj = json.load(open(p)) if os.path.exists(p) else []
    return {i["name"]: ("DTD" if espn_tag(i) == "O" and not out_now(i) else espn_tag(i)) for i in inj if i.get("name")}   # everyone on ESPN's report (K20); K871: an Out past its return date is DTD


def load_json(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


EAST = {"ATL","BOS","BKN","CHA","CHI","CLE","DET","IND","MIA","MIL","NYK","ORL","PHI","TOR","WAS"}
def nba_standings():
    """F11: NBA standings from our box scores (every finished game is in the box file): conference, W-L, GB, last 10, streak, home / away."""
    games = {}
    for r in _box():
        g = games.setdefault(r["gid"], {"date": r["date"], "pts": {}})
        g["pts"][r["team"]] = g["pts"].get(r["team"], 0) + int(r.get("pts") or 0)
    res = {}
    for g in sorted(games.values(), key=lambda g: g["date"]):
        if len(g["pts"]) != 2:
            continue
        (a, pa), (b, pb) = g["pts"].items()
        if pa == pb:
            continue
        res.setdefault(a, []).append(pa > pb); res.setdefault(b, []).append(pb > pa)
    out = {"E": [], "W": []}
    for t, rs in res.items():
        w = sum(rs); l = len(rs) - w; s = 1
        while s < len(rs) and rs[-1 - s] == rs[-1]:
            s += 1
        out["E" if t in EAST else "W"].append({"t": t, "w": w, "l": l, "l10": [sum(rs[-10:]), len(rs[-10:]) - sum(rs[-10:])], "st": ("W" if rs[-1] else "L") + str(s)})
    for k, v in out.items():
        v.sort(key=lambda x: (-(x["w"] / max(1, x["w"] + x["l"])), -x["w"], x["t"]))
        if v:
            top = v[0]
            for x in v:
                x["gb"] = ((top["w"] - x["w"]) + (x["l"] - top["l"])) / 2
    out["through"] = max((g["date"] for g in games.values()), default="")
    return out


def game_results():
    """F24: final score of every game in the box file, "date|TEAM" → [team pts, opponent pts] (sum of the box score)."""
    pts, opp = {}, {}
    for r in _box():
        k = (r["gid"], r["team"]); pts[k] = pts.get(k, 0) + int(r.get("pts") or 0); opp[k] = (r["date"], r.get("opp", ""))
    out = {}
    for (gid, t), v in pts.items():
        d, o = opp[(gid, t)]
        if (gid, o) in pts:
            out[f"{d}|{t}"] = [v, pts[(gid, o)]]
    return out


def rostered():
    """F23: ESPN % rostered + change. Our own daily snapshots (espn_ownership_hist.json): change over up to 3 days;
    until we have two days, ESPN's own change number (days = 0). name → [pct, change, days]."""
    own = load_json(os.path.join(RAW, "espn_ownership.json"), {})
    hist = load_json(os.path.join(RAW, "espn_ownership_hist.json"), {})
    ds = sorted(hist)
    out = {}
    if len(ds) >= 2:
        last = ds[-1]; d0 = dt.date.fromisoformat(last) - dt.timedelta(days=3)
        base = next((d for d in ds if d >= d0.isoformat()), ds[0])
        if base == last: base = ds[-2]
        days = (dt.date.fromisoformat(last) - dt.date.fromisoformat(base)).days
        for n, v in own.items():
            b = hist[base].get(n)
            out[n] = [v["pct"], round(v["pct"] - b, 1) if b is not None else None, days]
    else:
        out = {n: [v["pct"], v.get("chg"), 0] for n, v in own.items()}
    return out


_LR, _HOME = {}, {}


def _vs(g):
    """'vs' at home, '@' away (ESPN schedule cache: game id → home team)."""
    if not _HOME:
        sc = load_json(os.path.join(RAW, "espn_schedule_cache.json"), {}) or {}
        _HOME.update({e["id"]: e.get("home", "") for v in sc.values() for e in v if e.get("id")} or {"": ""})
    h = _HOME.get(g.get("gid"))
    return "@" if h and h != g["team"] else "vs"


def _last_rank():
    """Last season's per-game rank by player name. K178: our own box rank (player_history career — the one the views use); BBM's (season.json) only if missing."""
    if not _LR:
        p = os.path.join(PREV_NBA, "season.json")
        d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        _LR.update({n: v["rank"] for n, v in (d.get("players") or {}).items() if v.get("rank")})
        y, sf = (str(int(str(d["season"])[:4]) + 1) if d.get("season") else ""), season_facts()   # K178: our box rank (player_history), BBM's only as a fallback
        for n in set(_LR) | set(((load_json(os.path.join(NBA, "player_history.json"), {}) or {}).get("players") or {})):
            r = (sf.get(_jsn(n)) or {}).get(y)
            if r and r[0]:
                _LR[n] = r[0]
        _LR.setdefault("", 0)
    return _LR


def _basis(eid, name, rows_by, inj, news, at=""):
    """F39 (Serhat 3 Nov): what a take is based on, as plain facts built here (never by Claude): the game line, the injury note,
    the stats at the time of a weekly review, or the trade; plus the newest headline about the player before the take."""
    import datetime as _dt
    parts = (eid or "").split(":")
    kind, date = parts[0], next((x for x in parts[2:] if len(x) == 10 and x[4] == "-"), "")   # ids may end with ":v2" (F41 rules rewrite)
    rs = rows_by.get(name, [])
    f1 = lambda x: f"{x:.1f}"
    md = lambda d: (lambda x: x.strftime("%b ") + str(x.day))(_dt.date.fromisoformat(d[:10])) if d else ""
    out = None
    if kind == "game":
        g = next((r for r in rs if r["date"] == date), None)
        if g:
            res = ""
            if g.get("margin") is not None:
                res = f" · {'W' if g['margin'] > 0 else 'L'} by {abs(int(g['margin']))}"
            out = {"t": "game", "x": f"{md(date)} {_vs(g)} {g['opp']} · {int(g['min'])} min{' · bench' if not g.get('starter') else ''} · "
                   f"{int(g['pts'])} pts, {int(g['reb'])} reb, {int(g['ast'])} ast, {int(g['stl'])} stl, {int(g['blk'])} blk, {int(g['tpm'])} 3s, {int(g['tov'])} to · "
                   f"{int(g['fgm'])}/{int(g['fga'])} FG, {int(g['ftm'])}/{int(g['fta'])} FT{' · ' + str(int(g['pf'])) + ' fouls' if (g.get('pf') or 0) >= 5 else ''}{res}"}
    elif kind in ("injury", "status"):   # K17: status = an injury report update between games (events.py, 4 Kas)
        i = inj.get(name)
        # K582 (Serhat 22 Kas, Powell): the line is what was known when the note was written — the newest injury headline before the note;
        # ESPN's entry is today's (it was rewritten at 16:25, the 07:56 note showed the later "diagnosed" sentence)
        _hb = [x for x in (news.get(name) or []) if x.get("t") and at and x.get("at", "") <= at and x.get("ty") != "Story"]
        if at and _hb and (not i or str(i.get("date") or "") >= at[:10]):
            out = {"t": "injury", "x": _cut(_hb[0]["t"], 200)}
            return out
        out = {"t": "injury", "x": (f"{i.get('status', 'Out')}: {_cut(i.get('short', ''), 150)}" + (f" · ESPN return ~{md(i['return'])}" if i.get("return") else "")) if i else f"{md(date)} · listed out"}
    elif kind == "news":
        h = next((x for x in (news.get(name) or []) if x.get("t")), None)
        out = {"t": "news", "x": h["t"][:200]} if h else None
    elif kind == "trade":
        out = {"t": "trade", "x": f"Moved {parts[2].replace('>', ' → ')}" if len(parts) > 2 else "Trade"}
    elif kind == "review":
        b = [r for r in rs if r["date"] <= date] if date else rs
        if b:
            n = len(b); a = lambda k: sum(r[k] for r in b) / n
            fga, fta = sum(r["fga"] for r in b), sum(r["fta"] for r in b)
            pc = lambda m, a_: ("1.000" if a_ and m == a_ else f"{m / a_:.3f}"[1:]) if a_ else "–"
            # K50 (Serhat 3 Nov): the averages are in the card's Averages block; the review line says only where he stands
            out = {"t": "review", "x": f"Season to {md(date)}: {n} GP · {f1(a('min'))} min · {pc(sum(r['fgm'] for r in b), fga)} FG, "
                   f"{pc(sum(r['ftm'] for r in b), fta)} FT" + (f" · last season #{ls}" if (ls := _last_rank().get(name)) else "")}
    if kind == "game" and date:
        # K474 (Serhat 20 Kas 08:24, Kel'el Ware): the game's news is from after his previous game up to the morning after (UTC; an ET evening game's
        # "is starting" note is already the next day in UTC) — not the newest headline of any age before the date (a 6-day-old "won't start Friday")
        prev = max((r["date"] for r in rs if r["date"] < date), default="")
        hi = (_dt.date.fromisoformat(date) + _dt.timedelta(days=1)).isoformat() + "T12:00"
        hl = [x for x in (news.get(name) or []) if x.get("t") and (not prev or x.get("at", "")[:10] > prev) and x.get("at", "") <= hi][:1]
    else:
        hl = [x for x in (news.get(name) or []) if x.get("t") and (not date or x.get("at", "")[:10] <= date or kind != "game") and (not at or x.get("at", "") <= at)][:1]   # K582: never a headline from after the note
    # K425 (Serhat 18 Kas, G. Allen): ESPN's injury note and the RotoWire headline are often the same sentence; show it once
    _nz = lambda z: __import__("re").sub(r"[^a-z0-9]", "", str(z).lower())
    if out is not None and hl and out.get("t") == "injury" and (k := _nz(hl[0]["t"])[:40]) and _nz(out.get("x", "").split(": ", 1)[-1])[:40] == k:
        hl = []
    if out is not None and hl and hl[0].get("ty") != "Story" and kind != "news":
        out["n"] = hl[0]["t"][:200]; out["na"] = hl[0].get("at", ""); out["ns"] = "RotoWire" if hl[0].get("ty") == "Rotowire" else "ESPN"   # K53
    return out


def advice():
    """F22: notes per player, newest first, at most 2 on the site: Claude's takes (advice.json; a group's team note on top)
    and template notes (auto_takes.json, events.py) for events Claude did not write. src: c = Claude, a = template."""
    def rd(f):
        p = os.path.join(os.path.dirname(RAW), f)
        try:
            return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        except Exception:
            return {}
    d, au = rd("advice.json"), rd("auto_takes.json")
    rows_by = {}
    for r in _box():
        if r.get("played"):
            rows_by.setdefault(r["name"], []).append(r)
    pts = {}
    for v in rows_by.values():
        for r in v:
            pts.setdefault(r["gid"], {}).setdefault(r["team"], 0)
            pts[r["gid"]][r["team"]] += r.get("pts") or 0
    for v in rows_by.values():
        for r in v:
            g = pts.get(r["gid"], {}); r["margin"] = g.get(r["team"], 0) - g.get(r["opp"], 0)
    inj = {i["name"]: i for i in load_json(os.path.join(RAW, "espn_injuries.json"), [])}
    nw = news()
    tn = {x["id"]: x["text"] for v in (d.get("teams") or {}).values() for x in v if x.get("id")}
    TV = take_views()
    # K582: a note's basis is frozen the first time it is built (data/nba/<season>/basis_frozen.json); later news never rewrites it
    _bfp = os.path.join(NBA_SEASON, "basis_frozen.json"); BF = load_json(_bfp, {}) or {}; _bf0 = len(BF)
    def _bz(x, n):
        k = x.get("id") or ""
        if k and k in BF:
            return BF[k]
        b = _basis(x.get("id"), n, rows_by, inj, nw, x.get("at") or "")
        if k and b and x.get("at"):
            BF[k] = b
        return b
    out = {}
    # K793 / K810 (Serhat 4 Ara 19:12, Herro ← Cormac Ryan: "herro comment is ridiculous"): a teammate note written before K793 about a
    # teammate who was not in the team's rotation (under 5 games at 15+ minutes for that team before the note) is not shown — the same
    # rule events.py now applies before such a note is ever asked for
    def _ln(m):   # last name as events.py writes it in the id ("Jimmy Butler III" → Butler)
        w = [t for t in m.split() if t.rstrip(".") not in ("Jr", "Sr", "II", "III", "IV")]
        return w[-1] if w else m
    def _mate_ok(n, x):
        i = x.get("id") or ""
        if ":mate:" not in i or not rows_by.get(n):
            return True
        last, d0 = i.split(":mate:")[1].split(":")[0], (x.get("at") or "9999")[:10]
        tm = rows_by[n][-1]["team"]
        return any(sum(1 for r in rs if r["team"] == tm and r["date"] <= d0 and (r.get("min") or 0) >= 15) >= 5
                   for m, rs in rows_by.items() if m != n and _ln(m) == last)
    for n in set(d.get("players") or {}) | set(au.get("players") or {}):
        cs = [dict(x, src="c", **({"team_text": tn[x["group"]], "team_of": x["group"].split(":")[1]} if x.get("group") in tn else {}),
                   **({"basis": b} if (b := _bz(x, n)) else {})) for x in (d.get("players") or {}).get(n, []) if _mate_ok(n, x)]
        ids = {x.get("id") for x in cs}
        as_ = []   # Serhat 3 Nov: no template notes ("Quick note") on the site; only Claude's takes (auto_takes.json stays as a log)
        xs = sorted(cs + as_, key=lambda x: (x.get("date", ""), x.get("src") == "c", x.get("at", "")), reverse=True)[:4]
        for x in xs:   # K162 (Serhat 5 Kas, comments option 1): the view (Now tier) when the take was written and the one before it
            v = TV.get(x.get("id"))
            if v:
                x["vt"], x["pv"] = v[:2]
                if len(v) > 2 and v[2]:   # K253 (S93): the rest-of-season tier, the dated period's end / return, the role — the headline says what the text says
                    x["vw"] = v[2]
        if xs:
            out[n] = xs
    if len(BF) != _bf0:
        try:
            json.dump(BF, open(_bfp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        except OSError:
            pass
    return out


def take_views():
    """K162: take id → [view tier then, tier of the previous take] from the takes archive (data/nba/<season>/takes/*.jsonl)."""
    d, by = os.path.join(NBA_SEASON, "takes"), {}
    for f in sorted(glob.glob(os.path.join(d, "*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            try:
                x = json.loads(l)
            except Exception:
                continue
            if x.get("player") and x.get("id"):
                by.setdefault(x["player"], []).append(x)
    tv = lambda v: (v or {}).get("tier") or ("Out" if (v or {}).get("role") == "out" else None)
    # K845 (Serhat 8 Ara, Caleb Martin "Out until ~Dec 14" under a "~Dec 10" header): the automatic return shift (K745) moves the
    # view's date without a new note — a note whose date is the one the shift replaced shows the view's current date
    PS = (load_json(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players") or {}
    out = {}
    for pn, xs in by.items():
        cv = PS.get(pn) or {}
        ra, cwe = cv.get("return_auto") or {}, str(cv.get("window_end") or "")[:10]
        xs.sort(key=lambda x: x.get("at") or "")
        prev = pm = None
        for x in xs:
            v = x.get("view") or {}
            t = tv(v)
            if t:
                m = v.get("ros") or t   # the headline tier: rest of season (what the text says), else the view tier
                w = {k: v[k] for k in ("ros", "tier", "role") if v.get(k)}
                if v.get("window_end"): w["we"] = v["window_end"][:10]
                if x is xs[-1] and w.get("we") and ra.get("from") == w["we"] and cwe and str(x.get("at") or "")[:10] <= str(ra.get("on") or ""): w["we"] = cwe   # the latest note only; older ones stay as written
                if w.get("ros") and pm: w["pm"] = pm
                out[x["id"]] = [t, prev, w if w.get("ros") else None]
                prev, pm = t, m
    return out


RH_MIN_G = 5   # K227: P8 sıra geçmişinde haftalık nokta için en az maç


def rank_history(names):
    """P8 (Serhat 8 Kas): oyuncunun sezon başından o güne maç başı sırası, haftalık noktalarda (Pazar) + bugün → görüş grafiğinin gri çizgisi.
    Sıra 9 kategori, havuz ilk 168 (iki tur), havuzda en az 3 maç. names: görüşü olan oyuncular (veri küçük kalsın).
    K227 (Serhat 8 Kas): oyuncunun haftalık noktası ancak o güne kadar en az 5 maçı varsa çizilir (ilk nokta 5. maçından sonraki ilk
    Pazar; sabit "2. hafta" sezona sakat başlayanda işe yaramaz); bugünün noktası (son nokta) her zaman."""
    import statistics as st
    rows = [r for r in _box() if r.get("played")]
    if not rows:
        return {}
    K = ("pts", "reb", "ast", "stl", "blk", "tov", "tpm", "fgm", "fga", "ftm", "fta")
    days = sorted({r["date"] for r in rows})
    d0, d1 = dt.date.fromisoformat(days[0]), dt.date.fromisoformat(days[-1])
    cps, d = [], d0 + dt.timedelta(days=(6 - d0.weekday()) % 7)
    while d < d1:
        cps.append(d.isoformat()); d += dt.timedelta(days=7)
    cps.append(d1.isoformat())
    cps = cps[-6:]
    out = {}
    for cp in cps:
        tot = {}
        for r in rows:
            if r["date"] <= cp:
                t = tot.setdefault(r["name"], {k: 0.0 for k in K + ("g",)})
                t["g"] += 1
                for k in K:
                    t[k] += r.get(k) or 0
        P = {n: {k: t[k] / t["g"] for k in K} for n, t in tot.items() if t["g"] >= 3}
        if len(P) < 50:
            continue
        top = sorted(P, key=lambda n: -(P[n]["pts"] + P[n]["reb"] + P[n]["ast"]))[:168]
        cats = ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")
        for _ in range(2):
            S = [P[n] for n in top]
            lgF = sum(x["fgm"] for x in S) / (sum(x["fga"] for x in S) or 1)
            lgT = sum(x["ftm"] for x in S) / (sum(x["fta"] for x in S) or 1)
            val = lambda x, k: x["fgm"] - lgF * x["fga"] if k == "fg" else x["ftm"] - lgT * x["fta"] if k == "ft" else -x["tov"] if k == "tov" else x[k]
            NZ = {k: (st.mean([val(x, k) for x in S]), st.pstdev([val(x, k) for x in S]) or 1) for k in cats}
            V = {n: sum((val(P[n], k) - NZ[k][0]) / NZ[k][1] for k in cats) / 9 for n in P}
            top = sorted(P, key=lambda n: -V[n])[:168]
        order = sorted(P, key=lambda n: -V[n])
        for i, n in enumerate(order):
            if n in names and (tot[n]["g"] >= RH_MIN_G or cp == cps[-1]):
                out.setdefault(n, []).append([cp, i + 1])
    return out


_GPC = {}


def _gp():
    """Games played this season, by name (box score)."""
    if not _GPC:
        for r in _box():
            if r.get("played"):
                _GPC[r["name"]] = _GPC.get(r["name"], 0) + 1
    return _GPC


_CR = {}


_ULG = {}
def ulg():
    """K485 (Serhat 22 Kas 13:55, Sam Hauser #162 on 0.1 turnovers): league usage per minute ((FGA + 0.44 FTA + TO) / min) of players
    with 12+ minutes a game this season — a turnover bonus counts only as far as the player handles the ball (tof)."""
    if "u" not in _ULG:
        tot = {}
        for r in _box():
            if r.get("played") and (r.get("min") or 0) > 0:
                t = tot.setdefault(r["name"], [0, 0.0, 0.0])
                t[0] += 1; t[1] += r["min"]; t[2] += (r.get("fga") or 0) + .44 * (r.get("fta") or 0) + (r.get("tov") or 0)
        P = [t for t in tot.values() if t[0] and t[1] / t[0] >= 12]
        _ULG["u"] = round(sum(t[2] for t in P) / max(1.0, sum(t[1] for t in P)), 4) if P else 0
    return _ULG["u"]


def tof(t):
    """K485: share of a positive turnover z that counts = min(1, his usage per minute ÷ the league's)."""
    u, m = ulg(), t.get("min") or 0
    return 1.0 if not u or not m else min(1.0, ((t.get("fga") or 0) + .44 * (t.get("fta") or 0) + (t.get("tov") or 0)) / m / u)


def zw(k, zv, t):
    """K485 / KR-23: a category's weighted z — turnovers count half, and a turnover bonus only as far as he handles the ball."""
    if k != "tov":
        return zv
    return CW.get("tov", 1) * (zv * tof(t) if zv > 0 else zv)


def card_ranks(weeks, norms):
    """OD22 (8 Kas review): the card's own per-game rank, computed the way the page does it (template pcard / cpData: playerPool +
    zScores, season) so the label and the card's "#N" say the same number. Season = every box game from Week 1 to the last week with
    games; z per game against that week's season norms (league_norms → season.pg), average over the 9 categories; everyone who has
    played is ranked. l14 = the same over the last 14 site days (G20: the day turns at 13:00 Amsterdam), like the card's Last 14 days.
    → {"season": {name: [rank, gp]}, "l14": {name: rank}}. The browser adds tonight's live games, so the card can be one game ahead."""
    if _CR:
        return _CR
    from zoneinfo import ZoneInfo
    box = [r for r in _box() if r.get("played")]
    _CR.update({"season": {}, "l14": {}})
    if not weeks or not box:
        return _CR
    lp = next((w for w in reversed(weeks) if any(w["start"] <= r["date"] <= w["end"] for r in box)), None)
    N = (((norms or {}).get(lp["week"]) or {}).get("season") or {}).get("pg") if lp else None
    if not N or not N.get("lg"):
        return _CR
    K = ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")

    def rank(rows):
        tot = {}
        for r in rows:
            t = tot.setdefault(r["name"], {"gp": 0, **{c: 0.0 for c in STATS}})
            t["gp"] += 1
            for c in STATS:
                t[c] += r.get(c) or 0
        def z(t):
            g = t["gp"]
            raw = {"fg": (t["fgm"] - N["lg"]["fg"] * t["fga"]) / g, "ft": (t["ftm"] - N["lg"]["ft"] * t["fta"]) / g, "tov": -t["tov"] / g,
                   **{c: t[c] / g for c in ("tpm", "pts", "reb", "ast", "stl", "blk")}}
            return sum(zw(k, (raw[k] - N[k][0]) / (N[k][1] or 1), t) for k in K) / len(K)   # K485: weights as everywhere (KR-23 + usage)
        zs = {n: z(t) for n, t in tot.items()}
        return {n: [i + 1, tot[n]["gp"]] for i, n in enumerate(sorted(zs, key=lambda n: -zs[n]))}

    _CR["season"] = rank([r for r in box if weeks[0]["start"] <= r["date"] <= lp["end"]])
    day = max(r["date"] for r in box) if os.environ.get("DEMO_LIVE") else (dt.datetime.now(ZoneInfo("Europe/Amsterdam")) - dt.timedelta(hours=13)).date().isoformat()
    lo = (dt.date.fromisoformat(day) - dt.timedelta(days=14)).isoformat()
    _CR["l14"] = {n: v[0] for n, v in rank([r for r in box if lo < r["date"] <= lp["end"]]).items()}
    # KR-41 (Serhat 21 Kas 04:49, "keskin sınır koymamalıyız; aşağı gittikçe flulaşmalı, potansiyele forma bakmak lazım"): the gray zone's inputs —
    # the rank of each player's last 5 games and his minutes then against his season minutes
    by = {}
    for r in sorted((r for r in box if weeks[0]["start"] <= r["date"] <= lp["end"]), key=lambda r: r["date"]):
        by.setdefault(r["name"], []).append(r)
    _CR["l5"] = {n: v[0] for n, v in rank([r for rs in by.values() if len(rs) >= 3 for r in rs[-5:]]).items()}
    _CR["mt"] = {n: round(sum(r.get("min") or 0 for r in rs[-5:]) / len(rs[-5:]) - sum(r.get("min") or 0 for r in rs) / len(rs), 1) for n, rs in by.items() if len(rs) >= 5}
    return _CR


_AGES = {}
def _ages():
    """OD27: player age (player_history "age", ESPN roster) → lib/tiers.label's young (≤ 24) STASH rule."""
    if not _AGES:
        _AGES.update({n: p.get("age") for n, p in ((load_json(os.path.join(NBA, "player_history.json"), {}) or {}).get("players") or {}).items()})
    return _AGES


_OWNED = None
def _owned():
    global _OWNED
    if _OWNED is None:
        _OWNED = {p["name"] for t in rosters().values() for p in t}
    return _OWNED


_WRUL = None
def active_watch(name):
    """K627 (Serhat 23 Kas 15:33, Burries): the player's open watch rule (player_notes.json watch_rules, not expired), or None."""
    global _WRUL
    if _WRUL is None:
        try:
            N = json.load(open(os.path.join(NBA_SEASON, "player_notes.json")))
            N = N.get("players", N) if isinstance(N, dict) else {}
        except Exception:
            N = {}
        today = dt.date.today().isoformat()
        _WRUL = {n: [w for w in (x.get("watch_rules") or []) if isinstance(w, dict) and str(w.get("expires") or "9999")[:10] >= today]
                 for n, x in N.items() if isinstance(x, dict)}
    L = _WRUL.get(name) or []
    return L[0] if L else None


_INJR = None
def _ret_merge():
    """injRet: ESPN's return for players really out (K261); Claude's view return (player_state "return", F45) wins — unless ESPN, still
    listing him out, now gives a later date (K836, Serhat 6 Ara 11:58, LaMelo: the Nov 30 view said Dec 6, ESPN had moved to Dec 10 and
    the site counted Sunday's game: a long absence rolls forward, K834)."""
    esp = {i["name"]: i["return"][:10] for i in load_json(os.path.join(RAW, "espn_injuries.json"), []) if is_out(i) and i.get("return")}
    out = dict(esp)
    for n, v in ((load_json(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players") or {}).items():
        r = str(v.get("return") or "")[:10]
        if r:
            out[n] = max(r, esp[n]) if n in esp else r
    return out


def _inj_ret():
    global _INJR
    if _INJR is None:
        _INJR = {i["name"]: i["return"][:10] for i in load_json(os.path.join(RAW, "espn_injuries.json"), []) if is_out(i) and i.get("return")}
        _INJR.update({n: v["return"][:10] for n, v in ((load_json(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players") or {}).items() if v.get("return")})
    return _INJR


_LV = {}
def _watch_pays(v):
    """KR-58 (Serhat 24 Kas 22:54): WATCH only when the trigger's payoff is worth it — the view has an up-scenario of Top 100 or better
    (Sensabaugh: 27+ minutes would make him only Top 150 → no WATCH)."""
    import tiers as TR
    t = TR.label_target(v or {})
    return t is not None and TR.ORDER.index(t) <= TR.ORDER.index("Top 100")


def last_verdict(name):
    """KR-49 (Serhat 22 Kas 13:57): the newest note's call (Add / Spec add / Stream / Watch / Nobody) of the last 7 days, or None."""
    if "d" not in _LV:
        p = os.path.join(NBA_SEASON, "advice.json")
        try:
            pl = (json.load(open(p, encoding="utf-8")) or {}).get("players") or {}
        except Exception:
            pl = {}
        lim = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M")
        d = {}
        for n, xs in pl.items():
            ys = [x for x in xs or [] if x.get("verdict") in ("Add", "Spec add", "Stream", "Watch", "Nobody") and (x.get("at") or "") >= lim]
            if ys:
                y = max(ys, key=lambda x: x.get("at") or "")
                d[n] = (y["verdict"], (y.get("at") or "")[:10])
        _LV["d"] = d
    x = _LV["d"].get(name)
    return x[0] if x else None


_CD = {}
def dnp_cd_since(name, v=None):
    """K600 (Serhat 23 Kas 10:22: "watch dediğimiz adam coach's decision olduysa watch'tan çıkmamız lazım, niye 1 hafta bekledik"):
    the date of a coach's-decision DNP on or after the newest note's day (the note is written in the morning; that night's game counts), or None."""
    last_verdict(name)
    x = _LV["d"].get(name)
    if not x and (v or {}).get("at"):
        x = (None, str(v["at"])[:10])   # K816 (Serhat 4 Ara 23:43, Bamba: "bütün sene watch mı, son iki maçı koç hiç oynatmamış"): no note — a WATCH from the view (KR-86) ends at a coach's-decision DNP after the view
    if not x:
        return None
    if "d" not in _CD:
        d = {}
        for r in _box():
            if not r.get("played") and "COACH" in str(r.get("dnp") or "").upper():
                d.setdefault(r["name"], []).append(r["date"])
        _CD["d"] = d
    return next((g for g in sorted(_CD["d"].get(name, [])) if g >= x[1]), None)


_PJ = {}
_NIGHT = {}
def _role_proof(name, v):
    """KR-65 (Serhat 27 Kas 23:48, Graves / Bassey): a dated window's role as he has actually played it. Role games = his games after the
    teammate he stands in for last played, at role minutes (the view's proj.mate.min_out − 6, at least 20). Returns {"n": role games,
    "good": nights in the Top 100 of that night, "r5": per-game rank of his last 5 role games against everyone over the same dates}
    or None when the view names no teammate (the old rule stays)."""
    pm = ((v.get("proj") or {}).get("mate") or {})
    mate = pm.get("p") or next((d.get("p") for d in (v.get("deps") or []) if isinstance(d, dict) and d.get("k") == "mate_out"), None)
    if not mate:
        return None
    sys.path.insert(0, os.path.join(ROOT, "collectors"))
    import events as EV
    rows = [r for r in _box() if r.get("played") and (r.get("min") or 0) > 0]
    last = max((r["date"] for r in rows if r["name"] == mate), default="")
    # K782 / KR-65 değişikliği (Serhat 2 Ara 11:49 "kabul", Sensabaugh: 14 / 17 / 17 dakikalık geceler atılıp 40 sayılık gece sayılıyordu):
    # every night of the window counts — short nights and nights he did not play (n = his team's games), not only 20+ minute ones
    G = sorted((r for r in rows if r["name"] == name and r["date"] > last), key=lambda r: r["date"])
    tm = G[-1]["team"] if G else next((r["team"] for r in reversed(rows) if r["name"] == name), None)
    nT = len({r["date"] for r in rows if r["team"] == tm and r["date"] > last}) if tm else len(G)
    if not G:
        return {"n": nT, "good": 0, "r5": None}
    good = 0
    for r in G:
        if r["date"] not in _NIGHT:
            _NIGHT[r["date"]] = EV.ranks(rows, r["date"], r["date"])
        good += ((_NIGHT[r["date"]].get(name) or {}).get("rank") or 999) <= 100   # Top 100 of that night (~200–280 played): about a Top 120 season pace
    L5 = G[-5:]
    lo, hi = L5[0]["date"], L5[-1]["date"]
    tot = {}
    for r in rows:
        if lo <= r["date"] <= hi and (r["name"] != name or r in L5):
            o = tot.setdefault(r["name"], {"gp": 0, **{k: 0 for k in EV.KEYS}})
            o["gp"] += 1
            for k in EV.KEYS:
                o[k] += r[k] or 0
    r5 = (EV.ranks_tot(tot).get(name) or {}).get("rank")
    return {"n": max(nT, len(G)), "good": good, "r5": r5}


def _PJW():
    if "d" not in _PJ:
        _PJ["d"] = load_json(os.path.join(NBA_SEASON, "proj_week.json"), {}) or {}
    return _PJ["d"]



def _concrete_up(v):
    """KR-86 (Serhat 4 Ara 22:32–22:53: "watch etiketinde kimse yok niye" → "yap"): the view has an up scenario worth watching — a Top 100 or
    better tier with a stated trigger ("if he starts", "if minutes reach 25+"). Such a player is WATCH even without a note's Watch call (KR-49)
    and even on a league team with a 150+ view (KR-50 DROP)."""
    import tiers as TR
    top = TR.ORDER.index("Top 100") if "Top 100" in TR.ORDER else None
    for x in v.get("scenarios") or []:
        t = (x or {}).get("tier")
        if (x or {}).get("dir") == "up" and str((x or {}).get("if") or "").strip() and t in TR.ORDER and top is not None and TR.ORDER.index(t) <= top:
            return True
    return False


def view_extra(v, gp=0, name=None, cr=None):
    """P8 (v11): label from the view (lib/tiers.label) and the previous view if it changed in the last 7 days (the "Last view" box).
    OD22: the label is worked out at every build from today's numbers (card_ranks: the card's season rank and games, the last-14-days
    rank), not from the rank saved when the view was written (Murray-Boyles: #130 in the view, #139 today)."""
    import tiers as TR
    out = {}
    if (v.get("rv") or 0) < TR.V11:
        return out
    cur, l14 = v.get("rank_now"), None
    if cr and name:
        s = (cr.get("season") or {}).get(name)
        cur, gp, l14 = (s[0], s[1], (cr.get("l14") or {}).get(name)) if s else (None, 0, None)
        out["rk"] = cur   # the rank the label was worked out from (= the card's "#N")
        if (cr.get("l5") or {}).get(name): out["l5"] = cr["l5"][name]
        if l14: out["l14"] = l14
        if (cr.get("mt") or {}).get(name) is not None: out["mt"] = cr["mt"][name]
    try:
        lb = TR.label(v, rank_now=cur, gp=gp, rank_l14=l14, age=_ages().get(name), proj_rank=_proj_ros_rank().get(name))   # OD27: young (≤ 24) STASH rule; K884
    except TypeError:   # lib/tiers.label before OD21 (no last-14-days rank)
        lb = TR.label(v, cur, gp)
    if (lb or v.get("deps")) and hasattr(TR, "final_label"):   # K499: the shown label is made here (no translation on the site); K779: no label + a borrowed role → may stream
        owned = name in _owned()
        we = str(v.get("window_end") or "")[:10]
        mo = next((d for d in (v.get("deps") or []) if isinstance(d, dict) and d.get("k") == "mate_out" and d.get("p")), None)
        if mo and v.get("role") != "out" and _inj_ret().get(mo["p"]):
            we = _inj_ret()[mo["p"]]   # K490: the window ends when the teammate is due back
        lb0 = lb
        gpr = ((_PJW() or {}).get("players", {}).get(name) or {}).get("gp_rate")   # KR-59: does he play (rest nights)
        rl = _role_proof(name, v) if lb and TR.label_parts(lb)[0] == "STREAM" else None   # KR-65: a dated window's role, from his games in it
        if rl:
            out["role_g"] = rl
        lb = TR.final_label(lb, v, owned=owned, l5=out.get("l5"), l14=out.get("l14"), mt=out.get("mt"), we=we or None, rank=out.get("rk"), gp_rate=gpr, role=rl)
        if lb != lb0:
            out["label0"] = lb0
        out["lwhy"] = TR.label_why(lb, v, rank=out.get("rk"), l14=out.get("l14"), l5=out.get("l5"))
    # K552 (BBM box 22 Kas: Fears 34 min / 29 points showed STASH): STASH means out now (KR-45) — a healthy player on a team is ROSTER, whatever the young-player rule said
    # KR-52 (Serhat 22 Kas 20:31): whoever owns him — a healthy STASH is ROSTER (ROS Top 150 or better) or WATCH (his value is a scenario)
    if lb and TR.label_parts(lb)[0] == "STASH" and v.get("role") != "out":
        _rk = str(v.get("ros") or "")
        lb = TR.SEP.join(["ROSTER" if _rk.startswith("Top ") else "WATCH"] + TR.label_parts(lb)[1:])
        if _rk == "Top 150":   # KR-59 (R. Williams: a long-shot Top 35 made him a healthy STASH → ROSTER): the gray zone's own rule decides
            lb = TR.final_label(lb, v, owned=name in _owned(), l5=out.get("l5"), l14=out.get("l14"), mt=out.get("mt"), rank=out.get("rk"),
                                gp_rate=((_PJW() or {}).get("players", {}).get(name) or {}).get("gp_rate"))
    # KR-50 (Serhat 22 Kas 16:24, Kuminga: "Drop dememiz lazım, yeni etiket lazım, eğer değerli görmüyorsak"): a player on a league team whom our view
    # does not value — ROS 150+, not out (an injured one is STASH), no dated window still running — is DROP (the market part, if any, stays)
    # K748 (Serhat 29 Kas, Jenkins): a borrowed role is a running window even without a date (until X returns) — no DROP while it runs
    if name and name in _owned() and v.get("ros") == "150+" and v.get("role") not in ("out", "borrowed") and not (v.get("window_end") and str(v["window_end"])[:10] >= dt.date.today().isoformat()):
        ps0 = TR.label_parts(lb) if lb else []
        # K627 (Serhat 23 Kas 15:33, Burries "notumuz izle diyor, etiket bırak"): a Watch call (last 7 days) with its rule still open makes him WATCH, not DROP
        # KR-86 (Serhat 4 Ara 22:53 "yap"): a concrete up scenario in the view (Top 100 or better, with its trigger) is WATCH too, not DROP
        lb = TR.SEP.join(["WATCH" if (((last_verdict(name) == "Watch" and active_watch(name)) or _concrete_up(v)) and not dnp_cd_since(name, v)) else "DROP"] + [x for x in ps0 if x in ("SELL HIGH", "BUY LOW")])
    # K728 (KR-72 d, 28 Kas): an injured player on a league team, back within three weeks, who was producing (season or last 14 days Top 100)
    # is STASH even when the view's ROS is 150+ — no label branch caught him (KR-50 DROP leaves injured players out, STASH wanted Top 150)
    if name and name in _owned() and v.get("role") == "out" and not lb:
        rt = str(v.get("return") or "")[:10]
        good = min(x for x in (out.get("rk") or 999, out.get("l14") or 999))
        if rt and dt.date.today().isoformat() <= rt <= (dt.date.today() + dt.timedelta(days=21)).isoformat() and good <= 100:
            lb = "STASH"
    # KR-49 (Serhat 22 Kas 13:57, K478): a free agent's WATCH comes from the newest note's call, not from an up-scenario alone
    if name and name not in _owned():
        lv, ps = last_verdict(name), TR.label_parts(lb) if lb else []
        # K834 (Serhat 6 Ara, Hield: the Dec 4 note said "Nobody", the Dec 6 view puts him in a Top 100 window): a note's call older than the
        # view no longer speaks for it — the label comes from the view (KR-84); only a note written after the view can overrule it (KR-49)
        lvd = (_LV.get("d") or {}).get(name)
        if lv and lvd and lvd[1] < str(v.get("at") or "")[:10]:
            lv = None
        k779 = bool(ps) and ps[0] == "STREAM" and not out.get("label0") and str(lb).startswith("STREAM · until ") and v.get("role") == "borrowed"
        if k779:
            pass                                      # KR-79 (Serhat 1 Ara 15:49, Hield): a well-played borrowed role streams even if the last note said nobody
        elif ps and lv == "Nobody" and ps[0] in ("ROSTER", "WATCH", "STREAM"):   # KR-52: a free agent's ROSTER is the old ADD
            lb = TR.SEP.join(ps[1:]) or None          # KR-49: the newest note says nobody — no ADD / WATCH against it
        elif ps and ps[0] == "WATCH" and out.get("role_g") is not None and not dnp_cd_since(name, v):
            pass                                      # KR-65: a stand-in role not yet shown on the court is WATCH by rule (not by a note's call)
        elif ps and ps[0] == "WATCH" and ((lv != "Watch" and not _concrete_up(v)) or dnp_cd_since(name, v)):   # K600: a coach's-decision DNP after the Watch note ends it; KR-86: a concrete up scenario keeps WATCH without a Watch call
            lb = TR.SEP.join(ps[1:]) or None
        elif ps and ps[0] == "WATCH" and not _watch_pays(v):   # KR-58: no Top 100 payoff — no WATCH
            lb = TR.SEP.join(ps[1:]) or None
        elif lv == "Watch" and not ps and not dnp_cd_since(name, v) and _watch_pays(v):
            lb = "WATCH"
    # KR-83 (form floor on the label) was replaced by KR-84 (4 Ara): the label comes from the view; a view the form disagrees with gets a review (events.py k802)
    if lb and TR.label_parts(lb)[0].lower().startswith(("until ", "while ")):   # K779: a suffix left without its word is no label
        lb = None
    # K848 (Serhat 11 Ara 17:51, LaVine out five games with knee pain showed SELL HIGH): an injured player sells at his lowest — no SELL HIGH
    # while ESPN has him Out or the view's return date is still ahead (BUY LOW stays: buying him cheap is the point)
    if lb and "SELL HIGH" in TR.label_parts(lb) and (name in _out_now() or str(v.get("return") or "")[:10] > dt.date.today().isoformat()):
        lb = TR.SEP.join(x for x in TR.label_parts(lb) if x != "SELL HIGH") or None
    lb = _label_guard(name, v, lb)                    # K879
    if lb:
        out["label"] = lb
    h = (v.get("history") or [None])[0]
    if h and h.get("at") and v.get("at"):
        try:
            age = (dt.datetime.fromisoformat(v["at"].replace("Z", "+00:00")) - dt.datetime.fromisoformat(h["at"].replace("Z", "+00:00"))).days
        except ValueError:
            age = 99
        rr = h.get("ros_range") or ([h.get("ros"), h.get("ros")] if h.get("ros") else None)
        if age <= 7 and rr:
            o, n = TR.rng({"ros_range": rr, "ros": h.get("ros"), "rv": h.get("rv")}), TR.rng(v)
            if o != n and o[0] is not None:
                out["prev"] = {"range": [TR.ORDER[o[0]], TR.ORDER[o[1]]], "at": h["at"][:10], "rv": h.get("rv") or 0, "ros": h.get("ros") or ""}   # K276: ros = the most likely tier before; rv < 11: eski ölçekten eşlendi (liste oku göstermez)
    return out


K825_CLR = re.compile(r"\b(not listed on the injury report|no longer (?:on|listed on) the injury report|off the injury report|removed from the injury report|"
                      r"cleared to play|has been cleared|upgraded to available|will be available|is available|available to play|will play)\b", re.I)


def news():
    """Son haber başlıkları (collectors/news.py): sadece başlık + tarih + kaynak; metin yok."""
    p = os.path.join(RAW, "news.json")
    try:
        out = (json.load(open(p, encoding="utf-8")) or {}).get("players") or {}
    except Exception:
        out = {}
    # K788 (Serhat 2 Ara 20:39, Thybulle): "no longer on the injury report" lines (collectors/espn.py cleared) of the last 4 days, while he is
    # still off the report — the card's newest injury note is no longer a stale "questionable"
    on = {i.get("name") for i in load_json(os.path.join(RAW, "espn_injuries.json"), []) or []}
    cut = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=4)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for f in sorted(glob.glob(os.path.join(os.path.dirname(RAW), "news_log", "*.jsonl")))[-2:]:
        for l in open(f, encoding="utf-8"):
            try:
                x = json.loads(l)
            except Exception:
                continue
            if x.get("src") == "report" and (x.get("at") or "") >= cut and x.get("player") not in on:
                # K825 (Serhat 6 Ara 02:57 / 03:34, Towns: "üstteki iki yorumu aynı"): no ESPN "no longer on the injury report" line when a
                # RotoWire / ESPN news item within 12 hours already says he is cleared
                t0 = dt.datetime.strptime(x["at"][:19], "%Y-%m-%dT%H:%M:%S")
                near = lambda a: abs((dt.datetime.strptime(str(a)[:19], "%Y-%m-%dT%H:%M:%S") - t0).total_seconds()) <= 12 * 3600 if a else False
                if any(n.get("src") != "report" and K825_CLR.search(n.get("t") or "") and near(n.get("at")) for n in out.get(x["player"], [])):
                    continue
                out.setdefault(x["player"], []).insert(0, {"t": x["t"], "at": x["at"], "src": "report", "ty": "Report", "url": ""})
    for k in out:
        out[k].sort(key=lambda n: n.get("at") or "", reverse=True)
    return out


def injury_openings():
    """K196 (Serhat 8 Kas): Quick catch-up names an injury only when it opens something. Two small maps for the browser:
    "ww": absent player → teammates whose minutes rose without him this season (player_history with_without: [name, +min, min without, games]);
    "injx": ESPN's report → [status, short note, date, expected return] (the note says which game: "out for Sunday's game")."""
    ww = {}
    ph = load_json(os.path.join(NBA, "player_history.json"), {}) or {}
    for n, v in (ph.get("players") or {}).items():
        for x in ((v.get("seasons") or {}).get(SEASON) or {}).get("with_without") or []:   # this season only
            m = x.get("min") or [0, 0]
            if x.get("mate") and (x.get("games_without") or 0) >= 2 and m[1] - m[0] >= 4:
                ww.setdefault(x["mate"], []).append([n, round(m[1] - m[0], 1), round(m[1], 1), x["games_without"]])
    for k in ww:
        ww[k].sort(key=lambda r: -r[1])
        ww[k] = ww[k][:3]
    injx = {i["name"]: [i.get("status", ""), (i.get("short") or "")[:220], i.get("date") or "", (i.get("return") or "")[:10]]
            for i in load_json(os.path.join(RAW, "espn_injuries.json"), []) if i.get("name")}
    return {"ww": ww, "injx": injx}


def espn_ids():
    """Oyuncu → ESPN athlete id (oyuncu kartındaki fotoğraf ESPN'den doğrudan gösterilir; kopyası tutulmaz)."""
    p = os.path.join(RAW, "espn_rosters.json")
    nba = json.load(open(p)) if os.path.exists(p) else {}
    return {n: str(v["id"]) for n, v in nba.items() if v.get("id")}


def nba_team_of(weeks):
    """Lineup oyuncularının NBA takımı (ESPN kısaltması) — canlı maç eşleştirmesi için."""
    p = os.path.join(RAW, "espn_rosters.json")
    nba = json.load(open(p)) if os.path.exists(p) else {}
    return {s["player"]: (nba.get(s["player"]) or {}).get("team", "") or s["nba"]
            for w in weeks for sl in (w.get("lineups") or {}).values() for s in sl}


def demo_live():
    rows = _box()
    last = max(r["date"] for r in rows)
    day = [r for r in rows if r["date"] == last]
    games, players = {}, {}
    for i, gid in enumerate(sorted({r["gid"] for r in day})):
        g = [r for r in day if r["gid"] == gid]
        teams = sorted({r["team"] for r in g})
        st = ["in", "post", "in", "pre"][i % 4]
        games[gid] = {"id": gid, "state": st, "home": teams[0], "detail": {"post": "Final", "in": "Q3 05:21", "pre": "02:30"}[st],
                      "teams": teams, "score": {t: int(sum(r["pts"] for r in g if r["team"] == t)) for t in teams}}
        for r in g:
            k = 0.7 if st == "in" else 0 if st == "pre" else 1
            players[r["name"]] = {"team": r["team"], "gid": gid, "st": bool(r.get("starter")), "played": r["played"] and st != "pre", "dnp": "" if r["played"] else r.get("dnp", ""),
                                  "line": {c: round(r[c] * k) for c in ("min", "pts", "reb", "ast", "stl", "blk", "tpm", "fgm", "fga", "ftm", "fta", "tov")}}
    return {"date": last, "games": list(games.values()), "players": players}


def estimated_week(weeks):
    """K35 (Serhat 2 Kas: "Today yok"): a week that has started but has no lineup file yet (Yahoo screenshots / API not in) is built from the
    preview (last lineup, a dropped starter's slot filled by the best eligible bench player, G22) so the site can follow it live. Marked est."""
    from zoneinfo import ZoneInfo
    if not weeks or os.environ.get("DEMO_LIVE"):      # the screen test's fake live day has its own date
        return None
    d = (dt.datetime.now(ZoneInfo("Europe/Amsterdam")) - dt.timedelta(hours=13)).date().isoformat()   # the site's day (switches at 13:00, G20)
    if d <= weeks[-1]["end"]:
        return None
    up = upcoming_weeks(weeks)
    if not up or up[0]["start"] > d:
        return None
    u = up[0]
    zero = {"fg": 0.0, "ft": 0.0, "tpm": 0, "pts": 0, "reb": 0, "ast": 0, "stl": 0, "blk": 0, "tov": 0, "gp": 0}
    return {"week": u["week"], "start": u["start"], "end": u["end"], "final": False, "source": "estimated", "snapshot": "", "est": True,
            "teams": {t: dict(zero) for t in u["lineups"]}, "matchups": u["matchups"], "lineups": u["lineups"],
            "inactive": weeks[-1].get("inactive", []), **({"lineups_at": u["lineups_at"]} if u.get("lineups_at") else {})}   # K367: read from Yahoo before the lock


def main():
    weeks, source = load_weeks()
    ew = estimated_week(weeks)
    if ew:
        weeks = weeks + [ew]
    sample = source == "mock"
    norms = league_norms(weeks)
    cr = card_ranks(weeks, norms)   # OD22: today's card rank → the view label
    settings = json.load(open(os.path.join(LEAGUE, "settings.json")))
    names = sorted(weeks[-1]["teams"]) if weeks else []
    data = {
        "league": settings.get("league", "Lig"),
        "short": {n: short_name(n, settings.get("short_names", {})) for n in names},
        "abbr": {n: (settings.get("abbr") or {}).get(n) or "".join(w[0] for w in n.split())[:4].upper() if len(n) > 4 else n.upper() for n in names},
        "generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
        "sample": sample, "source": source, "seasonId": SEASON,
        "rules": {"faab": settings.get("faab_total"), "adds": settings.get("adds_per_week")},
        "pweeks": settings.get("playoff_weeks") or [],   # F134: fantasy playoff weeks (NBA › Schedule marks them)
        "slots": (settings.get("roster") or {}).get("slots") or {},   # starter slots (G 3, F 3, C 1, UTIL 3): an empty one shows as its own row   # team page: FAAB left, adds used this week
        "snapshot": (weeks[-1].get("snapshot") if weeks else "") or "",
        "pending": pending(weeks[-1] if weeks else None),
        "cats": [{"key": c, "name": n, "short": s, "dir": d} for c, n, s, d in haram.CATS],
        "weeks": [{"week": w["week"], "start": w["start"], "end": w["end"], "final": w.get("final", False),
                   "rows": haram.week_table(w), "lineups": w.get("lineups") or {},
                   "snapshot": w.get("snapshot", ""), "est": bool(w.get("est")), **({"lineups_at": w["lineups_at"]} if w.get("lineups_at") else {})} for w in weeks],
        "season": haram.season(weeks),
        "records": haram.records(weeks),
        "rosters": rosters(),
        "lines": player_lines(weeks),
        "glog": (_gl := game_logs(weeks)), "dnpr": dnp_reasons(set(_gl)), "gteam": GTEAM, "_er": (_er := load_json(os.path.join(RAW, "espn_rosters.json"), {})) and None,
        "checks": [x for x in (json.load(open(os.path.join(LEAGUE, "checks.json"), encoding="utf-8")).get("items", []) if os.path.exists(os.path.join(LEAGUE, "checks.json")) else []) if x.get("status") == "open"],   # Yahoo vs ESPN differences still open
        "spos": starter_pos(),
        "gturn": game_turns(),   # F70: role changes / returns per game (Games → Claude's takes "Interesting")
        "prev": prev_season(),
        "sfx": season_facts(),   # K178 / F61: season → [our box rank, NBA team] (card → More seasons)
        "career": career(),   # F2: older seasons (card → More seasons)
        "crank": {_jsn(n): {y: [q["rank"], q["of"], {k: q["z"][k] for k in q["z"]}] for y, q in ys.items()}   # K52: each older season ranked on its own pool
                  for n, ys in (load_json(os.path.join(NBA, "career_ranks.json"), {}) or {}).items()},
        "yelig": json.load(open(os.path.join(LEAGUE, "rosters.json"))).get("positions") or {},   # Yahoo position eligibility (where known)
        "fa": (lambda own, tm: {n: tm.get(n, "") for n in sorted(fa_names() - own)})({n for pl in rosters().values() for n in [p["name"] for p in pl]}, {r["name"]: r["team"] for r in sorted(_box(), key=lambda r: r["date"])}),   # free agent → NBA team
        "ppos": ppos_all(set(_gl) | {n for pl in rosters().values() for n in [p["name"] for p in pl]}),
        "espnId": espn_ids(),
        "news": news(),
        "cw": CW, "ulg": ulg(),   # K485
        "overnight": _overnight(),     # F112 (Serhat 15 Kas): important injuries + my roster status, last 72 h (lib/overnight.py, shared with the morning report)
        **injury_openings(),   # K196: who gains when a player is out (Quick catch-up)
        "nstand": nba_standings(),   # F11
        "depth": depth_charts(),   # F224
        "rosAt": str((load_json(os.path.join(LEAGUE, "rosters.json"), {}) or {}).get("processed") or "")[:16],   # K744: Yahoo rosters as of (Amsterdam)
        "injRet": _ret_merge(),   # K261 + F45 + K836
        # K809 (Serhat 4 Ara 16:25 / 19:12, Powell ~Dec 10: "nereden geliyor?" → "düzelt"): a return date whose only source is ESPN's injury
        # table (the view's date is ESPN's and the view names no other source, return_src) — the site marks it "ESPN est."
        "retEst": {i["name"]: i["return"][:10] for i in load_json(os.path.join(RAW, "espn_injuries.json"), []) if is_out(i) and i.get("return")
                   and (lambda v: (not v.get("return") or str(v["return"])[:10] == i["return"][:10]) and v.get("return_src") in (None, "", "espn"))(
                       (((load_json(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players") or {}).get(i["name"]) or {}))},
        "inj0": [{"n": i["name"], "s": i.get("status", ""), "r": i.get("return") or "", "t": (_er.get(i["name"]) or {}).get("team", ""), "p": (_er.get(i["name"]) or {}).get("pos", "")}
                 for i in load_json(os.path.join(RAW, "espn_injuries.json"), []) if i.get("status") in ("Out", "Day-To-Day") and i["name"] not in _gl],   # Serhat 2 Nov: injured players who haven't played yet (Lively) — Players lists them with ESPN's return estimate   # K31: ESPN return estimate of players who are out
        "nres": game_results(),   # F24
        # F111 / K301: questionable rates (player / team / league) for the live projection
        "qr": (lambda Q: {"league": Q.get("league"), "teams": Q.get("teams") or {}, "players": {n: v[0] for n, v in (Q.get("players") or {}).items()}})(load_json(os.path.join(os.path.dirname(RAW), "q_rates.json"), {}) or {}),
        "proj": (lambda P: {"weeks": P.get("weeks"), "today": P.get("today"), "pv": P.get("pv"),
                            # K876: the short-window table (type × course → next 3 games) for the live injury report on the site
                            "avail": {k: (load_json(os.path.join(ROOT, "config", "avail.json"), {}) or {}).get(k) for k in ("kinds", "all")}, "players": {n: {"src": v.get("src"), "why": v.get("why", ""), "min": v.get("min"), "w": v.get("w"), "b2b": v.get("b2b"),
                 # F102 (v2): week totals + game-by-game chances and minutes (the site adds "done so far + still expected"), what was pulled toward his
                 # career, the shot mix, the day-to-day call, how often he plays, the rest-of-season rank
                 **{k: v[k] for k in ("adj", "shot", "dtd", "gp_rate", "avail") if v.get(k)}, **({"ros": {kk: v["ros"].get(kk) for kk in ("rank", "rank_tot", "g", "min", "pg", "mate")}} if v.get("ros") else {}),
                 **{k: {kk: v[k][kk] for kk in ("week", "g", "g_sched", "drop", "pg", "tot", "days") if kk in v[k]} for k in ("cur", "next") if v.get(k)},
                 # F117 (Serhat 16 Kas 08:42): the week after next for the Matchups tab; Serhat 19 Kas 21:29: up to W+4; 28 Kas 17:41: every week to the playoffs
                 **{k: {kk: v[k][kk] for kk in (("week", "g", "g_sched", "drop", "pg", "tot", "days") if int(k[4:]) <= 4 else ("week", "g", "tot")) if kk in v[k]} for k in v if k.startswith("next") and k[4:].isdigit() and v.get(k)}} for n, v in (P.get("players") or {}).items()}})(
                 load_json(os.path.join(NBA_SEASON, "proj_week.json"), {}) or {}),   # F32: fantasy-week projection (collectors/projections.py)
        "rost": rostered(),   # F23
        "take_rules": (load_json(os.path.join(NBA_SEASON, "events.json"), {}) or {}).get("rules") or 0,   # F41: takes written under this rules version get "NEW"
        "tags": (lambda st: {n: {**{k: v[k] for k in ("tag", "tier", "window", "rank_now", "rv", "upside", "role", "ros", "upside_p", "upside_if", "now_why", "changes", "return", "window_end",
                                                       "ros_range", "now_range", "scenarios", "at", "change_why", "outlook", "deps", "trigger")
                                    if v.get(k) is not None}, **view_extra(v, _gp().get(n, 0), n, cr), **_ol_stale(n, v)} for n, v in st.items()
                             if v.get("tag") or v.get("tier") == "Below 150" or (v.get("rv") or 0) >= 9})(   # v9 (4 Nov): Now / ROS / upside; v11 (8 Nov, P8): ranges, scenarios, label, previous view
            (load_json(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players") or {}),   # F34 (Serhat 3 Nov): Claude's status tags, the same for everyone (G12 exception)
        "rhist": (lambda H: {n: xs[:-1] + [[xs[-1][0], cr["season"][n][0]]] if n in cr["season"] else xs for n, xs in H.items()})(   # OD22: today's point = the card's "#N"
            rank_history(set(((load_json(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players") or {})))),   # P8: season-to-date rank at weekly points
        "olAt": (load_json(os.path.join(NBA_SEASON, "outlook_stale.json"), {}) or {}).get("updated", ""),   # F100: when the outlook facts were last checked
        "advice": advice(),   # F22: Claude's takes (data/nba/<season>/advice.json, written by the scheduled Claude task)
        "nbaTeam": nba_team_of(weeks),
        "schedule": week_schedule(weeks),
        "nsched": nba_sched(weeks),
        "out": injured_out(weeks),
        "inj": injury_status(weeks),
        "na": na_list(weeks),   # K870: NA players who played this week (or the last 7 days) dropped   # Yahoo NA (manual week file): stays out when the browser refreshes ESPN injuries (K13)
        "pnames": player_names(weeks),
        "draft": draft_prices(),
        "tx": (roster_check(), transactions())[1],
        "moves": (json.load(open(os.path.join(LEAGUE, "transactions.json"), encoding="utf-8")).get("moves") if os.path.exists(os.path.join(LEAGUE, "transactions.json")) else []),   # League → Moves
        # S245 (Serhat 21 Kas): trades Yahoo has not processed yet, for the team page's Moves list
        "ptrades": [{"at": t.get("at"), "week": t.get("week"), "teams": t.get("teams")} for t in ((load_json(os.path.join(LEAGUE, "sources", "manual", "pending_trades.json"), {}) or {}).get("trades") or []) if not t.get("done")],
        "upcoming": upcoming_weeks(weeks),
        "norms": norms,
    }
    # F84 (Serhat 9 Kas, D1 + V1 + H2 + H3): the card's history, built here (no AI): league weeks, week rows, view periods;
    # the reason of a view change goes on the take written with it (folded line "▸ Claude · Nov 5 · 150+ → Top 60 (Duren hurt)")
    import player_hist
    _ph = player_hist.build(weeks, norms, (load_json(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players") or {},
                            today=max(r["date"] for r in _box()) if os.environ.get("DEMO_LIVE") and _box() else None)
    data.update({"lwk": _ph["lwk"], "wk": _ph["wk"], "vper": _ph["vper"]})
    # K739 / S417 (Serhat 29 Kas 00:41, News: "want to see the label here, if changed show it also"): a note carries the label as it stood when
    # it was written (frozen at the first build after it, like the note's basis, data/nba/<season>/label_frozen.json) and, if the player's
    # previous note had another label, that one too (lbp). Notes older than 2 days when this started get no frozen label (no false history).
    _lfp = os.path.join(NBA_SEASON, "label_frozen.json"); LF = load_json(_lfp, {}) or {}; _lf0 = len(LF)
    _lim = (dt.datetime.utcnow() - dt.timedelta(days=2)).strftime("%Y-%m-%dT%H:%M")
    for n, xs in data["advice"].items():
        cur = ((data["tags"].get(n) or {}).get("label")) or ""
        for x in xs:
            k = x.get("id") or ""
            if k and k not in LF and (x.get("at") or "") >= _lim:
                LF[k] = cur
        xs_old = sorted(xs, key=lambda x: x.get("at") or "")
        for i, x in enumerate(xs_old):
            lb = LF.get(x.get("id") or "")
            if lb is None:
                continue
            x["lb"] = lb
            pv = next((LF[y["id"]] for y in reversed(xs_old[:i]) if y.get("id") in LF), None)
            if pv is not None and pv != lb:
                x["lbp"] = pv
    if len(LF) != _lf0:
        try:
            json.dump(LF, open(_lfp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        except OSError:
            pass
    for n, xs in data["advice"].items():
        for x in xs:
            if x.get("at") and f"{n}|{x['at']}" in _ph["cw"]:
                x["cw"] = _ph["cw"][f"{n}|{x['at']}"]
    if os.environ.get("DEMO_LIVE"):                     # sadece ekran görüntüsü için: dünkü box score'lardan sahte "canlı" veri
        data["demoLive"] = demo_live()
    data["days"] = day_files(os.path.join(HERE, "out"))        # finished NBA days served by the site itself (Games tab)
    # K849 (Serhat 12 Ara 19:05, "Cup finali işlenmiş"): NBA days whose games don't count in fantasy (the NBA Cup final). The browser's
    # live ESPN fetch shows the score but adds no player lines for these days.
    try:
        sys.path.insert(0, os.path.join(ROOT, "collectors"))
        from espn import CUP as _CUP  # noqa: E402
        _f = _CUP.get("final") or ""
        data["nocount"] = [f"{_f[:4]}-{_f[4:6]}-{_f[6:]}"] if len(_f) == 8 else []
    except Exception:
        data["nocount"] = []
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = tpl.replace("__DATA__", blob).replace("__LEAGUE__", data["league"])
    # K463 (Serhat 19 Kas 20:54, 20 Kas 00:02: refresh'te yazılar daralıp genişliyor): Latin yazı tipleri sayfanın içinde (data: URI);
    # sayfa yenilenince Oswald / Inter ağdan gelene kadar yedek (geniş) yazı tipiyle çizilmez. latin-ext dosyaları dosya olarak kalır (nadir harfler).
    import base64, re as _re
    def _font(m):
        fp = os.path.join(HERE, "fonts", m.group(1))
        return "url(data:font/woff2;base64," + base64.b64encode(open(fp, "rb").read()).decode() + ")" if os.path.exists(fp) else m.group(0)
    html = _re.sub(r'<link rel="preload" as="font" type="font/woff2" crossorigin href="fonts/[a-z]+-latin-[0-9]+-normal\.woff2">', "", html)
    html = _re.sub(r"url\(fonts/([a-z]+-latin-[0-9]+-normal\.woff2)\)", _font, html)
    if os.environ.get("SITE_ENV") == "dev":        # test sitesi (mihrinba-dev.homebrew.workers.dev, kökte; 9 Kas'a kadar ssolak.github.io/mihrinba-dev/): göze batan DEV etiketi
        html = html.replace('<span class="badge" id="sample"', '<span style="display:inline-block;vertical-align:3px;margin-left:6px;background:#f97316;color:#fff;'
                            'font:800 9.5px/1 Inter,sans-serif;letter-spacing:.08em;padding:3px 7px;border-radius:999px">DEV</span><span class="badge" id="sample"', 1)   # next to the league name (no overlap with the header buttons)
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    open(os.path.join(out, ".nojekyll"), "w").close()
    for f in os.listdir(os.path.join(HERE, "static")):                  # simge vb.
        shutil.copy(os.path.join(HERE, "static", f), out)
    dev = os.environ.get("SITE_ENV") == "dev"
    if dev:                                                             # test sitesi: açık zeminli DEV simgesi, ana ekranda ayrı uygulama
        for f in os.listdir(os.path.join(HERE, "static-dev")):
            shutil.copy(os.path.join(HERE, "static-dev", f), out)
    json.dump({"name": data["league"] + (" DEV" if dev else ""), "short_name": "Mihri DEV" if dev else data["league"], "start_url": "/", "scope": "/", "display": "standalone",
               # K260 (10 Kas): dev de prod gibi kökte (Cloudflare); "/mihrinba-dev/" GitHub Pages'ten kalmaydı, yüklü uygulama 404 veriyordu.
               # Sabit uygulama kimliği (dev ve prod ayrı): eski kurulumların kalıntısıyla karışmasın, yeniden yüklemeden güncellensin
               "id": "/?app=" + ("mihrinba-dev" if dev else "mihrinba"),
               "background_color": "#0f1b33", "theme_color": "#15803d" if dev else "#0f1b33",
               "icons": [{"src": f"icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png", "purpose": "any maskable"} for n in (192, 512)]},
              open(os.path.join(out, "manifest.webmanifest"), "w"), ensure_ascii=False)
    shutil.copytree(os.path.join(HERE, "fonts"), os.path.join(out, "fonts"), dirs_exist_ok=True)   # kendi fontlarımız      # GitHub Pages: dosyaları olduğu gibi yayınla
    with open(os.path.join(out, "data.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    print(f"site: {len(weeks)} hafta · kaynak {source} → {out}/index.html")


if __name__ == "__main__":
    main()
