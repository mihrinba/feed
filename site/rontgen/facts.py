"""Hafta röntgeni için ham bilgiler (Claude seçsin diye). Karar/yorum yok, sadece hesap.

    python3 site/rontgen/facts.py --week 4        → JSON (stdout)
    (hafta verilmezse son tamamlanan hafta)

Veri: lib/league_source.py'nin seçtiği kaynak (data/league/<sezon>/source.json: yahoo / manual / mock).
mock seçiliyse "sample": true döner (ÖRNEK VERİ).
"""
import argparse, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
ROOT = os.path.dirname(SITE)
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, PREV_LEAGUE, NBA, NBA_SEASON, PREV_NBA, RAW, BOX, SEASON  # noqa: E402  sezon klasörleri
sys.path.insert(0, SITE)
import haram  # noqa: E402
from build import short_name  # noqa: E402

AY = ["", "Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def load():
    sys.path.insert(0, os.path.join(ROOT, "lib"))
    import league_source
    w, src = league_source.weeks()
    return w, src == "mock"


def pts(score):
    w, l, t = map(int, score.split("-")); return w + 0.5 * t


def sched_next(n):
    """Gelecek haftanın eşleşmeleri week dosyası yoksa data/league/<sezon>/schedule.json'dan."""
    p = os.path.join(LEAGUE, "schedule.json")
    try:
        sc = json.load(open(p))
    except (OSError, ValueError):
        return []
    return ((sc.get("weeks") or {}).get(str(n + 1)) or {}).get("matchups", [])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--week", type=int); a = ap.parse_args()
    weeks, sample = load()
    settings = json.load(open(os.path.join(LEAGUE, "settings.json")))
    fin = [w for w in weeks if w.get("final")]
    wk = next((w for w in fin if w["week"] == a.week), None) if a.week else (fin[-1] if fin else None)
    if not wk:
        sys.exit("Tamamlanmış hafta yok (ya da istenen hafta bitmemiş).")
    n = wk["week"]
    rows = haram.week_table(wk)
    N = len(rows) - 1
    per = []
    for r in rows:
        exp = (r["ap"]["cw"] + 0.5 * r["ap"]["ct"]) / N
        act = pts(r["actual"]["score"]) if r["actual"] else None
        per.append({"team": r["team"], "opp": (r["actual"] or {}).get("opp"), "score": (r["actual"] or {}).get("score"),
                    "aldi": act, "hak": round(exp, 2), "haram": round(act - exp, 2) if act is not None else None,
                    "yenerdi": r["ap"]["w"], "gp": r["gp"], "vals": r["vals"]})
    # sonuçlar (kazanan solda)
    seen, results = set(), []
    for p in sorted(per, key=lambda p: p["team"]):
        if not p["score"] or p["team"] in seen: continue
        seen |= {p["team"], p["opp"]}
        x, y, t = map(int, p["score"].split("-"))
        results.append([p["team"], x, y, p["opp"]] if x >= y else [p["opp"], y, x, p["team"]])
    results.sort(key=lambda m: -(m[1] - m[2]))
    # puan tablosu: bu hafta sonrası ve bir önceki hafta sonrası → sıra değişimi
    upto = [w for w in fin if w["week"] <= n]
    now = haram.season(upto)["rows"]
    prev = haram.season(upto[:-1])["rows"] if len(upto) > 1 else []
    prank = {s["team"]: i + 1 for i, s in enumerate(prev)}
    standings = [{"rank": i + 1, "team": s["team"], "puan": s["pts"], "hak": s["pexp"], "haram": s["pdiff"],
                  "degisim": (prank[s["team"]] - (i + 1)) if s["team"] in prank else 0} for i, s in enumerate(now)]
    # seriler (gerçek eşleşme sonuçları, en yeni haftadan geriye)
    streak = {}
    for t in wk["teams"]:
        res = []
        for w in reversed(upto):
            r = next((x for x in haram.week_table(w) if x["team"] == t), None)
            if r and r["actual"]: res.append(r["actual"]["res"])
        if res:
            k = res[0]; c = 0
            for x in res:
                if x != k: break
                c += 1
            streak[t] = {"tip": {"G": "galibiyet", "M": "mağlubiyet", "B": "beraberlik"}[k], "uzunluk": c}
    # sezon rekorları: bu hafta kırıldıysa
    records = []
    for c, name, short, sign in haram.CATS:
        best_before = None
        for w in upto[:-1]:
            for t, v in w["teams"].items():
                x = haram.val(v, c)
                if best_before is None or sign * x > sign * best_before: best_before = x
        top = max(wk["teams"].items(), key=lambda kv: sign * haram.val(kv[1], c))
        x = haram.val(top[1], c)
        if best_before is not None and sign * x > sign * best_before:      # sadece haftanın en iyisi, rekoru kırdıysa
            records.append({"kategori": short, "takim": top[0], "deger": x, "onceki_rekor": best_before})
    # kategori en iyi / en kötü (kısa adlarla) + oynanan maç sayısı
    kn = {t: short_name(t, settings.get("short_names", {})) for t in wk["teams"]}
    def fmt(c, x): return f"{x:.3f}".lstrip("0") if c in ("fg", "ft") else str(int(round(x)))
    uclar = []
    for c, name, short, sign in haram.CATS:
        srt = sorted(wk["teams"].items(), key=lambda kv: -sign * haram.val(kv[1], c))
        b, w = srt[0], srt[-1]
        uclar.append({"kategori": short, "en_iyi": [kn[b[0]], fmt(c, haram.val(b[1], c))],
                      "en_kotu": [kn[w[0]], fmt(c, haram.val(w[1], c))]})
    gps = sorted(((kn[p["team"]], p["gp"]) for p in per), key=lambda x: -x[1])
    uclar.append({"kategori": "MAÇ", "en_iyi": [gps[0][0], str(gps[0][1])], "en_kotu": [gps[-1][0], str(gps[-1][1])]})
    # oyuncu liderleri: sadece o haftanın kilitli lineup'ındaki ilk-10 oyuncular (Yahoo gibi yedekler sayılmaz)
    from build import player_lines, player_names
    pl = player_lines([wk]).get(n, {}).get("total", {})
    owner, pnm = {}, player_names([wk])
    for t, sl in (wk.get("lineups") or {}).items():
        for x in sl:
            if x.get("starter"): owner[x["player"]] = t
    pl = {k: v for k, v in pl.items() if k in owner}
    oy = {}
    for key, short, rev in (("pts", "PTS", True), ("reb", "REB", True), ("ast", "AST", True), ("stl", "ST", True),
                            ("blk", "BLK", True), ("tpm", "3PT", True), ("tov", "TO", True)):
        top = sorted(pl.items(), key=lambda kv: (-kv[1][key], -kv[1]["gp"], kv[0]))[:5]
        oy[short] = [{"oyuncu": k, "kisa": (pnm.get(k) or [None, None])[1], "orta": (pnm.get(k) or [None, None])[0],
                      "takim": kn[owner[k]], "deger": int(v[key]), "mac": v["gp"]} for k, v in top]
    # gelecek hafta eşleşmeleri (varsa)
    nxt = next((w for w in weeks if w["week"] == n + 1), None)
    out = {
        "week": n, "range": (f"{int(wk['start'][8:])}–{int(wk['end'][8:])} {AY[int(wk['end'][5:7])]}" if wk['start'][5:7] == wk['end'][5:7]
                  else f"{int(wk['start'][8:])} {AY[int(wk['start'][5:7])]}–{int(wk['end'][8:])} {AY[int(wk['end'][5:7])]}"),
        "sample": sample, "results": results,
        "kisa_adlar": {t: short_name(t, settings.get("short_names", {})) for t in wk["teams"]},
        "takimlar": sorted(per, key=lambda p: -(p["hak"])),
        "puan_tablosu": standings, "kategori_uclari": uclar, "oyuncu_liderleri": oy, "mac_sayilari": {kn[p["team"]]: p["gp"] for p in per}, "seriler": streak, "rekorlar": records,
        "gelecek_hafta_eslesmeleri": [[kn.get(a, a), kn.get(b, b)] for a, b in ((nxt or {}).get("matchups") or sched_next(n))],
    }
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
