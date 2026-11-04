"""F32 (Serhat 4 Kas): fantezi haftası (Pzt–Paz) projeksiyonu — yapay zekâsız hesap, ağırlıkları Claude koyar.

Claude her oyuncunun görüş kaydına (player_state.json → players.<isim>.proj) şunu yazar (docs/claude_yorum.md → "Projeksiyon ağırlıkları"):
  {"w": {"season": .5, "l14": .3, "l7": .2, "prev": 0}, "min": 32, "b2b": "plays" | "rests" | "?", "why": "kısa neden", "at": ISO}
Yoksa varsayılan ağırlık (sezon / son 14 / son 7 + az maç varsa geçen sezon) ve `src: "default"`.
BBM projeksiyonu kullanılmaz (Serhat: statik).

Hesap (oyuncu başına, bu hafta kalan günler + gelecek hafta):
  oranlar    = her pencerenin dakika başı istatistikleri (FG/FT: isabet + deneme) ağırlıklı ortalaması
  dakika     = proj.min, yoksa pencerelerin ağırlıklı dakikası
  maç        = haftanın NBA takvimi − sakat olduğu günler (görüşteki `return`, yoksa ESPN dönüşü) − B2B'de dinlenme (proj.b2b == "rests",
               ya da Claude yazmadıysa geçmiş B2B'lerin yarısından çoğunda ikinci maçı kaçırmış)
  maç başı   = oranlar × dakika; toplam = maç başı × maç
Çıktı: data/nba/<sezon>/proj_week.json = {"updated", "weeks": {"cur": N, "next": N+1}, "players": {isim: {"cur": {...}, "next": {...},
         "w", "src", "why", "min", "b2b": {"pairs", "rested", "rate", "rule"}}}}
  hafta = {"week", "g", "g_sched", "drop": [[tarih, "b2b" | "out"]], "pg": {9 kategori + min}, "tot": {sayılar + fgm/fga/ftm/fta}}"""
import collections, datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import BOX, LEAGUE, NBA_SEASON, RAW  # noqa: E402

OUT = os.path.join(NBA_SEASON, "proj_week.json")
K = ["pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta"]
DEF_W = {"season": .5, "l14": .3, "l7": .2, "prev": 0.0}


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def ymd(s):
    return dt.date(int(s[:4]), int(s[4:6]), int(s[6:8])) if "-" not in s else dt.date.fromisoformat(s[:10])


def calendar():
    s = load(os.path.join(LEAGUE, "settings.json"), {})
    a, e = dt.date.fromisoformat(s["season_start"]), dt.date.fromisoformat(s["week1_end"])

    def wk(d):
        return 1 if d <= e else 2 + (d - (e + dt.timedelta(days=1))).days // 7

    def rng(w):
        if w == 1:
            return a, e
        x = e + dt.timedelta(days=1 + 7 * (w - 2))
        return x, x + dt.timedelta(days=6)
    return wk, rng


def rates(rows):
    """Per-minute rates of the counting stats + FG / FT attempts (a window of played games)."""
    m = sum(r["min"] for r in rows)
    return ({k: sum(r[k] or 0 for r in rows) / m for k in K}, m / len(rows)) if m else (None, None)


def facts_b2b(rows, team_games):
    """B2B pairs of his team (consecutive days) where he played the first game: how often he missed the second (not injured: DNP rest / coach)."""
    played = {r["date"] for r in rows}
    days = sorted(team_games)
    pairs = rested = 0
    for a, b in zip(days, days[1:]):
        if (ymd(b) - ymd(a)).days == 1 and a in played:
            pairs += 1
            rested += b not in played
    return pairs, rested


def project(today=None):
    today = today or (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=10)).date()   # the NBA (US) day
    wk, rng = calendar()
    cur = wk(today)
    box = [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()] if os.path.exists(BOX) else []
    played = [r for r in box if r.get("played") and (r.get("min") or 0) > 0]
    by = collections.defaultdict(list)
    for r in sorted(played, key=lambda r: r["date"]):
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
    PST = load(os.path.join(NBA_SEASON, "player_state.json"), {}).get("players") or {}
    CAR = load(os.path.join(os.path.dirname(NBA_SEASON), "career.json"), {})
    INJ = {i["name"]: i for i in load(os.path.join(RAW, "espn_injuries.json"), []) if isinstance(i, dict)}
    prev_y = str(int(os.path.basename(NBA_SEASON)[:4]))       # 2026-27 → "2026" = 2025-26 in ESPN years
    out = {}
    for n, rows in by.items():
        if len(rows) < 2:
            continue
        team = rows[-1]["team"]
        last = ymd(rows[-1]["date"])
        win = {"season": rows, "l14": [r for r in rows if (last - ymd(r["date"])).days < 14], "l7": [r for r in rows if (last - ymd(r["date"])).days < 7]}
        pv = (CAR.get(n) or {}).get(prev_y)
        st = PST.get(n) or {}
        pj = st.get("proj") or {}
        if pj.get("w"):
            w, src = {k: float(pj["w"].get(k) or 0) for k in DEF_W}, "claude"
        else:
            w, src = dict(DEF_W), "default"
            if len(rows) < 8 and pv and pv.get("g", 0) >= 20:   # early season: last season still counts a little
                w = {"season": .45, "l14": .2, "l7": .1, "prev": .25}
        R, M, ws = collections.Counter(), 0.0, 0.0
        for k, wt in w.items():
            if wt <= 0:
                continue
            if k == "prev":
                if not pv or not pv.get("min"):
                    continue
                rt = {x: (pv.get(x) or 0) / pv["min"] for x in K}
                mm = pv["min"]
            else:
                if not win[k]:
                    continue
                rt, mm = rates(win[k])
                if rt is None:
                    continue
            for x in K:
                R[x] += wt * rt[x]
            M += wt * mm
            ws += wt
        if not ws:
            continue
        rt = {x: R[x] / ws for x in K}
        mins = float(pj.get("min") or M / ws)
        pg = {x: rt[x] * mins for x in K}
        pairs, rested = facts_b2b(rows, team_days[team])
        rate = rested / pairs if pairs else None
        b2b = pj.get("b2b") or ("rests" if pairs >= 2 and rate is not None and rate > .5 else "plays")
        back = st.get("return") or ((INJ.get(n) or {}).get("return") if (INJ.get(n) or {}).get("status") == "Out" else None)
        res = {"w": w, "src": src, "why": pj.get("why", ""), "min": round(mins, 1),
               "b2b": {"pairs": pairs, "rested": rested, "rate": None if rate is None else round(rate, 2), "rule": b2b, "from": "claude" if pj.get("b2b") else "data"}}
        for key, wno in (("cur", cur), ("next", cur + 1)):
            a, e = rng(wno)
            a = max(a, today) if key == "cur" else a
            ds = sorted(d for d in games.get(team, []) if a <= d <= e)
            drop, keep = [], []
            for d in ds:
                if back and d < dt.date.fromisoformat(back[:10]):
                    drop.append([d.isoformat(), "out"]); continue
                if b2b == "rests" and keep and (d - keep[-1]).days == 1:
                    drop.append([d.isoformat(), "b2b"]); continue
                keep.append(d)
            g = len(keep)
            res[key] = {"week": wno, "from": a.isoformat(), "g": g, "g_sched": len(ds), "drop": drop,
                        "pg": {**{x: round(pg[x], 2) for x in ("pts", "reb", "ast", "stl", "blk", "tpm", "tov")}, "min": round(mins, 1),
                               "fg": round(pg["fgm"] / pg["fga"], 3) if pg["fga"] else None, "ft": round(pg["ftm"] / pg["fta"], 3) if pg["fta"] else None},
                        "tot": {x: round(pg[x] * g, 1) for x in K}}
        out[n] = res
    return {"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "today": today.isoformat(), "weeks": {"cur": cur, "next": cur + 1},
            "players": out}


def main():
    P = project()
    json.dump(P, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    n = P["players"]
    print(f"projeksiyon: {len(n)} oyuncu · W{P['weeks']['cur']} / W{P['weeks']['next']} · Claude ağırlığı {sum(1 for v in n.values() if v['src'] == 'claude')}"
          f" · B2B dinlenen {sum(1 for v in n.values() if v['b2b']['rule'] == 'rests')}")


if __name__ == "__main__":
    main()
