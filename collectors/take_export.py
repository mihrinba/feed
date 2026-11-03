"""Yorum takip sayfası için dışa aktarım (yapay zekâ yok; Serhat 3 Kas: "her yorum ve etiketimiz, sonra ne yaptığı").

  data/nba/<sezon>/take_log.json   — şimdiye kadar yazılan BÜTÜN Claude yorumları (advice.json oyuncu başına 5 tutar; burada hepsi kalır)
                                     + yazıldığı andaki görüş (etiket, kademe, dönem; player_state.json'dan)
  reports/take_export.json         — sayfanın okuduğu dosya: son 60 günün yorumları + o günden beri oyuncunun maçları
                                     (maç sayısı, dakika, maç başı sıra, v) + kademe tuttu mu + çalıştırma maliyetleri (take_runs.json)
İlk çalıştırmada advice.json'un git geçmişinden geriye doğru doldurur (--backfill).
Sayfa: tools/take_tracker.html (claude.ai'de özel sayfa; puanlar orada saklanır). Hata olursa hattı durdurmaz."""
import datetime as dt, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "collectors"))
from seasons import NBA_SEASON, BOX, RAW, LEAGUE  # noqa: E402
from events import ranks, load, KEYS  # noqa: E402

ADV = os.path.join(NBA_SEASON, "advice.json")
STATE = os.path.join(NBA_SEASON, "player_state.json")
LOG = os.path.join(NBA_SEASON, "take_log.json")
RUNS = os.path.join(NBA_SEASON, "take_runs.json")
OUT = os.path.join(ROOT, "reports", "take_export.json")
TIER = {"Top 25": (1, 25), "Top 50": (26, 50), "Top 75": (51, 75), "Top 100": (76, 100), "Top 125": (101, 125),
        "Top 150": (126, 150), "Below 150": (151, 9999)}   # K55 (3 Kas): 7 kademe
TIER_V1 = {"Top 50": (1, 50), "Top 100": (51, 100), "Top 150": (101, 150), "Below 150": (151, 9999)}
DAYS, SLACK = 60, 15


def rng(tier, rv):
    """Aralık: v2+ görüş 7 kademe (K55), v1 eski 4 kademe."""
    T = TIER if (rv or 0) >= 2 else TIER_V1
    return T.get(tier)


def merge(log, adv):
    """Add / refresh takes from one advice.json version (same id rewritten → newest text, first `at` kept as `first_at`)."""
    tn = {x["id"]: x["text"] for v in (adv.get("teams") or {}).values() for x in v if x.get("id")}
    for n, L in (adv.get("players") or {}).items():
        for x in L:
            k = x.get("id")
            if not k:
                continue
            old = log.get(k)
            e = {"id": k, "player": n, "kind": x.get("kind", ""), "date": x.get("date", ""), "at": x.get("at", ""),
                 "text": x.get("text", ""), **({"rv": x["rv"]} if x.get("rv") else {}), **({"team_text": tn[x["group"]]} if x.get("group") in tn else {})}
            if old:
                e["first_at"] = old.get("first_at") or old.get("at")
                if old.get("view") and not x.get("at", "") > old.get("at", ""):
                    e["view"] = old["view"]
            log[k] = {**(old or {}), **e}


def backfill(log):
    shas = subprocess.run(["git", "-C", ROOT, "log", "--format=%H", "--reverse", "--", os.path.relpath(ADV, ROOT)],
                          capture_output=True, text=True).stdout.split()
    for h in shas:
        r = subprocess.run(["git", "-C", ROOT, "show", f"{h}:{os.path.relpath(ADV, ROOT)}"], capture_output=True, text=True)
        try:
            merge(log, json.loads(r.stdout))
        except Exception:
            pass


def view_at(st, at):
    """The view the take was written with: the newest of (current + history) not later than the take (+2 h)."""
    if not st:
        return None
    lim = (dt.datetime.fromisoformat(at.replace("Z", "+00:00")) + dt.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ") if at else "9"
    vs = sorted([st] + list(st.get("history") or []), key=lambda v: v.get("at", ""))
    ok = [v for v in vs if v.get("at", "") <= lim]
    v = ok[-1] if ok else None
    return {k: v.get(k) for k in ("tag", "tier", "window", "rank_now", "changes", "rv") if v and v.get(k) is not None} if v else None


def main():
    log = load(LOG, {}).get("takes") or {}
    if "--backfill" in sys.argv or not log:
        backfill(log)
    merge(log, load(ADV, {}))
    st = load(STATE, {}).get("players") or {}
    for k, e in log.items():
        if not e.get("view"):
            e["view"] = view_at(st.get(e["player"]), e.get("at", ""))
    json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "takes": log},
              open(LOG, "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    rows = [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if r.get("played")]
    last = max((r["date"] for r in rows), default="")
    lo = (dt.date.fromisoformat(last) - dt.timedelta(days=DAYS)).isoformat() if last else ""
    by = {}
    for r in rows:
        by.setdefault(r["name"], []).append(r)
    lg = load(os.path.join(LEAGUE, "rosters.json"), {})
    owner = {n: t for t, pl in (lg.get("teams") or {}).items() for n in pl}
    for t, pl in (lg.get("il") or {}).items():
        for n in pl:
            owner[n] = t
    ros = load(os.path.join(RAW, "espn_rosters.json"), {})
    cache, takes = {}, []
    for e in sorted(log.values(), key=lambda x: x.get("at", ""), reverse=True):
        if (e.get("date") or e.get("at", "")[:10]) < lo:
            continue
        d0 = e.get("date") or e.get("at", "")[:10]
        R = cache.setdefault(d0, ranks(rows, (dt.date.fromisoformat(d0) + dt.timedelta(days=1)).isoformat(), last) if last > d0 else {})
        g = [r for r in by.get(e["player"], []) if r["date"] > d0]
        q = R.get(e["player"])
        since = {"gp": len(g), "min": round(sum(r["min"] for r in g) / len(g), 1) if g else None,
                 **({k: round(sum(r[k] for r in g) / len(g), 1) for k in ("pts", "reb", "ast", "stl", "blk", "tpm", "tov")} if g else {}),
                 "fg": round(sum(r["fgm"] for r in g) / max(1, sum(r["fga"] for r in g)), 3) if g else None,
                 "ft": round(sum(r["ftm"] for r in g) / max(1, sum(r["fta"] for r in g)), 3) if g else None,
                 "rank": q["rank"] if q else None, "v": q["v"] if q else None,
                 "games": [[r["date"][5:], r["opp"], int(r["min"]), int(r["pts"]), int(r["reb"]), int(r["ast"])] for r in g[-8:]]}
        v = e.get("view") or {}
        hit, grade = None, None
        if rng(v.get("tier"), v.get("rv")) and q and len(g) >= 3:
            a, b = rng(v["tier"], v.get("rv"))
            off = 0 if a <= q["rank"] <= b else min(abs(q["rank"] - a), abs(q["rank"] - b))
            hit = off <= SLACK
            grade = 5 if off == 0 else 4 if off <= SLACK else 3 if off <= 30 else 2 if off <= 60 else 1   # Claude's own score: how far the rank landed from the tier
            if v.get("tag") == "Fade" and v.get("rank_now"):
                grade = 5 if q["rank"] > v["rank_now"] + 10 else 3 if q["rank"] > v["rank_now"] else 1      # Fade = the rank should fall
                hit = grade >= 3
        takes.append({**{k: e.get(k) for k in ("id", "player", "kind", "date", "at", "first_at", "text", "team_text", "rv")},
                      "nba": (ros.get(e["player"]) or {}).get("team", ""), "owner": owner.get(e["player"], "FA"),
                      "view": v or None, "since": since, "hit": hit, "grade": grade})
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "through": last, "takes": takes,
               "runs": (load(RUNS, {}).get("runs") or [])[-120:]}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("yorum dışa aktarım:", len(log), "yorum kayıtta ·", len(takes), "son", DAYS, "gün")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print("yorum dışa aktarım atlandı:", ex)
