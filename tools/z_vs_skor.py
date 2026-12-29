"""Takımın haftalık z toplamı ne kadar iyi bir gösterge? (Serhat 29 Ara 04:10)
Her biten hafta için: 14 takımın hafta toplamlarından kategori kategori z (FG / FT hacimli: isabet − lig oranı × deneme; TO eksi),
takımın 9 kategori z toplamı; her eşleşmede iki takımın z toplamı ve farkı ↔ eşleşme skoru (kazanılan − kaybedilen kategori).
Çıktı: haftalık ve toplam korelasyon, z toplamı yüksek olanın eşleşmeyi kazanma oranı, skora göre tablo.
  python3 tools/z_vs_skor.py            (biten bütün haftalar)
  python3 tools/z_vs_skor.py --week 9   (o haftanın eşleşmeleri ayrıntılı)"""
import json, math, os, sys, statistics as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, "data/league/2026-27/sources/manual/weeks")
CATS = ["fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov"]


def week(n):
    p = os.path.join(W, f"W{n}.json")
    if not os.path.exists(p):
        return None
    d = json.load(open(p, encoding="utf-8"))
    if not d.get("final") or not d.get("teams") or not d.get("matchups"):
        return None
    return d


def zs(T):
    if all(t.get("fga") and t.get("fta") for t in T.values()):   # hacimli: isabet − lig oranı × deneme
        fga = sum(t["fga"] for t in T.values()); fgp = sum(t["fgm"] for t in T.values()) / fga
        fta = sum(t["fta"] for t in T.values()); ftp = sum(t["ftm"] for t in T.values()) / fta
        raw = {k: {"fg": t["fgm"] - fgp * t["fga"], "ft": t["ftm"] - ftp * t["fta"], **{c: t[c] for c in CATS[2:]}} for k, t in T.items()}
    else:   # ilk haftaların dosyasında yalnız yüzde var
        raw = {k: {c: t[c] for c in CATS} for k, t in T.items()}
    z = {k: {} for k in T}
    for c in CATS:
        xs = [raw[k][c] for k in T]; m, s = st.mean(xs), st.pstdev(xs) or 1
        for k in T:
            z[k][c] = (raw[k][c] - m) / s * (-1 if c == "tov" else 1)
    return z


def score(a, b):
    w = l = 0
    for c in CATS:
        x, y = a[c], b[c]
        if c == "tov":
            x, y = -x, -y
        w += x > y; l += x < y
    return w, l


def corr(x, y):
    mx, my = st.mean(x), st.mean(y); sx = math.sqrt(sum((v - mx) ** 2 for v in x)); sy = math.sqrt(sum((v - my) ** 2 for v in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else 0


def main():
    one = int(sys.argv[sys.argv.index("--week") + 1]) if "--week" in sys.argv else None
    D, S, R = [], [], []
    for n in range(1, 30):
        d = week(n)
        if not d or (one and n != one):
            continue
        T = d["teams"]; z = zs(T); dd, ss = [], []
        for a, b in d["matchups"]:
            za, zb = sum(z[a].values()), sum(z[b].values()); w, l = score(T[a], T[b])
            dd.append(za - zb); ss.append(w - l); R.append((n, a, b, za, zb, w, l))
        D += dd; S += ss
        print(f"W{n}: {len(dd)} eşleşme · korelasyon (z farkı ↔ skor farkı) {corr(dd, ss):+.2f}")
    if not D:
        print("biten hafta yok"); return
    hit = sum(1 for d, s in zip(D, S) if s != 0 and (d > 0) == (s > 0)); dec = sum(1 for s in S if s != 0)
    print(f"Toplam {len(D)} eşleşme · korelasyon {corr(D, S):+.2f} · z toplamı yüksek olan kazandı {hit}/{dec} (%{100 * hit / dec:.0f})")
    for lo, hi in ((0, 1), (1, 2), (2, 4), (4, 99)):
        g = [(d, s) for d, s in zip(D, S) if lo <= abs(d) < hi and s != 0]
        if g:
            print(f"  z farkı {lo}–{hi if hi < 99 else '…'}: {len(g)} eşleşme, z'si yüksek olan %{100 * sum(1 for d, s in g if (d > 0) == (s > 0)) / len(g):.0f} kazandı")
    wrong = [r for r in R if (r[5] - r[6]) != 0 and ((r[3] - r[4]) > 0) != ((r[5] - r[6]) > 0)]
    print("  z'si yüksek olup kaybedenler:", "; ".join(f"W{n} {a if za > zb else b} ({max(za, zb):+.1f} vs {min(za, zb):+.1f}, {(w if za > zb else l)}–{(l if za > zb else w)})" for n, a, b, za, zb, w, l in wrong[:8]))
    if one:
        for n, a, b, za, zb, w, l in R:
            print(f"  {a} {za:+.1f} – {zb:+.1f} {b} · skor {w}–{l}")


if __name__ == "__main__":
    main()
