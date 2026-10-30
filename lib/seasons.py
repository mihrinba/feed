"""Sezon klasörleri — tek yer. Her sezon kendi klasöründe; biten sezona bir daha dokunulmaz.
  data/season.json                    {"current": "2026-27"}   (yeni sezon: klasörleri ekle, bunu değiştir)
  data/league/<sezon>/                ligin o sezonu: settings, rosters, transactions, schedule, draft, source + sources/<kaynak>/weeks/W<n>.json
  data/nba/<sezon>/                   NBA'in o sezonu: box.jsonl (maç maç oyuncu satırları), snapshots/, raw/ (son çekilen ESPN dosyaları), projections/
  data/nba/<sezon>/season.json        biten sezonun oyuncu ortalamaları + z / sıra (ör. 2025-26, BBM'den)
  data/nba/players.json               sezonlar arası ortak oyuncu listesi
Bağımlılığı yok (requests vb. gerekmez); her betik buradan okur."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
_cfg = json.load(open(os.path.join(DATA, "season.json"), encoding="utf-8"))
SEASON = os.environ.get("MIHRINBA_SEASON") or _cfg["current"]


def prev_season(s=SEASON):
    a = int(s[:4]) - 1
    return f"{a}-{str(a + 1)[2:]}"


PREV = prev_season()
LEAGUE = os.path.join(DATA, "league", SEASON)
PREV_LEAGUE = os.path.join(DATA, "league", PREV)
NBA = os.path.join(DATA, "nba")                       # shared across seasons (players.json)
NBA_SEASON = os.path.join(NBA, SEASON)
PREV_NBA = os.path.join(NBA, PREV)
RAW = os.path.join(NBA_SEASON, "raw")
BOX = os.path.join(NBA_SEASON, "box.jsonl")
