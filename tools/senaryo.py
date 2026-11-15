"""Senaryo sırası (KR-31): "X eksik kalırsa bu oyuncu kaçıncı olur?" sorusunu yorum yazan Claude'un tahminine bırakmadan hesaplar.

  python3 tools/senaryo.py "Kevin Huerter" --min 32
  python3 tools/senaryo.py "Kevin Huerter" --min 32 --rate pts=15
Oranlar projeksiyonun ROS satırından (dakika başı), dakika senaryonun dakikası; --rate kat=değer (30 dakika başı) yapısal değişiklik içindir
(ör. yıldız yokken şut hacmi). Sıra, defterle aynı hesap (lib/defter.rank_est: projeksiyon havuzu, 9 kategori, TO yarım)."""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import defter  # noqa: E402


def scenario(name, mins, rates=None):
    P = json.load(open(os.path.join(ROOT, "data", "nba", "2026-27", "proj_week.json"), encoding="utf-8"))["players"]
    x = P.get(name)
    if not x or not (x.get("ros") or {}).get("pg") or not x.get("min"):
        return None
    pg, pm = x["ros"]["pg"], x["min"]
    rows = []
    for c in defter.CATS:
        v = pg.get(c) if c in ("fg", "ft") else (pg.get(c) or 0) / pm * 30
        if rates and c in rates:
            v = rates[c]
        rows.append({"cat": c, "per30": v})
    nb = {"player": name, "sections": {"categories": {"rows": rows}}, "today": {"min": mins}}
    return defter.rank_est(nb)


def check(since):
    """KR-32 / K344: `since`ten sonra yazılmış görüşlerde `ros`, `proj.min` ile hesaplanan sıranın kademesi değilse (sınıra 10 sıradan yakın olmak serbest) HATA."""
    S = json.load(open(os.path.join(ROOT, "data", "nba", "2026-27", "player_state.json"), encoding="utf-8"))["players"]
    T, bad, n = defter.TIERS, 0, 0
    for name, v in S.items():
        pr = v.get("proj") or {}
        if (v.get("at") or "") < since or not pr.get("min") or v.get("ros") not in T or v.get("role") == "out":
            continue
        r = scenario(name, float(pr["min"]))
        if not r:
            continue
        n += 1
        lim = dict(zip(T, (10, 20, 35, 60, 100, 150, 10 ** 6)))
        lo = ([0] + [lim[t] for t in T])[T.index(v["ros"])]      # the tier's rank band: (lo, hi]
        hi = lim[v["ros"]]
        if not (lo - 10 < r[0] <= hi + 10):                        # K344: the same tier, or within 10 places of its edge
            bad += 1
            print(f"HATA {name} [kr32_tier] ros {v['ros']} ama {pr['min']} dakikalık satır #{r[0]} ({r[1]}): kademeyi hesaptan yaz (tools/senaryo.py)")
    print(f"{n} görüş · {bad} hata")
    return 1 if bad else 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--check":
        return check(sys.argv[2] if len(sys.argv) > 2 else "2026-11-16")
    a = argparse.ArgumentParser()
    a.add_argument("name")
    a.add_argument("--min", type=float, required=True)
    a.add_argument("--rate", action="append", default=[])
    o = a.parse_args()
    rates = {k: float(v) for k, v in (r.split("=") for r in o.rate)}
    r = scenario(o.name, o.min, rates)
    if not r:
        print(f"{o.name}: projeksiyonda yok"); return 1
    print(f"{o.name} · {o.min:g} dk{' · ' + ', '.join(o.rate) if o.rate else ''} → #{r[0]} ({r[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
