"""Sabah raporundan önce: veriler hazır mı? (Serhat 2 Kas: "veriler hazır değilse söylesin")
Kullanım: python3 advisor/ready.py  → her kalem için ✅ / ⏳ / ⚠️ ve tek satırlık sonuç.
Kontroller: gecenin maçları taslakta mı (brief.json last_game_date), Claude yorumları yazıldı mı (events.json boş + advice.json bugün),
kadro (rosters.json) son waiver'dan (09:00 Amsterdam) sonra mı güncellendi."""
import datetime as dt, json, os, sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, NBA_SEASON  # noqa: E402

AMS, ET = ZoneInfo("Europe/Amsterdam"), ZoneInfo("America/New_York")


def j(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def ts(s):
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def main():
    now = dt.datetime.now(AMS)
    last_night = (now.astimezone(ET) - dt.timedelta(days=1)).date().isoformat() if now.astimezone(ET).hour >= 6 else (now.astimezone(ET) - dt.timedelta(days=2)).date().isoformat()
    out, ok = [], True
    b = j(os.path.join(ROOT, "reports", "brief.json"), {}) or {}
    g = ts(b.get("generated_utc", "") or "")
    if b.get("last_game_date", "") >= last_night:
        out.append(f"✅ Taslak gecenin maçlarıyla ({last_night}) — {g.astimezone(AMS):%H:%M}" if g else "✅ Taslak güncel")
    else:
        ok = False
        out.append(f"⏳ Taslakta son maç günü {b.get('last_game_date', '?')}, dün gece ({last_night}) yok — sabah hattı 06:10–07:30 arası koşuyor")
    e = j(os.path.join(NBA_SEASON, "events.json"), {}) or {}
    a = j(os.path.join(NBA_SEASON, "advice.json"), {}) or {}
    au = ts(a.get("updated", "") or "")
    n_ev = len(e.get("events") or [])
    if e.get("last_night", "") >= last_night and n_ev == 0 and au and au.astimezone(AMS).date() == now.date():
        out.append(f"✅ Claude yorumları yazıldı ({au.astimezone(AMS):%H:%M})")
    elif n_ev:
        ok = False
        out.append(f"⏳ {n_ev} olay Claude yorumunu bekliyor — görev 07:30'da koşar, ~10 dk sürer")
    else:
        out.append("⚠️ Bu sabah Claude yorumu yok (olay çıkmamış olabilir) — kalıp notlar var")
    r = j(os.path.join(LEAGUE, "rosters.json"), {}) or {}
    upd = r.get("updated", "")
    waiver = now.replace(hour=9, minute=0, second=0, microsecond=0)
    if now >= waiver and upd < now.date().isoformat():
        out.append(f"⚠️ Kadro {upd} tarihli: bugünkü 09:00 waiver'ı işlenmedi — Yahoo → Transactions ekran görüntüsü lazım")
    else:
        out.append(f"✅ Kadro {upd}")
    print("\n".join(out))
    print("SONUÇ:", "hazır" if ok else "henüz hazır değil — 07:45'ten sonra tekrar dene")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
