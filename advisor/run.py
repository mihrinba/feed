#!/usr/bin/env python3
"""MihriNBA sabah hattı:  toplayıcılar → oyuncu tablosu → sinyaller → karar → çıktı.

Genişletme noktaları:
  - yeni veri kaynağı  : collectors/<kaynak>.py, burada çağır, Context'e ekle (model.build)
  - yeni sinyal        : advisor/signals/<sinyal>.py (compute(ctx) -> {key: [Evidence]}), signals/__init__.py REGISTRY
  - strateji/eşikler   : advisor/strategy.json (sadece Underwood) · lig ayarları: data/league/<sezon>/settings.json
  - Yahoo: herkese açık sayfalar (collectors/yahoo_pages.py → rosters.json); Yahoo API 18 Ara'da silindi
"""
import datetime as dt, os, sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
for _p in (_HERE, os.path.join(_ROOT, "lib"), _ROOT):      # advisor/, lib/ (core), kök (collectors)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from core import HIST, LEAGUE, Calendar, load_json, save_json   # noqa: E402
import model, decide, render             # noqa: E402
from collectors import espn, dan         # noqa: E402
import signals                           # noqa: E402


def snapshot_diff(today, inj, dn, write=True):
    """Bugünkü sakatlık listesi ve Dan board'unu kaydet; bir önceki günle karşılaştır → yeni/değişen kayıtlar.
    write=False (kuru çalıştırma): kayıt dosyasına yazmaz."""
    import glob
    snap_dir = os.path.join(HIST, "snapshots")
    os.makedirs(snap_dir, exist_ok=True)
    cur = {"injuries": {i["name"]: i["status"] + " | " + (i["short"] or "")[:80] for i in inj},
           "dan": {b["name"]: b["category"] for b in (dn or {}).get("board", [])}, "radar": []}
    prev_files = sorted(f for f in glob.glob(os.path.join(snap_dir, "*.json")) if os.path.basename(f) < f"{today}.json")
    prev = load_json(prev_files[-1], {}) if prev_files else {}
    # Günün İLK çalışmasının kaydı korunur: aynı gün sonraki çalışmalar (öğlen, elle tetikleme) onu ezerse gün içinde
    # çıkan haber ertesi sabah "değişiklik yok" görünür (28 Eki: Jackson Jr. MCL ve Edwards ameliyat haberleri kayboldu).
    tf = os.path.join(snap_dir, f"{today}.json")
    old = load_json(tf, {}) if os.path.exists(tf) else {}
    if old.get("injuries") is not None:
        cur = {**cur, "injuries": old["injuries"], "dan": old.get("dan", cur["dan"]), "radar": old.get("radar", [])}
    if write:
        save_json(tf, cur)
    live = {i["name"]: i["status"] + " | " + (i["short"] or "")[:80] for i in inj}
    pi, pd = prev.get("injuries", {}), prev.get("dan", {})
    today_file = os.path.join(snap_dir, f"{today}.json")
    return {"since": os.path.basename(prev_files[-1])[:10] if prev_files else None,
            "prev_radar": prev.get("radar", []), "today_file": today_file,
            "inj_new": [n for n in live if n not in pi],
            "inj_changed": [n for n in live if n in pi and pi[n].split(" | ")[0] != live[n].split(" | ")[0]],
            "inj_updated": [n for n in live if n in pi and pi[n] != live[n]],        # durum aynı, haber metni değişti (teşhis, süre)
            "inj_cleared": [n for n in pi if n not in live],
            "dan_new": [n for n in cur["dan"] if n not in pd],
            "dan_moved": [n for n in cur["dan"] if n in pd and pd[n] != cur["dan"][n]],
            "dan_removed": [n for n in pd if n not in cur["dan"]]}


def lineup_week(cal, ams_day):
    """Lineup Pazartesi (ABD maçları başlayınca) kilitlenir: Pazartesi sabahı kurulacak lineup BU haftanın,
    Salı–Pazar arası ise gelecek haftanın."""
    w = max(1, cal.week_of(ams_day))
    # K577 (Serhat 22 Kas 20:16): every Monday locks a lineup, also the second Monday of a two-week matchup (W7 7 Dec, W17 22 Feb):
    # that Monday's lineup is this matchup's second half; Tuesday–Sunday the next lock's week
    if ams_day.weekday() == 0:
        return w
    nm = ams_day + dt.timedelta(days=(7 - ams_day.weekday()) % 7 or 7)
    return max(1, cal.week_of(nm))


def offline_inputs(cal, today, far):
    """Kuru çalıştırma (--offline): ağ yok, hiçbir veri dosyasına yazılmaz; son hat çalışmasının önbellekleri okunur
    (takvim önbelleği, box.jsonl, raw/ altındaki ESPN ve Dan dosyaları)."""
    import json
    from core import BOX, RAW
    cache = load_json(os.path.join(RAW, "espn_schedule_cache.json"), {})
    games, d = [], cal.season_start
    while d <= far:
        games += [dict(e, date=d.isoformat()) for e in cache.get(d.strftime("%Y%m%d"), [])]
        d += dt.timedelta(days=1)
    box = [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()] if os.path.exists(BOX) else []
    return (games, box, load_json(os.path.join(RAW, "espn_injuries.json"), []), load_json(os.path.join(RAW, "espn_rosters.json"), {}),
            load_json(os.path.join(RAW, "espn_ownership.json"), {}), load_json(os.path.join(RAW, "dan.json"), {}))


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="MihriNBA sabah taslağı")
    ap.add_argument("--offline", action="store_true", help="kuru çalıştırma: ağ yok, veri dosyalarına yazmaz (önbellekleri okur)")
    ap.add_argument("--now", help="rapor anı (UTC, ISO; ör. 2026-11-09T07:00:00Z) — kuru çalıştırmada eski bir sabahı yeniden üretmek için")
    ap.add_argument("--out", help="çıktı klasörü (varsayılan reports/)")
    args = ap.parse_args(argv)
    # lig ayarları (Yahoo'dan gelecek) + kaynaklar + sadece bana özel strateji → tek sözlük
    cfg = {**load_json(os.path.join(LEAGUE, "settings.json")), "sources": load_json("collectors/sources.json"),
           **load_json("advisor/strategy.json")}
    # 14 Kas (rapor hatası: H5'in rakibi boştu): rakipler takvimden; strategy.json'daki elle liste yalnız takvimde olmayan hafta için
    _me = cfg.get("my_team")
    for _w, _x in ((load_json(os.path.join(LEAGUE, "schedule.json")) or {}).get("weeks") or {}).items():
        for _a, _b in _x.get("matchups") or []:
            if _me in (_a, _b):
                cfg.setdefault("opponents", {})[str(_w)] = _b if _a == _me else _a
    ros = load_json(os.path.join(LEAGUE, "rosters.json"))
    cal = Calendar.from_settings(cfg)   # K575: Yahoo'nun iki haftalık eşleşmeleri (long_weeks)
    now = dt.datetime.fromisoformat(args.now.replace("Z", "+00:00")) if args.now else dt.datetime.now(dt.timezone.utc)
    today = (now - dt.timedelta(hours=5)).date()          # ABD doğu tarihi
    cur_w = max(1, cal.week_of(today))
    notes = []

    _sch = load_json(os.path.join(LEAGUE, "schedule.json")).get("weeks") or {}
    _last = max([int(k) for k in _sch] + [cur_w + 2])
    # F134 (Serhat 18 Kas): NBA › Schedule shows the whole season — the fantasy playoffs (settings.json → playoff_weeks) and the NBA's last week (W25, 5–11 Apr 2027)
    _far = max([_last, 25] + [int(x) for x in (cfg.get("playoff_weeks") or [])])
    if args.offline:
        games, box, inj, rost, own, dn = offline_inputs(cal, today, cal.week_range(_last)[1])
        n_new = 0
        notes.append("kuru çalıştırma (önbellekten, veri dosyalarına yazılmadı)")
    else:
        games = espn.schedule(cal, today, cal.week_range(cur_w + 2)[1], far=cal.week_range(_far)[1])   # the whole season's games per team (Matchups' later weeks)
        box, n_new = espn.boxscores(games)
        inj = espn.injuries()
        rost = espn.team_rosters()
        own = espn.ownership(cal.season_start.year + 1)
        if not own:
            notes.append("ESPN sahiplik trendi alınamadı")
        try:
            dn = dan.fetch(cfg)
        except Exception as e:
            dn = {}; notes.append(f"Dan'in tablosu okunamadı: {e}")

    # sahiplik = aktif kadro + IL (29 Eki: IL'deki Holmgren "boşta" sanılıp aday listesine girdi)
    owned = {t: list(ps) + [p for p in (ros.get("il") or {}).get(t, []) if p not in ps] for t, ps in ros["teams"].items()}
    ctx = model.build(cfg, cal, today, owned, games, box, inj, rost, own, dn, ros.get("positions"))
    from zoneinfo import ZoneInfo
    report_day = now.astimezone(ZoneInfo("Europe/Amsterdam")).date()   # rapor günü: dünkü RAPORLA karşılaştır
    ctx.diff = snapshot_diff(report_day, inj, dn, write=not args.offline)
    ctx.lineup_week = lineup_week(cal, report_day)
    ctx.now = now                                      # rapor anı (kuru çalıştırmada --now)
    ctx.report_day = report_day
    ctx.il = ros.get("il", {})
    # F15: Claude'un görüş arşivi (tavsiye motorunun ana girdisi) + yaş (etiketteki genç STASH şartı, OD27)
    from core import NBA_SEASON
    ctx.views = (load_json(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players") or {}
    ctx.ages = {n: v.get("age") for n, v in (rost or {}).items() if isinstance(v, dict) and v.get("age")}
    if not ctx.views:
        notes.append("görüş arşivi (player_state.json) okunamadı: aday havuzu boş")
    # haftanın KİLİTLİ lineup'ları (skor sadece ilk 10'dan): eşleşme durumu bunlarla hesaplanır
    try:
        from league_source import weeks as _weeks
        _ws, _ = _weeks()
        _w = next((w for w in _ws if w.get("week") == ctx.cur_week), None)
        ctx.week_lineups = {t: [s["player"] for s in sl if s.get("starter")] for t, sl in ((_w or {}).get("lineups") or {}).items()}
    except Exception as e:
        ctx.week_lineups = {}; ctx.notes.append(f"kilitli lineup okunamadı: {e}")
    ctx.league = load_json(os.path.join(LEAGUE, "settings.json"))
    ctx.notes += notes
    stale = (now.date() - dt.date.fromisoformat(ros["updated"])).days
    if stale > 4:
        ctx.notes.append(f"kadro listesi {stale} gün önce güncellendi")
    sig = signals.run_all(ctx)
    D = decide.decide(ctx, sig)
    import checks
    try:
        D["checks"] = checks.run(ctx, D, sig)
    except Exception as e:
        D["checks"] = [{"code": "hata", "text": f"kontrol çalışmadı: {e}", "bad": [str(e)]}]
    for c in D["checks"]:
        if c["bad"]:
            print(f"::warning title=Rapor kontrolü ({c['code']})::{c['text']}: {', '.join(c['bad'])}")
    out = render.write(ctx, D, sig, now, out_dir=args.out)
    if not args.offline:
        snap = load_json(ctx.diff["today_file"], {})
        snap["radar"] = {r["p"]["name"]: (r["p"]["rows"][-1]["date"] if r["p"]["rows"] else None) for r in D["radar"]}
        save_json(ctx.diff["today_file"], snap)
    print(out)
    print(f"[{n_new} yeni box satırı, {len(ctx.players)} oyuncu, {len(own)} sahiplik kaydı, "
          f"Dan board {len(dn.get('board', []))}]")


if __name__ == "__main__":
    main()
