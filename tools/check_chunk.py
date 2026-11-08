"""Paralel yazım ajanları için öz-kontrol (8 Kas, v11 toplu yazım): bir parçanın çıktısını canlı dosyalara yazmadan denetler.

  python3 tools/check_chunk.py /tmp/ev 3        → /tmp/ev/in_3.json + out_3.json: her take ve view için check_takes kuralları
Çıktı: HATA / UYARI satırları; HATA varsa çıkış 1. Eksik olay (in'de olup out'ta take'i olmayan) da HATA."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "collectors"))
import check_takes as C  # noqa: E402


def main(d, k):
    i = json.load(open(os.path.join(d, f"in_{k}.json"), encoding="utf-8"))
    o = json.load(open(os.path.join(d, f"out_{k}.json"), encoding="utf-8"))
    E = {e["id"]: e for e in i["events"]}
    T = i.get("teams") or {}
    out_names = {x["name"]: t for t, v in (T.items() if isinstance(T, dict) else []) for x in v.get("injuries", []) if x.get("status") in ("Out", "Suspension")}
    rv = o.get("rules") or 11
    err, warn, got = [], [], set()
    for n, p in (o.get("players") or {}).items():
        tk = ([p["take"]] if p.get("take") else []) + list(p.get("takes") or [])
        for x in tk:
            got.add(x.get("id"))
            for lv, code, msg in C.check_take(n, {**x, "rv": rv}, E, T, out_names):
                (err if lv == "HATA" else warn).append(f"{n} [{x.get('id')}] {code}: {msg}")
        if p.get("view"):
            cx = next((e.get("ctx") for e in i["events"] if e["player"] == n), {}) or {}
            tm = cx.get("team") or next((e.get("team") for e in i["events"] if e["player"] == n), None)
            lt = tk[0]["text"] if tk else ""
            vt = " ".join(x.get("text", "") for x in tk)   # v11.1 Q10–Q14: senaryo kuralları görüşle yazılan bütün yorumlara bakar
            for lv, code, msg in C.check_view(n, {**p["view"], "rv": rv}, cx, lt, ((T.get(tm) or {}).get("injuries") if isinstance(T, dict) and tm else None), view_text=vt):
                (err if lv == "HATA" else warn).append(f"{n} görüş {code}: {msg}")
    for lv, code, msg in C.check_range_spread({n: {**p["view"], "rv": rv} for n, p in (o.get("players") or {}).items() if p.get("view")}):
        warn.append(f"görüşler (toplu) {code}: {msg}")   # OD23: parçadaki görüşlerin %90+'ı aynı genişlikte
    for e in i["events"]:
        if e["id"] not in got:
            err.append(f"{e['player']} [{e['id']}]: olay yazılmadı")
    for x in err:
        print("HATA ", x)
    for x in warn:
        print("UYARI", x)
    print(f"{len(got)} yorum · {len(err)} hata · {len(warn)} uyarı")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
