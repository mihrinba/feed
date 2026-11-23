"""Lig verisinin kaynağı. Üç kaynak, tek seçim (data/league/<sezon>/source.json → "active"):
  yahoo  : Yahoo API (onay gelince)            data/league/<sezon>/sources/yahoo/weeks/W<n>.json
  manual : Serhat'ın Yahoo ekran görüntüleri    data/league/<sezon>/sources/manual/weeks/W<n>.json
  mock   : test için örnek veri                 data/league/<sezon>/sources/mock/weeks/W<n>.json
Hafta dosyası: {week,start,end,final,snapshot?,teams{takım:{gp,..kategoriler}},matchups[[a,b]],lineups?{takım:[{pos,player,nba,starter}]}}
"lineups" o haftanın KİLİTLİ kadrosudur (Pazartesi kilitlenir; hafta içi alınan oyuncu ancak sonraki hafta girer).
Güncel kadro (Pazartesi'den geçerli) data/league/<sezon>/rosters.json'da durur.
"""
import glob, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seasons import LEAGUE  # noqa: E402  data/league/<sezon>
SOURCES = ("yahoo", "manual", "mock")


def active():
    if os.environ.get("LEAGUE_SOURCE"):                     # tek seferlik deneme için (ör. LEAGUE_SOURCE=mock)
        return os.environ["LEAGUE_SOURCE"]
    p = os.path.join(LEAGUE, "source.json")
    a = json.load(open(p)).get("active", "mock") if os.path.exists(p) else "mock"
    if a not in SOURCES:
        raise SystemExit(f"Bilinmeyen kaynak: {a} (seçenekler: {', '.join(SOURCES)})")
    return a


def weeks(source=None):
    src = source or active()
    files = glob.glob(os.path.join(LEAGUE, "sources", src, "weeks", "W*.json"))
    files.sort(key=lambda p: int(os.path.basename(p)[1:-5]))
    from weeks import merge_segments   # K577: a two-week matchup's second lineup (lib/weeks.py)
    out = [merge_segments(json.load(open(f))) for f in files]
    for w in out:   # F209 / K602 (Serhat 23 Kas): Yahoo's own final score of each matchup (collectors/yahoo_results.py) is the result
        yp = os.path.join(LEAGUE, "sources", "yahoo_results", f"W{w.get('week')}.json")
        if w.get("final") and os.path.exists(yp):
            Y = json.load(open(yp, encoding="utf-8"))
            if Y.get("final"):
                w["yahoo_result"] = {**{m["a"]: [m["aw"], m["bw"], m["t"]] for m in Y["matchups"]}, **{m["b"]: [m["bw"], m["aw"], m["t"]] for m in Y["matchups"]}}
    return out, src


def set_active(src):
    if src not in SOURCES:
        raise SystemExit(f"Bilinmeyen kaynak: {src}")
    p = os.path.join(LEAGUE, "source.json")
    d = json.load(open(p)) if os.path.exists(p) else {}
    d["active"] = src
    json.dump(d, open(p, "w"), ensure_ascii=False, indent=2)
    return src


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        print("aktif kaynak:", set_active(sys.argv[1]))
    else:
        w, s = weeks(); print("aktif kaynak:", s, "·", len(w), "hafta")
