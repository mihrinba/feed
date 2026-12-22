"""F219 · Değerlendirme seti: kural değişince neyi bozduğumuzu görmek (Serhat 28 Kas 22:26, "yap").

Geçmiş günlere (kesit) geri gider, o günün verisiyle bugünkü (ya da verilen) kodun etiketini yeniden hesaplar ve kesitten sonraki
günlerin gerçek sırasıyla ölçer. Yapay zekâ yok; GitHub Actions dakikası harcamaz (yerelde koşar).

    python3 tools/eval_rules.py                      # bugünkü kod: isabet raporu (reports/eval/latest.md + .json)
    python3 tools/eval_rules.py --before HEAD        # HEAD'deki kod ile çalışma kopyasındaki kod: etiket farkı + kim gerçeğe yakın
    python3 tools/eval_rules.py --cutoffs 2026-11-10,2026-11-14 --horizon 14
    python3 tools/eval_rules.py --baseline           # onaylı çizgiyi yenile (reports/eval/baseline.json); tests/test_eval_rules.py ona göre bakar

Kesit D (o günün 13:00'ü, Amsterdam; site günü G20):
  - görüşler: player_state.json'daki her oyuncunun D'den önce yazılmış en yeni hâli (kayıt + history)
  - box: D'den önceki maçlar · kadrolar: git'te D'deki data/league/<sezon>/rosters.json · notlar (advice): D'den önce yazılanlar
  - sakatlık listesi (raw/espn_injuries.json) kesitte yok: boş (dönüş tarihi görüşün kendisinden gelir) — bilinen sınır
  - proj_week.json (KR-59 gp_rate) kesitte yok: boş — bilinen sınır
  Kod: site/build.view_extra (etiketin sitede çıktığı yer) + card_ranks, saat freezegun ile D'ye dondurulur.
Gerçek: D'den sonraki `horizon` gün (en az 10 gün veri) — maç başı 9-cat sıra (events.ranks, sitenin yöntemi), en az 3 maç.
Puan (etiketin ilk parçası):
  TUT  = ROSTER, STREAM                                     → doğru: 3+ maç ve sıra ≤ 150
  AT   = DROP                                                  → doğru: < 3 maç ya da sıra > 150
  BUBBLE, WATCH, STASH                                         → ayrı sayılır (sınır / izleme / sakat), isabete girmez
  etiketsiz boştaki oyuncu → "kaçan": 5+ maç ve sıra ≤ 100
  Referans (naive): o günkü sezon sırası ≤ 150 → TUT, değilse AT; aynı oyuncularda. Kod ancak bundan iyiyse değer katar.
  BUY LOW / SELL HIGH: dönemdeki sıra kesitteki sezon sırasından iyi / kötü çıktı mı.
"""
import argparse, datetime as dt, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import NBA_SEASON, LEAGUE, BOX, SEASON  # noqa: E402

KEEP, CUT, SIDE = ("ROSTER", "STREAM"), ("DROP",), ("BUBBLE", "WATCH", "STASH")   # STASH = out now: a 14-day window cannot judge it (28 Kas: it cost 45 false misses)
OUT_DIR = os.path.join(ROOT, "reports", "eval")


# ---------- kesitin verisi ----------
def view_at(v, cut_iso):
    """the newest version of a view written before the cutoff: the record itself, else its history (newest first)"""
    if str(v.get("at") or "") < cut_iso:
        return {k: x for k, x in v.items() if k != "history"}
    for h in v.get("history") or []:
        if str(h.get("at") or "") < cut_iso:
            return dict(h)
    return None


def build_mirror(code_root, day):
    """a temporary repo root: lib / site / collectors from code_root, data = symlinks to the real data with the cutoff's files"""
    T = tempfile.mkdtemp(prefix="evalr_")
    for d in ("lib", "site", "collectors", "advisor"):
        if os.path.exists(os.path.join(code_root, d)):
            os.symlink(os.path.join(code_root, d), os.path.join(T, d))
    subprocess.run(["cp", "-rs", os.path.join(ROOT, "data"), os.path.join(T, "data")], check=True)
    rel = lambda p: os.path.join(T, os.path.relpath(p, ROOT))
    cut_iso = f"{day}T12:00:00Z"

    def put(path, obj=None, text=None):
        p = rel(path)
        if os.path.lexists(p):
            os.remove(p)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text if text is not None else json.dumps(obj, ensure_ascii=False))

    st = json.load(open(os.path.join(NBA_SEASON, "player_state.json"), encoding="utf-8"))
    pl = {}
    for n, v in (st.get("players") or {}).items():
        x = view_at(v, cut_iso)
        if x:
            pl[n] = x
    put(os.path.join(NBA_SEASON, "player_state.json"), {**{k: x for k, x in st.items() if k != "players"}, "players": pl})
    put(BOX, text="".join(l for l in open(BOX, encoding="utf-8") if json.loads(l).get("date", "") < day))
    adv = json.load(open(os.path.join(NBA_SEASON, "advice.json"), encoding="utf-8"))
    adv["players"] = {n: [x for x in xs or [] if str(x.get("at") or "") < cut_iso] for n, xs in (adv.get("players") or {}).items()}
    put(os.path.join(NBA_SEASON, "advice.json"), adv)
    put(os.path.join(NBA_SEASON, "raw", "espn_injuries.json"), [])
    put(os.path.join(NBA_SEASON, "proj_week.json"), {})
    rp = os.path.relpath(os.path.join(LEAGUE, "rosters.json"), ROOT)
    sha = subprocess.run(["git", "-C", ROOT, "rev-list", "-1", f"--before={day}T12:00:00Z", "HEAD", "--", rp], capture_output=True, text=True).stdout.strip()
    if not sha:   # K844: sığ klonda o günün kadrosu yok; bugünkü kadroyla sessizce ölçmek sonucu bozar (sığ klon 3 puan düşük gösteriyordu)
        sys.exit(f"eval_rules: {day} için kadro commit'i git geçmişinde yok (sığ klon?): git fetch --unshallow")
    put(os.path.join(LEAGUE, "rosters.json"), text=subprocess.run(["git", "-C", ROOT, "show", f"{sha}:{rp}"], capture_output=True, text=True).stdout)
    return T


DRIVER = r'''
import json, os, sys, datetime as dt
from freezegun import freeze_time
T, day = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(T, "lib")); sys.path.insert(0, os.path.join(T, "site")); sys.path.insert(0, os.path.join(T, "collectors"))
with freeze_time(f"{day} 12:00:00"):
    import build as B
    weeks, _ = B.load_weeks()
    weeks = [w for w in weeks if w["start"] < day]
    norms = B.league_norms(weeks)
    cr = B.card_ranks(weeks, norms)
    st = json.load(open(os.path.join(B.NBA_SEASON, "player_state.json"), encoding="utf-8"))["players"]
    own = B._owned() if hasattr(B, "_owned") else {p["name"] for t in B.rosters().values() for p in t}
    out = {}
    for n, v in st.items():
        try:
            x = B.view_extra(v, (cr.get("season", {}).get(n) or [0, 0])[1], n, cr)
        except Exception as e:
            x = {"err": repr(e)[:120]}
        s = cr.get("season", {}).get(n)
        out[n] = {"label": x.get("label"), "err": x.get("err"), "rk": s[0] if s else None, "gp": s[1] if s else 0,
                  "l14": cr.get("l14", {}).get(n), "owned": n in own, "ros": v.get("ros"), "role": v.get("role")}
print(json.dumps(out, ensure_ascii=False))
'''


def labels_at(code_root, day):
    T = build_mirror(code_root, day)
    try:
        r = subprocess.run([sys.executable, "-c", DRIVER, T, day], capture_output=True, text=True, timeout=900)
        if r.returncode:
            raise SystemExit(f"{day}: kesit hesaplanamadı\n{r.stderr[-2000:]}")
        return json.loads(r.stdout.strip().splitlines()[-1])
    finally:
        shutil.rmtree(T, ignore_errors=True)


# ---------- gerçek ----------
def outcome(day, horizon):
    sys.path.insert(0, os.path.join(ROOT, "collectors"))
    import events as EV
    rows = [json.loads(l) for l in open(BOX, encoding="utf-8")]
    rows = [r for r in rows if r.get("played")]
    last = max(r["date"] for r in rows)
    hi = min(last, (dt.date.fromisoformat(day) + dt.timedelta(days=horizon - 1)).isoformat())
    R = EV.ranks(rows, day, hi)
    gp = {}
    for r in rows:
        if day <= r["date"] <= hi:
            gp[r["name"]] = gp.get(r["name"], 0) + 1
    # F222 (Serhat 29 Kas): total value = per-game value × games in the window — what a player gave a H2H week, missed games included
    tv = {n: (R.get(n) or {}).get("v", 0) * g for n, g in gp.items() if (R.get(n) or {}).get("rank")}
    trk = {n: i + 1 for i, n in enumerate(sorted(tv, key=lambda n: -tv[n]))}
    return {n: {"rank": (R.get(n) or {}).get("rank"), "gp": g, "trank": trk.get(n)} for n, g in gp.items()}, hi


def head(lb):
    return str(lb or "").split(" · ")[0].strip() or None


def keep_ok(o):
    return bool(o) and o["gp"] >= 3 and o["rank"] is not None and o["rank"] <= 150


def score(L, O):
    """→ dict of counts + per-player rows"""
    c = {"keep": [0, 0], "cut": [0, 0], "naive": [0, 0], "bubble": 0, "watch": 0, "missed": [], "buy": [0, 0], "sell": [0, 0], "rows": []}
    for n, x in L.items():
        h, o = head(x["label"]), O.get(n)
        real = keep_ok(o)
        row = {"p": n, "label": x["label"], "rk": x["rk"], "out": (o or {}).get("rank"), "ogp": (o or {}).get("gp", 0)}
        if h in KEEP or h in CUT:
            ok = real if h in KEEP else not real
            c["keep" if h in KEEP else "cut"][0] += ok
            c["keep" if h in KEEP else "cut"][1] += 1
            nv = (x["rk"] is not None and x["rk"] <= 150 and x["gp"] >= 3)
            c["naive"][0] += (nv == real)
            c["naive"][1] += 1
            row["ok"] = ok
            row["naive_ok"] = nv == real
            realt = bool(o) and o.get("trank") is not None and o["trank"] <= 150     # F222: by total value (games count)
            c.setdefault("total", [0, 0])
            c["total"][0] += (realt if h in KEEP else not realt)
            c["total"][1] += 1
        elif h == "BUBBLE":
            c["bubble"] += 1
        elif h in ("WATCH", "STASH"):
            c["watch"] += 1
        elif not x["owned"] and o and o["gp"] >= 5 and o["rank"] and o["rank"] <= 100:
            c["missed"].append(n)
        lb = str(x["label"] or "")
        if o and o["gp"] >= 3 and x["rk"] and o["rank"]:
            if "BUY LOW" in lb:
                c["buy"][0] += o["rank"] < x["rk"]
                c["buy"][1] += 1
            if "SELL HIGH" in lb:
                c["sell"][0] += o["rank"] > x["rk"]
                c["sell"][1] += 1
        c["rows"].append(row)
    return c


def pct(a):
    return f"{a[0]}/{a[1]} ({100 * a[0] / a[1]:.0f}%)" if a[1] else "–"


def cutoffs_default(horizon):
    rows_last = max(json.loads(l)["date"] for l in open(BOX, encoding="utf-8"))
    last_ok = dt.date.fromisoformat(rows_last) - dt.timedelta(days=max(10, horizon // 2) - 1)
    d, out = dt.date(2026, 11, 10), []   # v11 görüşleri 8 Kas'ta başladı; etiket v11 ister
    while d <= last_ok:
        out.append(d.isoformat())
        d += dt.timedelta(days=3)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", help="karşılaştırılacak kodun git referansı (ör. HEAD)")
    ap.add_argument("--cutoffs")
    ap.add_argument("--horizon", type=int, default=14)
    ap.add_argument("--out", default=OUT_DIR, help="rapor klasörü (test için)")
    ap.add_argument("--baseline", action="store_true", help="sonucu reports/eval/baseline.json olarak kaydet (onaylı isabet çizgisi)")
    a = ap.parse_args()
    cuts = a.cutoffs.split(",") if a.cutoffs else cutoffs_default(a.horizon)
    wt = None
    if a.before:
        wt = tempfile.mkdtemp(prefix="evalr_wt_")
        subprocess.run(["git", "-C", ROOT, "worktree", "add", "-q", "--detach", wt, a.before], check=True)
    res = {"cutoffs": {}, "horizon": a.horizon, "before": a.before}
    try:
        for d in cuts:
            O, hi = outcome(d, a.horizon)
            L = labels_at(ROOT, d)
            r = {"through": hi, "now": score(L, O)}
            if wt:
                L0 = labels_at(wt, d)
                r["before"] = score(L0, O)
                ch = []
                for n in sorted(set(L) | set(L0)):
                    x0, x1 = (L0.get(n) or {}).get("label"), (L.get(n) or {}).get("label")
                    if x0 != x1:
                        o = O.get(n)
                        real = keep_ok(o)
                        v = lambda lb: None if head(lb) not in KEEP + CUT else (head(lb) in KEEP) == real
                        ch.append({"p": n, "before": x0, "now": x1, "out": (o or {}).get("rank"), "ogp": (o or {}).get("gp", 0),
                                   "ok_before": v(x0), "ok_now": v(x1)})
                r["changed"] = ch
            res["cutoffs"][d] = r
            print(f"{d}: tamam ({hi}'e kadar)", file=sys.stderr)
    finally:
        if wt:
            subprocess.run(["git", "-C", ROOT, "worktree", "remove", "--force", wt])
    os.makedirs(a.out, exist_ok=True)
    res["total"] = totals(res)
    json.dump(res, open(os.path.join(a.out, "latest.json"), "w"), ensure_ascii=False, indent=0)
    if a.baseline:
        # K762 (1 Ara): a baseline only from cutoffs whose window is over — the 28 Kas line had a window still running and its accuracy fell as it filled
        bad = [d for d, r in res["cutoffs"].items() if r["through"] < (dt.date.fromisoformat(d) + dt.timedelta(days=a.horizon - 1)).isoformat()]
        if bad:
            sys.exit(f"çizgi yenilenmedi: penceresi bitmemiş kesit(ler) {', '.join(bad)} (ufuk {a.horizon} gün); daha eski kesit seç ya da pencere dolunca yenile")
        json.dump({"date": dt.date.today().isoformat(), "cutoffs": cuts, "horizon": a.horizon, "total": res["total"]},
                  open(os.path.join(OUT_DIR, "baseline.json"), "w"), ensure_ascii=False, indent=1)
    md = report(res)
    open(os.path.join(a.out, "latest.md"), "w").write(md)
    print(md)


def totals(res, w="now"):
    """{"ok", "n", "naive_ok"} over all cutoffs (TUT + AT)"""
    rs = [r[w] for r in res["cutoffs"].values() if w in r]
    return {"ok": sum(r["keep"][0] + r["cut"][0] for r in rs), "n": sum(r["keep"][1] + r["cut"][1] for r in rs),
            "naive_ok": sum(r["naive"][0] for r in rs), "missed": sum(len(r["missed"]) for r in rs),
            "total_ok": sum((r.get("total") or [0, 0])[0] for r in rs)}


def report(res):
    T = lambda k, w="now": [sum(r[w][k][i] for r in res["cutoffs"].values() if w in r) for i in (0, 1)]
    L = [f"# Kural değerlendirmesi (F219) — {dt.date.today().isoformat()}", "",
         f"Kesitler: {', '.join(res['cutoffs'])} · ufuk {res['horizon']} gün · doğru = TUT etiketinde dönemde 3+ maç ve sıra ≤ 150, AT'ta değil.", "",
         "| | TUT isabet | AT isabet | toplam | naive (sezon sırası) | BUBBLE | WATCH / STASH | kaçan (etiketsiz, ≤ 100) | BUY LOW | SELL HIGH |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for w in ("now", "before"):
        if not any(w in r for r in res["cutoffs"].values()):
            continue
        k, c, nv = T("keep", w), T("cut", w), T("naive", w)
        tot = [k[0] + c[0], k[1] + c[1]]
        L.append(f"| {'şimdi' if w == 'now' else 'önce (' + str(res['before']) + ')'} | {pct(k)} | {pct(c)} | **{pct(tot)}** | {pct(nv)} | "
                 f"{sum(r[w]['bubble'] for r in res['cutoffs'].values())} | {sum(r[w]['watch'] for r in res['cutoffs'].values())} | "
                 f"{sum(len(r[w]['missed']) for r in res['cutoffs'].values())} | {pct(T('buy', w))} | {pct(T('sell', w))} |")
    L += ["", "## Kesit başına", "", "| kesit | gerçek (–) | TUT | AT | naive | kaçan |", "|---|---|---|---|---|---|"]
    for d, r in res["cutoffs"].items():
        L.append(f"| {d} | {r['through']} | {pct(r['now']['keep'])} | {pct(r['now']['cut'])} | {pct(r['now']['naive'])} | {', '.join(r['now']['missed'][:6])} |")
    if res.get("before"):
        ch = [dict(x, d=d) for d, r in res["cutoffs"].items() for x in r.get("changed", [])]
        better = sum(1 for x in ch if x["ok_now"] is True and x["ok_before"] is not True)
        worse = sum(1 for x in ch if x["ok_before"] is True and x["ok_now"] is not True)
        L += ["", f"## Değişen etiketler: {len(ch)} · gerçeğe yaklaşan {better} · uzaklaşan {worse}", "",
              "| kesit | oyuncu | önce | şimdi | dönemde sıra (maç) | |", "|---|---|---|---|---|---|"]
        for x in ch[:150]:
            mark = "✓" if x["ok_now"] is True and x["ok_before"] is not True else "✗" if x["ok_before"] is True and x["ok_now"] is not True else ""
            L.append(f"| {x['d']} | {x['p']} | {x['before'] or '–'} | {x['now'] or '–'} | {x['out'] or '–'} ({x['ogp']}) | {mark} |")
    L += ["", "Bilinen sınırlar: kesitte sakatlık listesi ve haftalık projeksiyon (gp_rate) yok; görüşün history'sinde deps / proj yok (KR-65 rol kanıtı ve "
          "dakika kuralları kesitte eksik çalışabilir). Mutlak isabetten çok iki kod sürümünün farkı güvenilirdir."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
