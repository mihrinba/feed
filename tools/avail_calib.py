#!/usr/bin/env python3
"""K876 (Serhat 26 Ara 03:23 / 03:26): sakatlık raporundaki oyuncunun SONRAKİ 1–3 maçta oynama oranı, türe ve seyre göre.

Kaynak: ESPN sakatlık raporunun git geçmişi (`data/nba/<sezon>/raw/espn_injuries.json`, her hat çalışmasında bir kopya) +
`box.jsonl` (o maçta oynadı mı). Uzun sakatlıklarda ESPN'in dönüş tarihi esas; tablo yalnız kısa pencereyi ölçer:
ESPN'in dönüş tarihinden itibaren (ya da tarih yoksa / day-to-day ise ilk maçtan) sayılan 1., 2., 3. maç.

Çıktı: `config/avail.json` — `{"kinds": {tür: {durum: [p1, p2, p3]}}, "n": …}`; `collectors/projections.py` ve site okur.
Çalıştır: `python3 tools/avail_calib.py` (yaklaşık 1 dk; sonucu yazar ve özet basar)."""
import collections, datetime as dt, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from collectors.avail import kind_of, state_of, keyed, KINDS, STATES_K as STATES   # noqa: E402

SEASON = json.load(open(os.path.join(ROOT, "data/season.json")))["current"]
INJ = f"data/nba/{SEASON}/raw/espn_injuries.json"
BOX = os.path.join(ROOT, f"data/nba/{SEASON}/box.jsonl")
K = 3                   # ölçülen maç sayısı (dönüşten sonraki 1., 2., 3.)
PRIOR_N = 6             # tür satırı üst gruba (durumun tüm türler ortalaması) bu kadar maçlık ağırlıkla çekilir


def snapshots():
    """Günde bir kopya: 06–16 UTC arası (sabah hattı) en son olanı — gecenin maçları bitmiş, o günün maçları başlamamış."""
    out = {}
    log = subprocess.run(["git", "log", "--format=%H %cI", "--", INJ], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
    for ln in log:
        if not ln.strip():
            continue
        h, t = ln.split()
        u = dt.datetime.fromisoformat(t).astimezone(dt.timezone.utc)
        if not 6 <= u.hour < 16:
            continue
        d = u.date()
        if d not in out or u > out[d][0]:
            out[d] = (u, h)
    for d in sorted(out):
        raw = subprocess.run(["git", "show", f"{out[d][1]}:{INJ}"], cwd=ROOT, capture_output=True, text=True).stdout
        try:
            yield d, json.loads(raw)
        except ValueError:
            continue


def box():
    games, played, mins = collections.defaultdict(set), set(), collections.defaultdict(list)
    for ln in open(BOX, encoding="utf-8"):
        r = json.loads(ln)
        d = dt.date.fromisoformat(r["date"])
        games[r["team"]].add(d)
        if r.get("played") and (r.get("min") or 0) > 0:
            played.add((r["name"], d))
            mins[r["name"]].append((d, r["min"]))
    return {t: sorted(v) for t, v in games.items()}, played, mins


def rotation(mins, n, d):
    """A rotation player before `d`: 5+ games played, 15+ minutes a game (end-of-bench DNPs would read as 'injured, did not play')."""
    xs = [m for g, m in mins.get(n, []) if g < d]
    return len(xs) >= 5 and sum(xs) / len(xs) >= 15


def mpg_bucket(m):
    return "32+" if m >= 32 else "25-32" if m >= 25 else "<25"


def team_of(name, played_team):
    return played_team.get(name)


def main():
    games, played, mins = box()
    last_team = {}
    for ln in open(BOX, encoding="utf-8"):
        r = json.loads(ln)
        last_team.setdefault(r["name"], {})[r["date"]] = r["team"]
    teamd = {n: sorted(v.items()) for n, v in last_team.items()}

    def team_at(n, d):
        xs = teamd.get(n)
        if not xs:
            return None
        t = xs[0][1]
        for ds, tm in xs:
            if ds <= d.isoformat():
                t = tm
        return t

    cnt = collections.defaultdict(lambda: [[0, 0] for _ in range(K)])     # (kind, state) → [[played, n] × K]
    ep = {}               # (player, first game of the window) → the last report before it: one episode counted once
    prev = {}
    last_day = max(max(v) for v in games.values())
    for d, rep in snapshots():
        cur = {}
        for it in rep:
            n = it.get("name")
            tm = team_at(n, d)
            if not n or not tm:
                continue
            st = state_of(it, prev.get(n))
            cur[n] = it
            if not st or not rotation(mins, n, d):
                continue
            kd = kind_of(it)
            up = [g for g in games.get(tm, []) if g >= d]
            ret = it.get("return")
            # ESPN's return date: the window starts at the first game on / after it (long injuries: its date is the answer)
            start = [g for g in up if not ret or g >= dt.date.fromisoformat(ret[:10])] if st.startswith("out") else up
            if st == "out_far":       # dönüş tarihi 2+ maç ötede: pencere ESPN tarihinde başlar
                pass
            w = start[:K]
            if len(w) < K or w[-1] > last_day:
                continue
            m = 0                                   # team games missed in a row before the report, + the games before the window
            for g in reversed([g for g in games.get(tm, []) if g < d]):
                if (n, g) in played:
                    break
                m += 1
            st = keyed(st, m + sum(1 for g in up if g < w[0]))
            xs = [mm for g, mm in mins.get(n, []) if g < d]
            mb = mpg_bucket(sum(xs) / len(xs))
            ep.setdefault((n, w[0]), []).append((kd, st, [(n, g) in played for g in w], mb))
        prev = cur
    mbc = collections.defaultdict(lambda: [[0, 0] for _ in range(K)])   # minutes bucket → played / n (pooled over states)
    for obs in ep.values():           # every morning's report is an observation; one episode weighs 1 in all
        for kd, st, pl, mb in obs:
            for i, x in enumerate(pl):
                c = cnt[(kd, st)][i]
                c[1] += 1 / len(obs)
                c[0] += x / len(obs)
                c2 = mbc[mb][i]
                c2[1] += 1 / len(obs)
                c2[0] += x / len(obs)
    # tablo: durum ortalaması (tüm türler) → tür satırı ona çekilir
    tot = {}
    for st in STATES:
        rows = [v for (k, s), v in cnt.items() if s == st]
        tot[st] = [(sum(r[i][0] for r in rows) + 1) / (sum(r[i][1] for r in rows) + 2) for i in range(K)]
    table, ns = {}, {}
    for kd in KINDS:
        for st in STATES:
            v = cnt.get((kd, st))
            n = [round(v[i][1], 1) if v else 0 for i in range(K)]
            p = [round(((v[i][0] if v else 0) + PRIOR_N * tot[st][i]) / ((v[i][1] if v else 0) + PRIOR_N), 3) for i in range(K)]
            # a later game is never less likely than an earlier one (noise)
            for i in range(1, K):
                p[i] = max(p[i], p[i - 1])
            table.setdefault(kd, {})[st] = p
            ns.setdefault(kd, {})[st] = n
    # Serhat 27 Ara 22:39 (SGA): heavy-minute starters come back sooner (one-game absence: 32+ min 74 / 82 / 76 %, under 25 min 45 / 60 / 64 %)
    # — an odds ratio per minutes bucket against everyone, by game, applied on top of the type × course row
    po = [sum(v[i][0] for v in mbc.values()) / max(1e-9, sum(v[i][1] for v in mbc.values())) for i in range(K)]
    odds = lambda p: p / (1 - p)
    mor = {b: [round(odds((v[i][0] + 2 * po[i]) / (v[i][1] + 2)) / odds(po[i]), 3) for i in range(K)] for b, v in mbc.items()}
    out = {"_": __doc__.split("\n")[0], "built": dt.date.today().isoformat(), "games": K, "kinds": table, "n": ns, "mpg_or": mor,
           "all": {st: [round(x, 3) for x in tot[st]] for st in STATES}}
    json.dump(out, open(os.path.join(ROOT, "config/avail.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("durum (tüm türler):", {st: out["all"][st] for st in STATES})
    print("dakika odds oranı:", mor)
    for kd in KINDS:
        print(f"{kd:10}", "  ".join(f"{st}:{table[kd][st]}({ns[kd][st][0]})" for st in STATES))


if __name__ == "__main__":
    main()
