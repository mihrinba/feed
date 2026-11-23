"""F209 (Serhat 23 Kas 11:04 / 11:39: "ana sayfada haftanın biten skorları var, onları almıyor muyuz"; "hepsini yap"):
Yahoo'nun kendi hafta sonuçları (eşleşme başına W-L-T, kategori kategori) → sources/yahoo_results/W<N>.json.

Girişsiz, herkese açık lig sayfaları (yahoo_pages.py ile aynı okuyucu ve bekleme). Yahoo API dosyalarından bağımsız.
    python3 collectors/yahoo_results.py [--week N] [--probe]   # --probe: ham HTML'i sources/yahoo_raw/'a kaydeder (ayrıştırıcı yazmak için)
"""
import argparse, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib")); sys.path.insert(0, os.path.join(ROOT, "collectors"))
from seasons import LEAGUE  # noqa: E402
import yahoo_pages as YP  # noqa: E402
from weeks import Calendar  # noqa: E402

OUT = os.path.join(LEAGUE, "sources", "yahoo_results")
RAWD = os.path.join(LEAGUE, "sources", "yahoo_raw")


def last_final_week(today):
    c = Calendar.from_settings(json.load(open(os.path.join(LEAGUE, "settings.json"), encoding="utf-8")))
    w = c.week_of(today)
    while w > 1 and c.week_range(w)[1] >= today:
        w -= 1
    return w


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--week", type=int); ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    today = dt.datetime.now(YP.AMS).date()
    w = a.week or last_final_week(today)
    pages = {"home": "", "home_w": f"?matchup_week={w}", "scoreboard": f"scoreboard?week={w}"}
    got = {}
    for k, p in pages.items():
        try:
            got[k] = YP.fetch(p)
        except YP.Stop as e:
            print(f"YAHOO_RESULTS: {k} okunamadı: {e}")
    if a.probe:
        os.makedirs(RAWD, exist_ok=True)
        for k, b in got.items():
            open(os.path.join(RAWD, f"W{w}_{k}.html"), "w", encoding="utf-8").write(b)
        print(f"YAHOO_RESULTS: ham sayfalar kaydedildi ({', '.join(f'{k} {len(b) // 1000} kB' for k, b in got.items())})")


if __name__ == "__main__":
    main()
