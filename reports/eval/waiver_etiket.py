"""Serhat 2 Oca 17:16 ("waiver taglerinde kötüyüz" → "ölç"): boştaki oyunculara verdiğimiz etiket ve şimdiki kademe, sonraki 14 günde tuttu mu?
Kesit: her Pazartesi 16 Kas–21 Ara; oyuncunun o güne kadarki son görüşü (takes, view); boşta = o haftanın kilitli kadrolarında (W*.json lineups) yok.
Sonuç: sonraki 14 günün maç başı değer sırası (bizim ölçü, havuz 156, ≥ 3 maç); 3 maçtan az oynayan 'oynamadı'."""
import json, sys, os, glob, collections, datetime as dt, statistics as st
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "lib")); sys.path.insert(0, os.path.join(ROOT, "collectors"))
import projections as PJ  # noqa: E402
from take_export import label_of  # noqa: E402
box = [json.loads(l) for l in open(os.path.join(ROOT, "data/nba/2026-27/box.jsonl"))]
K = ("pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta", "min")
def ranks(lo, hi, mn):
    by = collections.defaultdict(list)
    for r in box:
        if r["played"] and r["min"] > 0 and lo <= r["date"] < hi: by[r["name"]].append(r)
    pg = {n: {k: sum(r[k] for r in rs) / len(rs) for k in K} for n, rs in by.items() if len(rs) >= mn}
    return PJ._rank({n: {"ros": {"min": pg[n]["min"]}} for n in pg}, list(pg), pg, 156)[1]
takes = collections.defaultdict(list)
for f in sorted(glob.glob(os.path.join(ROOT, "data/nba/2026-27/takes/*.jsonl"))):
    for l in open(f):
        d = json.loads(l)
        if d.get("view"): takes[d["player"]].append((d["at"], d["view"]))
weeks = {}
for f in glob.glob(os.path.join(ROOT, "data/league/2026-27/sources/manual/weeks/W*.json")):
    W = json.load(open(f))
    if W.get("start"): weeks[(W["start"], W["end"])] = {e["player"] for l in W.get("lineups", {}).values() for e in l}
rows = []
for d0 in ("2026-11-16", "2026-11-23", "2026-11-30", "2026-12-07", "2026-12-14", "2026-12-21"):
    D = dt.date.fromisoformat(d0); f14 = (D + dt.timedelta(14)).isoformat()
    rost = next((v for (a, b), v in weeks.items() if a <= d0 <= b), None)
    if rost is None: continue
    F = ranks(d0, f14, 3)
    gp = collections.Counter(r["name"] for r in box if r["played"] and r["min"] > 0 and d0 <= r["date"] < f14)
    for n, tk in takes.items():
        if n in rost: continue
        past = [v for a, v in tk if a[:10] < d0]
        if not past: continue
        v = past[-1]; lb = label_of(v, 10, n)
        if not lb: continue
        rows.append((d0, n, lb, v.get("tier"), F.get(n) if gp[n] >= 3 else None))
print(f"{len(rows)} boştaki oyuncu-hafta (etiketli görüş)\n")
def dist(xs):
    pl = [x for x in xs if x is not None]; n = len(xs)
    if not pl: return f"n={n} hepsi oynamadı"
    return (f"n={n:4d} · oynamadı %{100*(n-len(pl))/n:3.0f} · oynayanlarda medyan #{st.median(pl):3.0f} · Top 60 %{100*sum(x<=60 for x in pl)/len(pl):3.0f}"
            f" · Top 100 %{100*sum(x<=100 for x in pl)/len(pl):3.0f} · Top 150 %{100*sum(x<=150 for x in pl)/len(pl):3.0f}")
print("Etikete göre (sonraki 14 gün):")
for lb in ("ROSTER", "BUBBLE", "STREAM", "WATCH", "STASH", "DROP", "SELL HIGH", "BUY LOW"):
    xs = [r[4] for r in rows if r[2] == lb]
    if xs: print(f"  {lb:9s} {dist(xs)}")
print("\nŞimdiki kademeye göre:")
for t in ("Top 35", "Top 60", "Top 100", "Top 150", "150+", "Below 150"):
    xs = [r[4] for r in rows if r[3] == t]
    if xs: print(f"  {t:9s} {dist(xs)}")
# kaçırdıklarımız: sonraki 14 günde Top 60 olan boştakiler, o gün hangi etiketi taşıyordu
miss = [r for r in rows if r[4] and r[4] <= 60 and r[2] not in ("ROSTER",)]
print(f"\nSonraki 14 günde Top 60 yapan boştaki oyuncular: {sum(1 for r in rows if r[4] and r[4]<=60)}; ROSTER demediğimiz: {len(miss)}")
print("  etiketleri:", collections.Counter(r[2] for r in miss).most_common())
for r in sorted(miss, key=lambda r: r[4])[:15]: print("   ", r)
