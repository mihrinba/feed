"""Senaryo sırası: "bu dakikada / X eksik kalırsa bu oyuncu kaçıncı olur?" için **referans** hesap.

KR-91 (21 Ara 2026, KR-32'nin "kademe hesaptan" kısmının yerine; Serhat: "tahmini Claude değil statik bir şeyler yapıyor"): kademe Claude'un
yargısıdır; bu araç dakika başı oranları doğrusal ölçekleyen bir referans verir (yedek oyuncunun oranları dakika artınca çoğu zaman düşer,
Bassey 18 dk → 29 dk "Top 35" çıkmıştı). `--check` artık HATA vermez: kademe hesaptan 2+ kademe farklı ve görüşte `tier_why` yoksa UYARI.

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
sys.path.insert(0, os.path.join(ROOT, "collectors"))
import projections as PJ  # noqa: E402


CNT = ("tpm", "pts", "reb", "ast", "stl", "blk", "tov", "fgm", "fga", "ftm", "fta")


_PC = {}


def _proj():
    """proj_week.json once per process (K805: events.py asks for every player who played last night)"""
    f = os.path.join(ROOT, "data", "nba", "2026-27", "proj_week.json")
    m = os.path.getmtime(f)
    if _PC.get("m") != m:
        _PC.update(m=m, P=json.load(open(f, encoding="utf-8"))["players"])
    return _PC["P"]


def scenario(name, mins, rates=None, period="ros"):
    """K407 (Serhat 17 Kas 22:18–22:25, Okoro: this tool said #144, the site's projection #179 for the same 30 minutes): one calculation —
    the projection's own ranking (projections._score: the same pool of 168, the same values, TO at half). The player's line is his projection
    line scaled to `mins`: period "ros" = his season-to-go line (ros.pg at ros.min); period "now" = his line while the teammate in proj.mate is
    out (ros.mate.now at mate.min_out; the rest of the league as the projection's "now" side). --rate kat=değer (per 30 minutes) overrides."""
    P = _proj()
    x = P.get(name)
    R = (x or {}).get("ros") or {}
    if not R.get("pg") or not R.get("min"):
        return None
    names = [n for n, v in P.items() if ((v.get("ros") or {}).get("pg") and (v["ros"].get("min") or 0) >= 10)]
    if name not in names:
        names.append(name)
    side = lambda n: ((P[n]["ros"].get("mate") or {}).get("now") if period == "now" else None) or P[n]["ros"]["pg"]
    pg = {n: dict(side(n)) for n in names}
    M = R.get("mate") or {}
    base_line, base_min = (M["now"], float(M.get("min_out") or R["min"])) if period == "now" and M.get("now") else (R["pg"], float(R["min"]))
    k = mins / base_min if base_min else 1.0
    line = {c: (base_line.get(c) or 0) * k for c in CNT}
    for c, v in (rates or {}).items():
        if c == "fg":
            line["fgm"] = v * line["fga"]
        elif c == "ft":
            line["ftm"] = v * line["fta"]
        elif c in line:
            line[c] = v * mins / 30
    pg[name] = line
    pool = sorted([n for n in names if n != name], key=lambda n: -(P[n]["ros"].get("v") or -99))[:168]
    vs = PJ._score(names, pg, pool)
    r = 1 + sum(1 for m in names if m != name and vs[m] > vs[name])
    return r, defter.tier_of(r) if hasattr(defter, "tier_of") else next((t for t, hi in zip(defter.TIERS, (10, 20, 35, 60, 100, 150, 10 ** 6)) if r <= hi))


def check(since):
    """KR-91 (eski KR-32 / K344): `since`ten sonra yazılmış görüşlerde `ros`, `proj.min` ile hesaplanan sıranın kademesinden 2+ kademe farklı ve
    görüşte `tier_why` (farkın tek cümlelik nedeni) yoksa UYARI. Kademe Claude'un yargısı; hesap referans. Her zaman 0 döner."""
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
        if abs(T.index(v["ros"]) - T.index(r[1])) >= 2 and not v.get("tier_why"):   # KR-91: 2+ kademe fark ve gerekçe yok
            bad += 1
            print(f"UYARI {name} [kr91_tier] ros {v['ros']}, {pr['min']} dakikalık doğrusal hesap #{r[0]} ({r[1]}): kademe senin yargın; farkın nedenini görüşe tier_why olarak yaz")
        # K407 (Serhat 17 Kas, Okoro "Top 150 while Wilson out", projection #179): the dated tier against the projection's line for that period
        m = pr.get("mate") if isinstance(pr.get("mate"), dict) else None
        if m and m.get("min_out") and v.get("tier") in T and v.get("tier") != v.get("ros"):
            r2 = scenario(name, float(m["min_out"]), period="now")
            if r2:
                lo2, hi2 = ([0] + [lim[t] for t in T])[T.index(v["tier"])], lim[v["tier"]]
                if abs(T.index(v["tier"]) - T.index(r2[1])) >= 2 and not v.get("tier_why"):
                    bad += 1
                    print(f"UYARI {name} [k407_tier] tier {v['tier']} ({m.get('p')} yokken), {m['min_out']} dakikalık doğrusal hesap #{r2[0]} ({r2[1]}): farkın nedenini tier_why olarak yaz")
    print(f"{n} görüş · {bad} uyarı (KR-91: referans; HATA yok)")
    return 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--check":
        return check(sys.argv[2] if len(sys.argv) > 2 else "2026-11-16")
    a = argparse.ArgumentParser()
    a.add_argument("name")
    a.add_argument("--min", type=float, required=True)
    a.add_argument("--rate", action="append", default=[])
    a.add_argument("--now", action="store_true", help="the dated period: while the teammate in proj.mate is out (the card's \"while X out\")")
    o = a.parse_args()
    rates = {k: float(v) for k, v in (r.split("=") for r in o.rate)}
    r = scenario(o.name, o.min, rates, "now" if o.now else "ros")
    if not r:
        print(f"{o.name}: projeksiyonda yok"); return 1
    print(f"{o.name} · {o.min:g} dk{' · ' + ', '.join(o.rate) if o.rate else ''}{' · yokken (now)' if o.now else ''} → #{r[0]} ({r[1]}) · referans (KR-91)")
    base = ((_proj().get(o.name) or {}).get("ros") or {}).get("min")
    if base and o.min / float(base) >= 1.25:
        print(f"  not: {float(base):g} → {o.min:g} dk doğrusal ölçek (x{o.min / float(base):.2f}); yedek oyuncunun dakika başı oranları dakika artınca "
              "çoğu zaman düşer, rakibin en iyi oyuncularına karşı oynar — kademeyi bununla tart")
    return 0


if __name__ == "__main__":
    sys.exit(main())
