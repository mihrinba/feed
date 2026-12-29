"""Denetim 29 Ara: turun sayılarını bağımsız yeniden hesapla (K854, K904, K867)."""
import json, random, collections, statistics, datetime as dt, sys, os
R = sys.argv[1]
SP = os.path.dirname(os.path.abspath(__file__))
NB = f"{R}/data/nba/2026-27"
WK = f"{R}/data/league/2026-27/sources/manual/weeks"
random.seed(7)

box = [json.loads(l) for l in open(f"{NB}/box.jsonl") if l.strip()]

def week(n):
    w = json.load(open(f"{WK}/W{n}.json")); h = json.load(open(f"{NB}/proj_hist/W{n}.json"))
    act = collections.defaultdict(lambda: [0, 0.0])
    for r in box:
        if w["start"] <= r["date"] <= w["end"] and r.get("played") and (r.get("min") or 0) > 0:
            act[r["name"]][0] += 1; act[r["name"]][1] += r["min"]
    return w, h, act

def boot(rows, f=statistics.mean, B=2000):
    """rows: (player, value); oyuncu bazında önyükleme"""
    byp = collections.defaultdict(list)
    for p, v in rows: byp[p].append(v)
    ps = list(byp); est = f([v for _, v in rows]); bs = []
    for _ in range(B):
        s = [v for p in (random.choice(ps) for _ in ps) for v in byp[p]]
        bs.append(f(s))
    bs.sort(); return est, bs[int(.025 * B)], bs[int(.975 * B)], len(rows), len(ps)

def fmt(t): return f"{t[0]:+.2f} ({t[1]:+.2f} … {t[2]:+.2f}; n={t[3]}, oyuncu={t[4]})"

out = []
# ---- K854: dakika bandı, oynanan maçlarda gerçek − projeksiyon
rows = collections.defaultdict(list)
for n in (8, 9):
    w, h, act = week(n)
    for p, x in h["players"].items():
        a = act.get(p)
        if not a or not x.get("min"): continue
        d = a[1] / a[0] - x["min"]; m = x["min"]
        b = "<18" if m < 18 else "18-24" if m < 24 else "24-30" if m < 30 else "30+"
        rows[(b, "W8-9")].append((p, d)); rows[(b, f"W{n}")].append((p, d))
        if m >= 34: rows[("34+", f"W{n}")].append((p, d)); rows[("34+", "W8-9")].append((p, d))
out.append("## K854 dakika bandı (oynanan maç ort. − proj. dakika)")
for k in sorted(rows): out.append(f"- {k[0]} {k[1]}: {fmt(boot(rows[k]))}")
# DNP dahil (seçim yanlılığı kontrolü): oynamadığı maçları 0 dk saymak yerine, takvim maçı başına dakika − proj.min×g/g_sched
rows2 = collections.defaultdict(list)
for n in (8, 9):
    w, h, act = week(n)
    for p, x in h["players"].items():
        if not x.get("min") or not x.get("g_sched"): continue
        a = act.get(p, [0, 0.0])
        d = a[1] / x["g_sched"] - x["min"] * x["g"] / x["g_sched"]
        m = x["min"]; b = "<18" if m < 18 else "18-24" if m < 24 else "24-30" if m < 30 else "30+"
        rows2[b].append((p, d))
out.append("- takvim maçı başına (DNP 0 dk, beklenen dk = proj.min × g/g_sched), W8–W9:")
for k in ("<18", "18-24", "24-30", "30+"): out.append(f"  - {k}: {fmt(boot(rows2[k]))}")

# ---- K904: proj.min yaşı (hafta başındaki player_state, git'ten)
st = {8: f"{SP}/ps_c3ffb571.json", 9: f"{SP}/ps_3e7f9d0b.json"}
r4 = collections.defaultdict(list); same = diff = 0; r4b = collections.defaultdict(list)
for n in (8, 9):
    w, h, act = week(n); made = dt.datetime.fromisoformat(h["made"].replace("Z", "+00:00"))
    ps = json.load(open(st[n]))["players"]
    for p, s in ps.items():
        pj = s.get("proj") or {}
        if not pj.get("min") or not str(pj.get("at","")).startswith("20") or p not in h["players"] or p not in act: continue
        x = h["players"][p]
        if abs(float(pj["min"]) - x["min"]) < .05: same += 1
        else: diff += 1
        age = (made - dt.datetime.fromisoformat(pj["at"].replace("Z", "+00:00"))).total_seconds() / 86400
        a = act[p]; e = a[1] / a[0] - x["min"]
        b = "0-7" if age < 7 else "7-14" if age < 14 else "14-28" if age < 28 else "28+"
        r4[b].append((p, abs(e))); r4[b + " işaretli"].append((p, e))
        mb = "<24" if x["min"] < 24 else "24+"
        r4b[(mb, "14+" if age >= 14 else "<14")].append((p, abs(e)))
out.append(f"\n## K904 proj.min yaşı (hafta başı player_state; hist min = proj.min: {same}, farklı: {diff})")
for k in ("0-7", "7-14", "14-28", "28+"):
    out.append(f"- {k} gün mutlak: {fmt(boot(r4[k]))} · işaretli: {fmt(boot(r4[k + ' işaretli']))}")
out.append("- dakika bandı × yaş (mutlak hata):")
for k in sorted(r4b): out.append(f"  - proj {k[0]} dk, yaş {k[1]}: {fmt(boot(r4b[k]))}")
# taban: aynı oyuncu-haftalarda sezon ortalaması dakikası (hafta başına kadar) ile mutlak hata
r4c = collections.defaultdict(list)
for n in (8, 9):
    w, h, act = week(n); made = dt.datetime.fromisoformat(h["made"].replace("Z", "+00:00")); ps = json.load(open(st[n]))["players"]
    for p, s in ps.items():
        pj = s.get("proj") or {}
        if not pj.get("min") or not str(pj.get("at","")).startswith("20") or p not in h["players"] or p not in act: continue
        prev = [r["min"] for r in box if r["name"] == p and r["date"] < w["start"] and r.get("played") and (r.get("min") or 0) > 0][-5:]
        if not prev: continue
        age = (made - dt.datetime.fromisoformat(pj["at"].replace("Z", "+00:00"))).total_seconds() / 86400
        a = act[p]; am = a[1] / a[0]; l5 = statistics.mean(prev)
        g = "14+" if age >= 14 else "<14"
        r4c[(g, "proj")].append((p, abs(am - h["players"][p]["min"])))
        r4c[(g, "son5")].append((p, abs(am - l5)))
        r4c[(g, "sapma4+")].append((p, 1.0 if abs(l5 - float(pj["min"])) >= 4 else 0.0))
out.append("- taban: son 5 maç ort. dakikası (hafta öncesi) aynı oyuncu-haftalarda:")
for k in sorted(r4c): out.append(f"  - yaş {k[0]} {k[1]}: {fmt(boot(r4c[k]))}")

# ---- K867: W9, sağlam (dtd yok) dizilişteki oyuncular, oran bandı
for n in (9,):
    w, h, act = week(n)
    lu = {s["player"] for sl in w["lineups"].values() for s in sl if s.get("starter")}
    rb = collections.defaultdict(list)
    for p in lu:
        x = h["players"].get(p)
        if not x or not x.get("g_sched"): continue
        r = x["g"] / x["g_sched"]; played = act.get(p, [0])[0] / x["g_sched"]
        grp = "dtd" if x.get("dtd") else "sağlam"
        b = "<50" if r < .5 else "50-75" if r < .75 else "75-85" if r < .85 else "85-92" if r < .92 else "92+"
        rb[(grp, b)].append((p, r, played, x["g"] - act.get(p, [0])[0]))
    out.append(f"\n## K867 W{n} (dizilişte ilk 10, n={len(lu)})")
    for k in sorted(rb):
        v = rb[k]
        out.append(f"- {k[0]} {k[1]}: n={len(v)} dedik %{100*statistics.mean(a for _, a, _, _ in v):.0f} oynadı %{100*statistics.mean(b for _, _, b, _ in v):.0f}"
                   f" fark {fmt(boot([(p, 100*(b-a)) for p, a, b, _ in v]))} · bek−oyn maç {statistics.mean(d for *_, d in v):+.2f}")
print("\n".join(out))
