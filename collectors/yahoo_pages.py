"""Yahoo'nun herkese açık lig sayfalarından kadro, hareket ve hafta lineup'ları (K285, Serhat 13 Kas 2026).

API başvurusu reddedildi (yalnız ABD / Kanada); lig herkese açık, sayfalar girişsiz okunuyor. GitHub Actions'ta çalışır
(`.github/workflows/yahoo_pages.yml`); Yahoo API entegrasyonu 18 Ara 2026'da silindi.

    python3 collectors/yahoo_pages.py            # sayfaları okur, dosyaları günceller, özet yazar
    python3 collectors/yahoo_pages.py --dir D    # sayfaları D'deki kayıtlı HTML'den okur (test / hata ayıklama)
    python3 collectors/yahoo_pages.py --dry      # yazmadan özet

Okunan sayfalar (günde bir-iki kez, aralarında bekleme; engel / CAPTCHA görülürse durur, aşmaya çalışmaz):
  transactions (son 50)            → transactions.json `moves` (alım / bırakma / takas; saat ABD Doğu → Amsterdam)
  transactions?transactionsfilter=faab → kazanan alımın `bids` alanı (kaybeden FAAB teklifleri)
  startingrosters (tarihsiz)       → yalnız bayatlık kontrolü (seçili gün bugün olmalı)
  startingrosters?date=<gelecek Pazartesi> → sources/yahoo_next.json (kilitlenmemiş gelecek hafta dizilişi; site Next week'te gösterir) ve
                                             rosters.json (güncel kadro + IL: Yahoo haftalık kilitte, hafta içi alınan oyuncuyu
                                             ancak gelecek haftanın sayfasında gösterir)
  startingrosters?date=<bu haftanın Pazartesi'si> → sources/manual/weeks/W<N>.json (kilitli ilk 10; kilit = Pazartesi'nin ilk NBA maçı,
                                             ESPN'den; dosya yoksa yazılır, varsa ve ilk 10 farklıysa güncellenir)

Güvenlik: sayfa bayatsa (tarihsiz Starting Rosters bugünü göstermiyorsa), 14 takım çıkmazsa, bir ad eşleşmezse ya da kadro kontrolü tutmazsa
kadro / hareket dosyalarına HİÇBİR ŞEY yazmaz, nedeni `sources/yahoo_pages.json`'a yazar ve 3 ile çıkar (iş akışı kırmızı olur).
"""
import argparse, datetime as dt, html as _html, json, os, re, subprocess, sys, time, unicodedata, urllib.request
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import LEAGUE, RAW  # noqa: E402

BASE = "https://basketball.fantasysports.yahoo.com/nba/2669/"
UA = "mihrinba-feed (personal league site; a few requests per day)"
ET, AMS = ZoneInfo("America/New_York"), ZoneInfo("Europe/Amsterdam")
WEEKS = os.path.join(LEAGUE, "sources", "manual", "weeks")
RAWDIR = os.path.join(LEAGUE, "sources", "manual", "raw")
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


class Stop(Exception):
    pass


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


def nsuf(s):       # adın son eksiz hali: "Bobby Portis Jr." = "Bobby Portis"
    return norm(re.sub(r"\b(jr|sr|ii|iii|iv)\.?$", "", s.strip(), flags=re.I))


def load(p, d=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d


def dump(p, o):
    json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


_last = [0.0]


def fetch(path, d=None, name=None):
    if d:
        p = os.path.join(d, name + ".html")
        if not os.path.exists(p):
            raise Stop(f"kayıtlı sayfa yok: {p}")
        return open(p, encoding="utf-8", errors="replace").read()
    wait = 15 - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            code, body = r.status, r.read().decode("utf-8", "replace")
    except Exception as e:
        raise Stop(f"okunamadı ({path}): {e}")
    finally:
        _last[0] = time.time()
    if code != 200 or re.search(r"captcha|unusual traffic", body, re.I) and "Tst-" not in body:
        raise Stop(f"Yahoo engelledi ya da beklenmeyen sayfa ({path}, HTTP {code}); aşmaya çalışılmadı")
    return body


def txt(s):
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


# ---------- ad eşleme
class Names:
    def __init__(self):
        self.ros = load(os.path.join(LEAGUE, "rosters.json"))
        self.teams = list(self.ros["teams"])
        self.tk = {norm(t): t for t in self.teams}
        self.tk.update({"skynet": "skynet", "gametimedesicion": "Game Time Decision", "thnc": "TheHouseNegroCollective"})
        self.tk = {k: v for k, v in self.tk.items() if v in self.teams}
        pool = set(n for L in self.ros["teams"].values() for n in L) | set(n for L in (self.ros.get("il") or {}).values() for n in L)
        esp = load(os.path.join(RAW, "espn_rosters.json"), {}) or {}
        self.nba = {n: v.get("team", "") for n, v in esp.items()}
        for m in (load(os.path.join(LEAGUE, "transactions.json"), {}) or {}).get("moves", []):
            pool.add(m["player"])
        self.by, self.by2 = {}, {}
        # K753 (Serhat 30 Kas, Nurkić): ESPN's spelling first — every other file (projection, views, the site's owner lookup) keys on it;
        # a league spelling that differs only by accents ("Nurkić") made an owned player show as a free agent for two weeks
        for n in list(esp) + list(pool):
            self.by.setdefault(norm(n), n)
            self.by2.setdefault(nsuf(n), n)
        self.miss = []

    def team(self, y):
        t = self.tk.get(norm(y))
        if not t:
            raise Stop(f"takım eşleşmedi: {y!r}")
        return t

    def player(self, y):
        y = y.strip()
        n = self.by.get(norm(y)) or self.by2.get(nsuf(y))
        if not n:
            self.miss.append(y)
            return y
        return n


# ---------- ayrıştırma
def when(s, today):
    """'Nov 13, 4:19 am' (ABD Doğu) → Amsterdam (tarih, 'HH:MM'), ham metin."""
    m = re.match(r"([A-Z][a-z]{2}) (\d{1,2}), ?(\d{1,2}):(\d{2}) ?([ap]m)", s.strip())
    if not m:
        raise Stop(f"tarih okunamadı: {s!r}")
    mo, d, h, mi, ap = MON[m.group(1)], int(m.group(2)), int(m.group(3)) % 12, int(m.group(4)), m.group(5)
    y = today.year if mo <= today.month + 1 else today.year - 1
    t = dt.datetime(y, mo, d, h + (12 if ap == "pm" else 0), mi, tzinfo=ET).astimezone(AMS)
    return t.date().isoformat(), t.strftime("%H:%M")


def parse_tx(body, N, today):
    m = re.search(r'<table[^>]*Tst-transaction-table[^>]*>(.*?)</table>', body, re.S)
    if not m:
        raise Stop("Transactions tablosu bulunamadı")
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(1), re.S)
    out, i = [], 0
    while i < len(rows):
        r = rows[i]
        ts = re.search(r'F-timestamp[^>]*>([^<]+)<', r)
        if "Traded to" in r:                       # takas: iki satır, her biri "bu oyuncular → şu takım"
            pair = [r, rows[i + 1]] if i + 1 < len(rows) and "Traded to" in rows[i + 1] else [r]
            sides = []
            for x in pair:
                pl = [txt(a) for a in re.findall(r'<a href="https://sports\.yahoo\.com/nba/players/\d+" target="sports">(.*?)</a>', x)]
                to = re.search(r'<a href="https://basketball\.fantasysports\.yahoo\.com/nba/2669/\d+">(.*?)</a>', x)
                t2 = re.search(r'F-timestamp[^>]*>([^<]+)<', x)
                sides.append((pl, N.team(txt(to.group(1))), t2.group(1) if t2 else None))
            if len(sides) == 2:
                d, tm = when(sides[0][2] or sides[1][2], today)
                (pa, ta, _), (pb, tb, _) = sides
                for p in pa:
                    out += [dict(date=d, time=tm, team=ta, type="trade_in", player=N.player(p)), dict(date=d, time=tm, team=tb, type="trade_out", player=N.player(p))]
                for p in pb:
                    out += [dict(date=d, time=tm, team=tb, type="trade_in", player=N.player(p)), dict(date=d, time=tm, team=ta, type="trade_out", player=N.player(p))]
            i += len(pair)
            continue
        tmn = re.search(r'Tst-team-name[^>]*>(.*?)</a>', r)
        if ts and tmn:
            d, tm = when(ts.group(1), today)
            team = N.team(txt(tmn.group(1)))
            for blk in re.findall(r'<div class="Pbot-xs">(.*?)</div>', r, re.S):
                a = re.search(r'target="sports">(.*?)</a>', blk)
                lab = txt((re.search(r"<h6[^>]*>(.*?)</h6>", blk, re.S) or [None, ""])[1])
                if not a:
                    continue
                p = N.player(txt(a.group(1)))
                f = re.match(r"\$(\d+) Waiver", lab)
                if f:
                    out.append(dict(date=d, time=tm, team=team, type="add", player=p, faab=int(f.group(1))))
                elif re.match(r"Free Agent", lab, re.I):
                    out.append(dict(date=d, time=tm, team=team, type="add", player=p, faab=0))
                elif re.match(r"To Waivers|Dropped|To Free Agen", lab, re.I):
                    out.append(dict(date=d, time=tm, team=team, type="drop", player=p))
                else:
                    raise Stop(f"hareket etiketi tanınmadı: {lab!r} ({p})")
        i += 1
    return out


def parse_faab(body, N, today):
    m = re.search(r'<table[^>]*Tst-transaction-table[^>]*>(.*?)</table>', body, re.S)
    if not m:
        return {}
    out = {}
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(1), re.S):
        a = re.search(r'target="sports">(.*?)</a>', r)
        ts = re.search(r'F-timestamp[^>]*>([^<]+)<', r)
        aw = re.search(r'Awarded To:.*?<a href="[^"]*/nba/2669/\d+">(.*?)</a>', r, re.S)
        if not (a and ts and aw):
            continue
        bids = []
        for tn, amt, why in re.findall(r'<p><a href="[^"]*/nba/2669/\d+">(.*?)</a>\s*\$(\d+)\s*\(([^)]*)\)</p>', r, re.S):
            b = {"team": N.team(txt(tn)), "faab": int(amt)}
            if not re.match(r"Lower Offer", why, re.I):
                b["note"] = why.strip()
            bids.append(b)
        d, _ = when(ts.group(1), today)
        out[(N.player(txt(a.group(1))), N.team(txt(aw.group(1))), d)] = bids
    return out


def parse_sr(body, N):
    cur = re.search(r'title="Current Date">([^<]+)<', body)
    sel = re.search(r'<li class="Navitem[^"]*Selected[^"]*"><a class="Navtarget" href="[^"]*date=(\d{4}-\d\d-\d\d)"', body)
    teams = {}
    for tn, tb in re.findall(r'<p class="W-100 Fz-med Ta-c"><a href="/nba/2669/\d+">(.*?)</a>.*?<tbody>(.*?)</tbody>', body, re.S):
        rows = []
        for r in re.findall(r"<tr[^>]*>(.*?)</tr>", tb, re.S):
            pos = re.search(r'<td class="pos[^"]*">(.*?)</td>', r, re.S)
            a = re.search(r'class="Nowrap name F-link playernote"[^>]*title="([^"]+)"', r)
            nb = re.search(r'<span class="Fz-xxs">([A-Z]{2,4}) - [^<]*</span>', r)
            if pos and a:
                rows.append((txt(pos.group(1)), N.player(_html.unescape(a.group(1))), nb.group(1) if nb else ""))
        teams[N.team(txt(tn))] = rows
    return {"current": cur.group(1).strip() if cur else "", "date": sel.group(1) if sel else "", "teams": teams}


def parse_totals(body, N):
    """F118 (Serhat 15 Kas): headtoheadstats?pt=P&type=stats → 14 takımın sezon toplamları {takım: {fg, ft, tpm, pts, reb, ast, stl, blk, tov}}.
    Takım adı tanınmayan ya da 9 sayı çıkmayan satır atlanır; 14 takım çıkmazsa None (kadro / hareket akışını durdurmaz)."""
    K = ("fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")
    out = {}
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S):
        cells = [txt(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
        t = next((N.tk.get(norm(c)) for c in cells[:3] if N.tk.get(norm(c))), None)
        if not t:
            continue
        nums = [c for c in cells if re.fullmatch(r"-?\d*\.?\d+", c.replace(",", ""))]
        if len(nums) < 9:
            continue
        v = [float(x.replace(",", "")) for x in nums[-9:]]
        out[t] = dict(zip(K, v))
    return out if len(out) == len(N.teams) else None


# ---------- güncelleme
def week_bounds():
    """Kayıtlı hafta numaraları ve hafta → (ilk gün, son gün) (lib/weeks.py takvimi)."""
    ws = sorted(int(f[1:-5]) for f in os.listdir(WEEKS) if re.match(r"W\d+\.json$", f))
    from weeks import Calendar   # K575 (Serhat 22 Kas): Yahoo's two-week matchups (W7, W17) — settings.json → long_weeks
    c = Calendar.from_settings(load(os.path.join(LEAGUE, "settings.json")))
    return ws, c.week_range


def week_of(day, wb, ws):
    n = ws[-1]
    while day < wb(n)[0]:
        n -= 1
    while day > wb(n)[1]:
        n += 1
    return n


def lock_time(mon, d=None):
    """Haftalık kilit: Pazartesi'nin (ABD Doğu günü) ilk NBA maçının başlama saati + 3 dk. ESPN okunamazsa Salı 01:15 Amsterdam."""
    fb = dt.datetime.combine(mon + dt.timedelta(days=1), dt.time(1, 15), AMS)
    if d:
        return fb
    try:
        u = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=" + mon.strftime("%Y%m%d")
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=20) as r:
            ev = json.load(r).get("events", [])
        ts = [dt.datetime.fromisoformat(e["date"].replace("Z", "+00:00")) for e in ev if e.get("date")]
        return (min(ts) + dt.timedelta(minutes=3)).astimezone(AMS) if ts else fb
    except Exception:
        return fb


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dir"); ap.add_argument("--dry", action="store_true"); ap.add_argument("--today")
    a = ap.parse_args()
    now = dt.datetime.now(AMS) if not a.today else dt.datetime.fromisoformat(a.today).replace(tzinfo=AMS)
    today = now.date()
    N = Names()
    ws, wb = week_bounds()
    cur_w = week_of(today, wb, ws)
    # güncel kadro ve bir sonraki lineup: dosyası henüz olmayan ilk haftanın Pazartesi'si (Pazartesi kilitten önce bu hafta, sonra gelecek hafta)
    tgt_w = cur_w if not os.path.exists(os.path.join(WEEKS, f"W{cur_w}.json")) else cur_w + 1
    next_mon = wb(tgt_w)[0]
    notes, changed = [], []

    # 1) hareketler
    tx = parse_tx(fetch("transactions", a.dir, "transactions"), N, today)
    tx += parse_tx(fetch("transactions?transactionsfilter=all&count=25", a.dir, "transactions2"), N, today) if not a.dir or os.path.exists(os.path.join(a.dir, "transactions2.html")) else []
    bids = parse_faab(fetch("transactions?transactionsfilter=faab", a.dir, "faab"), N, today)
    if not tx:
        raise Stop("Transactions sayfasında hiç hareket yok (beklenmeyen)")
    # 2) güncel kadro: gelecek Pazartesi'nin sayfası
    sr = parse_sr(fetch(f"startingrosters?date={next_mon.isoformat()}", a.dir, "sr_mon"), N)
    # bayatlık kontrolü: tarihsiz sayfa "bugün"ü (ABD Doğu) seçili göstermeli; donmuş bir kopya eski günü gösterir
    et_today = dt.datetime.now(ET).date() if not a.today else today
    td = parse_sr(fetch("startingrosters", a.dir, "sr_today"), N)
    if not td["date"] or abs((dt.date.fromisoformat(td["date"]) - et_today).days) > 1:
        raise Stop(f"sayfa bayat: Yahoo'nun bugünü {td['date'] or '?'}, gerçek bugün {et_today}")
    if sr["date"] != next_mon.isoformat():
        raise Stop(f"Starting Rosters istenen günü göstermedi: {sr['date']!r} (istenen {next_mon})")
    if len(sr["teams"]) != len(N.teams):
        raise Stop(f"Starting Rosters'ta {len(sr['teams'])} takım okundu ({len(N.teams)} olmalı)")
    # K365 (Serhat 16 Kas: "Goodwin'e basınca free agent"): Pazartesi kilitten önce hedef hafta bu hafta; o gün sabah işlenen waiver'lar
    # (from_week = gelecek hafta) bu haftanın sayfasında yok. Kadro (rosters.json) her zaman en güncel sayfadan, yani gelecek haftanın
    # Pazartesi'sinden okunur; o haftanın dizilişi de yahoo_next.json → "after" olarak saklanır (site W+1'i oradan kurar).
    sa = None
    if tgt_w == cur_w:
        sa_mon = wb(cur_w + 1)[0]
        try:
            sa = parse_sr(fetch(f"startingrosters?date={sa_mon.isoformat()}", a.dir, "sr_after"), N) if not a.dir or os.path.exists(os.path.join(a.dir, "sr_after.html")) else None
        except Stop as e:
            print("gelecek haftanın sayfası okunamadı:", e); sa = None
        if sa and (sa["date"] != sa_mon.isoformat() or len(sa["teams"]) != len(N.teams)):
            print(f"gelecek haftanın sayfası beklenen gibi değil ({sa['date']!r}); kadro bu haftanın sayfasından"); sa = None
    if N.miss:
        raise Stop("ad eşleşmedi (ESPN kadrosunda / ligde yok): " + ", ".join(sorted(set(N.miss))[:12]))

    T = load(os.path.join(LEAGUE, "transactions.json"))
    have = {(m_["date"], m_["team"], m_["type"], norm(m_["player"])) for m_ in T["moves"]}     # ad yazımı farkı (Schroder / Schröder) aynı hareket
    lo = max(m_["date"] for m_ in T["moves"]) if T["moves"] else "0000"
    stamp = now.strftime("%Y-%m-%d %H:%M")
    new = []
    for x in sorted(tx, key=lambda x: (x["date"], x["time"])):
        k = (x["date"], x["team"], x["type"], norm(x["player"]))
        if k in have or any(abs((dt.date.fromisoformat(x["date"]) - dt.date.fromisoformat(d)).days) <= 1 and (t, ty, p) == k[1:] for d, t, ty, p in have):
            continue        # aynı hareket (elle girilmiş kayıt bir gün kaymış olabilir)
        if x["date"] < (dt.date.fromisoformat(lo) - dt.timedelta(days=21)).isoformat():
            continue
        mv = {"date": x["date"], "time": x["time"], "team": x["team"], "type": x["type"], "player": x["player"],
              "faab": x.get("faab") if x["type"] == "add" else None,
              "from_week": week_of(dt.date.fromisoformat(x["date"]), wb, ws) + 1,
              "note": f"Yahoo Transactions sayfası (GitHub toplayıcı, {stamp})"}
        new.append(mv); have.add(k)
    T["moves"] += new
    nb = 0
    for m_ in T["moves"]:
        if m_["type"] == "add" and not m_.get("bids"):
            b = bids.get((m_["player"], m_["team"], m_["date"]))
            if b:
                m_["bids"] = b; nb += 1
    if new:
        changed.append("transactions"); notes += [f"{m_['team']}: {'+' if m_['type'] in ('add', 'trade_in') else '−'}{m_['player']}" + (f" ${m_['faab']}" if m_.get("faab") else "") + (" (takas)" if m_["type"].startswith("trade") else "") for m_ in new]
    if nb:
        changed.append("bids"); notes.append(f"{nb} alıma kaybeden teklifler eklendi")

    R = N.ros
    src = sa or sr
    rt = {t: [p for s, p, _ in rows if s != "IL"] for t, rows in src["teams"].items()}
    ril = {t: [p for s, p, _ in rows if s == "IL"] for t, rows in src["teams"].items()}
    allp = [p for t in rt for p in rt[t] + ril[t]]
    if len(allp) != len(set(allp)):
        raise Stop("bir oyuncu iki takımda görünüyor: " + ", ".join(sorted({p for p in allp if allp.count(p) > 1})))
    bad = [f"{t} {len(rt[t]) + len(ril[t])}" for t in rt if not 10 <= len(rt[t]) + len(ril[t]) <= 14]
    if bad:
        raise Stop("kadro sayısı tutmuyor: " + ", ".join(bad))
    diff = []
    for t in N.teams:
        o, n = set(R["teams"][t]), set(rt[t]); oi, ni = set((R.get("il") or {}).get(t, [])), set(ril[t])
        if o != n or oi != ni:
            diff.append(f"{t}: " + " ".join([f"+{p}" for p in sorted((n | ni) - (o | oi))] + [f"−{p}" for p in sorted((o | oi) - (n | ni))] + [f"IL→{p}" for p in sorted(ni - oi & (o | oi))][:0])
                        + ("".join(f" IL+{p}" for p in sorted(ni - oi)) + "".join(f" IL−{p}" for p in sorted(oi - ni))))
            R["teams"][t] = [p for p in R["teams"][t] if p in n] + [p for p in rt[t] if p not in o]     # sırayı koru
            R.setdefault("il", {})[t] = ril[t]
    if diff:
        R["updated"] = today.isoformat(); R["processed"] = f"{stamp} (Yahoo Starting Rosters {src['date']}, GitHub toplayıcı)"
        changed.append("rosters"); notes += ["kadro " + d for d in diff]

    # 3) haftanın kilitli lineup'ları (Serhat 13 Kas: "maçlar başlamadan hemen önce / başlar başlamaz çekmemiz lazım"):
    #    kilit = Pazartesi'nin ilk NBA maçının başlama saati (ESPN). Kilit geçince dosya yoksa yazılır; varsa ve sayfadaki ilk 10
    #    dosyadakinden farklıysa (Yahoo sonradan gösterdi / düzeltti) yeniden yazılır.
    wk_file = os.path.join(WEEKS, f"W{cur_w}.json")
    mon = wb(cur_w)[0]
    raw_path = None
    locked = now >= lock_time(mon, a.dir)
    have_w = load(wk_file) if os.path.exists(wk_file) else None
    if locked and (have_w is None or (not have_w.get("final") and (a.dir is None or os.path.exists(os.path.join(a.dir, "sr_week.html"))))):
        lk = parse_sr(fetch(f"startingrosters?date={mon.isoformat()}", a.dir, "sr_week"), N)
        if N.miss:
            raise Stop("ad eşleşmedi: " + ", ".join(sorted(set(N.miss))[:12]))
        if len(lk["teams"]) != len(N.teams) or any(sum(1 for s, _, _ in rows if s not in ("BN", "IL")) != 10 for rows in lk["teams"].values()):
            raise Stop(f"Hafta {cur_w} lineup'ları eksik (14 takım × 10 başlayan bekleniyordu); hafta dosyası yazılmadı")
        same = have_w is not None and all({x["player"] for x in have_w.get("lineups", {}).get(t, []) if x.get("starter")} == {p for sl, p, _ in lk["teams"][t] if sl not in ("BN", "IL")} for t in N.teams)
    else:
        same = True
    if not same:
        new_week = have_w is None
        sch = load(os.path.join(LEAGUE, "schedule.json"))["weeks"][str(cur_w)]["matchups"]
        prev = load(os.path.join(WEEKS, f"W{cur_w - 1}.json"), {}) or {}
        # K870 (Serhat 23 Ara, Kevin Porter Jr.): NA is not carried forward from last week's file (it stuck since early Nov); only this week's
        # own file keeps what was written for it (by hand from a Yahoo screenshot)
        ina = [p for p in (have_w or {}).get("inactive", []) if p in allp]
        L = [f"# Yahoo Starting Rosters (?date={mon.isoformat()}), GitHub toplayıcı, {stamp} (Amsterdam). Hafta {cur_w} kilitli lineup'ları; toplamlar 0: hat ESPN box score'dan hesaplar."]
        for t in N.teams:
            L.append(f"[{t}] 0 0 0 0 0 0 0 0 0 0 | gp 0")
            L.append(" ; ".join(f"{s} {p} {nb_ or N.nba.get(p, '')}".strip() for s, p, nb_ in lk["teams"][t]))
        if ina:
            L.append("INACTIVE: " + " ; ".join(ina))
        L.append("MATCHUPS: " + " ; ".join(f"{x}-{y}" for x, y in sch))
        raw_path = os.path.join(RAWDIR, f"W{cur_w}_{now.strftime('%Y-%m-%d_%H%M')}.txt")
        if not a.dry:
            open(raw_path, "w", encoding="utf-8").write("\n".join(L) + "\n")
        changed.append(f"W{cur_w}"); notes.append(f"Hafta {cur_w} lineup'ları (14 takım)" + ("" if new_week else ", güncellendi"))
        if new_week and not a.dry:      # yeni hafta: site maçlar sürerken doğru ilk 10'u göstersin diye iş akışı hattı bir kez başlatır
            open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a").write("hat=1\n")

    # 3b) K577 (Serhat 22 Kas 20:16 / 22:18): a two-week matchup (W7, W17) locks again on its second Monday — that lineup is kept in the
    #     week file as a segment ({"from": <Monday>, "lineups": …}); the first lineup stays as "lineups" (lib/weeks.merge_segments counts each
    #     player only on the days he started)
    seg_new = None
    ws_, we_ = wb(cur_w)
    for k in range(1, (we_ - ws_).days // 7 + 1):
        m2 = ws_ + dt.timedelta(days=7 * k)
        if not os.path.exists(wk_file):
            continue
        # K813 (Serhat 4 Ara 22:37 / 23:16: "pazartesi kadromda Thybulle yerine Bassey var, niye update olmamış"): before the second lock the
        # half's lineup as it is set on Yahoo now is kept too, marked "pre" (it can still change); the locked read replaces it
        pre = m2 > today or now < lock_time(m2, a.dir)
        hw = load(wk_file) or {}
        old = next((g for g in hw.get("segments") or [] if g.get("from") == m2.isoformat()), None)
        if hw.get("final") or (pre and old and not old.get("pre")):
            continue
        try:
            lk2 = parse_sr(fetch(f"startingrosters?date={m2.isoformat()}", a.dir, "sr_seg_pre" if pre else "sr_seg"), N)
        except Stop as e:
            print(f"Hafta {cur_w} ikinci yarı ({m2}) okunamadı:", e); continue
        bad = (lambda n: n > 10) if pre else (lambda n: n != 10)   # before the lock an empty slot is possible
        if N.miss or lk2.get("date") not in (None, "", m2.isoformat()) or len(lk2["teams"]) != len(N.teams) or any(bad(sum(1 for sl, _, _ in rows if sl not in ("BN", "IL"))) for rows in lk2["teams"].values()):
            print(f"Hafta {cur_w} ikinci {'yarı (kilit öncesi)' if pre else 'kilit'} ({m2}) okunamadı; segment yazılmadı"); continue
        L2 = {t: [{"pos": sl, "player": p_, "nba": nb_ or N.nba.get(p_, ""), "starter": sl not in ("BN", "IL")} for sl, p_, nb_ in lk2["teams"][t]] for t in N.teams}
        if old and old.get("lineups") == L2 and bool(old.get("pre")) == pre:
            continue
        segs = [g for g in hw.get("segments") or [] if g.get("from") != m2.isoformat()] + [{"from": m2.isoformat(), "lineups": L2, "at": stamp, **({"pre": True} if pre else {})}]
        hw["segments"] = sorted(segs, key=lambda g: g["from"]); seg_new = hw
        changed.append(f"W{cur_w}b"); notes.append(f"Hafta {cur_w} ikinci yarı lineup'ları ({m2:%d %b}{', kilit öncesi' if pre else ''})")

    # 4) gelecek haftanın (kilitlenmemiş) lineup'ı: site "Next week"te Yahoo'da o an dizili ilk 10'u göstersin (Serhat 13 Kas:
    #    "gelecek haftaki kadromda hâlâ Markkanen ilk 10'da"; eskiden bu haftanın dizilişi taşınıyordu). Kilide kadar değişebilir.
    nx_p = os.path.join(LEAGUE, "sources", "yahoo_next.json")
    nx = {"week": tgt_w, "date": next_mon.isoformat(), "at": stamp,
          "lineups": {t: [{"pos": sl, "player": p, "nba": nb_ or N.nba.get(p, ""), "starter": sl not in ("BN", "IL")} for sl, p, nb_ in sr["teams"][t]] for t in N.teams}}
    if sa:   # K365: Pazartesi kilitten önce gelecek haftanın dizilişi de (o sabahki waiver'larla)
        nx["after"] = {"week": cur_w + 1, "date": sa["date"],
                       "lineups": {t: [{"pos": sl, "player": p, "nba": nb_ or N.nba.get(p, ""), "starter": sl not in ("BN", "IL")} for sl, p, nb_ in sa["teams"][t]] for t in N.teams}}
    # 4b) Serhat 24 Kas 21:01 ("W7-1 ve 2, W8, W9 kadrolarımı Yahoo'da güncelledim, onları al"): the Mondays after that — a two-week
    #     matchup's second Monday (W7-2) and the next two weeks — as "more": [{"week", "date", "lineups"}]. site/build.py uses each as that
    #     week's (or that half's) lineup while it still matches the roster. A page that does not come back as asked is skipped.
    mons = []
    for k in range(tgt_w, tgt_w + 3):
        a0, b0 = wb(k)
        for m in (a0, a0 + dt.timedelta(days=7)):
            if m <= b0 and m != next_mon and not (sa and m.isoformat() == sa["date"]) and (m - a0).days in (0, 7):
                mons.append((k, m))
    more = []
    for k, m in mons[:4]:
        try:
            if a.dir and not os.path.exists(os.path.join(a.dir, f"sr_{m.isoformat()}.html")):
                continue
            pm = parse_sr(fetch(f"startingrosters?date={m.isoformat()}", a.dir, f"sr_{m.isoformat()}"), N)
        except Stop as e:
            print(f"{m} dizilişi okunamadı:", e); continue
        if pm["date"] != m.isoformat() or len(pm["teams"]) != len(N.teams):
            print(f"{m} sayfası beklenen gibi değil ({pm['date']!r}); atlandı"); continue
        more.append({"week": k, "date": m.isoformat(),
                     "lineups": {t: [{"pos": sl, "player": p, "nba": nb_ or N.nba.get(p, ""), "starter": sl not in ("BN", "IL")} for sl, p, nb_ in pm["teams"][t]] for t in N.teams}})
    if more:
        nx["more"] = more
    old_nx = load(nx_p, {}) or {}
    mkey = lambda x: [(g["date"], g["lineups"]) for g in x.get("more") or []]
    nx_new = (old_nx.get("week"), old_nx.get("lineups"), (old_nx.get("after") or {}).get("lineups"), mkey(old_nx)) != (nx["week"], nx["lineups"], (nx.get("after") or {}).get("lineups"), mkey(nx))
    if nx_new:
        mine = [t for t in N.teams if [x["player"] for x in (old_nx.get("lineups") or {}).get(t, []) if x["starter"]] != [x["player"] for x in nx["lineups"][t] if x["starter"]]]
        changed.append("next"); notes.append(f"Hafta {tgt_w} dizilişi (kilit öncesi): {len(mine)} takımda değişti")
    # 5) F118: sezon toplamları (skor mutabakatı, collectors/checks.py): günün son okuması saklanır (Pazartesi gece = haftanın kapanışı)
    try:
        tot = parse_totals(fetch("headtoheadstats?pt=P&type=stats", a.dir, "totals"), N)
        if tot:
            tp = os.path.join(LEAGUE, "sources", "yahoo_totals", f"{today.isoformat()}.json")
            old_t = (load(tp, {}) or {}).get("teams")
            if old_t != tot and not a.dry:
                os.makedirs(os.path.dirname(tp), exist_ok=True)
                dump(tp, {"date": today.isoformat(), "at": stamp, "src": "headtoheadstats?pt=P&type=stats", "teams": tot})
            if old_t != tot:
                changed.append("totals"); notes.append("Yahoo sezon toplamları")
        else:
            print("Yahoo toplamları okunamadı (14 takım çıkmadı); kadroya dokunulmadı")
    except Stop as e:
        print("Yahoo toplamları okunamadı:", e)
    print("YAHOO:", "değişiklik yok" if not changed else "; ".join(notes))
    if a.dry or not changed:
        return 0
    dump(os.path.join(LEAGUE, "transactions.json"), T)
    dump(os.path.join(LEAGUE, "rosters.json"), R)
    if nx_new:
        dump(nx_p, nx)
    keep_segs = (seg_new or load(wk_file, {}) or {}).get("segments") if os.path.exists(wk_file) else None
    if seg_new is not None and not raw_path:
        dump(wk_file, seg_new)
    if raw_path:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "collectors", "manual.py"), raw_path, "--week", str(cur_w), "--snapshot", now.isoformat(timespec="minutes"),
                            "--start", mon.isoformat(), "--end", wb(cur_w)[1].isoformat()], capture_output=True, text=True)
        if r.returncode:
            os.remove(raw_path)
            raise Stop("manual.py hafta dosyasını kuramadı: " + (r.stderr or r.stdout)[-400:])
        w = load(wk_file); w["source"] = f"manual · Yahoo Starting Rosters sayfası ({stamp}, GitHub toplayıcı); kilitli Hafta {cur_w} lineup'ları"
        if keep_segs:
            w["segments"] = keep_segs   # K577: manual.py rebuilds the file from the first lineup; the second Monday's lineup stays
        dump(wk_file, w)
    open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a").write("summary=" + "; ".join(notes)[:300].replace("\n", " ") + "\n")
    return 0


def status(ok, note):
    """Her gerçek çalışmada: son kontrol zamanı ve sonucu (sabah raporu / site 'kadro ne zaman doğrulandı'yı buradan okur)."""
    p = os.path.join(LEAGUE, "sources", "yahoo_pages.json")
    o = load(p, {}) or {}
    now = dt.datetime.now(AMS).strftime("%Y-%m-%d %H:%M")
    o.update({"checked": now, "ok": ok, "note": note})
    if ok:
        o["last_ok"] = now
    dump(p, o)


if __name__ == "__main__":
    real = not any(x in sys.argv for x in ("--dir", "--dry"))
    try:
        main()
        if real:
            status(True, "")
    except Stop as e:
        print("YAHOO OKUNAMADI:", e)
        if real:
            status(False, str(e)[:300])
        sys.exit(3)
