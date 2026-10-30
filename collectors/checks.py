"""Yahoo ↔ ESPN kontrolü (birikmeli liste). Her hafta için: Yahoo'nun takım toplamı (hafta dosyası; manuel ya da Yahoo API)
ile bizim ESPN box score'larından aynı kilitli ilk-10 ile hesapladığımız toplam karşılaştırılır.
  data/league/<sezon>/checks.json → {"items": [{id, week, team, cat, yahoo, espn, first_seen, last_seen, status, closed, note}]}
  status: open (fark duruyor) · resolved (sonradan eşitlendi: biri düzeltildi) · ignored (Serhat yoksay dedi)
Yoksayma: sitedeki Data status penceresinde 'Ignore' → GitHub'da "ignore check <id>" başlıklı issue açılır;
bu betik açık issue'ları okur, maddeyi ignored yapar ve issue'yu kapatır (GITHUB_TOKEN + GITHUB_REPOSITORY gerekir).
Karşılaştırılan haftalar: Yahoo toplamı olan (final) haftalar. Süren hafta Yahoo toplamı gelince eklenir."""
import datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, BOX  # noqa: E402
import league_source  # noqa: E402

OUT = os.path.join(LEAGUE, "checks.json")
CATS = ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov", "gp")
NAME = {"fg": "FG%", "ft": "FT%", "tpm": "3PT", "pts": "PTS", "reb": "REB", "ast": "AST", "stl": "ST", "blk": "BLK", "tov": "TO", "gp": "GP"}


def espn_totals(week, rows):
    out = {}
    for team, slots in (week.get("lineups") or {}).items():
        st = {s["player"] for s in slots if s.get("starter")}
        R = [r for r in rows if r["name"] in st and week["start"] <= r["date"] <= week["end"] and r.get("played")]
        t = {k: sum(r[k] for r in R) for k in ("fgm", "fga", "ftm", "fta", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")}
        out[team] = {"fg": t["fgm"] / t["fga"] if t["fga"] else 0, "ft": t["ftm"] / t["fta"] if t["fta"] else 0,
                     **{k: int(t[k]) for k in ("tpm", "pts", "reb", "ast", "stl", "blk", "tov")}, "gp": len(R)}
    return out


def same(c, y, e):
    if c in ("fg", "ft"):
        d = len(str(y).split(".")[1]) if "." in str(y) else 3        # Yahoo's own precision (.48 or .825)
        return round(e, d) == round(float(y), d)
    return int(round(float(y))) == int(e)


def fmt(c, v):
    return f"{float(v):.3f}".lstrip("0") if c in ("fg", "ft") else str(int(round(float(v))))


def ignores():
    """Open GitHub issues titled 'ignore check <id>' → {id: issue number}."""
    tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not tok or not repo:
        return {}, None
    import requests
    H = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}
    try:
        r = requests.get(f"https://api.github.com/repos/{repo}/issues?state=open&per_page=100", headers=H, timeout=20)
        r.raise_for_status()
    except Exception as e:
        print("issue'lar okunamadı:", e); return {}, None
    out = {}
    for i in r.json():
        t = (i.get("title") or "").strip().lower()
        if t.startswith("ignore check "):
            out[t[len("ignore check "):].strip()] = i["number"]

    def close(num, msg):
        try:
            requests.post(f"https://api.github.com/repos/{repo}/issues/{num}/comments", headers=H, json={"body": msg}, timeout=20)
            requests.patch(f"https://api.github.com/repos/{repo}/issues/{num}", headers=H, json={"state": "closed"}, timeout=20)
        except Exception as e:
            print("issue kapatılamadı:", num, e)
    return out, close


def main():
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    db = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"items": []}
    items = {x["id"]: x for x in db["items"]}
    rows = [json.loads(l) for l in open(BOX)] if os.path.exists(BOX) else []
    seen = set()
    for w in league_source.weeks()[0]:
        if not w.get("final") or not w.get("teams"):
            continue
        E = espn_totals(w, rows)
        for team, y in w["teams"].items():
            e = E.get(team)
            if not e:
                continue
            for c in CATS:
                if c not in y:
                    continue
                cid = f"W{w['week']}-{team}-{c}".replace(" ", "_")
                if same(c, y[c], e[c]):
                    continue
                seen.add(cid)
                it = items.get(cid)
                if not it:
                    items[cid] = it = {"id": cid, "week": w["week"], "team": team, "cat": NAME[c], "first_seen": now, "status": "open"}
                it.update({"yahoo": fmt(c, y[c]), "espn": fmt(c, e[c]), "last_seen": now})
                if it["status"] == "resolved":
                    it["status"], it["closed"] = "open", None            # came back
    for cid, it in items.items():                                     # no longer different → someone corrected it
        if it["status"] == "open" and cid not in seen:
            it.update(status="resolved", closed=now, note="values match now")
    ign, close = ignores()
    for cid, num in ign.items():
        it = items.get(cid)
        if it and it["status"] != "ignored":
            it.update(status="ignored", closed=now, note=f"ignored (issue #{num})")
        if close:
            close(num, f"Check `{cid}` marked as ignored." if it else f"No check `{cid}` found; closing.")
    db["items"] = sorted(items.values(), key=lambda x: (x["week"], x["team"], x["cat"]))
    db["updated"] = now
    json.dump(db, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"checks: {sum(1 for x in items.values() if x['status'] == 'open')} open, {len(items)} total")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:        # never break the pipeline
        print("checks failed:", e)
