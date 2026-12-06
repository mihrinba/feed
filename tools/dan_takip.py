"""Dan karşılaştırması takip (Serhat 15 Kas): ayrıştığımız oyuncularda 2 hafta sonra kim haklı çıktı.

  python3 tools/dan_takip.py snapshot   # reports/karsilastirma/takip/<tarih>_dan_youtube.json (görüşlerin donmuş kopyası)
  python3 tools/dan_takip.py eval [dosya] [--through YYYY-MM-DD]   # hüküm tablosu (markdown) stdout'a

Ölçüm (take_eval ile aynı yöntem): pencerede 9-cat maç başı sıra (events.ranks, %40 maç süzgeci). Her iddia bir sıra aralığıdır;
gerçekleşen sıra hangi aralığa daha yakınsa o taraf haklı (aynı uzaklık → berabere; < 4 maç → ölçülemez).
Pencere: yazıldığı günden bugüne; "from_mate_back" iddialarında takım arkadaşının ilk maçından sonra; "from_return"da oyuncunun ilk maçından."""
import datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "lib"), os.path.join(ROOT, "collectors")]
from seasons import NBA_SEASON, BOX  # noqa: E402
from events import ranks  # noqa: E402
import tiers  # noqa: E402

DIR = os.path.join(ROOT, "reports", "karsilastirma", "takip")
B = lambda t: list(tiers.bounds(t, 12))

# Dan (YouTube Friday recap, 14 Kas; 13 Kas maçları) ile ayrıştığımız oyuncular. Dan tarafı kendi cümlemizle.
CLAIMS = [
    ("Norman Powell", "kotumser", "Wilson yokken Top 40 kullanımı/değeri", [1, 40], None, "Wilson yokken (~13 Ara'ya kadar)"),
    ("Saddiq Bey", "kotumser", "Kısa vadede çok iyi (Murphy ve Murray yokken)", [1, 75], None, "kısa vade"),
    ("Franz Wagner", "kotumser", "'Point Franz' Banchero dönünce de sürer; sıra ~30'larda kalır", [1, 35], "Paolo Banchero", "Banchero döndükten sonra"),
    ("Ivica Zubac", "kotumser", "29-30 dk ile ~75-80. sıra pivot", [61, 90], None, "ROS"),
    ("Yves Missi", "kotumser", "Dönünce Top 100 pivot", [61, 100], "@self", "döndükten sonra"),
    ("Alex Caruso", "kotumser", "24-25 dk alırsa eklenir (≈Top 100)", [61, 100], None, "dakika şartlı"),
    ("Tari Eason", "kotumser", "~Top 100", [61, 100], None, "ROS"),
    ("Derrick Jones Jr.", "kotumser", "#81, tutulur", [61, 100], None, "ROS"),
    ("Meleek Thomas", "iyimser", "Tek gecelik / streamer, kadro değeri yok", [151, 9999], None, "ROS"),
    ("Mikal Bridges", "iyimser", "Waiver seviyesi, umursamıyor", [151, 9999], None, "ROS"),
    ("Andrew Wiggins", "iyimser", "Bir şey yapmıyor, waiver", [151, 9999], None, "ROS"),
    ("Julian Champagnie", "iyimser", "Vassell döndü, yedeğe düşer, değeri gider", [151, 9999], None, "ROS"),
]
# 6 Ara (Serhat 03:29 "değiştirmeyelim kalsın bakarız kim haklı sonra"; KR-58 aynı kaldı): Dan 5 Ara "Add, Drop or Hold" ile ayrıştıklarımız
CLAIMS_1206 = [
    ("Khaman Maluach", "kotumser", "Al: 26 dk ile ilk 5, 25+ dk'da Top 90 (FT %77, FG ~%60)", [61, 100], None, "ROS"),
    ("Duncan Robinson", "iyimser", "Bırak: üçlük uzmanı, ~27 dk tavan, geçen yıl 27 dk'da #191", [151, 9999], None, "ROS"),
    ("Brayden Burries", "iyimser", "6-8 hafta sürer, şimdilik tutulmaz", [151, 9999], None, "ROS"),
    ("Isaiah Joe", "kotumser", "Cade ve Duren dönünce üçlük uzmanı, 24 dk'da ~130-150", [101, 150], "Cade Cunningham", "Cunningham döndükten sonra"),
    ("Neemias Queta", "kotumser", "Savunma istatistiği / FT / top kaybı döner, bir dönem ~Top 80", [61, 100], None, "ROS"),
]
SETS = {"2026-11-15": dict(claims=None, eval_on="2026-11-29", start="2026-11-14", source="dan_youtube (Friday recap, 14 Kas; 13 Kas maçları)",
                           report="reports/karsilastirma/2026-11-15.md", rv=12),
        "2026-12-06": dict(claims=CLAIMS_1206, eval_on="2026-12-20", start="2026-12-05", source="dan_youtube (Add, Drop or Hold, 5 Ara)",
                           report="reports/karsilastirma/2026-12-05-dan.md", rv=13)}
FACTS = [("Dejounte Murray", "Takas olana kadar evine gönderildi; başka takımda iyi olur (buy low)",
          "Bizde yok (haberlerde 'ankle, out' + takas isteği; dönüş ~20 Kas). Kontrol: 29 Kas'a kadar NOP'ta oynadı mı, takas oldu mu?")]
KEEP = ("tier", "ros", "ros_range", "now_range", "window", "window_end", "role", "rank_now", "now_why", "outlook", "change_why",
        "scenarios", "deps", "proj", "return", "rv", "at")


def our_range(v, after_window=False):
    """Ölçülen pencereye uyan bizim aralık: dönemli görüşte pencere içi `tier`; takım arkadaşı dönünce ölçülüyorsa `ros`
    (Franz: Banchero dönünce iki kademe düşer = ROS Top 60)."""
    if after_window and v.get("ros"):
        return v["ros"], B(v["ros"])
    return v.get("tier"), B(v["tier"]) if v.get("tier") in ("Top 20", "Top 35", "Top 60", "Top 100", "Top 150", "150+") else None


def snapshot(key="2026-11-15"):
    if key != "2026-11-15":
        return snapshot_set(key)
    st = json.load(open(os.path.join(NBA_SEASON, "player_state.json"), encoding="utf-8"))
    P = st["players"]
    head = os.popen(f"git -C {ROOT} rev-parse HEAD").read().strip()
    out = {"created": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "eval_on": "2026-11-29", "measure_start": "2026-11-14", "source": "dan_youtube (Friday recap, 14 Kas; 13 Kas maçları)",
           "comparison_report": "reports/karsilastirma/2026-11-15.md",
           "logic": {"rule_version": 12, "doc": "docs/claude_yorum.md",
                     "notes": ["v12 (9 Kas)", "v12.1 (9 Kas akşam, OD35)", "v12-P (13 Kas, outlook + deps, KR-19)",
                               "F102 (13 Kas, projeksiyon v2)", "14 Kas akşam toplu yeniden yazım (309 görüş)",
                               "15 Kas gece: Powell dönemli kademe düzeltmesi (Top 60 Wilson yokken), K300 açık"],
                     "commit": head, "player_state_updated": st.get("updated")},
           "players": []}
    for name, side, dan, rng, start, scope in CLAIMS:
        v = P.get(name, {})
        cur = {k: v.get(k) for k in KEEP if k in v}
        prev = (v.get("history") or [{}])[0]
        t, r = our_range(v, bool(start) and start != "@self")
        out["players"].append({"player": name, "we_are": side, "dan": dan, "dan_range": rng, "scope": scope,
                               "measure_from": start, "ours_tier": t, "ours_range": r, "ours_ros": v.get("ros"),
                               "ours_comment_at": v.get("at"), "ours_view": cur, "ours_previous_view": prev})
    out["facts"] = [{"player": p, "dan": d, "check": c} for p, d, c in FACTS]
    os.makedirs(DIR, exist_ok=True)
    f = os.path.join(DIR, "2026-11-15_dan_youtube.json")
    json.dump(out, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f)


def snapshot_set(key):
    """Later comparisons (SETS): same file shape, no FACTS."""
    S_ = SETS[key]
    st = json.load(open(os.path.join(NBA_SEASON, "player_state.json"), encoding="utf-8"))
    P = st["players"]
    head = os.popen(f"git -C {ROOT} rev-parse HEAD").read().strip()
    out = {"created": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "eval_on": S_["eval_on"], "measure_start": S_["start"],
           "source": S_["source"], "comparison_report": S_["report"],
           "logic": {"rule_version": S_["rv"], "doc": "docs/claude_yorum.md", "notes": [], "commit": head, "player_state_updated": st.get("updated")},
           "players": [], "facts": []}
    for name, side, dan, rng, start, scope in S_["claims"]:
        v = P.get(name, {})
        t, r = our_range(v, bool(start) and start != "@self")
        out["players"].append({"player": name, "we_are": side, "dan": dan, "dan_range": rng, "scope": scope, "measure_from": start,
                               "ours_tier": t, "ours_range": r, "ours_ros": v.get("ros"), "ours_comment_at": v.get("at"),
                               "ours_view": {k: v.get(k) for k in KEEP if k in v}, "ours_previous_view": (v.get("history") or [{}])[0]})
    os.makedirs(DIR, exist_ok=True)
    f = os.path.join(DIR, f"{key}_dan_youtube.json")
    json.dump(out, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f)


def dist(x, r):
    return 0 if r[0] <= x <= r[1] else min(abs(x - r[0]), abs(x - r[1]))


def evaluate(f, through):
    S = json.load(open(f, encoding="utf-8"))
    rows = [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()]
    d0 = S.get("measure_start", S["created"][:10])
    first = lambda n: min([r["date"] for r in rows if r["name"] == n and r.get("played") and r["date"] >= d0] or ["9999"])
    print(f"# Dan takibi · {S['source']} · ölçüm {d0} → {through}\n")
    print(f"Mantık: kural v{S['logic']['rule_version']}, commit {S['logic']['commit'][:7]}, görüşler {S['logic']['player_state_updated']}\n")
    print("| Oyuncu | Dan | Biz | Pencere | Maç | Dk | Gerçek sıra | Haklı |\n|---|---|---|---|---|---|---|---|")
    score = {"Dan": 0, "Biz": 0, "berabere": 0, "ölçülemez": 0}
    for p in S["players"]:
        n = p["player"]
        lo = d0
        if p["measure_from"] == "@self":
            lo = first(n)
        elif p["measure_from"]:
            lo = first(p["measure_from"])
        if lo == "9999":
            w, res = "başlamadı", "ölçülemez"
            gp = mn = rk = "-"
        else:
            R = ranks(rows, lo, through)
            mx = max([q["gp"] for q in R.values()] or [0])
            ok = sorted([k for k, q in R.items() if q["gp"] >= max(1, round(.4 * mx))], key=lambda k: -R[k]["v"])
            q = R.get(n, {})
            gp = q.get("gp", 0)
            mins = [r["min"] for r in rows if r["name"] == n and lo <= r["date"] <= through and r.get("played")]
            mn = round(sum(mins) / len(mins), 1) if mins else "-"
            rk = ok.index(n) + 1 if n in ok else ("pool dışı" if gp else "-")
            w = f"{lo} →"
            if gp < 4:
                res = "ölçülemez"
            else:
                x = rk if isinstance(rk, int) else 999
                dd, db = dist(x, p["dan_range"]), dist(x, p["ours_range"] or [0, 0])
                res = "Dan" if dd < db else "Biz" if db < dd else "berabere"
        score[res] += 1
        print(f"| {n} | {p['dan']} | {p['ours_tier']} (ROS {p['ours_ros']}) | {w} | {gp} | {mn} | {rk} | **{res}** |")
    print(f"\n**Skor:** Biz {score['Biz']} · Dan {score['Dan']} · berabere {score['berabere']} · ölçülemez {score['ölçülemez']}\n")
    for x in S.get("facts", []):
        tm = sorted({(r["team"]) for r in rows if r["name"] == x["player"] and r["date"] >= d0 and r.get("played")})
        gp = sum(1 for r in rows if r["name"] == x["player"] and r["date"] >= d0 and r.get("played"))
        print(f"- **{x['player']}** — Dan: {x['dan']}. Box: {d0} sonrası {gp} maç, takım(lar): {', '.join(tm) or 'yok'}. {x['check']}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "snapshot":
        snapshot(a[1] if len(a) > 1 else "2026-11-15")
    else:
        th = a[a.index("--through") + 1] if "--through" in a else dt.date.today().isoformat()
        fs = [x for x in a[1:] if x.endswith(".json")] or [os.path.join(DIR, "2026-11-15_dan_youtube.json")]
        evaluate(fs[0], th)
