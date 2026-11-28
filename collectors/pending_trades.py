"""Yahoo'da henüz işlenmemiş takaslar (Serhat 15 Kas 22:20, Markkanen ↔ LaVine: "gelecek haftaki kadromu ona göre güncelle, LaVine'i ilk 10'a al").

Yahoo okuması (collectors/yahoo_pages.py) kadroyu Yahoo'nun gösterdiğine eşitler; takas Yahoo'da işlenene kadar bu dosya onu yeniden uygular:
data/league/2026-27/sources/manual/pending_trades.json → rosters.json (teams / il) ve sources/yahoo_next.json (gelecek haftanın dizilişi:
`next_lineup` verilen takımda o, verilmeyen takımda çıkan oyuncunun yerine giren). Yahoo takası gösterince (giren oyuncuların hepsi yeni
takımında) takas "done" olur ve bir daha uygulanmaz. Hat'ta Yahoo okumasından sonra çalışır."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LG = os.path.join(ROOT, "data", "league", "2026-27")
PF = os.path.join(LG, "sources", "manual", "pending_trades.json")
RF = os.path.join(LG, "rosters.json")
NF = os.path.join(LG, "sources", "yahoo_next.json")


def main():
    if not os.path.exists(PF):
        return 0
    P = json.load(open(PF, encoding="utf-8"))
    R = json.load(open(RF, encoding="utf-8"))
    N = json.load(open(NF, encoding="utf-8")) if os.path.exists(NF) else {}
    A = N.get("after") or {}       # K365: Pazartesi kilitten önce gelecek haftanın dizilişi (yahoo_pages)
    nbaof = {sl["player"]: sl.get("nba", "") for src in (N, A) for ls in (src.get("lineups") or {}).values() for sl in ls}
    changed, notes = False, []
    import datetime as dt
    yp = os.path.join(LG, "sources", "yahoo_pages.json")
    yok = (json.load(open(yp, encoding="utf-8")).get("last_ok") or "") if os.path.exists(yp) else ""   # "YYYY-MM-DD HH:MM" Amsterdam
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).strftime("%Y-%m-%d %H:%M")
    for tr in P.get("trades") or []:
        if tr.get("done"):
            continue
        if tr.get("week") and max(N.get("week") or 0, A.get("week") or 0) < tr["week"]:     # the trade counts from that week: until Yahoo's next lineup is that week, nothing
            continue
        T = tr["teams"]
        on = lambda t, p: p in (R["teams"].get(t) or []) or p in ((R.get("il") or {}).get(t) or [])
        pre = any(on(t, p) for t, x in T.items() for p in x["out"])          # the roster still as before the trade (Yahoo has not processed it)
        if not pre:
            # K476 (Serhat 20 Kas 08:36, "takası geri almış"): "done" only when a Yahoo read happened in this very run (last_ok within 15 min) and
            # Yahoo's own roster already has the new players. Before, a later read after our re-apply (applied stays the first time) made it "done"
            # with our own applied roster, and the next read put Yahoo's old roster back for good.
            fresh = yok >= (dt.datetime.now(dt.timezone(dt.timedelta(hours=1))) - dt.timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M")
            # K726 (Serhat 28 Kas: Diabaté takası 28 Kas 09:56'da "done" sayıldı, 13:41'deki Yahoo okuması eski kadroyu geri getirdi): a trade
            # bound to a week is not taken as processed before the day before that week starts (Yahoo processes on Sunday at the earliest)
            early = False
            if tr.get("week"):
                try:
                    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
                    from weeks import Calendar
                    ws = Calendar.from_settings(json.load(open(os.path.join(LG, "settings.json"), encoding="utf-8"))).week_range(tr["week"])[0]
                    early = now[:10] < (ws - dt.timedelta(days=1)).isoformat()
                except Exception:
                    early = False
            if all(on(t, p) for t, x in T.items() for p in x["in"]) and fresh and not early:
                tr["done"] = True; changed = True; notes.append(f"takas Yahoo'da işlendi ({tr['at']}); bundan sonra Yahoo'nun kadrosu ve dizilişi geçerli")
            continue                                                         # already applied, no Yahoo read since
        for t, x in T.items():
            R["teams"][t] = [p for p in R["teams"][t] if p not in x["out"]] + [p for p in x["in"] if p not in R["teams"][t]]
            if t in (R.get("il") or {}):
                R["il"][t] = [p for p in R["il"][t] if p not in x["out"]]
            W = A if tr.get("week") and A.get("week") == tr["week"] else N
            L = (W.get("lineups") or {}).get(t)
            if L is not None and (not tr.get("week") or W.get("week") == tr["week"]):
                if (tr.get("next_lineup") or {}).get(t):
                    # K716 (Serhat 27 Kas 21:20): a lineup we set by hand ("ed": the site marks it "Edited") — this week and every later Monday read
                    # from Yahoo ("more": a two-week matchup's second half, the weeks after), so Yahoo's pre-trade lineup does not come back there
                    NLt = [{**sl, "nba": nbaof.get(sl["player"], ""), "starter": sl["pos"] not in ("BN", "IL"), "ed": True} for sl in tr["next_lineup"][t]]
                    W["lineups"][t] = [dict(sl) for sl in NLt]
                    for g in (N.get("more") or []):
                        if (g.get("week") or 0) >= (tr.get("week") or 0) and t in (g.get("lineups") or {}):
                            g["lineups"][t] = [dict(sl) for sl in NLt]
                else:
                    sw = dict(zip(x["out"], x["in"]))
                    for sl in L:
                        if sl["player"] in sw:
                            sl["player"] = sw[sl["player"]]; sl["nba"] = nbaof.get(sl["player"], "")
        tr["applied"] = tr.get("applied") or now; changed = True          # the first time only: the file stays the same on re-applies
        notes.append("bekleyen takas uygulandı: " + "; ".join(f"{t} +{', '.join(x['in'])} −{', '.join(x['out'])}" for t, x in T.items()))
    if changed:
        json.dump(R, open(RF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        if N:
            json.dump(N, open(NF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(P, open(PF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(notes) or "bekleyen takas yok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
