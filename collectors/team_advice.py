"""Takım başına al / bırak önerisi (yapay zekâ yok; 4 Kas, Serhat: "her oyuncunun yorumu var, onu bilerek her takıma al-sat").

Kişisel katmanın ilk denemesi (docs/yorum_sistemi.md §10). Tarafsız görüşlerin (player_state.json: etiket / kademe / dönem / upside)
üstüne kurulur; görüşleri değiştirmez. Sadece Take Tracker'da (özel) görünür; site okumaz (G12).

Kural (açık ve ölçülebilir):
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
from events import window_date  # noqa: E402

ORDER = ["Top 25", "Top 50", "Top 75", "Top 100", "Top 125", "Top 150", "Below 150"]
OUT = os.path.join(ROOT, "reports", "team_advice.json")
LOG = os.path.join(NBA_SEASON, "team_advice")
MAX_PER_TEAM = 3


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def week_value(v, today, side="add"):
    """Tier index for next fantasy week (lower = better) and a short reason."""
    if not v:
        return 6, "no view"
    t = v.get("tier")
    rv = v.get("rv") or 8
    if v.get("role") == "out" and not t:
        t = v.get("ros")                # v9: an injured player has no "now"; his value is from the return on
    i = TR.idx(t, rv) if TR.is_tier(t) else 6
    tag, w = TR.legacy_tag(v), v.get("window") or ""
    if rv >= 9 and v.get("role") == "own" and v.get("upside_p") in ("mid", "high") and side == "add" and TR.is_tier(v.get("upside")):
        return min(i, TR.idx(v["upside"], 9) + 1), f"upside {v['upside']} ({v['upside_p']}): {v.get('upside_if') or ''}"[:80]
    nm = today + dt.timedelta(days=(7 - today.weekday()) % 7 or 7)
    d = window_date(w, today)
    if tag == "Stash":
        if d and d > nm + dt.timedelta(days=3):
            return 6, f"out until {d:%b %d}"
        return i, "back for next week" if d else "return unclear"
    if tag == "Rental" and d and d < nm + dt.timedelta(days=4):
        return min(6, i + 1), f"role ends ~{d:%b %d}"
    if tag == "Radar":                 # Radar = evidence still thin: as an add only the upside counts (speculative);
        return (6, "radar") if side == "add" else (min(i, 5), "radar: hold while it plays out")   # on a roster it is not a drop by default
    if tag is None and t is None:
        return 6, "no tier"
    return i, ""


def main():
    st = load(os.path.join(NBA_SEASON, "player_state.json"), {}).get("players") or {}
    lg = load(os.path.join(LEAGUE, "rosters.json"), {})
    teams = lg.get("teams") or {}
    il = lg.get("il") or {}
    owned = {n for pl in teams.values() for n in pl} | {n for pl in il.values() for n in pl}
    today = dt.date.today()
    fa = []
    for n, v in st.items():
        if n in owned:
            continue
        wv, why = week_value(v, today)
        up = TR.idx(v["upside"], v.get("rv") or 8) if TR.is_tier(v.get("upside")) else None
        fa.append({"player": n, "wv": wv, "why": why, "tag": TR.legacy_tag(v) if v.get("rv", 0) < 9 else None, "tier": v.get("tier"), "ros": v.get("ros"),
                   "role": v.get("role"), "window": v.get("window"), "upside": v.get("upside"), "upside_p": v.get("upside_p"), "up": up})
    out = {}
    for team, pl in teams.items():
        roster = []
        for n in pl:
            v = st.get(n)
            wv, why = week_value(v, today, "drop")
            vt = (v or {}).get("tier") or (v or {}).get("ros")
            keep = TR.legacy_tag(v) == "Stash" and (TR.idx(vt, (v or {}).get("rv") or 8) if TR.is_tier(vt) else 6) <= 3   # injured good player: hold
            roster.append({"player": n, "wv": wv, "why": why, "tag": (v or {}).get("tag"), "tier": (v or {}).get("tier"), "ros": (v or {}).get("ros"),
                           "role": (v or {}).get("role"), "window": (v or {}).get("window"), "keep": keep})
        drops = sorted([r for r in roster if not r["keep"]], key=lambda r: -r["wv"])[:4]
        sug, used = [], set()
        for d in drops:
            best = None
            for f in fa:
                if f["player"] in used:
                    continue
                gain = d["wv"] - f["wv"]
                spec = (f["tag"] == "Radar" or f.get("upside_p") in ("mid", "high")) and f["up"] is not None and d["wv"] == 6 and d["wv"] - f["up"] >= 2   # only for a real drop (Below 150)
                if gain >= 1 or spec:
                    score = (gain if gain >= 1 else .5) + {"Lock": .2, "Fade": -.3}.get(f["tag"], 0)   # same gain: a held role beats a fading one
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
                    fh.write(json.dumps({"date": k[0], "team": team, "add": k[2], "drop": k[3], "add_tier": s["add"]["tier"], "drop_tier": s["drop"]["tier"],
                                         "gain": s["gain"], "speculative": s["speculative"]}, ensure_ascii=False) + "\n")
    print("takım önerileri:", sum(len(o["suggestions"]) for o in out.values()), "öneri,", len(out), "takım")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print("takım önerileri atlandı:", ex)
