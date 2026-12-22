"""KR-73 · Karne: bütün katmanların ölçüsü tek raporda (docs/iyilestirme_sistemi.md §5, plan 3).

    python3 tools/karne.py                 # → reports/karne/latest.md + reports/karne/YYYY-MM-DD.md + latest.json
    python3 tools/karne.py --before HEAD   # L3'ü iki kod sürümüyle (eval_rules --before) — kapı için

Katmanlar (yalnız var olan ölçüler; olmayanlar "yok" diye yazılır, plan §7):
  L1 projeksiyon   reports/proj_eval/W<n>.json: maç / dakika / kategori hatası
  L4 eşleşme       reports/proj_eval/W<n>.json calib: Brier, bant kalibrasyonu, beklenen skor hatası (referans: yazı tura 0.25)
  L2 görüş         data/nba/<sezon>/take_summary.json: kural sürümüne göre isabet ve naive'e göre daha iyi / kötü
  L3 etiket        tools/eval_rules.py: B seti ayar (tek sıradaki kesitler) / saklı (çift sıradaki) ayrı; referans sezon sırası
  A  geçen sezon   reports/karne/sezon_testi.json: bu ayın geçen sezon değerleri (yönlendirme)
"""
import argparse, datetime as dt, glob, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import NBA_SEASON  # noqa: E402

OUT = os.path.join(ROOT, "reports", "karne")
AY = {10: "Eki", 11: "Kas", 12: "Ara", 1: "Oca", 2: "Şub", 3: "Mar", 4: "Nis"}


def load(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def pct(a, b):
    return f"{a}/{b} (%{100 * a / b:.0f})" if b else "–"


def l3(before=None):
    """eval_rules on the default cutoffs, split: odd positions = tuning set, even = held out"""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import eval_rules as ER
    # K844 (iyileştirme turu 8 Ara): hat sığ klonla (fetch-depth 1) ve freezegun'suz koşuyor; o zaman eval_rules kesit kadrosunu git geçmişinde
    # bulamıyor ya da hiç çalışmıyor. Sessizce yanlış sayı yerine: L3 yalnız tam geçmişli klonda (haftalık iyileştirme turu) ölçülür.
    shallow = subprocess.run(["git", "-C", ROOT, "rev-parse", "--is-shallow-repository"], capture_output=True, text=True).stdout.strip() == "true"
    try:
        import freezegun  # noqa: F401
    except ImportError:
        return {"tümü": {"skip": "freezegun yok; L3 haftalık iyileştirme turunda ölçülür"}}
    if shallow:
        return {"tümü": {"skip": "sığ klon (git geçmişi eksik, kesit kadroları bulunamaz); L3 haftalık iyileştirme turunda tam geçmişle ölçülür"}}
    cuts = ER.cutoffs_default(14)
    sets = {"ayar": cuts[0::2], "saklı": cuts[1::2]}
    out = {}
    for k, cs in sets.items():
        if not cs:
            continue
        with tempfile.TemporaryDirectory() as d:
            cmd = [sys.executable, os.path.join(ROOT, "tools", "eval_rules.py"), "--cutoffs", ",".join(cs), "--out", d] + (["--before", before] if before else [])
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
            if r.returncode:
                out[k] = {"err": r.stderr[-400:]}
                continue
            res = json.load(open(os.path.join(d, "latest.json")))
            out[k] = {"cutoffs": cs, "now": ER.totals(res), **({"before": ER.totals(res, "before")} if before else {}),
                      "changed": sum(len(r.get("changed", [])) for r in res["cutoffs"].values())}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before")
    a = ap.parse_args()
    today = dt.date.today()
    K = {"date": today.isoformat()}
    L = [f"# Karne (KR-73) — {today.isoformat()}", "", "Her katman: ölçü, referans ve eğilim. Tasarım: `docs/iyilestirme_sistemi.md`.", ""]

    # L1 + L4
    W = sorted((load(p) for p in glob.glob(os.path.join(ROOT, "reports", "proj_eval", "W*.json"))), key=lambda x: x["week"])
    W = [w for w in W if w]
    K["L1"] = [{"week": w["week"], "g_mae": w["all"]["g_mae"], "pts_mae": w["all"]["mae"]["pts"], "cat_hit": [w["matchups"]["hit"], w["matchups"]["n"]]} for w in W]
    K["L4"] = [{"week": w["week"], **w["calib"]} for w in W if w.get("calib")]
    L += ["## L1 Projeksiyon · L4 Eşleşme tahmini (biten haftalar)", "",
          "| hafta | maç hatası / oyuncu | sayı hatası / oyuncu | kategori kazananı | Brier (0.25 = yazı tura) | %50–62 → tuttu | %62–85 → tuttu | %85+ → tuttu | beklenen skor hatası |",
          "|---|---|---|---|---|---|---|---|---|"]
    for w in W:
        c = w.get("calib") or {}
        b = {x["band"]: x for x in c.get("bands", [])}
        bt = lambda k: f"%{100 * b[k]['won']:.0f} ({b[k]['n']})" if k in b and b[k]["n"] else "–"
        L.append(f"| W{w['week']} | {w['all']['g_mae']} | {w['all']['mae']['pts']} | {pct(w['matchups']['hit'], w['matchups']['n'])} | "
                 f"{c.get('brier', '–')} | {bt('50–62%')} | {bt('62–85%')} | {bt('85–100%')} | {c.get('exp_mae', '–')} |")
    if not W:
        L.append("| – | henüz ölçülmüş hafta yok | | | | | | | |")
    L.append("")
    # F223: miss decomposition — what share of the projection error is fixable (games, minutes, role) vs luck (shooting, steals / blocks)
    Dw = [(w["week"], w["decomp"]) for w in W if w.get("decomp")]
    K["F223"] = {f"W{k}": d["share"] for k, d in Dw}
    if Dw:
        L += ["**Sapma ayrıştırması (F223):** projeksiyon hatasının nedenleri; düzeltme yalnız kalıcı nedenlerde (maç, dakika, rol), isabet ve savunma şanstır.", "",
              "| hafta | maç | dakika | rol | isabet | savunma | düzeltilebilir |", "|---|---|---|---|---|---|---|"]
        for k, d in Dw:
            sh = d["share"]
            L.append(f"| W{k} | %{100 * sh['maç']:.0f} | %{100 * sh['dakika']:.0f} | %{100 * sh['rol']:.0f} | %{100 * sh['isabet']:.0f} | %{100 * sh['savunma']:.0f} | %{100 * d['fixable_share']:.0f} |")
        L.append("")

    # L2
    ts = load(os.path.join(NBA_SEASON, "take_summary.json"), {}) or {}
    br = ((ts.get("summary") or {}).get("by_rv")) or {}
    K["L2"] = br
    up = (ts.get("updated") or "")[:10]
    K["L2_updated"] = up
    bayat = up and (dt.date.today() - dt.date.fromisoformat(up)).days >= 2
    L += ["## L2 Görüş (kural sürümüne göre; take_eval)", ""] + ([f"**UYARI: ölçü {up} tarihli, bayat** (take_eval hatta düşüyor olabilir: `python3 collectors/take_export.py`; K759).", ""] if bayat or not up else []) + ["", "| kural sürümü | ölçülen | isabet | naive'den iyi / aynı / kötü | iyimser / kötümser (iki uçlu bant) | kötümser (alt ucu 150+) |", "|---|---|---|---|---|---|"]
    for rv, x in sorted(br.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0)[-4:]:
        vn = x.get("vs_naive") or {}
        L.append(f"| v{rv} | {x.get('measured')} | %{x.get('hit_pct', '–')} | {vn.get('better', 0)} / {vn.get('same', 0)} / {vn.get('worse', 0)} | {x.get('optimistic')} / {x.get('pessimistic')} | {x.get('pessimistic_one_sided', '–')} |")
    L.append("")

    # L3
    l3r = l3(a.before)
    K["L3"] = l3r
    L += ["## L3 Etiket (B seti; ayar = tek sıradaki kesitler, saklı = çift sıradaki)", "",
          "| set | kesitler | etiket isabeti | toplam değerle (F222) | sezon sırası (referans) | kaçan (etiketsiz → ≤ 100) |" + (" önce | değişen |" if a.before else ""),
          "|---|---|---|---|---|---|" + ("---|---|" if a.before else "")]
    for k, x in l3r.items():
        if "err" in x:
            L.append(f"| {k} | hata: {x['err'][:80]} | | | |")
            continue
        if "skip" in x:
            L.append(f"| {k} | ölçülmedi: {x['skip']} | | | |")
            continue
        t = x["now"]
        row = f"| {k} | {', '.join(c[5:] for c in x['cutoffs'])} | **{pct(t['ok'], t['n'])}** | {pct(t.get('total_ok', 0), t['n'])} | {pct(t['naive_ok'], t['n'])} | {t['missed']} |"
        if a.before:
            b = x["before"]
            row += f" {pct(b['ok'], b['n'])} | {x['changed']} |"
        L.append(row)
    L.append("")

    # F222 · kararlılık: görüş kademesi (tier / ros) değişimleri ve geri dönenler (flip-flop), son 14 gün
    PS = (load(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players", {})
    since = (today - dt.timedelta(days=14)).isoformat()
    ch = ff = rewrites = 0; flip = []
    for n, v in PS.items():
        seq = [(h.get("at") or "", h.get("tier"), h.get("ros")) for h in reversed(v.get("history") or [])] + [(v.get("at") or "", v.get("tier"), v.get("ros"))]
        seq = [x for x in seq if x[0]]
        rw = [x for x in seq if x[0][:10] >= since]
        rewrites += len(rw)
        st = [(x[1], x[2]) for x in seq]
        for i in range(1, len(seq)):
            if seq[i][0][:10] < since or st[i] == st[i - 1]:
                continue
            ch += 1
            if i >= 2 and st[i] == st[i - 2]:
                ff += 1; flip.append(n)
    K["stability"] = {"rewrites": rewrites, "changes": ch, "flipflop": ff, "flip_players": sorted(set(flip))[:10]}
    L += ["## Kararlılık (F222; son 14 gün, görüş kademesi)", "",
          f"- Yazılan görüş: **{rewrites}**; kademe ya da ROS değişen: **{ch}** (%{100 * ch / max(1, rewrites):.0f}); değişip geri dönen (flip-flop): **{ff}**"
          + (f" — {', '.join(sorted(set(flip))[:8])}" if flip else ""), ""]
    # F222 · maliyet: take_runs haftalık
    RUNS = (load(os.path.join(NBA_SEASON, "take_runs.json"), {}) or {}).get("runs", [])
    wk = {}
    for r in RUNS:
        try:
            d = dt.date.fromisoformat(r["at"][:10])
        except Exception:
            continue
        k = f"{d.isocalendar()[0]}-H{d.isocalendar()[1]:02d}"
        x = wk.setdefault(k, {"runs": 0, "events": 0, "comments": 0, "views": 0, "in": 0, "out": 0, "min": 0})
        x["runs"] += 1; x["events"] += r.get("events") or 0; x["comments"] += r.get("comments") or 0; x["views"] += r.get("views") or 0
        x["in"] += r.get("in_tokens") or 0; x["out"] += r.get("out_tokens") or 0; x["min"] += r.get("minutes") or 0
    K["cost"] = wk
    L += ["## Maliyet (F222; yorum çalışmaları, take_runs)", "", "| hafta | çalışma | olay | not | görüş | girdi token | çıktı token | dakika | not başına token |", "|---|---|---|---|---|---|---|---|---|"]
    for k in sorted(wk)[-4:]:
        x = wk[k]
        L.append(f"| {k} | {x['runs']} | {x['events']} | {x['comments']} | {x['views']} | {x['in'] / 1e6:.2f} M | {x['out'] / 1e3:.0f} k | {x['min']} | "
                 f"{(x['in'] + x['out']) / max(1, x['comments'] + x['views']) / 1e3:.0f} k |")
    L.append("")

    # A
    A = load(os.path.join(OUT, "sezon_testi.json"), {}) or {}
    m = today.month
    L += [f"## A · Geçen sezonlarda bu ay ({AY.get(m, m)}) — yönlendirme", "",
          "| sezon | ρ sezon sırası | ρ son 14 | Top 150 isabeti (sezon sırası) | sıcak seri dönüşü | sınır 120–180 → Top 150 | oynama (ilk 150) |", "|---|---|---|---|---|---|---|"]
    for s, cuts in A.items():
        cs = [c for c in cuts if int(c["d"][5:7]) == m]
        if not cs:
            continue
        mean = lambda xs: sum(xs) / len(xs) if xs else 0
        L.append(f"| {s} | {mean([c['sezon']['rho'] for c in cs if c['sezon']['rho'] is not None]):.2f} | {mean([c['son14']['rho'] for c in cs if c['son14']['rho'] is not None]):.2f} | "
                 f"%{100 * mean([c['sezon']['acc'] for c in cs]):.0f} | {mean([c['sicak_donus'][0] for c in cs if c['sicak_donus'][0] is not None]):.2f} | "
                 f"%{100 * mean([c['sinir'][0] for c in cs if c['sinir'][0] is not None]):.0f} | %{100 * mean([c['oynama'] for c in cs]):.0f} |")
    L += ["", "## Henüz ölçülmeyenler (plan §7)", "- L5 tetikler, L7 tavsiye, L8 oynama olasılığı kalibrasyonu. L6 vaka seti: `tests/cases/` (haftalık turda, talimat değişince).", ""]
    md = "\n".join(L) + "\n"
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "latest.md"), "w").write(md)
    open(os.path.join(OUT, f"{today.isoformat()}.md"), "w").write(md)
    json.dump(K, open(os.path.join(OUT, "latest.json"), "w"), ensure_ascii=False, indent=0)
    print(md)


if __name__ == "__main__":
    main()
