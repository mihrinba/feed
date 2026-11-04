"""Paralel ajanlarla yazılan toplu görüşleri canlı dosyalara işler (tek seferlik koşular: başlangıç, kural yenilemesi).
  python3 tools/batch_merge.py data/nba/2026-27/lab/refresh_4kas v8
lab/<dir>/out_*.json → advice.json (yeni yorum öne eklenir; aynı gün aynı id varsa yerine), player_state.json (eski görüş history'ye),
player_notes.json (ajan dosyanın tamamını yazar; önceki bilgiyi korumak ajanın işi). Eksik oyuncuları listeler, çıkış 1."""
import datetime as dt, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data", "nba", "2026-27")


def main(b, suffix):
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    want = {}
    for f in sorted(glob.glob(os.path.join(b, "in_*.json"))):
        want.update(json.load(open(f, encoding="utf-8"))["players"])
    adv = json.load(open(os.path.join(D, "advice.json"), encoding="utf-8"))
    st = json.load(open(os.path.join(D, "player_state.json"), encoding="utf-8"))
    nt = json.load(open(os.path.join(D, "player_notes.json"), encoding="utf-8"))
    got = set()
    for f in sorted(glob.glob(os.path.join(b, "out_*.json"))):
        o = json.load(open(f, encoding="utf-8"))
        rv, at = o.get("rules"), o.get("at") or now
        for n, p in (o.get("players") or {}).items():
            if n not in want or not p.get("text"):
                continue
            got.add(n)
            day = at[:10]
            tid = f"review:{n}:{day}:{suffix}"
            L = [x for x in adv["players"].get(n, []) if x.get("id") != tid]
            adv["players"][n] = ([{"id": tid, "kind": "review", "date": day, "at": at, "text": p["text"], "rv": rv}] + L)[:5]
            old = st["players"].get(n) or {}
            hist = ([{"at": old["at"], "tier": old.get("tier"), "tag": old.get("tag"), "rank_now": old.get("rank_now")}] if old.get("at") else []) + (old.get("history") or [])
            st["players"][n] = {**(p.get("view") or {}), "at": at, "rv": rv, "history": hist[:6]}
            nt["players"][n] = {**(p.get("note") or {}), "at": at, "rv": rv}
    for name, obj in (("advice.json", adv), ("player_state.json", st), ("player_notes.json", nt)):
        obj["updated"] = now
        json.dump(obj, open(os.path.join(D, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    miss = sorted(set(want) - got)
    print(f"{len(got)}/{len(want)} oyuncu işlendi" + (f" · eksik: {miss}" if miss else ""))
    return miss


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1], sys.argv[2]) else 0)
