"""Gece ne oldu (K306 sabah raporu + F112 sitenin haber akışı; Serhat 15 Kas: "sabah raporunda gece önemli bir şey olmuş mu göremiyorum;
gece bir sakatlık olduysa appte de görmek istiyorum").

Tek kaynak, iki kullanıcı: sabah raporu `python3 lib/overnight.py --hours 14` çıktısıyla "Gece ne oldu" bloğunu yazar; site (build.py)
`important(hours=72)` ile League › Injuries akışını ve "Overnight" şeridini kurar.

Önemli sakatlık (lig geneli): (a) ESPN raporunda Out ve dönüş tarihi 7+ gün sonra, ya da (b) haber metninde kötü işaret
(MRI, kırık, yırtık, ameliyat, sedye / yardımla çıktı, maçın kalanında yok, haftalarca ...) — kesinleşmemiş olsa da.
Fırsat: aynı NBA takımında ligde sahipsiz oyuncular; önce görüşü bu oyuncunun yokluğuna bağlı olanlar (deps mate_out), sonra
bu sezon dakikası en yüksek olanlar. Her biri için görüş (tier / ros) ve etiket.
"""
import collections
import datetime as dt
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NBA = os.path.join(ROOT, "data", "nba", "2026-27")
LEAGUE = os.path.join(ROOT, "data", "league", "2026-27")

BAD = re.compile(r"\b(MRI|X-rays? (?:revealed|showed)|fracture[sd]?|broken|torn|tear|ACL|MCL|Achilles|meniscus|surgery|stretcher|carted|"
                 r"helped off|(?:won'?t|will not|did not|didn'?t) return|ruled out for the (?:rest|remainder)|indefinitely|"
                 r"(?:several|multiple|a few|\d+(?:-\d+)?|two|three|four|six|eight) (?:weeks|months)|re-?evaluated in|season-ending|"
                 r"high-ankle|grade [23]|dislocat\w+|concussion protocol)\b", re.I)
MINOR = re.compile(r"\b(soreness|sore|tightness|cramp\w*|illness|ill|personal|rest|load management|precaution\w*)\b", re.I)   # K449: an in-game exit with only these is not a bad sign
POS = re.compile(r"\b(cleared|no structural damage|negative|minor|precaution\w*|available)\b", re.I)


def _load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def _news(since):
    out = []
    for f in sorted(glob.glob(os.path.join(NBA, "news_log", "*.jsonl")))[-2:]:
        for line in open(f, encoding="utf-8"):
            try:
                x = json.loads(line)
            except Exception:
                continue
            if x.get("player") and (x.get("at") or "") >= since:
                out.append(x)
    return out


def context():
    S = (_load(os.path.join(NBA, "player_state.json"), {}) or {}).get("players") or {}
    R = _load(os.path.join(LEAGUE, "rosters.json"), {}) or {}
    owner = {}
    for t, ps in (R.get("teams") or {}).items():
        for p in ps:
            owner[p if isinstance(p, str) else p.get("name")] = t
    for t, ps in (R.get("il") or {}).items():
        for p in ps:
            owner[p if isinstance(p, str) else p.get("name")] = t
    team, mins = {}, collections.defaultdict(list)
    for line in open(os.path.join(NBA, "box.jsonl"), encoding="utf-8"):
        r = json.loads(line)
        team[r["name"]] = r["team"]
        if (r.get("min") or 0) > 0:
            mins[r["name"]].append(r["min"])
    INJ = {i["name"]: i for i in _load(os.path.join(NBA, "raw", "espn_injuries.json"), []) if isinstance(i, dict)}
    return S, owner, team, {n: sum(v[-5:]) / len(v[-5:]) for n, v in mins.items()}, INJ, R.get("my_team") or "Underwood"


def _view(S, n):
    v = S.get(n) or {}
    lab = None
    try:
        sys.path.insert(0, ROOT)
        from lib import tiers
        lab = tiers.label(v, v.get("rank_now")) if v else None
        lab = lab if isinstance(lab, str) else (lab or {}).get("label") if isinstance(lab, dict) else None
    except Exception:
        lab = None
    return {"tier": v.get("tier"), "ros": v.get("ros"), "label": lab}


def opportunities(n, S, owner, team, mpg, k=3, INJ=None):
    t = team.get(n)
    if not t:
        return []
    INJ = INJ or {}
    mates = [m for m in team if team[m] == t and m != n and m not in owner and (INJ.get(m) or {}).get("status") != "Out"]   # K448: an injured teammate (J. Williams, out to March) is no opportunity
    dep = [m for m in mates if any(isinstance(d, dict) and d.get("k") == "mate_out" and d.get("p") == n for d in (S.get(m) or {}).get("deps") or [])]
    rest = sorted((m for m in mates if m not in dep and mpg.get(m, 0) >= 12), key=lambda m: -mpg.get(m, 0))
    return [{"player": m, "mpg": round(mpg.get(m, 0)), "why": "his view depends on it" if m in dep else "next in minutes", **_view(S, m)}
            for m in (dep + rest)[:k]]


def important(hours=72, now=None, mine_too=True):
    """Önemli sakatlıklar ve kadromdaki durum haberleri, en yeni önce."""
    now = now or dt.datetime.now(dt.timezone.utc)
    since = (now - dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%S")
    S, owner, team, mpg, INJ, me = context()
    seen, out = set(), []
    for x in sorted(_news(since), key=lambda x: x["at"], reverse=True):
        n, t = x["player"], x.get("t") or ""
        last = re.sub(r"\s+(Jr\.?|Sr\.?|II|III|IV)$", "", n).split(" ")[-1]
        if "/story/" in (x.get("url") or "") or not re.search(r"\b" + re.escape(last) + r"\b", t, re.I):
            continue                       # K475 (Serhat 20 Kas 08:26, D. Murray): an ESPN story / a headline that does not name him is not his injury news
        i = INJ.get(n) or {}
        ret = i.get("return")
        long_out = i.get("status") == "Out" and ret and ret >= (now + dt.timedelta(days=7)).date().isoformat()
        bad = bool(BAD.search(t)) and not (POS.search(t) and not re.search(r"\b(MRI|fracture|torn|surgery)\b", t, re.I))
        if bad and MINOR.search(t) and not re.search(r"\b(MRI|X-rays?|fracture|torn|tear|surgery|stretcher|carted|helped off|weeks|months|re-?evaluated|indefinitely|concussion)\b", t, re.I):
            bad = False                    # K449 (Caruso / Topic, 19 Kas): "won't return due to hip soreness" — a short in-game exit, not a bad sign
        sv = S.get(n) or {}
        matters = bool(owner.get(n)) or (sv.get("rank_now") or 999) <= 150
        if not matters and mpg.get(n, 0) >= 24:
            # K703 (Serhat 26 Kas, Schröder): 24+ minutes alone is not enough — an unrostered player outside the Top 150 is listed only when
            # his absence opens something worth a pick-up (a teammate who gets a label: STREAM / WATCH / ROSTER …, or a Top 150 view)
            matters = any(o.get("label") or o.get("tier") not in (None, "", "150+") for o in opportunities(n, S, owner, team, mpg, INJ=INJ))
        if not matters and not (mine_too and owner.get(n) == me):
            continue                       # K448 (Serhat 19 Kas, Nikola Topic): League › Injuries only for players who matter (rostered, top 150 or 24+ min)
        if bad and ret and ret < (now + dt.timedelta(days=5)).date().isoformat():
            bad = False                    # ESPN already expects him back within a few days: not a long absence
        mine = owner.get(n) == me and re.search(r"\b(out|questionable|doubtful|probable|available|injur|left|sprain|strain|sore|ill)", t, re.I)
        if not (long_out or bad or (mine_too and mine)) or n in seen:
            continue
        seen.add(n)
        out.append({"player": n, "team": team.get(n), "owner": owner.get(n), "mine": owner.get(n) == me, "at": x["at"], "text": t,
                    "url": x.get("url") or "", "src": x.get("src") or "", "status": i.get("status"), "return": ret,
                    "sev": "long" if long_out else "bad-sign" if bad else "status",
                    "opp": opportunities(n, S, owner, team, mpg, INJ=INJ) if (long_out or bad) else []})
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=14)
    a = ap.parse_args()
    print(json.dumps(important(a.hours), ensure_ascii=False, indent=1))
