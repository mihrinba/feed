"""Ekran görüntüsü kaynağı: Serhat'ın Yahoo ekran görüntülerinden elle yazılan metni haftalık JSON'a çevirir.

    python3 collectors/manual.py data/league/<sezon>/sources/manual/raw/W1_....txt --week 1 [--final] [--snapshot "2026-10-25T01:13+02:00"]

Ham metin biçimi (raw/*.txt): her takım için
    [Takım] FG% FT% 3PTM PTS REB AST ST BLK TO SKOR | gp N
    G A. Reaves LAL ; G T. Herro MIL ; ... ; BN ... ; IL ...
ve en sonda   MATCHUPS: A-B ; C-D ; ...
Kısaltılmış isimler (A. Reaves) ESPN kadrolarından ve rosters.json'dan tam ada çevrilir; çevrilemeyen olursa hata verir.
Çıktı: data/league/<sezon>/sources/manual/weeks/W<n>.json  (site ve araçlar bunu okur)
"""
import argparse, glob, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, PREV_LEAGUE, NBA, NBA_SEASON, PREV_NBA, RAW, BOX, SEASON  # noqa: E402  sezon klasörleri
OUT = os.path.join(LEAGUE, "sources", "manual", "weeks")
KEYS = ["fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov"]


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", "", s.replace("-", " ")).strip()


def candidates():
    names = {}
    p = os.path.join(RAW, "espn_rosters.json")
    for n, v in (json.load(open(p)) if os.path.exists(p) else {}).items():
        names[n] = v.get("team", "")
    for pl in json.load(open(os.path.join(LEAGUE, "rosters.json")))["teams"].values():
        for n in pl:
            names.setdefault(n, "")
    # K905 (iyileştirme turu / denetim 29 Ara): a past week's raw text names a player today's ESPN rosters may lack (D. DeRozan on a day his
    # trade was in transit) — everyone in this season's box scores and the saved week lineups is a candidate too (their last team)
    try:
        bx = BOX
        for ln in open(bx, encoding="utf-8"):
            r = json.loads(ln)
            if r.get("name") and r["name"] not in names:
                names[r["name"]] = r.get("team", "")
    except OSError:
        pass
    for p in glob.glob(os.path.join(LEAGUE, "sources", "manual", "weeks", "W*.json")):
        for sl in (json.load(open(p, encoding="utf-8")).get("lineups") or {}).values():
            for x in sl:
                names.setdefault(x.get("player") or "", x.get("team") or "")
    names.pop("", None)
    return names


def resolve(short, team, cands, mine=()):
    """'A. Reaves' + 'LAL' → 'Austin Reaves'. Birden fazla aday varsa o fantezi takımın kadrosundaki (rosters.json) tercih edilir."""
    m = re.match(r"^(\w)\.\s*(.+)$", short.strip())
    if not m:
        return short
    ini, last = m.group(1).lower(), norm(m.group(2))
    hits = [n for n in cands if norm(n).startswith(ini) and norm(n).split(" ", 1)[-1] == last]
    if len(hits) > 1:
        same = [n for n in hits if cands[n] == team]
        hits = same or hits
    if len(hits) != 1:
        # soyadı tek kelimeden fazlaysa (Gilgeous-Alexander, Murray-Boyles) ya da son ek (Jr., III)
        hits2 = [n for n in cands if norm(n).startswith(ini) and norm(n).endswith(last)]
        same = [n for n in hits2 if cands[n] == team]
        hits = same or hits2 if len(hits) != 1 else hits
    if len(hits) > 1:
        own = [n for n in hits if n in mine]
        hits = own or hits
    return hits[0] if len(hits) == 1 else None


ROS = json.load(open(os.path.join(LEAGUE, "rosters.json")))["teams"]
# players a team already had in a saved week lineup also count as "its own" (a later drop must not break re-parsing that week)
import glob as _glob
for _p in _glob.glob(os.path.join(LEAGUE, "sources", "manual", "weeks", "W*.json")):
    for _t, _sl in (json.load(open(_p, encoding="utf-8")).get("lineups") or {}).items():
        ROS.setdefault(_t, [])
        ROS[_t] = ROS[_t] + [s["player"] for s in _sl if s["player"] not in ROS[_t]]


inactive = []


def parse(txt, cands):
    teams, lineups, matchups, errs = {}, {}, [], []
    inactive.clear()
    cur = None
    for line in txt.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("INACTIVE:"):          # Yahoo NA / suspended: their games are not counted as remaining
            inactive.extend(x.strip() for x in line[9:].split(";") if x.strip())
            continue
        if line.startswith("MATCHUPS:"):
            matchups = [[x.strip() for x in m.split("-", 1)] for m in line[9:].split(";") if m.strip()]
            continue
        m = re.match(r"^\[(.+?)\]\s+(.+?)\s*(?:\|\s*gp\s+(\d+))?$", line)
        if m:
            cur = m.group(1)
            v = m.group(2).split()
            row = {k: (float(x) if k in ("fg", "ft") else int(x)) for k, x in zip(KEYS, v[:9])}
            row["gp"] = int(m.group(3)) if m.group(3) else None
            teams[cur] = row
            teams[cur]["_score"] = int(v[9]) if len(v) > 9 else None
            continue
        slots = []
        for item in line.split(";"):
            mm = re.match(r"^\s*(G|F|C|Util|BN|IL)\s+(.+?)\s+([A-Z]{2,4})\s*$", item)
            if not mm:
                errs.append(f"{cur}: anlaşılmadı → {item!r}"); continue
            pos, short, nba = mm.groups()
            full = resolve(short, nba, cands, ROS.get(cur, []))
            if not full:
                errs.append(f"{cur}: isim bulunamadı → {short} ({nba})"); full = short
            slots.append({"pos": pos, "player": full, "nba": nba, "starter": pos not in ("BN", "IL")})
        lineups[cur] = slots
    return teams, lineups, matchups, errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("--week", type=int, required=True)
    ap.add_argument("--final", action="store_true"); ap.add_argument("--snapshot", default="")
    ap.add_argument("--start", default=""); ap.add_argument("--end", default="")
    a = ap.parse_args()
    settings = json.load(open(os.path.join(LEAGUE, "settings.json")))
    teams, lineups, matchups, errs = parse(open(a.raw, encoding="utf-8").read(), candidates())
    # skor kontrolü: ekrandaki kategori skoru ile bizim hesabımız aynı mı
    sys.path.insert(0, os.path.join(ROOT, "site"))
    import haram
    for x, y in matchups:
        w, l, d = haram.compare(teams[x], teams[y])
        if teams[x]["_score"] is not None and (w, l) != (teams[x]["_score"], teams[y]["_score"]):
            errs.append(f"skor tutmuyor: {x} {w}-{l} (ekranda {teams[x]['_score']}-{teams[y]['_score']}) vs {y}")
    if errs:
        print("HATALAR:\n  " + "\n  ".join(errs)); sys.exit(1)
    for t in teams.values():
        t.pop("_score", None)
    start = a.start or (settings["season_start"] if a.week == 1 else "")
    end = a.end or (settings["week1_end"] if a.week == 1 else "")
    os.makedirs(OUT, exist_ok=True)
    out = {"week": a.week, "start": start, "end": end, "final": a.final, "source": "manual",
           "snapshot": a.snapshot, "teams": teams, "matchups": matchups, "lineups": lineups, "inactive": list(inactive)}
    p = os.path.join(OUT, f"W{a.week}.json")
    json.dump(out, open(p, "w"), ensure_ascii=False, indent=1)
    print(f"{p}: {len(teams)} takım, {len(matchups)} eşleşme, skorlar ekranla aynı")


if __name__ == "__main__":
    main()
