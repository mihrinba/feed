#!/usr/bin/env python3
"""Geçmiş sezonların Yahoo sayfaları (Serhat 27 Ara 16:06: "geçmiş yıllara bak, Underwood – GTD maçları nasıl bitmiş").

Herkese açık lig sayfaları, girişsiz, istekler arası 15 sn (yahoo_pages.py ile aynı nezaket); engellenirse durur.
1) /nba/2669/history → geçmiş sezonların lig adresleri
2) her geçmiş sezon için: lig ana sayfası, H2H kayıt tablosu, haftalık eşleşme sayfaları (--weeks, varsayılan 1–24)
Çıktı: data/league/history/raw/<yıl>_<lig>_<sayfa>.txt (etiketsiz metin + bağlantılar) ve index.json. Elle: workflow yahoo_tarih.yml.
"""
import argparse, json, os, re, sys, time, urllib.request, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "league", "history", "raw")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
HOST = "https://basketball.fantasysports.yahoo.com"
_last = [0.0]


def get(url):
    w = 15 - (time.time() - _last[0])
    if w > 0:
        time.sleep(w)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.8"}), timeout=40) as r:
            code, body = r.status, r.read().decode("utf-8", "replace")
    finally:
        _last[0] = time.time()
    if code != 200 or (re.search(r"captcha|unusual traffic", body, re.I) and "Tst-" not in body):
        sys.exit(f"Yahoo engelledi / beklenmeyen sayfa: {url} (HTTP {code}); aşmaya çalışılmadı")
    return body


def text(body):
    links = sorted(set(re.findall(r'href="([^"]*?/nba/[^"]+)"', body)))
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", body, flags=re.S | re.I)
    t = re.sub(r"<(tr|li|div|p|h\d|br)[^>]*>", "\n", t, flags=re.I)
    t = re.sub(r"<(td|th)[^>]*>", " | ", t, flags=re.I)
    t = H.unescape(re.sub(r"<[^>]+>", " ", t))
    t = "\n".join(re.sub(r"[ \t]+", " ", x).strip() for x in t.split("\n"))
    t = re.sub(r"\n{2,}", "\n", t)
    return t + "\n\n=== LINKS ===\n" + "\n".join(links)


def save(name, body):
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8").write(text(body))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--league", default="2669")
    ap.add_argument("--seasons", type=int, default=1, help="kaç geçmiş sezon (en yeniden)")
    ap.add_argument("--weeks", default="1-24")
    a = ap.parse_args()
    hist = get(f"{HOST}/nba/{a.league}")
    save("home", hist)
    for alt in ("/2025/nba/12155", "/2024/nba/12155"):                  # project docs mention league 12155 (an older season's id?)
        try:
            b = get(HOST + alt)
            save(alt.strip("/").replace("/", "_"), b)
            hist += b
        except Exception as e:
            print("yok", alt, e)
    past = []
    for y, lid in re.findall(r"/(\d{4})/nba/(\d+)", hist):
        if (y, lid) not in past:
            past.append((y, lid))
    past.sort(reverse=True)
    idx = {"past": past}
    w0, w1 = (int(x) for x in a.weeks.split("-"))
    for y, lid in past[: a.seasons]:
        base = f"{HOST}/{y}/nba/{lid}"
        save(f"{y}_{lid}_home", get(base))
        save(f"{y}_{lid}_h2h", get(f"{base}/headtoheadstats?pt=P&type=record"))
        for w in range(w0, w1 + 1):
            b = get(f"{base}?matchup_week={w}&module=matchups&lhst=matchups")
            save(f"{y}_{lid}_w{w:02d}", b)
    json.dump(idx, open(os.path.join(OUT, "index.json"), "w"), indent=1)
    print(json.dumps(idx))


if __name__ == "__main__":
    main()
