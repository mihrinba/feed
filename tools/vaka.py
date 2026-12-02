"""KR-74 vaka seti koşucusu (tests/cases/vaka.json, README.md).

    python3 tools/vaka.py prep <klasör>                 # <klasör>/in_1.json: vakaların kayıtlı olayları (ctx dahil), yorum görevinin parça biçiminde
    python3 tools/vaka.py score <klasör> <ad>           # <klasör>/out_<ad>.json → oto denetim + hakem soruları; <klasör>/score_<ad>.json
    python3 tools/vaka.py gate <klasör> <önce> <sonra>  # hakem cevapları yazılmış iki score dosyasını karşılaştırır; çıkış 1 = kapı kapalı

out_<ad>.json, yorum görevinin alt ajan çıktısıyla aynı biçimdedir (tools/event_chunks.py başı): {"rules": N, "players": {ad: {"take"|"takes", "view"?}}}.
score_<ad>.json'da her hakem sorusu {"q": ..., "ok": null} olarak gelir; koşan Claude ok'u true / false yapar ("why" ile).
Kapı: önceki sürümün geçtiği hiçbir vaka bozulmaz (oto + hakem), ve adayın "hedef" vakaları (--hedef V1,V2) geçer.
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = os.path.join(ROOT, "tests", "cases", "vaka.json")
INP = os.path.join(ROOT, "data", "nba", "2026-27", "inputs")


def load_inputs(ids):
    got = {}
    for f in sorted(glob.glob(os.path.join(INP, "*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            if not any(i in l[:200] for i in ids):
                continue
            x = json.loads(l)
            if x["id"] in ids:
                got[x["id"]] = x                 # the latest record of that id wins
    return got


def prep(d):
    V = json.load(open(CASES, encoding="utf-8"))
    ids = [c["input"] for c in V["cases"]]
    got = load_inputs(set(ids))
    miss = [i for i in ids if i not in got]
    ev = []
    for c in V["cases"]:
        x = got.get(c["input"])
        if not x:
            continue
        e = {k: v for k, v in x.items() if k != "at"}
        e["kind"] = x["id"].split(":")[0]
        e["team"] = (x.get("ctx") or {}).get("team")
        e["must"] = True
        e["vaka"] = c["id"]
        ev.append(e)
    os.makedirs(d, exist_ok=True)
    json.dump({"rules": None, "events": ev, "teams": {}, "groups": []}, open(os.path.join(d, "in_1.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{len(ev)} vaka → {d}/in_1.json" + (f"; kayıtta yok: {miss}" if miss else ""))
    return 1 if miss else 0


def takes_of(p):
    return ([p["take"]] if p.get("take") else []) + list(p.get("takes") or [])


def score(d, name):
    V = json.load(open(CASES, encoding="utf-8"))
    G = V["global"]
    o = json.load(open(os.path.join(d, f"out_{name}.json"), encoding="utf-8"))
    by_id = {}
    for n, p in (o.get("players") or {}).items():
        for t in takes_of(p):
            by_id[t.get("id")] = (n, t, p.get("view") or {})
    res = []
    for c in V["cases"]:
        n, t, v = by_id.get(c["input"], (None, None, {}))
        txt = (t or {}).get("text", "")
        fails = []
        if not t:
            fails.append("take yok")
        for pat in G["must_not"]:
            if re.search(pat, txt, re.I):
                fails.append(f"iç atıf: {pat}")
        lim = G["max_chars_game"] if c["input"].startswith("game:") else G["max_chars_review"]
        if len(txt) > lim:
            fails.append(f"{len(txt)} karakter > {lim}")
        oto = c.get("oto") or {}
        for w in oto.get("must", []):
            if w.lower() not in txt.lower():
                fails.append(f"'{w}' geçmiyor")
        for pat in oto.get("must_not", []):
            if re.search(pat, txt.strip(), re.I | re.M):
                fails.append(f"yasak: {pat}")
        if oto.get("view_role") and v.get("role") != oto["view_role"]:
            fails.append(f"görüş rolü {v.get('role')!r}, beklenen {oto['view_role']!r}")
        for w in oto.get("view_now_why_not", []):
            if w in str(v.get("now_why") or "").lower():
                fails.append(f"now_why bayat: '{w}'")
        if oto.get("max_sentences") and len([s for s in re.split(r"(?<=[.!?])\s+", txt.strip()) if s]) > oto["max_sentences"]:
            fails.append(f"{oto['max_sentences']} cümleden uzun")
        res.append({"id": c["id"], "durum": c["durum"], "text": txt, "oto_ok": not fails, "oto": fails,
                    "hakem": [{"q": q, "ok": None, "why": ""} for q in c.get("hakem", [])]})
    out = os.path.join(d, f"score_{name}.json")
    json.dump({"rules": o.get("rules"), "cases": res}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in res:
        print(f"{r['id']} oto {'OK' if r['oto_ok'] else 'X ' + '; '.join(r['oto'])} · hakem {len(r['hakem'])} soru")
    print(f"→ {out}: hakem sorularını doldur (ok: true/false, why)")


def passed(r):
    return r["oto_ok"] and all(h.get("ok") is True for h in r["hakem"])


def gate(d, a, b, hedef=()):
    A = {r["id"]: r for r in json.load(open(os.path.join(d, f"score_{a}.json"), encoding="utf-8"))["cases"]}
    B = {r["id"]: r for r in json.load(open(os.path.join(d, f"score_{b}.json"), encoding="utf-8"))["cases"]}
    if any(h.get("ok") is None for r in list(A.values()) + list(B.values()) for h in r["hakem"]):
        print("hakem cevabı eksik"); return 1
    broke = [i for i in A if passed(A[i]) and not passed(B.get(i, {"oto_ok": False, "hakem": []}))]
    miss = [i for i in hedef if not passed(B.get(i, {"oto_ok": False, "hakem": []}))]
    print(f"önce {sum(map(passed, A.values()))}/{len(A)} · sonra {sum(map(passed, B.values()))}/{len(B)}")
    if broke:
        print("BOZULAN:", ", ".join(broke))
    if miss:
        print("HEDEFİ TUTMAYAN:", ", ".join(miss))
    print("KAPI " + ("KAPALI" if broke or miss else "AÇIK"))
    return 1 if broke or miss else 0


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep":
        sys.exit(prep(sys.argv[2]))
    if cmd == "score":
        score(sys.argv[2], sys.argv[3])
    if cmd == "gate":
        h = next((x.split("=", 1)[1].split(",") for x in sys.argv[5:] if x.startswith("--hedef=")), ())
        sys.exit(gate(sys.argv[2], sys.argv[3], sys.argv[4], h))
