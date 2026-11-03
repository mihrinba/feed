"""3 Kas başlangıç noktası: lab/baseline_3kas/out_*.json → advice.json, player_state.json, player_notes.json (tek seferlik).
Her oyuncu için id `review:<ad>:2026-11-03:base`, kind review, rv = çıktının kural sürümü. Eksik oyuncuları listeler."""
import datetime as dt, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data", "nba", "2026-27")
B = os.path.join(D, "lab", "baseline_3kas")


def main():
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    want = {}
    for f in sorted(glob.glob(os.path.join(B, "in_*.json"))):
        want.update(json.load(open(f, encoding="utf-8"))["players"])
    adv = {"updated": now, "teams": {}, "players": {}}
    st = {"updated": now, "players": {}}
    nt = {"updated": now, "players": {}}
    got, models = set(), set()
    for f in sorted(glob.glob(os.path.join(B, "out_*.json"))):
        o = json.load(open(f, encoding="utf-8"))
        rv, at = o.get("rules") or 7, o.get("at") or now
        models.add(o.get("model"))
        for n, p in (o.get("players") or {}).items():
            if n not in want:
                print("beklenmeyen oyuncu:", n)
                continue
            got.add(n)
            adv["players"][n] = [{"id": f"review:{n}:2026-11-03:base", "kind": "review", "date": "2026-11-03", "at": at, "text": p["text"], "rv": rv}]
            v = dict(p.get("view") or {})
            v.update(at=at, rv=rv, history=[])
            st["players"][n] = v
            nt["players"][n] = {**(p.get("note") or {}), "at": at, "rv": rv, "answered": []}
    miss = sorted(set(want) - got)
    for name, obj in (("advice.json", adv), ("player_state.json", st), ("player_notes.json", nt)):
        json.dump(obj, open(os.path.join(D, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(got)}/{len(want)} oyuncu birleşti · modeller {models}" + (f" · eksik: {miss}" if miss else ""))
    return miss


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
