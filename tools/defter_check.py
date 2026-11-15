"""Oyuncu defterlerinin denetimi (KR-30, docs/defter.md). Yorum görevi defter yazdıktan sonra, commit'ten önce çalıştırır.

  python3 tools/defter_check.py            → bütün defterler; geçmiş korunumu son commit'teki hâline göre (git show HEAD:…)
  python3 tools/defter_check.py "Yves Missi"
  python3 tools/defter_check.py --queue 25 → defteri olmayan oyunculardan kurulum sırası (kadrolu → görüşü Top 150 olan boştaki → kalan)
Çıkış: HATA varsa 1."""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import defter  # noqa: E402


def prev_of(name):
    rel = os.path.relpath(defter.path(name), ROOT)
    try:
        return json.loads(subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    except Exception:
        return None


def queue(n):
    S = (json.load(open(os.path.join(ROOT, "data", "nba", "2026-27", "player_state.json"), encoding="utf-8")).get("players") or {})
    R = json.load(open(os.path.join(ROOT, "data", "league", "2026-27", "rosters.json"), encoding="utf-8"))
    own = {p if isinstance(p, str) else p.get("name") for ps in list((R.get("teams") or {}).values()) + list((R.get("il") or {}).values()) for p in ps}
    have = set(defter.all_names())
    O = defter.TIERS
    def key(x):
        v = S.get(x) or {}
        r = v.get("ros") if v.get("ros") in O else "150+"
        return (0 if x in own else 1 if O.index(r) <= O.index("Top 150") else 2, O.index(r), x)
    return [x for x in sorted(S, key=key) if x not in have][:n]


def main():
    a = sys.argv[1:]
    if a and a[0] == "--queue":
        for x in queue(int(a[1]) if len(a) > 1 else 25):
            print(x)
        return 0
    names = a or defter.all_names()
    bad = 0
    for n in names:
        nb = defter.load(n)
        if not nb:
            print(f"{n}: defter yok"); bad += 1; continue
        for lv, code, msg in defter.check(nb, prev_of(n)):
            print(f"{lv} {n} [{code}] {msg}")
            bad += lv == "HATA"
    print(f"{len(names)} defter · {bad} hata")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
