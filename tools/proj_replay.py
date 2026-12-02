"""K784 (Serhat 2 Ara 18:00 "yap"): projeksiyon sürümlerini geçmiş haftalarda TAM yeniden oynatarak ölçer.

`proj_eval.py --backtest` yalnız formülü ölçer (sakatlık raporu ve Claude ayarı yok), o yüzden maç sayısı hatası sürümden bağımsızdır.
Bu araç her haftanın başlangıcındaki girdileri (player_state.json, espn_injuries.json, team_notes.json) git geçmişinden alır, yalnız
o günden önceki maçlarla projeksiyonu yeniden kurar ve gerçekleşenle karşılaştırır: maç sayısı (oyun ihtimali grubuna göre), oynanan
maç başına sayma kategorileri, FG% / FT% (hafta ve sezonun geri kalanı), eşleşmelerde kategori kazananı.

  python3 tools/proj_replay.py --weeks 3-6 --versions v4,v7      → reports/proj_eval/replay.md (+ .json)

Sınırlar: q_rates (questionable oranı) bugünkü haber kaydını kullanır (küçük sızıntı); takvim önbelleği bugünkü."""
import argparse, collections, datetime as dt, json, os, statistics, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib")); sys.path.insert(0, os.path.join(ROOT, "collectors")); sys.path.insert(0, os.path.join(ROOT, "tools"))
import projections as PJ  # noqa: E402
import proj_eval as PE    # noqa: E402

SEA = "data/nba/2026-27"
REP = os.path.join(ROOT, "reports", "proj_eval")
KS = ["pts", "reb", "ast", "tpm", "stl", "blk", "tov"]
GROUPS = [("şüpheli (<0.8)", 0, .8), ("orta (0.8–0.95)", .8, .95), ("tam (≥0.95)", .95, 9)]
GX = GROUPS + [("ESPN dönüş tarihi hafta içinde (15+ dk)",)]


def git_json(commit, path, default):
    try:
        return json.loads(subprocess.check_output(["git", "-C", ROOT, "show", f"{commit}:{path}"], stderr=subprocess.DEVNULL))
    except Exception:
        return default


def inputs_at(when):
    """the last main commit before `when` (UTC) → the projection's inputs as they were then"""
    c = subprocess.check_output(["git", "-C", ROOT, "rev-list", "-1", f"--before={when}", "HEAD"]).decode().strip()
    return c, {"pst": (git_json(c, f"{SEA}/player_state.json", {}) or {}).get("players") or {},
               "inj": git_json(c, f"{SEA}/raw/espn_injuries.json", []),
               "teams": (git_json(c, f"{SEA}/team_notes.json", {}) or {}).get("teams") or {}}


def actual_rest(a, e):
    """gerçekleşen isabet / deneme, a..e (sezonun geri kalanı için)"""
    out = collections.defaultdict(collections.Counter)
    for r in PJ.read_box(PJ.BOX):
        if a.isoformat() <= r["date"] <= e.isoformat() and (r.get("min") or 0) > 0:
            for k in ("fgm", "fga", "ftm", "fta"):
                out[r["name"]][k] += r.get(k) or 0
    return out


def pct_err(pairs, mk, at, min_att):
    """deneme ağırlıklı ortalama mutlak yüzde hatası (puan) ve yön: [(tahmin yüzdesi, gerçek isabet, gerçek deneme)]"""
    xs = [(p, m / a, a) for p, m, a in pairs if a >= min_att and p is not None]
    if not xs:
        return None, None, 0
    w = sum(a for _, _, a in xs)
    return round(sum(abs(p - q) * a for p, q, a in xs) / w * 100, 2), round(sum((p - q) * a for p, q, a in xs) / w * 100, 2), len(xs)


def run(weeks, versions):
    last = max(r["date"] for r in PJ.read_box(PJ.BOX))
    last_d = dt.date.fromisoformat(last)
    res = {}
    for n in weeks:
        wf = PE.week_file(n)
        a, e = dt.date.fromisoformat(wf["start"]), dt.date.fromisoformat(wf["end"])
        if e > last_d:
            print(f"W{n}: hafta bitmedi, atlandı"); continue
        commit, inp = inputs_at(f"{a.isoformat()}T09:00:00Z")
        act = PE.actual(a, e)
        rest = actual_rest(a, last_d)
        lu = {t: [s["player"] for s in sl if s.get("starter")] for t, sl in (wf.get("lineups") or {}).items()}
        uni = sorted({p for sl in lu.values() for p in sl})
        sch = (PJ.load(os.path.join(PE.LEAGUE, "schedule.json"), {}).get("weeks") or {}).get(str(n), {}).get("matchups") or []
        for v in versions:
            P = PJ.project(a, v, inputs=inp)["players"]
            pred = {p: {"g": x["cur"]["g"], "tot": x["cur"]["tot"]} for p, x in P.items()}
            m = PE.measure(pred, act, uni)
            hit, tot, _ = PE.matchups(lu, pred, lu, act, sch)
            grp = {}
            for name, lo, hi in GROUPS:
                rows = [(P[p]["cur"]["g"], act[p]["g"]) for p in uni if p in P and P[p]["cur"]["g_sched"] and lo <= P[p]["cur"]["g"] / P[p]["cur"]["g_sched"] < hi]
                grp[name] = [round(sum(x for x, _ in rows), 1), sum(y for _, y in rows), len(rows)]
            ib = {i["name"] for i in inp["inj"] if isinstance(i, dict) and i.get("status") == "Out" and i.get("return")
                  and a.isoformat() <= i["return"][:10] <= e.isoformat() and not ((inp["pst"].get(i["name"]) or {}).get("return"))}
            rows = [(P[p]["cur"]["g"], act[p]["g"]) for p in ib if p in P and (P[p].get("min") or 0) >= 15]
            grp["ESPN dönüş tarihi hafta içinde (15+ dk)"] = [round(sum(x for x, _ in rows), 1), sum(y for _, y in rows), len(rows)]
            wk = [((P[p]["cur"]["tot"].get("fgm") or 0) / P[p]["cur"]["tot"]["fga"] if P[p]["cur"]["tot"].get("fga") else None, act[p]["fgm"], act[p]["fga"]) for p in uni if p in P]
            wkf = [((P[p]["cur"]["tot"].get("ftm") or 0) / P[p]["cur"]["tot"]["fta"] if P[p]["cur"]["tot"].get("fta") else None, act[p]["ftm"], act[p]["fta"]) for p in uni if p in P]
            ro = [(P[p]["cur"]["pg"].get("fg"), rest[p]["fgm"], rest[p]["fga"]) for p in uni if p in P]
            rof = [(P[p]["cur"]["pg"].get("ft"), rest[p]["ftm"], rest[p]["fta"]) for p in uni if p in P]
            res.setdefault(v, {})[n] = {**m, "hit": hit, "hn": tot, "groups": grp, "commit": commit,
                                        "fg_wk": pct_err(wk, "fgm", "fga", 15), "ft_wk": pct_err(wkf, "ftm", "fta", 6),
                                        "fg_rest": pct_err(ro, "fgm", "fga", 40), "ft_rest": pct_err(rof, "ftm", "fta", 15)}
            print(f"W{n} {v}: maç {m['g_mae']} ({m['g_bias']:+}) · kategori {hit}/{tot} · FG hafta {res[v][n]['fg_wk'][:2]} kalan {res[v][n]['fg_rest'][:2]} · FT hafta {res[v][n]['ft_wk'][:2]} kalan {res[v][n]['ft_rest'][:2]}")
    return res, last


def report(res, last):
    L = ["# Projeksiyon: tam yeniden oynatma (K784)", "",
         f"Her hafta başının girdileri (görüş, ESPN sakatlık raporu, takım notları) git geçmişinden; maçlar o günden öncesi. Evren: o hafta ligde ilk 10'da olanlar. Son maç günü {last}.", "",
         "## Özet (haftaların ortalaması; kategori kazananı toplam)",
         "| sürüm | maç hatası (yön) | " + " | ".join(k.upper() + " / maç" for k in KS) + " | FG% hafta | FT% hafta | FG% kalan | FT% kalan | kategori |",
         "|---|---|" + "---|" * (len(KS) + 5)]
    summ = {}
    for v, d in res.items():
        mean = lambda f: statistics.mean(f(m) for m in d.values())
        mp = lambda key: (round(mean(lambda m: m[key][0]), 2), round(mean(lambda m: m[key][1]), 2))
        s = {"g": (round(mean(lambda m: m["g_mae"]), 2), round(mean(lambda m: m["g_bias"]), 2)),
             "pg": {k: (round(mean(lambda m: m["pg_mae"][k]), 3), round(mean(lambda m: m["pg_bias"][k]), 2)) for k in KS},
             "fg_wk": mp("fg_wk"), "ft_wk": mp("ft_wk"), "fg_rest": mp("fg_rest"), "ft_rest": mp("ft_rest"),
             "hit": sum(m["hit"] for m in d.values()), "hn": sum(m["hn"] for m in d.values())}
        summ[v] = s
        L.append(f"| {v} | {s['g'][0]} ({s['g'][1]:+}) | " + " | ".join(f"{s['pg'][k][0]:.2f} ({s['pg'][k][1]:+.2f})" for k in KS) +
                 f" | {s['fg_wk'][0]} ({s['fg_wk'][1]:+}) | {s['ft_wk'][0]} ({s['ft_wk'][1]:+}) | {s['fg_rest'][0]} ({s['fg_rest'][1]:+}) | {s['ft_rest'][0]} ({s['ft_rest'][1]:+}) | {s['hit']}/{s['hn']} |")
    L += ["", "Yüzde hataları puan cinsinden, deneme ağırlıklı (hafta: 15+ FGA / 6+ FTA; kalan: 40+ FGA / 15+ FTA). Yön + = fazla tahmin.", "",
          "## Maç sayısı, oyun ihtimali grubuna göre (beklenen / takvim)", "| sürüm | hafta | " + " | ".join(g[0] + " beklenen / oynadı (n)" for g in GX) + " |", "|---|---|" + "---|" * len(GX)]
    for v, d in res.items():
        for n, m in d.items():
            L.append(f"| {v} | W{n} | " + " | ".join(f"{m['groups'][g[0]][0]} / {m['groups'][g[0]][1]} ({m['groups'][g[0]][2]})" for g in GX) + " |")
    L += ["", "## Hafta hafta", "| sürüm | hafta | girdi commit | maç hatası | kategori | FG% hafta | FG% kalan | FT% kalan |", "|---|---|---|---|---|---|---|---|"]
    for v, d in res.items():
        for n, m in d.items():
            L.append(f"| {v} | W{n} | {m['commit'][:8]} | {m['g_mae']} ({m['g_bias']:+}) | {m['hit']}/{m['hn']} | {m['fg_wk'][0]} | {m['fg_rest'][0]} | {m['ft_rest'][0]} |")
    os.makedirs(REP, exist_ok=True)
    open(os.path.join(REP, "replay.md"), "w", encoding="utf-8").write("\n".join(L) + f"\n\nÖlçüm: {dt.date.today().isoformat()}.\n")
    json.dump({"at": dt.date.today().isoformat(), "summary": summ, "weeks": res}, open(os.path.join(REP, "replay.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return summ


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--weeks", default="3-6"); ap.add_argument("--versions")
    a = ap.parse_args()
    lo, hi = (int(x) for x in a.weeks.split("-")) if "-" in a.weeks else (int(a.weeks), int(a.weeks))
    vs = a.versions.split(",") if a.versions else [PJ.load(PJ.CFG, {}).get("active")]
    r, last = run(range(lo, hi + 1), vs)
    report(r, last)
