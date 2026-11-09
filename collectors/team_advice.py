"""Takım başına al / bırak önerisi (yapay zekâ yok; 4 Kas, Serhat: "her oyuncunun yorumu var, onu bilerek her takıma al-sat").

Kişisel katmanın ilk denemesi (docs/yorum_sistemi.md §10). Tarafsız görüşlerin (player_state.json: etiket / kademe / dönem / upside)
üstüne kurulur; görüşleri değiştirmez. Sadece Take Tracker'da (özel) görünür; site okumaz (G12).

Kural (F15 / K237, 9 Kas: lib/view_value.week_value; advisor ile aynı):
  - Değer = oynayacağı haftanın kademesi (v11): ROS; tarihli dönem o haftayı kapsıyorsa dönem; sakat ve dönüşü o haftadan sonra → 150+.
  - Bırakılabilecekler: CORE (ROS Top 60+) ve STASH hariç en zayıflar. Alınabilecekler: en az bir kademe iyi; spekülatif = bırakılan 150+
    iken yukarı senaryosu ROS'undan ve bırakılandan 2+ kademe iyi.
Eski kural (v10 ve öncesi, tarih için):
  - Bir oyuncunun "gelecek hafta değeri" = kademe sırası (Top 25 = 0 … Below 150 = 6); Stash / Rental dönemine göre:
    Stash dönüşü gelecek haftadan sonraysa o hafta Below 150 sayılır; Rental dönemi gelecek hafta bitmeden sona eriyorsa bir kademe aşağı.
  - Bırakılabilecekler: kadrodaki en zayıf gelecek-hafta değerleri (Stash'te yüksek kademe hariç: o tutulur).
  - Alınabilecekler: boştakiler (lig kadrosunda olmayan, görüşü olan), gelecek-hafta değeri bırakılandan en az 1 kademe iyi;
    Radar sadece upside'ı bırakılandan 2+ kademe iyiyse ("spekülatif").
  - Radar'ın kademesi sayılmaz (kanıt az); sadece upside'ı 2+ kademe iyiyse spekülatif. Aynı kazançta Lock önce, Fade sonra.
  - Takım başına en çok 3 öneri, en büyük kazanç önce; bir boştaki birden çok takıma önerilebilir (herkesin gördüğü havuz).
Çıktı: reports/team_advice.json (panel) + data/nba/<sezon>/team_advice/YYYY-MM.jsonl (önerilerin geçmişi; sonradan ölçülür, Y14)."""
import datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "collectors"))
from seasons import NBA_SEASON, LEAGUE  # noqa: E402
import tiers as TR  # noqa: E402
import view_value as VV  # noqa: E402

OUT = os.path.join(ROOT, "reports", "team_advice.json")
LOG = os.path.join(NBA_SEASON, "team_advice")
MAX_PER_TEAM = 3


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


VIEW_KEYS = ("rv", "ros", "ros_range", "tier", "now_range", "window", "window_end", "role", "scenarios", "return", "at", "tag", "upside", "upside_p")


def week_value(v, today, side="add"):
    """Tier index (v11 scale, lower = better) for the week an add made today plays, and a short reason.
    F15 / K237 (9 Kas): lib/view_value.week_value (ros_range, dated window, role out + return, scenarios) — the same rule the advisor uses.
    Before: legacy tag / upside fields that v11 views never write, so the speculative add was silently never produced."""
    w = VV.week_value(v, today)
    if not w:
        return 6, "no view", None
    return w["wv"], w["why"], w


def _row(n, v, today, side):
    wv, why, w = week_value(v, today, side)
    v = v or {}
    r = {"player": n, "wv": wv, "why": why, **{k: v[k] for k in VIEW_KEYS if v.get(k) not in (None, "", [])},
         "up": (w or {}).get("up"), "ros_i": (w or {}).get("ros", 6)}
    try:
        r["label"] = TR.label(v, v.get("rank_now"), 10) if (v.get("rv") or 0) >= TR.V11 else None
    except Exception:
        r["label"] = None
    return r


def main():
    st = load(os.path.join(NBA_SEASON, "player_state.json"), {}).get("players") or {}
    lg = load(os.path.join(LEAGUE, "rosters.json"), {})
    teams = lg.get("teams") or {}
    owned = {n for pl in teams.values() for n in pl} | {n for pl in (lg.get("il") or {}).values() for n in pl}
    today = dt.date.today()
    fa = [_row(n, v, today, "add") for n, v in st.items() if n not in owned]
    out = {}
    for team, pl in teams.items():
        roster = []
        for n in pl:
            r = _row(n, st.get(n), today, "drop")
            r["keep"] = r["ros_i"] <= TR.ORDER.index("Top 60") or "STASH" in TR.label_parts(r.get("label"))   # CORE / STASH: hold
            roster.append(r)
        drops = sorted([r for r in roster if not r["keep"]], key=lambda r: (-r["wv"], -r["ros_i"]))[:4]
        sug, used = [], set()
        for d in drops:
            best = None
            for f in fa:
                if f["player"] in used or (f.get("role") == "out" and f["wv"] == 6):
                    continue
                gain = d["wv"] - f["wv"]
                # K237: speculative = an up scenario 2+ tiers better than his own ROS and than the (150+) drop
                spec = f["up"] is not None and d["wv"] == 6 and f["ros_i"] - f["up"] >= 2 and d["wv"] - f["up"] >= 2
                if gain >= 1 or spec:
                    score = (gain if gain >= 1 else .5) - .1 * f["ros_i"]      # same gain: the better rest of season first
                    if not best or score > best[0]:
                        best = (score, f, spec and gain < 1)
            if best:
                used.add(best[1]["player"])
                sug.append({"add": best[1], "drop": d, "gain": max(0, d["wv"] - best[1]["wv"]), "speculative": best[2]})
        sug.sort(key=lambda s: -s["gain"])
        out[team] = {"roster": sorted(roster, key=lambda r: r["wv"]), "suggestions": sug[:MAX_PER_TEAM]}
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"updated": now, "date": today.isoformat(), "my_team": lg.get("my_team"), "teams": out}, open(OUT, "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    # history: one line per (team, add, drop) per day, for evaluation later
    os.makedirs(LOG, exist_ok=True)
    f = os.path.join(LOG, today.strftime("%Y-%m") + ".jsonl")
    seen = set()
    if os.path.exists(f):
        for l in open(f, encoding="utf-8"):
            try:
                x = json.loads(l)
                seen.add((x["date"], x["team"], x["add"], x["drop"]))
            except Exception:
                pass
    with open(f, "a", encoding="utf-8") as fh:
        for team, o in out.items():
            for s in o["suggestions"]:
                k = (today.isoformat(), team, s["add"]["player"], s["drop"]["player"])
                if k not in seen:
                    fh.write(json.dumps({"date": k[0], "team": team, "add": k[2], "drop": k[3], "add_tier": s["add"].get("tier"), "drop_tier": s["drop"].get("tier"),
                                         "gain": s["gain"], "speculative": s["speculative"]}, ensure_ascii=False) + "\n")
    print("takım önerileri:", sum(len(o["suggestions"]) for o in out.values()), "öneri,", len(out), "takım")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print("takım önerileri atlandı:", ex)
