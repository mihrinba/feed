"""K916 / K908 (Serhat 30 Ara): ESPN maç akışından oyuncu başına çeyrek dakikaları ve çeyrek başı skor farkı.

Çıktı data/nba/<sezon>/qmin.jsonl, maç başına bir satır:
  {"gid", "date", "teams": {abbr: {"home": bool}}, "margin": [her çeyreğin başında ev − deplasman],
   "p": {ad: {"team", "starter", "q": [Ç1, Ç2, Ç3, Ç4, UZ], "box": maç sonu dakikası}}}
Sahada kim var: oyuncunun çeyrekteki ilk olayı "oyuna girdi" değilse çeyreğe sahada başlamıştır; çeyrekte hiç olayı yoksa önceki
çeyreğin sonundaki durum sürer. Doğrulama: çeyrek toplamı ≈ box dakikası (log'da yazar).
Kullanım: python tools/ceyrek.py [--max N]   (zaten çekilmiş maçları atlar)
"""
import json, os, re, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from core import BOX, http_json  # noqa: E402

SITE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
OUT = os.path.join(os.path.dirname(BOX), "qmin.jsonl")


def secs(clock):
    s = str(clock or "0")
    if ":" in s:
        m, x = s.split(":", 1)
        return int(m) * 60 + float(x)
    try:
        return float(s)
    except ValueError:
        return 0.0


def parse(b):
    comp = ((b.get("header") or {}).get("competitions") or [{}])[0]
    side = {}
    for c in comp.get("competitors") or []:
        side[str((c.get("team") or {}).get("id"))] = c.get("homeAway")
    abbr, team_of, name, starter, box = {}, {}, {}, {}, {}
    for tb in (b.get("boxscore") or {}).get("players") or []:
        t = tb.get("team") or {}
        abbr[str(t.get("id"))] = t.get("abbreviation")
        st = (tb.get("statistics") or [{}])[0]
        lab = [x.upper() for x in (st.get("labels") or [])]
        for a in st.get("athletes") or []:
            aid = str((a.get("athlete") or {}).get("id"))
            team_of[aid] = str(t.get("id")); name[aid] = a["athlete"].get("displayName")
            starter[aid] = bool(a.get("starter"))
            s = a.get("stats") or []
            try:
                box[aid] = float(s[lab.index("MIN")]) if "MIN" in lab and s else 0.0
            except (ValueError, IndexError):
                box[aid] = 0.0
    plays = b.get("plays") or []
    nper = max([int((p.get("period") or {}).get("number") or 0) for p in plays] or [4])
    plen = lambda k: 720.0 if k <= 4 else 300.0  # noqa: E731
    mins = {a: [0.0] * nper for a in team_of}
    on = {a for a in team_of if starter[a]}
    margin, last = [], (0, 0)
    for k in range(1, nper + 1):
        pp = [p for p in plays if int((p.get("period") or {}).get("number") or 0) == k]
        margin.append(last[0] - last[1])
        first = {}
        for p in pp:
            typ = ((p.get("type") or {}).get("text") or "").lower()
            parts = [str(((x or {}).get("athlete") or {}).get("id")) for x in (p.get("participants") or [])]
            for j, a in enumerate(parts):
                if a in team_of and a not in first:
                    first[a] = "in" if ("substitution" in typ and j == 0) else "on"
        cur = {a for a in team_of if first.get(a) == "on"} | {a for a in on if a not in first}
        t0 = plen(k)
        for p in pp:
            t = secs((p.get("clock") or {}).get("displayValue"))
            typ = ((p.get("type") or {}).get("text") or "").lower()
            if "substitution" in typ:
                parts = [str(((x or {}).get("athlete") or {}).get("id")) for x in (p.get("participants") or [])]
                if len(parts) >= 2:
                    for a in cur:
                        mins[a][k - 1] += (t0 - t) / 60
                    t0 = t
                    cur.discard(parts[1]); cur.add(parts[0])
            try:
                last = (int(p.get("homeScore")), int(p.get("awayScore")))
            except (TypeError, ValueError):
                pass
        for a in cur:
            if a in mins:
                mins[a][k - 1] += t0 / 60
        on = cur
    out = {}
    for a in team_of:
        q = mins[a][:4] + [sum(mins[a][4:])]
        if box.get(a, 0) <= 0 and sum(q) < 0.5:
            continue
        out[name[a]] = {"team": abbr.get(team_of[a]), "home": side.get(team_of[a]) == "home", "starter": starter[a],
                        "q": [round(x, 2) for x in q], "box": box.get(a, 0)}
    return {"margin": margin[:4], "p": out}


def main():
    mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10 ** 6
    games = {}
    with open(BOX) as f:
        for l in f:
            r = json.loads(l)
            games.setdefault(r["gid"], r["date"])
    have = set()
    if os.path.exists(OUT):
        with open(OUT) as f:
            have = {json.loads(l)["gid"] for l in f if l.strip()}
    todo = [g for g in sorted(games, key=games.get) if g not in have][:mx]
    errs, n = [], 0
    with open(OUT, "a") as f:
        for g in todo:
            b = http_json(f"{SITE}/summary?event={g}")
            if not b:
                continue
            try:
                r = parse(b)
            except Exception as e:  # biçim beklenmedikse maçı atla, logla
                print("hata", g, e); continue
            d = [abs(sum(v["q"]) - v["box"]) for v in r["p"].values() if v["box"] > 0]
            errs += d; n += 1
            f.write(json.dumps({"gid": g, "date": games[g], **r}, ensure_ascii=False) + "\n")
            time.sleep(0.2)
    if errs:
        errs.sort()
        print(f"{n} maç · oyuncu {len(errs)} · |çeyrek toplamı − box| medyan {errs[len(errs)//2]:.2f} dk, "
              f"%90 {errs[int(len(errs)*.9)]:.2f}, >3 dk {sum(e > 3 for e in errs)}")


if __name__ == "__main__":
    main()
