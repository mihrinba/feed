"""F84 (Serhat 9 Kas, D1 + V1 + H2 + H3): oyuncu kartının geçmişi — kodla kurulur, yapay zekâ yok.

  lwk   : sezonun lig haftaları [[n, başlangıç, bitiş], ...] (H2 kare sırası; settings + schedule.json)
  wk    : oyuncu → hafta satırları (kompakt dizi, sadece görüşü olan oyuncular; data.json küçük kalsın)
          [hafta, oynadı, takım maçı, ort. dk, played like #sıra, hafta sonu görüş, hafta başı görüş, [notlar], sebep]
          görüş = v11 kademe sırası (0 = Top 10 … 6 = 150+), sakatsa +10, yoksa -1
  vper  : oyuncu → görüş dönemleri (H3), en yeniden eskiye: [başlangıç, bitiş ("" = sürüyor), görüş, sebep, maç, ort. dk]
  cw    : take id → görüşü değiştiren yorumun kısa sebebi (D1 katlanmış satır "(Duren hurt)")

Görüş geçmişi = player_state `history` + güncel görüş; sebep = görüşün `change_why` alanı (x1 sözleşmesi), yoksa `now_why`'nin
ilk kısa cümlesi. Hafta satırının notları (en çok iki, öncelik sırasıyla): kaçırdığı maç ve sebebi · ilk beş ↔ yedek değişimi ·
önceki haftaya göre ±6 dk · sonucu farklı biten haber (Q → oynadı). Sıfat yok.
"""
import datetime as dt
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import sys
sys.path.insert(0, os.path.join(ROOT, "lib"))
import tiers as TR  # noqa: E402
from seasons import LEAGUE, NBA_SEASON, RAW, BOX  # noqa: E402

K9 = ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")
SUM = ("min", "pts", "reb", "ast", "stl", "blk", "tpm", "fgm", "fga", "ftm", "fta", "tov")
MIN_PERIOD_H = 24   # H3: bir günden kısa görüş (aynı gün yazılıp düzeltilen) dönem sayılmaz


def _load(p, d):
    try:
        return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d
    except Exception:
        return d


def _box():
    return [json.loads(l) for l in open(BOX)] if os.path.exists(BOX) else []


def league_weeks(weeks):
    """Season league weeks: the week files' dates, then schedule.json, then Monday–Sunday steps."""
    st = _load(os.path.join(LEAGUE, "settings.json"), {})
    sch = (_load(os.path.join(LEAGUE, "schedule.json"), {}) or {}).get("weeks") or {}
    known = {w["week"]: (w["start"], w["end"]) for w in weeks or []}
    for k, e in sch.items():
        if e.get("start") and int(k) not in known:
            known[int(k)] = (e["start"], e["end"])
    last = max([int(k) for k in sch] + list(known) + [1])
    out, prev_end = [], None
    s0, e1 = st.get("season_start"), st.get("week1_end")
    for k in range(1, last + 1):
        if k in known:
            s, e = known[k]
        elif k == 1 and s0 and e1:
            s, e = s0, e1
        elif s0 and e1:   # K575: Yahoo's two-week matchups (settings.json → long_weeks)
            import sys as _s, os as _o
            _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "lib"))
            from weeks import Calendar
            a, b = Calendar.from_settings(st).week_range(k)
            s, e = a.isoformat(), b.isoformat()
        else:
            continue
        out.append([k, s, e]); prev_end = e
    return out


def first_sentence(v):
    """H3: the view's reason — change_why, else the first sentence of now_why (whole)."""
    s = (v or {}).get("change_why") or ""
    return s or re.split(r"(?<=[.!?])\s+(?=[A-Z])", ((v or {}).get("now_why") or "").strip())[0].strip()


def short_why(v):
    """The reason in a few words: change_why (≤ 40 characters by the x1 rule), else the first clause of now_why."""
    s = (v or {}).get("change_why") or ""
    if not s:
        s = re.split(r"(?<!~)[.;:—](?:\s|$)|, (?:then|and|but|so) ", ((v or {}).get("now_why") or "").strip())[0].strip()
    if len(s) > 60:
        w, o = s.split(), ""
        for x in w:
            if len((o + " " + x).strip()) > 58:
                break
            o = (o + " " + x).strip()
        s = o.rstrip(",;") + "…"
    return s


def _vidx(v):
    """A view → its v11 tier index (+10 when out), or None."""
    if not v:
        return None
    t = v.get("tier") or v.get("ros")
    if not t or not TR.is_tier(t):
        return None
    i = TR.idx(t, v.get("rv"))
    if i is None:
        return None
    return i + (10 if v.get("role") == "out" else 0)


def _views(st):
    """player_state entry → [(at, idx, view)] oldest first (history + the current view)."""
    xs = [h for h in (st.get("history") or []) if h.get("at")] + ([st] if st.get("at") else [])
    out = []
    for v in sorted(xs, key=lambda v: v["at"]):
        i = _vidx(v)
        if i is not None:
            out.append((v["at"], i, v))
    return out


def _ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def _periods(vs):
    """H3: runs of the same view (from its first writing); a run that lasted < 1 day is dropped and its neighbours merge."""
    def runs(xs):
        out = []
        for x in xs:
            if not out or out[-1][1] != x[1]:
                out.append(x)
        return out
    rs = runs(vs)
    keep = [x for k, x in enumerate(rs) if k + 1 == len(rs) or (_ts(rs[k + 1][0]) - _ts(x[0])).total_seconds() >= MIN_PERIOD_H * 3600]
    return runs(keep)


def _zrank(tot, N):
    """{name: summed stats (gp)} → {name: per-game rank} with the 9-category z of league norms N (as card_ranks)."""
    def z(t):
        g = t["gp"]
        raw = {"fg": (t["fgm"] - N["lg"]["fg"] * t["fga"]) / g, "ft": (t["ftm"] - N["lg"]["ft"] * t["fta"]) / g, "tov": -t["tov"] / g,
               **{c: t[c] / g for c in ("tpm", "pts", "reb", "ast", "stl", "blk")}}
        return sum((raw[k] - N[k][0]) / (N[k][1] or 1) for k in K9) / len(K9)
    zs = {n: z(t) for n, t in tot.items() if t["gp"]}
    return {n: i + 1 for i, n in enumerate(sorted(zs, key=lambda n: -zs[n]))}


DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
QW = re.compile(r"\b(questionable|doubtful|game-time|probable|uncertain)\b", re.I)


def build(weeks, norms, players, today=None):
    """→ {"lwk": [...], "wk": {...}, "vper": {...}, "cw": {...}}. players = player_state["players"]."""
    lw = league_weeks(weeks)
    today = today or (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=12)).date().isoformat()
    box = _box()
    if not lw or not box:
        return {"lwk": lw, "wk": {}, "vper": {}, "cw": {}}
    wof = lambda d: next((k for k, s, e in lw if s <= d <= e), None)
    names = set(players)
    # team games per week (distinct game ids), the player's rows by week
    tg, rows, team_last = {}, {}, {}
    for r in sorted(box, key=lambda r: r["date"]):
        k = wof(r["date"])
        if k is None:
            continue
        tg.setdefault((r["team"], k), set()).add(r["gid"])
        if r["name"] in names:
            rows.setdefault((r["name"], k), []).append(r)
            team_last[r["name"]] = r["team"]
    # played like #rank: every player's per-game rank in each week
    rank = {}
    nk = {int(x): v for x, v in (norms or {}).items()}
    last_n = nk[max(nk)] if nk else {}
    for k, s, e in lw:
        if s > today:
            break
        N = ((nk.get(k) or last_n).get("season") or {}).get("pg")
        if not N or not N.get("lg"):
            continue
        tot = {}
        for r in box:
            if r.get("played") and s <= r["date"] <= e:
                t = tot.setdefault(r["name"], {"gp": 0, **{c: 0.0 for c in SUM}})
                t["gp"] += 1
                for c in SUM:
                    t[c] += r.get(c) or 0
        if tot:
            rank[k] = _zrank(tot, N)
    news = (_load(os.path.join(RAW, "news.json"), {}) or {}).get("players") or {}
    wk, vper, cw = {}, {}, {}
    for n, st in players.items():
        vs = _views(st)
        tm = team_last.get(n)
        # first team seen (for the weeks before he appears in the box: still his team)
        firsts = [rows[(n, k)][0]["team"] for k, _, _ in lw if (n, k) in rows]
        out, prev = [], None
        for k, s, e in lw:
            if s > today:
                break
            rs = rows.get((n, k), [])
            before = [rows[(n, kk)][-1]["team"] for kk, _, _ in lw if kk < k and (n, kk) in rows]
            team = rs[-1]["team"] if rs else before[-1] if before else firsts[0] if firsts else tm
            g = len(tg.get((team, k), ()))
            pl = [r for r in rs if r.get("played")]
            gp = len(pl)
            mn = round(sum(r["min"] for r in pl) / gp) if gp else 0
            rk = rank.get(k, {}).get(n, 0) if gp else 0
            t0, t1 = s + "T12:00:00Z", (dt.date.fromisoformat(e) + dt.timedelta(days=1)).isoformat() + "T12:00:00Z"
            v0 = next((x for x in reversed(vs) if x[0] <= t0), None)
            v1 = next((x for x in reversed(vs) if x[0] <= t1), None)
            why = ""
            if v1 and v0 and v0[1] != v1[1]:
                ch = [x for x in vs if t0 < x[0] <= t1]
                why = " ".join(short_why(ch[-1][2] if ch else v1[2]).rstrip("…").split()[:5]) if ch else ""
            notes = []
            if g and gp < g:   # missed games and why (ESPN's DNP reason; not in the box at all = out)
                why_m = {}
                for r in rs:
                    if not r.get("played"):
                        d = (r.get("dnp") or "").upper()
                        x = "DNP-CD" if "COACH" in d else "rest" if d == "REST" else "suspended" if "SUSPEND" in d else "out"
                        why_m[x] = why_m.get(x, 0) + 1
                absent = g - gp - sum(why_m.values())
                if absent > 0:
                    why_m["out"] = why_m.get("out", 0) + absent
                notes.append(f"missed {g - gp} (" + ", ".join(f"{c} {x}" if len(why_m) > 1 else x for x, c in why_m.items()) + ")")
            if prev and prev[1] and gp:   # starting five ↔ bench
                st_now, st_prev = sum(1 for r in pl if r.get("starter")), prev[3]
                if (st_now * 2 > gp) != (st_prev * 2 > prev[1]):
                    notes.append(f"started {st_now} of {gp} (Week {prev[0]}: {st_prev} of {prev[1]})")
            if prev and prev[1] and gp and abs(mn - prev[2]) >= 6:
                notes.append(f"{'+' if mn > prev[2] else '−'}{abs(mn - prev[2])} min vs Week {prev[0]}")
            for h in news.get(n) or []:   # a headline that ended otherwise: questionable → played, probable → sat
                d0 = (h.get("at") or "")[:10]
                m = QW.search(h.get("t") or "")
                if not m or not (s <= d0 <= e) or h.get("ty") == "Story":
                    continue
                nx = [r for r in sorted(rs, key=lambda r: r["date"]) if d0 <= r["date"] <= (dt.date.fromisoformat(d0) + dt.timedelta(days=1)).isoformat()]
                if not nx:
                    continue
                w0, played = m.group(1).lower(), bool(nx[0].get("played"))
                if (w0 == "probable") != played:
                    notes.append(f"{'questionable' if w0 in ('game-time', 'uncertain') else w0} {DOW[dt.date.fromisoformat(nx[0]['date']).weekday()]}, {'played' if played else 'did not play'}")
                    break
            if g or gp or v1:
                row = [k, gp, g, mn, rk, v1[1] if v1 else -1, v0[1] if v0 else -1, notes[:2], why]
                while row[-1] in ("", []):   # compact: trailing empty fields dropped
                    row.pop()
                out.append(row)
            prev = (k, gp, mn, sum(1 for r in pl if r.get("starter")))
        if out:
            wk[n] = out
        runs = _periods(vs)
        pp = []
        for j, (at, i, v) in enumerate(runs):
            d0 = at[:10]
            d1 = runs[j + 1][0][:10] if j + 1 < len(runs) else ""
            inrun = [x[2] for x in vs if x[0] >= at and (j + 1 == len(runs) or x[0] < runs[j + 1][0]) and x[1] == i]
            why = next((x["change_why"] for x in inrun if x.get("change_why")), "") or next((first_sentence(x) for x in reversed(inrun) if x.get("now_why")), "")
            pl = [r for kk in [x[0] for x in lw] for r in rows.get((n, kk), []) if r.get("played") and r["date"] >= d0 and (not d1 or r["date"] < d1)]
            pp.append([d0, d1, i, why, len(pl), round(sum(r["min"] for r in pl) / len(pl)) if pl else 0])
        if pp:
            vper[n] = pp[::-1]
        for at, i, v in vs:   # the take written with a view → its reason (D1: "▸ Claude · Nov 5 · 150+ → Top 60 (Duren hurt)")
            r = short_why(v)
            if r:
                cw[f"{n}|{at}"] = r
    return {"lwk": lw, "wk": wk, "vper": vper, "cw": cw}


if __name__ == "__main__":
    st = (_load(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players") or {}
    sys.path.insert(0, HERE)
    import build as B
    w, _ = B.load_weeks()
    r = build(w, B.league_norms(w), st)
    for n in sys.argv[1:] or ["Paul Reed", "Chet Holmgren", "John Collins", "Santi Aldama"]:
        print(n, json.dumps(r["wk"].get(n), ensure_ascii=False), json.dumps(r["vper"].get(n), ensure_ascii=False))
    print(r["lwk"])
    print(len(json.dumps(r["wk"])), len(json.dumps(r["vper"])), len(json.dumps(r["cw"])))
