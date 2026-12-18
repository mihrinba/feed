"""Draft fiyatları (oyuncu başına) → data/league/<sezon>/draft.json.

GÜNLÜK ÇEKİLMEZ. Draft sonuçları sezon boyunca değişmez; bu yüzden hat.yml bu dosyayı hiç çalıştırmaz.
Sıra (ilk bulunan kazanır, site/build.py `load()` ile okur):
  1. data/league/<sezon>/draft.json          — el ile ya da `fetch` ile yazılmış, güncel sezonun gerçek sonuçları
  2. data/league/<geçen sezon>/draft.json — YEDEK: geçen yılın fiyatları; siteye "'25 $" diye işaretli gider

Komutlar (elle, gerektiğinde):
  python collectors/draft.py fetch   — Yahoo draftresults → data/league/<sezon>/draft.json (Yahoo bağlantısı gerekir; sezonda en çok 1 kez)
  python collectors/draft.py csv F   — "oyuncu,fiyat[,takım]" CSV'den yaz (Sheets SATILANLAR sekmesi)
  python collectors/draft.py status
Yahoo tarafına (yahoo_feed.py) dokunmaz; sadece onun Y / access_token yardımcılarını okur.
"""
import csv, datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, PREV_LEAGUE, NBA, NBA_SEASON, PREV_NBA, RAW, BOX, SEASON  # noqa: E402  sezon klasörleri
CUR = os.path.join(LEAGUE, "draft.json")
FALLBACK = os.path.join(PREV_LEAGUE, "draft.json")
SEASON = "2026-27"
sys.path.insert(0, os.path.join(ROOT, "lib"))
from core import norm  # noqa: E402


def load():
    """→ {'season', 'fallback': bool, 'prices': {norm(name): price}} ya da None."""
    for path, fb in ((CUR, False), (FALLBACK, True)):
        if os.path.exists(path):
            d = json.load(open(path, encoding="utf-8"))
            pl = [p for p in d.get("players", []) if p.get("price") is not None]
            return {"season": d.get("season", ""), "fallback": fb, "raw": pl,
                    "prices": {norm(p["name"]): p["price"] for p in pl}}
    return None


def _write(players, source):
    out = {"season": SEASON, "source": source, "fetched": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "players": players}
    json.dump(out, open(CUR, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(players)} oyuncu yazıldı → {os.path.relpath(CUR, ROOT)} ({source})")


def cmd_csv(path):
    rows = []
    for r in csv.reader(open(path, encoding="utf-8")):
        if len(r) >= 2 and r[1].strip().replace("$", "").strip().isdigit():
            rows.append({"name": r[0].strip(), "price": int(r[1].strip().replace("$", "")), "team": r[2].strip() if len(r) > 2 else ""})
    _write(rows, "csv")


def cmd_fetch():
    """Yahoo draftresults. Bağlı değilsek hata verir ve mevcut dosyaya dokunmaz (yedek devam eder)."""
    if os.path.exists(CUR) and "--force" not in sys.argv:
        sys.exit("draft.json zaten var; sezonda bir kez çekilir. Yenilemek için --force.")
    sys.exit("Yahoo API 18 Ara 2026'da kaldırıldı (yahoo_feed.py silindi); draft verisi elle girilir.")
    import yahoo_feed as yf  # noqa: F401 (ulaşılmaz)
    y = yf.Y(yf.access_token())
    game = yf.flat(y.get("game/nba")["game"])
    lk = f"{game['game_key']}.l.{yf.LEAGUE_ID}"
    dr = y.get(f"league/{lk}/draftresults")["league"][1]["draft_results"]
    picks = [yf.flat(p) if not isinstance(p, dict) else p for p in yf.items(dr, "draft_result")]
    cost = {p["player_key"]: int(p.get("cost") or 0) for p in picks if p.get("player_key")}
    keys = list(cost)
    rows = []
    for i in range(0, len(keys), 25):
        chunk = ",".join(keys[i:i + 25])
        pl = y.get(f"players;player_keys={chunk}")["players"]
        for p in yf.items(pl, "player"):
            row = yf.player_row(p)
            rows.append({"name": row["name"], "price": cost.get(row["player_key"], 0), "nba": row["team"]})
    _write(rows, "yahoo")


def cmd_status():
    d = load()
    print("kaynak yok" if not d else f"{d['season']} · {'YEDEK (2025)' if d['fallback'] else 'güncel'} · {len(d['prices'])} oyuncu")


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"fetch": cmd_fetch, "status": cmd_status}.get(c, lambda: cmd_csv(sys.argv[2]) if c == "csv" else sys.exit(__doc__))()
