"""Yorum laboratuvarı (3 Kas): kural değişikliklerini canlıya almadan önce geriye dönük test.

Parçalar
  data/nba/<sezon>/lab/snap_<YYYY>W<ww>_<tarih>.json   events.py'nin her hafta dondurduğu bağlam: sabit, katmanlı ~30 oyuncu
                                                        (pilot + her etiketten 2 + sıraya yayılmış kadro oyuncuları) ve o günkü canlı görüş.
  data/nba/<sezon>/lab/out_<snap>_v<N>.json            bir kural sürümünün o bağlamla yazdığı görüş + yorumlar (replay; Sonnet alt ajanı yazar).
  data/nba/<sezon>/lab/results.json                    her skor / kapı kararı (panel → Rules).
  tests/golden_takes.json                              Serhat'ın puanladığı yorumlar: kontrol aracının insanla uyumu.

Komutlar
  python3 collectors/lab.py list                                  anlık görüntüler ve çıktılar
  python3 collectors/lab.py prompt  --snap S --rules FILE --out F  replay alt ajanına verilecek talimat (stdout)
  python3 collectors/lab.py check   --snap S --out F              replay'in kendi check_takes adımı
  python3 collectors/lab.py judge-pack --snap S --control A --candidate B   mantık denetçisine kör A/B paketi + talimat (stdout)
  python3 collectors/lab.py score   --snap S --control A --candidate B [--replicate A2] [--note "…"]
                                                                  A2 = kontrol kurallarının aynı veriyle ikinci çalıştırması (gürültü tabanı)
                                                                  iki çıktıyı karşılaştırır, kapı kararını yazar (çıkış 0 = geçti, 2 = kaldı)
  python3 collectors/lab.py golden                                altın set: kötü notluları yakalama / iyi notluları rahat bırakma oranı
  python3 collectors/lab.py promote                               adayı (docs/claude_yorum_aday.md) etkin kural yapar, eskisini docs/kurallar/'a arşivler

Kapı iki eksende (Serhat 3 Kas: ifade ≠ mantık). Aday geçer ancak:
  ifade  (1) HATA 0 · (2) ifade uyarısı / yorum kontrolden en çok %10 + 0.1 kötü · (3) altın set dengeli isabet düşmez
         ((yakalanan kötü notlu oranı + temiz geçen iyi notlu oranı) / 2)
  mantık (4) mantık uyarısı / yorum en çok %10 + 0.1 kötü · (5) mantık denetçisi (ayrı model, kör A/B, 1–5) en çok 0.2 düşük
         · (6) anlık görüntü olgunsa (≥ 8 oyuncu 4+ maç oynadı) sonuç notu en çok 0.15 düşük; olgun değilse "henüz ölçülemez",
         ~2 hafta sonra aynı anlık görüntüyle yeniden ölçülür
  sadece [ifade] etiketli değişiklik: (7) kademesi değişen oyuncu ≤ %10 (fazlası, mantığın da değiştiği demek).
Çalışmamış bir kontrol (–) kararı engellemez ama raporda görünür."""
import datetime as dt, glob, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "collectors"))
from seasons import NBA_SEASON, BOX  # noqa: E402
import check_takes as C  # noqa: E402
import take_eval as TE  # noqa: E402

LAB = os.path.join(NBA_SEASON, "lab")
RES = os.path.join(LAB, "results.json")
GOLD = os.path.join(ROOT, "tests", "golden_takes.json")
RULES = os.path.join(ROOT, "docs", "claude_yorum.md")
CAND = os.path.join(ROOT, "docs", "claude_yorum_aday.md")
ARCH = os.path.join(ROOT, "docs", "kurallar")
NOISE = 0.4   # share of tiers that change when the same rules run twice on the same data (measured 4 Kas: 9/23)


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def path(f):
    return f if os.path.isabs(f) or os.path.exists(f) else os.path.join(LAB, f)


def rules_v(p):
    m = re.search(r"Kural sürümü:\s*(\d+)", open(p, encoding="utf-8").read())
    return int(m.group(1)) if m else 0


def cmd_list():
    for f in sorted(glob.glob(os.path.join(LAB, "snap_*.json"))):
        s = load(f, {})
        outs = sorted(glob.glob(os.path.join(LAB, "out_" + os.path.basename(f)[5:-5] + "_v*.json")))
        print(os.path.basename(f), f"{len(s.get('players') or {})} oyuncu · kural v{s.get('rules')} ·",
              "çıktılar:", ", ".join(os.path.basename(o) for o in outs) or "yok")


def cmd_prompt():
    snap, rules, out = path(arg("--snap")), arg("--rules"), arg("--out")
    print(f"""Laboratuvar replay'i (canlıya dokunma). Görev: {rules} talimatına harfiyen uyarak, {snap} dosyasındaki her oyuncu için görüş,
oyuncu dosyası ve yorum yaz; sanki o gün ({load(snap, {}).get('date')}) çalışıyormuşsun gibi.
- Sadece şu iki dosyayı oku: {rules} ve {snap}. Başka veri dosyası (box.jsonl, advice.json, player_state.json, events.json, reports/) okuma:
  geleceği görmüş olursun ve test bozulur. Talimattaki "Girdi" bölümü burada snap'teki `players[<ad>].ctx` (+ `teams`) demek; her oyuncu için
  olay türü `review` gibi davran (yorum zorunlu). `prod_view` o günkü canlı görüştür: sadece "önceki görüş" (ctx.view) olarak kullan.
- Çıktı: {out} (tek JSON, UTF-8): {{"rules": <talimattaki Kural sürümü>, "model": "<model id>", "at": "<ISO>",
  "players": {{"<ad>": {{"view": {{tag, tier, window, changes, upside?, rank_now, rv}}, "note": {{story, question, watch}}, "text": "<yorum>"}}}}}}
- Canlı dosyalara (advice.json, player_state.json, player_notes.json, take_*.json) ve docs/ altına yazma; commit / push yapma.
- Yazdıktan sonra üretimdeki check_takes adımının aynısı: `python3 collectors/lab.py check --snap {os.path.basename(snap)} --out {out}`;
  HATA varsa ilgili yorumu / görüşü düzelt ve tekrar çalıştır (HATA 0 olana kadar). Kodların anlamı collectors/check_takes.py'nin başında.
- Bitince sadece şunu söyle: kaç oyuncu yazıldı, son kontrolde kaç HATA / uyarı kaldı.""")


def realized(snap):
    """Outcome since the snapshot: per-game rank of each snapped player in the window his view is about (take_eval rules)."""
    rows = [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if r.get("played")]
    through = max(r["date"] for r in rows)
    by = {}
    for r in rows:
        by.setdefault(r["name"], []).append(r)
    for v in by.values():
        v.sort(key=lambda r: r["date"])
    return rows, by, through


def score_out(snap, out, rows, by, through, cache):
    S, O = load(path(snap), {}), load(path(out), {})
    rv = O.get("rules") or 0
    res = {"file": os.path.basename(out), "rules_v": rv, "model": O.get("model"), "n": 0, "errors": 0, "warnings": 0, "codes": {},
           "style": {"errors": 0, "warnings": 0}, "logic": {"errors": 0, "warnings": 0},
           "words": 0, "numbers": 0, "measured": 0, "grade_sum": 0, "vs_adjusted": {"better": 0, "same": 0, "worse": 0}, "players": {}}
    out_names = {i["name"]: t for t, v in (S.get("teams") or {}).items() for i in v.get("injuries", []) if i.get("status") in ("Out", "Suspension")}
    for n, p in (O.get("players") or {}).items():
        sp = (S.get("players") or {}).get(n)
        if not sp:
            continue
        res["n"] += 1
        x = {"id": f"lab:{n}", "kind": "review", "at": O.get("at") or "9", "rv": rv, "text": p.get("text", ""), "team": sp["ctx"].get("team")}
        ev = {x["id"]: {"id": x["id"], "kind": "review", "player": n, "team": sp["ctx"].get("team"), "ctx": sp["ctx"]}}
        iss = C.check_take(n, x, ev, S.get("teams") or {}, out_names) + C.check_view(n, dict(p.get("view") or {}, rv=rv, at=S["date"] + "T07:00:00Z"), sp["ctx"], x["text"],
                                                                                        ((S.get("teams") or {}).get(sp["ctx"].get("team")) or {}).get("injuries"))
        for lv, code, msg in iss:
            k = "errors" if lv == "HATA" else "warnings"
            res[k] += 1
            res[C.AXIS.get(code, "style")][k] += 1
            res["codes"][code] = res["codes"].get(code, 0) + 1
        res["words"] += len(x["text"].split())
        res["numbers"] += len(C.NUM.findall(x["text"]))
        v = p.get("view") or {}
        pr = {"tag": v.get("tag"), "tier": v.get("tier"), "issues": [[lv, c] for lv, c, m in iss]}
        call = {"player": n, "tag": v.get("tag"), "tier": v.get("tier"), "window": v.get("window"), "rv": rv, "at": S["date"] + "T07:00:00Z"}
        start, end, note = TE.window_of(call, by, through)
        rr = TE.rng(v.get("tier"), max(rv, 2))
        if start and end >= start and rr:
            gp = sum(1 for r in by.get(n, []) if start <= r["date"] <= end)
            if gp >= TE.MIN_GP:
                W = cache.setdefault((start, end), TE.window_ranks(rows, start, end))
                q = W.get(n)
                if q:
                    d = TE.dist(q["rank"], rr)
                    res["measured"] += 1
                    res["grade_sum"] += TE.grade(d)
                    adj = ((sp["ctx"].get("rank") or {}).get("adjusted") or (sp["ctx"].get("rank") or {}).get("season"))
                    if adj:
                        db = TE.dist(q["rank"], TE.TIER[TE.band(adj)])
                        res["vs_adjusted"]["better" if d < db else "worse" if d > db else "same"] += 1
                    pr.update(rank=q["rank"], gp=gp, grade=TE.grade(d))
        res["players"][n] = pr
    res["grade"] = round(res["grade_sum"] / res["measured"], 2) if res["measured"] else None
    res["warn_per_take"] = round(res["warnings"] / res["n"], 2) if res["n"] else None
    for ax in ("style", "logic"):
        res[ax]["warn_per_take"] = round(res[ax]["warnings"] / res["n"], 2) if res["n"] else None
    res["words_avg"] = round(res["words"] / res["n"], 1) if res["n"] else None
    res["numbers_avg"] = round(res["numbers"] / res["n"], 1) if res["n"] else None
    return res


def cmd_check():
    """The replay's own check_takes step (same checks as production, on the lab output)."""
    snap, out = arg("--snap"), arg("--out")
    rows, by, through = realized(snap)
    X = score_out(snap, path(out), rows, by, through, {})
    for n, p in X["players"].items():
        for lv, code in p["issues"]:
            print(lv, n, code)
    print(f"{X['n']} oyuncu · HATA {X['errors']} · uyarı {X['warnings']}")
    sys.exit(1 if X["errors"] else 0)


def golden(strict=None, axis=None):
    """Checker vs Serhat: of the takes he rated ≤ 2, how many does the checker flag (any HATA); of those rated ≥ 4, how many does it
    wrongly flag. strict = rules version to apply (None = each take's own). axis = "style" / "logic": only that axis' checks, and only
    the low-rated takes whose complaint was on that axis (golden_takes.json → axis)."""
    G = load(GOLD, {}).get("takes") or []
    bad = [g for g in G if g["score"] <= 2 and (not axis or axis in (g.get("axis") or "").split("+"))]
    good = [g for g in G if g["score"] >= 4]
    flag = lambda g: any(lv == "HATA" and (not axis or C.AXIS.get(c) == axis)
                         for lv, c, m in C.check_take(g["player"], {"id": g["id"], "kind": g.get("kind", "review"), "at": g["at"],
                                                                     "rv": g.get("rv"), "text": g["text"]}, {}, {}, {}, strict=strict))
    caught = [g["player"] + " " + g["id"].split(":")[-1] for g in bad if flag(g)]
    false = [g["player"] + " " + g["id"].split(":")[-1] for g in good if flag(g)]
    bal = round(((len(caught) / len(bad) if bad else 1) + (1 - len(false) / len(good) if good else 1)) / 2, 3)
    return {"bad": len(bad), "caught": len(caught), "good": len(good), "false_alarm": len(false), "balanced": bal,
            "caught_list": caught, "false_list": false}


def cmd_golden():
    for ax in ("style", "logic"):
        g = golden(C.STRICT_V, ax)
        print(f"  {ax}: kötü notlu {g['bad']} yorumdan {g['caught']} yakalandı ({g['caught_list']}) · yanlış alarm {g['false_alarm']}/{g['good']}")
    for s in (None, C.STRICT_V):
        g = golden(s)
        print(f"kurallar {'yorumun kendi sürümü' if s is None else 'v' + str(s)}: kötü notlu {g['bad']} yorumdan {g['caught']} yakalandı · "
              f"iyi notlu {g['good']} yorumdan {g['false_alarm']} yanlış alarm {g['false_list']} · dengeli isabet {g['balanced']}")


def cmd_score():
    snap, ca, cb = arg("--snap"), arg("--control"), arg("--candidate")
    rows, by, through = realized(snap)
    cache = {}
    A = score_out(snap, path(ca), rows, by, through, cache)
    B = score_out(snap, path(cb), rows, by, through, cache) if cb else None
    gate = None
    if B:
        g0, g1 = golden(A["rules_v"]), golden(B["rules_v"])
        kind = change_kind()
        changed = sum(1 for n in B["players"] if (A["players"].get(n) or {}).get("tier") != B["players"][n]["tier"])
        wp = lambda X, ax: X[ax]["warn_per_take"] or 0
        checks = [("errors", B["errors"] == 0, f"HATA {B['errors']} (ifade {B['style']['errors']}, mantık {B['logic']['errors']})"),
                  ("style", wp(B, "style") <= wp(A, "style") * 1.1 + .1,
                   f"ifade uyarısı/yorum {wp(B, 'style')} (kontrol {wp(A, 'style')})"),
                  ("logic", wp(B, "logic") <= wp(A, "logic") * 1.1 + .1,
                   f"mantık uyarısı/yorum {wp(B, 'logic')} (kontrol {wp(A, 'logic')})")]
        # Noise floor (4 Kas): the same rules on the same data move ~40% of the tiers by themselves (v7 pilot vs baseline: 9 of 23).
        # With --replicate (the control rules run a second time) the floor is measured; otherwise NOISE is assumed.
        rep = arg("--replicate")
        if rep:
            R2 = score_out(snap, path(rep), rows, by, through, cache)
            floor = sum(1 for n in A["players"] if (R2["players"].get(n) or {}).get("tier") not in (None, A["players"][n]["tier"]))
            floor_txt = f"ölçülen gürültü {floor}/{A['n']} (kontrol iki kez)"
        else:
            floor = round(NOISE * B["n"])
            floor_txt = f"varsayılan gürültü %{round(100 * NOISE)}"
        if kind == {"ifade"}:      # a writing-only change must not move the calls more than the noise does
            checks.append(("tiers_stable", changed <= floor + max(2, round(.1 * B["n"])),
                           f"sadece [ifade] değişikliği: kademesi değişen {changed}/{B['n']}; {floor_txt} + %10 payı geçmemeli"))
        js = judge_scores(snap, path(ca), path(cb))
        checks.append(("logic_judge", (js["candidate"] >= js["control"] - .2) if js else None,
                       f"mantık denetçisi (kör, {js['model']}): aday {js['candidate']} · kontrol {js['control']} ({js['n']} oyuncu)" if js else
                       "mantık denetçisi çalışmadı (lab.py judge-pack)"))
        checks += [
                  ("golden", g1["balanced"] >= g0["balanced"],
                   f"altın set dengeli isabet {g1['balanced']} (kontrol {g0['balanced']}): yakalama {g1['caught']}/{g1['bad']}, yanlış alarm {g1['false_alarm']}/{g1['good']}")]
        ripe = min(A["measured"], B["measured"]) >= 8
        checks.append(("accuracy", (B["grade"] or 0) >= (A["grade"] or 0) - .15 if ripe else None,
                       f"not {B['grade']} (kontrol {A['grade']}, {B['measured']} oyuncu ölçüldü)" if ripe else
                       f"henüz ölçülemez ({B['measured']} oyuncu ≥ {TE.MIN_GP} maç); ~2 hafta sonra aynı anlık görüntüyle yeniden"))
        gate = {"kind": sorted(kind), "pass": all(c[1] is not False for c in checks), "checks": [{"k": k, "ok": ok, "text": t} for k, ok, t in checks],
                "tier_changes": changed}
    run = {"at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "snap": os.path.basename(path(snap)), "through": through,
           "note": arg("--note", ""), "control": A, "candidate": B, "gate": gate}
    R = load(RES, {"runs": []})
    R["runs"] = (R.get("runs") or []) + [run]
    os.makedirs(LAB, exist_ok=True)
    json.dump(R, open(RES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for X in (A, B):
        if X:
            print(f"v{X['rules_v']}: {X['n']} oyuncu · HATA {X['errors']} · uyarı {X['warnings']} ({X['warn_per_take']}/yorum) · "
                  f"ort. {X['words_avg']} kelime, {X['numbers_avg']} sayı · ölçülen {X['measured']} · not {X['grade']} · en sık {sorted(X['codes'].items(), key=lambda c: -c[1])[:4]}")
    if gate:
        for c in gate["checks"]:
            print(("✓" if c["ok"] else "–" if c["ok"] is None else "✗"), c["k"], c["text"])
        print("KAPI:", "GEÇTİ" if gate["pass"] else "KALDI", f"· kademesi değişen oyuncu {gate['tier_changes']}")
        sys.exit(0 if gate["pass"] else 2)


def judge_files(snap, a, b):
    base = os.path.basename(path(snap))[5:-5] + f"_{os.path.basename(a).rsplit('_', 1)[-1][:-5]}_{os.path.basename(b).rsplit('_', 1)[-1][:-5]}"
    return os.path.join(LAB, f"judge_pack_{base}.json"), os.path.join(LAB, f"judge_key_{base}.json"), os.path.join(LAB, f"judge_{base}.json")


def cmd_judge_pack():
    """Blind A/B pack for the logic judge (a separate model): per player the data (ctx) and two takes + views labelled X / Y at random.
    The key (which label is which version) is written to a separate file the judge must not read."""
    import random
    snap, a, b = arg("--snap"), path(arg("--control")), path(arg("--candidate"))
    S, A, B = load(path(snap), {}), load(a, {}), load(b, {})
    pack, key = {"date": S.get("date"), "teams": S.get("teams"), "players": {}}, {}
    rnd = random.Random(os.path.basename(a) + os.path.basename(b))
    for n, sp in (S.get("players") or {}).items():
        pa, pb = (A.get("players") or {}).get(n), (B.get("players") or {}).get(n)
        if not pa or not pb:
            continue
        flip = rnd.random() < .5
        x, y = (pb, pa) if flip else (pa, pb)
        key[n] = {"X": "candidate" if flip else "control", "Y": "control" if flip else "candidate"}
        pack["players"][n] = {"ctx": sp["ctx"], "X": {"view": x.get("view"), "text": x.get("text")}, "Y": {"view": y.get("view"), "text": y.get("text")}}
    fp, fk, fo = judge_files(snap, a, b)
    json.dump(pack, open(fp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(key, open(fk, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"""Mantık denetçisi (kör A/B). Sadece {fp} dosyasını oku ({os.path.basename(fk)} dosyasını OKUMA). Her oyuncu için X ve Y görüş + yorumunu,
o günkü veriye (ctx: sıralar, düzeltilmiş sıra, şans kalemleri, geçen sezonlar, dakikalar, varken/yokken dakika, takımın sakatları) göre
**sadece mantık** açısından 1–5 puanla; yazı güzelliği, uzunluk, üslup puana girmez. Bak: kademe veriyle tutarlı mı (düzeltilmiş sıra,
rol, geçmiş sezonlar), etiket ve dönem doğru mu (Rental ≥ 1 hafta, Stash ≥ 1 hafta, Below 150 etiketsiz), nedensellik kanıtlı mı
(with_without, pozisyon), dönüş yönü doğru mu, veride olmayan iddia var mı, oyuncunun asıl sorusuna cevap veriyor mu.
5 = savunulabilir ve kanıtlı, 3 = kabul edilebilir ama bir zayıf halka, 1 = veriyle çelişiyor.
Çıktı {fo}: {{"model": "<id>", "players": {{"<ad>": {{"X": {{"score": n, "why": "<tek cümle>"}}, "Y": {{"score": n, "why": "…"}}}}}}}}.
Commit yapma. Bitince X ve Y ortalamasını söyle.""")


def judge_scores(snap, a, b):
    fp, fk, fo = judge_files(snap, a, b)
    J, K = load(fo, {}), load(fk, {})
    out = {"control": [], "candidate": [], "model": J.get("model")}
    for n, j in (J.get("players") or {}).items():
        for lab_, who in (K.get(n) or {}).items():
            sc = (j.get(lab_) or {}).get("score")
            if isinstance(sc, (int, float)):
                out[who].append(sc)
    avg = lambda xs: round(sum(xs) / len(xs), 2) if xs else None
    return {"control": avg(out["control"]), "candidate": avg(out["candidate"]), "n": len(out["candidate"]), "model": out["model"]} if out["candidate"] else None


def change_kind():
    """[ifade] / [mantık] tags of the candidate's newest version-history line (both when untagged)."""
    try:
        t = open(CAND, encoding="utf-8").read().split("## Sürüm geçmişi", 1)[1]
        first = next(l for l in t.splitlines() if l.startswith("- v"))
    except Exception:
        return {"ifade", "mantık"}
    k = {x for x in ("ifade", "mantık") if f"[{x}]" in first}
    return k or {"ifade", "mantık"}


def cmd_promote():
    if not os.path.exists(CAND):
        sys.exit("aday yok: docs/claude_yorum_aday.md")
    old, new = rules_v(RULES), rules_v(CAND)
    if new <= old:
        sys.exit(f"aday sürümü ({new}) etkin sürümden ({old}) büyük olmalı")
    R = load(RES, {}).get("runs") or []
    ok = [r for r in R if r.get("gate") and r["gate"]["pass"] and (r.get("candidate") or {}).get("rules_v") == new]
    if not ok and "--force" not in sys.argv:
        sys.exit(f"v{new} için geçmiş bir kapı kararı yok (lab.py score); zorlamak için --force (Serhat onayıyla)")
    os.makedirs(ARCH, exist_ok=True)
    shutil.copy(RULES, os.path.join(ARCH, f"v{old}.md"))
    t = open(CAND, encoding="utf-8").read().replace(" (aday)", "")
    open(RULES, "w", encoding="utf-8").write(t)
    os.remove(CAND)
    print(f"v{new} etkin; v{old} → docs/kurallar/v{old}.md. events.py bir sonraki hatta bütün görüşleri v{new} ile yeniden ister (pilot önce).")


if __name__ == "__main__":
    {"list": cmd_list, "prompt": cmd_prompt, "check": cmd_check, "judge-pack": cmd_judge_pack, "score": cmd_score, "golden": cmd_golden, "promote": cmd_promote}.get(
        sys.argv[1] if len(sys.argv) > 1 else "list", cmd_list)()
