"""Ortak yardımcılar: config, isim eşleştirme, HTTP, hafta hesapları, 9-cat değer."""
import datetime as dt, json, os, re, time, unicodedata
from collections import defaultdict
from dataclasses import dataclass, field

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seasons import SEASON, NBA, NBA_SEASON, RAW, LEAGUE, BOX   # noqa: E402  sezon klasörleri (lib/seasons.py)
HIST = NBA_SEASON                               # bu sezonun NBA geçmişi: box.jsonl, snapshots/
REPORTS = os.path.join(ROOT, "reports")          # sadece Underwood'a özel tavsiye çıktıları
UA = {"User-Agent": "Mozilla/5.0 (mihrinba-feed)", "Accept": "application/json"}


def load_json(path, default=None):
    p = path if os.path.isabs(path) else os.path.join(ROOT, path)
    if not os.path.exists(p):
        return default
    with open(p) as f:
        return json.load(f)


def save_json(path, obj):
    p = path if os.path.isabs(path) else os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=str)


def http_json(url, headers=None, tries=3):
    for i in range(tries):
        try:
            r = requests.get(url, headers={**UA, **(headers or {})}, timeout=30)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (400, 401, 403, 404):
                return None
        except (requests.RequestException, ValueError):
            pass
        time.sleep(2 * (i + 1))
    return None


# ---------- isimler ----------
ALIAS = {"herb jones": "herbert jones", "cam johnson": "cameron johnson", "nicolas claxton": "nic claxton",
         "moe wagner": "moritz wagner", "jaxon hayes": "jaxson hayes", "dennis schröder": "dennis schroder"}


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z ]", "", s.replace("-", " "))
    s = re.sub(r"\b(jr|sr|ii|iii|iv)\b", "", s)
    s = " ".join(s.split())
    return ALIAS.get(s, s)


class NameIndex:
    """Tam isim, yoksa tekil 'baş harf + soyad' ile eşleştirir."""

    def __init__(self, mapping):
        self.full = {norm(k): v for k, v in mapping.items()}
        short = defaultdict(list)
        for k, v in self.full.items():
            p = k.split()
            if len(p) >= 2:
                short[p[0][0] + " " + p[-1]].append((p[0], v))
        self.short = {k: v[0] for k, v in short.items() if len(v) == 1}

    def get(self, name, default=None):
        k = norm(name)
        if k in self.full:
            return self.full[k]
        p = k.split()
        if len(p) < 2:
            return default
        hit = self.short.get(p[0][0] + " " + p[-1])
        if not hit:
            return default
        a, b = p[0], hit[0]
        # 'A. Wiggins' ↔ 'Andrew Wiggins' ya da 'Nic' ↔ 'Nicolas' olur; 'Andrew' ↔ 'Aaron' olmaz (27 Eki: Aaron'un sakatlığı Andrew'a yazıldı)
        ok = len(a) <= 2 or len(b) <= 2 or a.startswith(b) or b.startswith(a)
        return hit[1] if ok else default


# ---------- haftalar ----------
@dataclass
class Calendar:
    season_start: dt.date
    week1_end: dt.date

    def week_of(self, d):
        if d < self.season_start:
            return 0
        if d <= self.week1_end:
            return 1
        return 2 + (d - (self.week1_end + dt.timedelta(days=1))).days // 7

    def week_range(self, w):
        if w == 1:
            return self.season_start, self.week1_end
        s = self.week1_end + dt.timedelta(days=1 + 7 * (w - 2))
        return s, s + dt.timedelta(days=6)


# ---------- değer ----------
MEAN = {"pts": 14.5, "reb": 5.5, "ast": 3.5, "stl": 0.95, "blk": 0.6, "tpm": 1.6, "tov": 1.7}
SD = {"pts": 6.5, "reb": 2.8, "ast": 2.2, "stl": 0.45, "blk": 0.55, "tpm": 0.95, "tov": 0.9}
FG_AVG, FT_AVG = 0.475, 0.78
STATS = ("min", "pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fgm", "fga", "ftm", "fta")


def cat_z(r):
    z = {c: (r[c] - MEAN[c]) / SD[c] for c in ("pts", "reb", "ast", "stl", "blk", "tpm")}
    z["tov"] = -(r["tov"] - MEAN["tov"]) / SD["tov"]
    z["fg"] = (r["fgm"] - FG_AVG * r["fga"]) / 0.9
    z["ft"] = (r["ftm"] - FT_AVG * r["fta"]) / 0.7
    return z


def value(r, weights):
    return round(sum(weights.get(c, 1.0) * v for c, v in cat_z(r).items()), 2)


def avg(rows):
    if not rows:
        return None
    n = len(rows)
    a = {c: sum(r.get(c, 0) for r in rows) / n for c in STATS}
    a["gp"] = n
    a["starts"] = sum(1 for r in rows if r.get("starter"))
    return a


def short_line(a):
    """İnsan-okur kısa istatistik: '24dk 15.2p 8.1r 1.4b 2.0 3PM'"""
    if not a:
        return "-"
    parts = [f"{a['min']:.0f}dk", f"{a['pts']:.1f}p", f"{a['reb']:.1f}r"]
    if a["stl"] >= 1.0:
        parts.append(f"{a['stl']:.1f}s")
    if a["blk"] >= 0.8:
        parts.append(f"{a['blk']:.1f}b")
    if a["tpm"] >= 1.0:
        parts.append(f"{a['tpm']:.1f} 3PM")
    if a["fga"] >= 4:
        parts.append(f"FG %{a['fgm'] / a['fga'] * 100:.0f}")
    return " ".join(parts)


def pos_set(pos):
    p = (pos or "").upper()
    s = set()
    if "G" in p:
        s.add("G")
    if "F" in p:
        s.add("F")
    if "C" in p:
        s.add("C")
    return s or {"F"}


# ---------- sinyal kanıtı ----------
@dataclass
class Evidence:
    signal: str
    score: float          # + iyi / - kötü (fantasy değeri açısından)
    text: str             # rapora girecek kısa Türkçe gerekçe
    tags: list = field(default_factory=list)   # ör. ["urgent"], ["injury_long"]
