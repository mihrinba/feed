"""Dış kaynakların oyuncu görüşleri (3 Kas, Serhat: "Yahoo, Basketball Monster, Dan'in YouTube yorumlarıyla karşılaştırma").

Hepsi bizim görüş biçimimize çevrilir ve take_eval.py onları da bizim gibi ölçer (panel → Sources: aynı oyuncuda kim daha yakın çıktı).
Biçim (bir satır = bir görüş; lib/takestore.py → data/nba/<sezon>/experts/<kaynak>/YYYY-MM.jsonl):
  {"source", "date": "YYYY-MM-DD", "player", "rank"?: 87, "tier"?: "Top 100", "tag"?: "Rental", "window"?: "...", "note"?: "...",
   "basis"?: "season" | "rest of season" | "board"}

Kaynaklar
  dan_board     Dan'in G-Sheet'i (raw/dan.json, hat her gün çeker): Injury Replacement Board. Otomatik (hat). Eşleme yaklaşık (DAN_MAP).
  dan_youtube   Dan'in bölümleri: Serhat dökümü sohbete atar → Claude oyuncu görüşlerini çıkarır → `add`. Elle.
  bbm           Basketball Monster sıralaması: Serhat BBM'den xls / csv indirir → `bbm --file`. Elle, haftada bir.
  yahoo         Yahoo sıralaması: API onayı gelince otomatik; o zamana kadar ekran görüntüsünden `add`. Elle.

Komutlar
  python3 collectors/experts.py dan-board                         (hat) değişen board girdilerini ekler
  python3 collectors/experts.py add --source S --file F.json      [{player, rank?, tier?, tag?, window?, note?}] ya da {"date", "players": [...]}
  python3 collectors/experts.py bbm --file F.xls [--basis "rest of season"] [--date YYYY-MM-DD]
  python3 collectors/experts.py names --file F.json               adları sitedeki oyuncu adlarıyla karşılaştır (yazım farkı uyarısı)"""
import datetime as dt, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import RAW, BOX  # noqa: E402
import takestore  # noqa: E402
import tiers as TR  # noqa: E402

# K203 (8 Kas): v11 kademeleri (Top 10 / 20 / 35 / 60 / 100 / 150 / 150+); yeni girdiler "rv": 11 ile yazılır, eskileri kendi ölçeğinde okunur
ORDER = TR.ORDER
# Dan's board is a pickup board, not a ranking: an approximate translation (edit here if it reads wrong).
DAN_MAP = {"Graduates": ("Lock", "Top 100"), 3: ("Rental", "Top 100"), 2: ("Rental", "Top 150"), 1: ("Rental", "Top 150"), "fries": ("Stream", "150+")}


def band(r):
    return TR.band(int(r))


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z ]", "", n.lower().replace("-", " ")).replace(" jr", "").replace(" iii", "").replace(" ii", "").strip()


def known_names():
    names = set()
    try:
        for l in open(BOX, encoding="utf-8"):
            if l.strip():
                names.add(json.loads(l)["name"])
    except Exception:
        pass
    return {norm(n): n for n in names}


ALIAS = {"alexandre sarr": "alex sarr", "nicolas claxton": "nic claxton", "herb jones": "herbert jones", "lu dort": "luguentz dort",
         "cam johnson": "cameron johnson", "tj mcconnell": "t j mcconnell", "dereck lively": "dereck lively", "jimmy butler": "jimmy butler iii"}


def fix_names(items):
    """Map spellings to the site's names (Luka Dončić → Luka Doncic); report the ones not found."""
    K = known_names()
    miss = []
    for x in items:
        k = norm(x["player"])
        k = norm(ALIAS.get(k, k)) if ALIAS.get(k) else k
        if x["player"] not in K.values():
            import difflib
            close = difflib.get_close_matches(k, list(K), n=1, cutoff=.88)
            if k in K or close:
                x["player"] = K[k if k in K else close[0]]
            else:
                miss.append(x["player"])
    return miss


def latest(source):
    out = {}
    for x in takestore.load_experts(source):
        out[x["player"]] = x
    return out


def dan_board():
    d = json.load(open(os.path.join(RAW, "dan.json"), encoding="utf-8"))
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{2})", d.get("board_updated") or "")
    date = f"20{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else dt.date.today().isoformat()
    last = latest("dan_board")
    new = []
    for b in d.get("board") or []:
        if b.get("struck"):
            continue
        key = "Graduates" if b.get("category") == "Graduates" else "fries" if b.get("fries") else b.get("burgers")
        tag, tier = DAN_MAP.get(key, (None, None))
        repl = re.match(r"(.+?) yerine", b.get("note") or "")
        window = "this week" if tag == "Stream" else (f"until {repl.group(1).split(',')[0].strip()} returns" if repl and tag == "Rental" else
                                                      "rest of season" if tag == "Lock" else None)
        x = {"date": date, "player": b["name"], "tag": tag, "tier": tier, "window": window, "basis": "board", "rv": TR.V11,
             "note": f"{b.get('category')}{'; ' + b['note'] if b.get('note') else ''}"}
        o = last.get(b["name"])
        if not o or (o.get("tag"), o.get("tier"), o.get("window")) != (tag, tier, window):
            new.append(x)
    miss = fix_names(new)
    takestore.append_experts("dan_board", new)
    print("dan_board:", len(new), "yeni / değişen görüş", f"· bulunamayan ad: {miss}" if miss else "")


def add():
    src, f = arg("--source"), arg("--file")
    j = json.load(open(f, encoding="utf-8"))
    date = (j.get("date") if isinstance(j, dict) else None) or arg("--date") or dt.date.today().isoformat()
    items = j.get("players") if isinstance(j, dict) else j
    out = []
    for x in items:
        x = dict(x)
        x.setdefault("date", date)
        if x.get("rank") and not x.get("tier"):
            x["tier"] = band(x["rank"])
        if x.get("tier") and x["tier"] not in ORDER:
            sys.exit(f"tanımsız kademe (v11: {', '.join(ORDER)}): {x}")
        x.setdefault("rv", TR.V11)
        out.append(x)
    miss = fix_names(out)
    takestore.append_experts(src, out)
    print(f"{src}: {len(out)} görüş eklendi ({date})", f"· sitede bulunamayan ad: {miss}" if miss else "")


def bbm():
    """BBM 'Player Rankings' export (xls is an HTML table, or csv) → rank + tier per player."""
    import pandas as pd
    f = arg("--file")
    try:
        df = pd.read_excel(f)
    except Exception:
        try:
            df = pd.read_html(f)[0]
        except Exception:
            df = pd.read_csv(f)
    cols = {c.lower().strip(): c for c in df.columns.astype(str)}
    rc, nc = cols.get("rank") or cols.get("r#"), cols.get("name") or cols.get("player")
    if not rc or not nc:
        sys.exit(f"Rank / Name sütunu bulunamadı: {list(df.columns)[:12]}")
    basis = arg("--basis", "season")
    date = arg("--date", dt.date.today().isoformat())
    out = [{"date": date, "player": str(r[nc]).strip(), "rank": int(r[rc]), "tier": band(int(r[rc])), "basis": basis, "rv": TR.V11}
           for _, r in df.iterrows() if str(r[rc]).strip().isdigit() and int(r[rc]) <= 250]
    miss = fix_names(out)
    takestore.append_experts("bbm", out)
    print(f"bbm: {len(out)} oyuncu ({basis}, {date})", f"· bulunamayan ad: {miss[:15]}" if miss else "")


def names():
    j = json.load(open(arg("--file"), encoding="utf-8"))
    items = j.get("players") if isinstance(j, dict) else j
    print("sitede bulunamayan:", fix_names([dict(x) for x in items]))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "dan-board"
    try:
        {"dan-board": dan_board, "add": add, "bbm": bbm, "names": names}[cmd]()
    except Exception as ex:
        if cmd == "dan-board":   # never stop the pipeline
            print("dan_board atlandı:", ex)
        else:
            raise
