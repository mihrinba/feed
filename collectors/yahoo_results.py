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


def parse_home(body, N):
    """Lig ana sayfası (?matchup_week=N): "Week N Matchups · Final results" listesi → [{a, b, aw, bw, t, mid1, mid2}]."""
    i = body.find("Tst-matchups-body")
    if i < 0:
        raise YP.Stop("ana sayfada eşleşme listesi yok")
    seg = body[i:]
    seg = seg[:seg.find("</ul>")]
    final = "Final results" in body[max(0, i - 3000):i + 3000]
    out = []
    for li in re.findall(r"<li class='Linkable.*?</li>", seg, re.S):
        m = re.search(r"matchup\?week=(\d+)&mid1=(\d+)&mid2=(\d+)", li)
        names = [YP.txt(x) for x in re.findall(r'<a class="F-link" href="[^"]*/nba/2669/\d+">(.*?)</a>', li)]
        sc = re.findall(r"<div class='Fz-lg[^']*'>\s*([\d.]+)\s*</div>", li)
        if not m or len(names) != 2 or len(sc) != 2:
            raise YP.Stop(f"eşleşme satırı okunamadı: {YP.txt(li)[:120]}")
        a, b = (N.tk.get(YP.norm(x)) for x in names)
        if not a or not b:
            raise YP.Stop(f"takım adı eşleşmedi: {names}")
        aw, bw = float(sc[0]), float(sc[1])
        out.append({"a": a, "b": b, "aw": int(aw), "bw": int(bw), "t": 9 - int(aw) - int(bw), "mid1": m.group(2), "mid2": m.group(3)})
    return out, final


def one(w, N, d=None, probe=False):
    home = YP.fetch(f"?matchup_week={w}&module=matchups&lhst=matchups", d, f"W{w}_home_w")
    ms, final = parse_home(home, N)
    if probe:
        os.makedirs(RAWD, exist_ok=True)
        x = ms[0]
        b = YP.fetch(f"matchup?week={w}&mid1={x['mid1']}&mid2={x['mid2']}")
        open(os.path.join(RAWD, f"W{w}_matchup_{x['mid1']}_{x['mid2']}.html"), "w", encoding="utf-8").write(b)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, f"W{w}.json")
    o = {"week": w, "final": final, "at": dt.datetime.now(YP.AMS).strftime("%Y-%m-%d %H:%M"), "src": "Yahoo lig ana sayfası, Week N Matchups",
         "matchups": ms}
    old = YP.load(p, {}) or {}
    if {k: v for k, v in old.items() if k != "at"} != {k: v for k, v in o.items() if k != "at"}:
        YP.dump(p, o)
    print(f"YAHOO_RESULTS: Hafta {w} " + ("final" if final else "sürüyor") + " · " + " · ".join(f"{m['a']} {m['aw']}-{m['bw']}-{m['t']} {m['b']}" for m in ms))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--week", type=int); ap.add_argument("--probe", action="store_true"); ap.add_argument("--dir")
    ap.add_argument("--if-missing", action="store_true", help="yalnız sonucu (final) kayıtlı olmayan bitmiş haftaları oku (hat her çalışmada çağırır)")
    a = ap.parse_args()
    today = dt.datetime.now(YP.AMS).date()
    last = last_final_week(today)
    have = lambda w: (YP.load(os.path.join(OUT, f"W{w}.json"), {}) or {}).get("final")
    if a.week:
        todo = [a.week]
    else:
        todo = [w for w in range(1, last + 1) if not have(w)] + ([] if a.if_missing or not have(last) else [last])   # the last week again: Yahoo's stat corrections
    N = YP.Names()
    rc = 0
    for w in todo:
        try:
            one(w, N, a.dir, a.probe)
        except YP.Stop as e:
            print(f"YAHOO_RESULTS: Hafta {w} okunamadı: {e}"); rc = 3
    return rc


if __name__ == "__main__":
    sys.exit(main())
