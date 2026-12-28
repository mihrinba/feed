"""K343 (Serhat 29 Ara 00:18, Diabaté: RotoWire "probable for Tuesday" at 19:34Z, ESPN's injury list still "Out" at 21:02Z): a player's newest
headline that upgrades him (probable / available / upgraded / cleared / will play) and is newer than his ESPN injury entry replaces the
entry's status and comment, so the projection, the matchup and whole games use it before ESPN's list catches up.
Reads raw/news.json and raw/espn_injuries.json, rewrites raw/espn_injuries.json; ESPN's own values stay in `espn` ({status, short, date})
and the entry gets `news_at`. A later ESPN report that changes the entry wins again (collectors/espn.py compares ESPN's own values).
Runs after collectors/news.py, before collectors/projections.py; never stops the pipeline."""
import json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import RAW  # noqa: E402

UP = re.compile(r"\b(probable|available|upgraded|cleared|will play|expected to play|good to go|set to return|will return)\b", re.I)
NOT = re.compile(r"\b(not expected to play|won't play|will not play|ruled out|doubtful|questionable|out for)\b", re.I)


def norm(s):
    s = unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", "", s).strip()


def apply(inj, news):
    """→ number of entries changed (in place)."""
    np = (news or {}).get("players") or {}
    byn = {norm(k): v for k, v in np.items()}
    n = 0
    for i in inj:
        if not isinstance(i, dict) or not i.get("name"):
            continue
        own = i.get("espn") or {"status": i.get("status", ""), "short": i.get("short", ""), "date": i.get("date", "")}
        if own.get("status") not in ("Out", "Day-To-Day") or (own.get("status") == "Day-To-Day" and UP.search(own.get("short") or "")):
            continue
        hs = sorted(np.get(i["name"]) or byn.get(norm(i["name"])) or [], key=lambda h: h.get("at") or "", reverse=True)
        if not hs:
            continue
        # ESPN's comment is usually one of the headlines: its time is that headline's; else the entry's date (end of day is not known → the date)
        same = next((h for h in hs if norm(h.get("t")) == norm(own.get("short"))), None)
        ref = (same or {}).get("at") or (own.get("date") or "") + "T23:59"
        top = hs[0]
        t = top.get("t") or ""
        if (top.get("at") or "") > ref and UP.search(t) and not NOT.search(t) and norm(t) != norm(own.get("short")):
            i["espn"] = own
            i["status"], i["short"], i["news_at"] = "Day-To-Day", t, top["at"]
            i["return"] = ""
            n += 1
        elif i.get("espn") and not ((top.get("at") or "") > ref and UP.search(t)):
            i["status"], i["short"] = own["status"], own["short"]      # the news no longer stands over ESPN
            i.pop("news_at", None); i.pop("espn", None)
    return n


def main():
    try:
        inj = json.load(open(os.path.join(RAW, "espn_injuries.json"), encoding="utf-8"))
        news = json.load(open(os.path.join(RAW, "news.json"), encoding="utf-8"))
    except Exception as e:
        print(f"inj_news: okunamadı ({e})"); return
    n = apply(inj, news)
    json.dump(inj, open(os.path.join(RAW, "espn_injuries.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"inj_news: {n} oyuncunun sakatlık durumu daha yeni haberle güncellendi")


if __name__ == "__main__":
    main()
