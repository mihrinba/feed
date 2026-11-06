"""Oyuncu haberleri (deneme): ligdeki kadrolarda olan oyuncular için son haber BAŞLIKLARI.
Sadece başlık + tarih + kaynağa link saklanır; haber metni saklanmaz ve sitede gösterilmez (telif).
Kaynaklar:
  espn  — ESPN fantasy haber akışı (oyuncu başına, resmi olmayan açık uç)
  rw    — RotoWire NBA RSS (genel akış; başlıktaki oyuncu adıyla eşleşir)
Çıktı: data/nba/<sezon>/raw/news.json = {"updated": ISO, "sources": {ad: {"ok": bool, "n": int, "err": str}},
        "players": {oyuncu: [{"t": başlık, "at": ISO, "src": "espn"|"rw", "url": link}]}}  (oyuncu başına en yeni 3)
Hata olursa eski dosya kalır; hattı durdurmaz."""
import datetime as dt, json, os, re, sys, time, unicodedata
import xml.etree.ElementTree as ET

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, RAW  # noqa: E402

OUT = os.path.join(RAW, "news.json")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
     "Accept": "application/json, text/xml, */*"}
ESPN_NEWS = "https://site.api.espn.com/apis/fantasy/v2/games/fba/news/players?playerId={}&limit=10"
RW_RSS = "https://www.rotowire.com/rss/news.php?sport=NBA"
KEEP = 3
BOXRE = re.compile(r"\(\d+-\d+ FG|\d+ points?\b.*\b(rebounds?|assists?|FG)\b|\bstat line\b", re.I)
MAX_AGE_DAYS = 21


def norm(s):
    s = unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z ]", "", s).strip()


def rostered():
    """League rosters + every player Claude covers (player_state.json: rosters + the best free agents, ~280; 4 Kas: waiver needs FA news)."""
    r = json.load(open(os.path.join(LEAGUE, "rosters.json"), encoding="utf-8"))
    names = {n for pl in r["teams"].values() for n in pl}
    names |= {n for pl in (r.get("il") or {}).values() for n in pl}
    try:
        names |= set((json.load(open(os.path.join(os.path.dirname(RAW), "player_state.json"), encoding="utf-8")).get("players") or {}))
    except Exception:
        pass
    try:   # 4 Kas (Serhat: Aldama, Butler): players who ranked inside the top 175 in the last two seasons, even without games now
        import datetime as _dt
        cr = json.load(open(os.path.join(os.path.dirname(os.path.dirname(RAW)), "career_ranks.json"), encoding="utf-8"))
        y0 = str(_dt.date.today().year - 2)
        names |= {n for n, s in cr.items() if any(((v or {}).get("rank") or 999) <= 175 for y, v in s.items() if y >= y0)}
    except Exception:
        pass
    return sorted(names)


def iso(s):
    """ESPN ISO / RSS RFC 822 → ISO (UTC)."""
    for f in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ", "%a, %d %b %Y %H:%M:%S %z", "%a, %d %b %Y %H:%M:%S %Z"):
        try:
            d = dt.datetime.strptime(s.strip(), f)
            if not d.tzinfo:
                d = d.replace(tzinfo=dt.timezone.utc)
            return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        except Exception:
            pass
    return ""


def espn(names, ids):
    out, n, err = {}, 0, ""
    for name in names:
        pid = ids.get(name)
        if not pid:
            continue
        try:
            r = requests.get(ESPN_NEWS.format(pid), headers=H, timeout=15)
            r.raise_for_status()
            feed = (r.json() or {}).get("feed") or []
        except Exception as e:
            err = str(e)[:160]
            continue
        for it in feed:
            t = (it.get("headline") or "").strip()
            if not t or BOXRE.search(t):      # box-score recaps: the game log already has them
                continue
            url = (((it.get("links") or {}).get("web") or {}).get("href")) or ""
            ty = str(it.get("type") or "")
            if ty.lower() in ("media", "video") or "/video/" in url:      # highlight clips, not news
                continue
            out.setdefault(name, []).append({"t": t, "at": iso(it.get("published") or it.get("lastModified") or ""), "src": "espn", "url": url, "ty": ty})
            n += 1
        time.sleep(0.15)
    return out, {"ok": n > 0, "n": n, "err": err}


def rotowire(names):
    out, n = {}, 0
    try:
        r = requests.get(RW_RSS, headers=H, timeout=20)
        r.raise_for_status()
        root = ET.fromstring(r.content)
    except Exception as e:
        return out, {"ok": False, "n": 0, "err": str(e)[:160]}
    full = {norm(x): x for x in names}
    for item in root.iter("item"):
        t = (item.findtext("title") or "").strip()
        nt = norm(t)
        hit = next((full[k] for k in full if k and (nt.startswith(k + " ") or f" {k} " in f" {nt} ")), None)
        if not hit:
            continue
        out.setdefault(hit, []).append({"t": t, "at": iso(item.findtext("pubDate") or ""), "src": "rw", "url": (item.findtext("link") or "").strip()})
        n += 1
    return out, {"ok": n > 0, "n": n, "err": ""}


def fresh(minutes):
    """Actions dakikası (Serhat 6 Kas): haberler son `minutes` dakikada çekildiyse tekrar çekilmez (adım ~100 sn; yorum push'larıyla günde ~12 hat çalışıyor)."""
    try:
        up = dt.datetime.fromisoformat(json.load(open(OUT, encoding="utf-8")).get("updated", "").replace("Z", "+00:00"))
    except (OSError, ValueError, AttributeError):
        return None
    if up.tzinfo is None:
        up = up.replace(tzinfo=dt.timezone.utc)
    return up if (dt.datetime.now(dt.timezone.utc) - up).total_seconds() < minutes * 60 else None


def main():
    gap = int(os.environ.get("NEWS_MIN_AGE_MIN", "0") or 0)
    if gap and fresh(gap):
        print(f"haberler son {gap} dk içinde çekilmiş ({fresh(gap).isoformat()}); atlandı")
        return
    names = rostered()
    p = os.path.join(RAW, "espn_rosters.json")
    nba = json.load(open(p)) if os.path.exists(p) else {}
    ids = {k: str(v["id"]) for k, v in nba.items() if v.get("id")}
    srcs, merged = {}, {}
    for key, fn in (("espn", lambda: espn(names, ids)), ("rw", lambda: rotowire(names))):
        try:
            got, info = fn()
        except Exception as e:
            got, info = {}, {"ok": False, "n": 0, "err": str(e)[:160]}
        srcs[key] = info
        for k, v in got.items():
            merged.setdefault(k, []).extend(v)
    cut = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=MAX_AGE_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    players = {}
    for k, v in merged.items():
        seen, keep = set(), []
        for it in sorted(v, key=lambda x: x["at"], reverse=True):
            if it["at"] and it["at"] < cut:
                continue
            sig = norm(it["t"])[:60]
            if sig in seen:
                continue
            seen.add(sig); keep.append(it)
        if keep:
            players[k] = keep[:KEEP]
    print("haberler:", json.dumps(srcs), "oyuncu:", len(players), "/", len(names))
    if not any(s["ok"] for s in srcs.values()):
        print("hiçbir kaynak cevap vermedi; eski dosya kalıyor"); return
    json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "sources": srcs, "players": players},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 4 Kas: every new headline is kept for the season (headline + date + link only) → news_log/YYYY-MM.jsonl, so a player's news history
    # survives even when no take is written (player file, season arc, next year's draft). Claude reads the last ones in ctx.news_log.
    log_dir = os.path.join(os.path.dirname(RAW), "news_log")
    os.makedirs(log_dir, exist_ok=True)
    seen = set()
    for f in sorted(os.listdir(log_dir)):
        for l in open(os.path.join(log_dir, f), encoding="utf-8"):
            try:
                x = json.loads(l); seen.add((x["player"], norm(x["t"])[:60]))
            except Exception:
                pass
    new = [{"player": k, "t": it["t"], "at": it["at"], "src": it["src"], "url": it.get("url", "")}
           for k, v in merged.items() for it in v if it.get("at") and it["at"] >= cut and (k, norm(it["t"])[:60]) not in seen]
    uniq = {}
    for x in sorted(new, key=lambda x: x["at"]):
        uniq.setdefault((x["player"], norm(x["t"])[:60]), x)
    by_m = {}
    for x in uniq.values():
        by_m.setdefault(x["at"][:7], []).append(x)
    for m, xs in by_m.items():
        with open(os.path.join(log_dir, f"{m}.jsonl"), "a", encoding="utf-8") as fh:
            for x in xs:
                fh.write(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n")
    print("haber günlüğü:", len(uniq), "yeni başlık")


if __name__ == "__main__":
    main()
