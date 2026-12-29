"""K916 / K908: maç içi kalan dakika kuralı — geçmiş maçların çeyrek dakikalarından (data/nba/<sezon>/qmin.jsonl).
Plan = oyuncunun o maçtan önceki son 10 maçının dakika ortalaması (projeksiyonun yerine; aynı mertebe). Plan ≥ 10 dk, uzatmasız maçlar.
Kontrol noktaları: Ç1 sonu, devre, Ç3 sonu. Gerçek kalan = maç sonu − o ana kadar.
Kurallar:  A şimdiki: min(plan − oynanan, plan × kalan oran)
           B plan payı: plan × (rolün o noktadan sonra oynadığı tipik pay)   [ilk beş / yedek ayrı]
           C B + b × sapma, sapma = oynanan − plan × (rolün o noktaya kadarki tipik payı); b eğitimde (ilk yarı maçlar) bulunur
Fark: Ç4 başındaki skor farkına göre C'nin Ç4 hatası ve gerçek / beklenen oranı."""
import json, os, statistics as st, sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))
from core import BOX  # noqa: E402

Q = os.path.join(os.path.dirname(BOX), "qmin.jsonl")
games = [json.loads(l) for l in open(Q) if l.strip()]
games.sort(key=lambda g: (g["date"], g["gid"]))
hist = defaultdict(list)
rows = []
for g in games:
    ot = any(v["q"][4] > 0.1 for v in g["p"].values())
    for n, v in g["p"].items():
        tot = sum(v["q"])
        h = hist[n]
        if len(h) >= 5 and not ot:
            plan = st.mean(h[-10:])
            if plan >= 10:
                m4 = g["margin"][3] if len(g["margin"]) > 3 else 0
                rows.append({"d": g["date"], "n": n, "s": v["starter"], "plan": plan, "q": v["q"][:4], "tot": tot,
                             "m4": m4 if v["home"] else -m4,
                             "m3": (g["margin"][2] if len(g["margin"]) > 2 else 0) * (1 if v["home"] else -1)})
        if tot > 0:
            h.append(tot)

dates = sorted({r["d"] for r in rows}); cut = dates[len(dates) // 2]
tr = [r for r in rows if r["d"] < cut]; te = [r for r in rows if r["d"] >= cut]
print(f"{len(games)} maç · {len(rows)} oyuncu-maç (eğitim {len(tr)} < {cut} ≤ test {len(te)})\n")

# rolün kontrol noktasına kadar oynadığı tipik pay (eğitimden)
share = {}
for s in (True, False):
    sub = [r for r in tr if r["s"] == s]
    for k in (1, 2, 3):
        share[s, k] = sum(sum(r["q"][:k]) for r in sub) / sum(r["tot"] for r in sub)
print("Tipik pay (maç dakikasının o ana kadar oynanan kısmı):")
for s in (True, False):
    print(f"  {'ilk beş' if s else 'yedek  '}: Ç1 sonu %{share[s,1]*100:.0f} · devre %{share[s,2]*100:.0f} · Ç3 sonu %{share[s,3]*100:.0f}")

bs = {}
for k in (1, 2, 3):
    xs, ys = [], []
    for r in tr:
        so = sum(r["q"][:k]); dev = so - r["plan"] * share[r["s"], k]
        base = r["plan"] * (1 - share[r["s"], k])
        xs.append(dev); ys.append((r["tot"] - so) - base)
    bs[k] = sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)


def preds(r, k):
    so = sum(r["q"][:k]); left = 1 - k / 4
    a = max(0, min(r["plan"] - so, r["plan"] * left))
    b = r["plan"] * (1 - share[r["s"], k])
    c = max(0, b + bs[k] * (so - r["plan"] * share[r["s"], k]))
    return r["tot"] - so, a, b, c


print("\nTest (ikinci yarı maçlar): kalan dakika hatası, ortalama |hata| (dk) ve ortalama sapma (+ = fazla tahmin)")
print("  nokta    b     A şimdiki        B plan payı      C B+b×sapma")
for k, lab in ((1, "Ç1 sonu"), (2, "devre  "), (3, "Ç3 sonu")):
    P = [preds(r, k) for r in te]
    out = []
    for j in (1, 2, 3):
        e = [p[j] - p[0] for p in P]
        out.append(f"{st.mean(abs(x) for x in e):5.2f} ({st.mean(e):+.2f})")
    print(f"  {lab} {bs[k]:5.2f}   " + "   ".join(out))

print("\nSerhat'ın örnekleri (devrede, ilk beş, plan 22):")
for so in (5, 11, 20):
    r = {"plan": 22, "s": True, "q": [so / 2, so / 2, 0, 0], "tot": 0}
    _, a, b, c = preds(r, 2)
    print(f"  devrede {so:>2} dk → A {a:4.1f} · C {c:4.1f} dk kalan")
r = {"plan": 22, "s": True, "q": [7, 0, 0, 0], "tot": 0}
_, a, b, c = preds(r, 1)
print(f"  Ç1 sonunda 7 dk (ilk beş, plan 22) → A {a:4.1f} · C {c:4.1f} (plan payı {b:.1f})")

print("\nÇ4 başındaki fark (takım açısından) → Ç4 dakikası gerçek ÷ C'nin beklediği:")
bk = defaultdict(list)
for r in rows:
    so = sum(r["q"][:3]); _, _, _, c = preds(r, 3)
    if c < 2:
        continue
    m = abs(r["m4"]); g = "0–9" if m < 10 else "10–14" if m < 15 else "15–19" if m < 20 else "20–24" if m < 25 else "25+"
    tier = "yıldız (plan ≥ 30)" if r["plan"] >= 30 else "diğer"
    bk[tier, g].append((r["tot"] - so) / c)
for tier in ("yıldız (plan ≥ 30)", "diğer"):
    print(" ", tier + ":", " · ".join(f"{g} {st.mean(bk[tier, g]):.2f} (n={len(bk[tier, g])})"
                                    for g in ("0–9", "10–14", "15–19", "20–24", "25+") if bk[tier, g]))

# --- Basit sürüm: pay = maçın geçen oranı (rol ayrımı yok), b sabit; Ç3 sonunda yıldıza fark çarpanı (eğitimden) ---
def simple(r, k, b, fac=None):
    so = sum(r["q"][:k]); f = k / 4
    c = max(0, r["plan"] * (1 - f) + b * (so - r["plan"] * f))
    if fac and k == 3 and r["plan"] >= 30:
        m = abs(r["m4"]); c *= fac[0 if m < 10 else 1 if m < 15 else 2 if m < 20 else 3 if m < 25 else 4]
    return c

ft = defaultdict(list)
for r in tr:
    c = simple(r, 3, 0.4)
    if c >= 2 and r["plan"] >= 30:
        m = abs(r["m4"]); ft[0 if m < 10 else 1 if m < 15 else 2 if m < 20 else 3 if m < 25 else 4].append((r["tot"] - sum(r["q"][:3])) / c)
fac = [round(st.mean(ft[i]), 2) for i in range(5)]
print("\nBasit sürüm (pay = geçen oran, b sabit) test |hata| (sapma):  eğitimden yıldız Ç4 çarpanları", fac)
for b in (0.3, 0.4, 0.5):
    s = []
    for k in (1, 2, 3):
        e = [simple(r, k, b) - (r["tot"] - sum(r["q"][:k])) for r in te]
        s.append(f"{st.mean(abs(x) for x in e):.2f} ({st.mean(e):+.2f})")
    e = [simple(r, 3, b, fac) - (r["tot"] - sum(r["q"][:3])) for r in te]
    print(f"  b={b}: Ç1 {s[0]} · devre {s[1]} · Ç3 {s[2]} · Ç3+fark çarpanı {st.mean(abs(x) for x in e):.2f} ({st.mean(e):+.2f})")
ys = [r for r in te if r["plan"] >= 30]
for lab, fc in (("çarpansız", None), ("çarpanlı", fac)):
    e = [simple(r, 3, 0.4, fc) - (r["tot"] - sum(r["q"][:3])) for r in ys]
    print(f"  yıldızlar Ç3 sonu {lab}: {st.mean(abs(x) for x in e):.2f} ({st.mean(e):+.2f}) n={len(ys)}")
