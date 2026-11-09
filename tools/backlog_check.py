"""Backlog denetimi (9 Kas: "bu hep önümüze geliyor, niye up to date kalamıyor").

    python3 tools/backlog_check.py          # rapor; HATA varsa çıkış kodu 1

HATA  aynı numara iki farklı işe verilmiş (başlıklar farklı) — numara çakışması (8–9 Kas: K183, K188–K192, K203–K209, OD34, F79).
UYARI açık bölümde (Bitti / Dev'de bölümlerinden önce) durumu "pkg-…'de" ya da "dev'de" olan satır → "Dev'de, canlıyı bekliyor"a taşınmalı.
UYARI açık bölümde durumu "yapıldı" / "bitti" diye başlayan satır → "Bitti"ye taşınmalı.
Eski (Ekim) Bitti satırlarındaki aynı başlıklı tekrarlar sayılmaz.
"""
import re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID = re.compile(r"^\| ([A-Z]+\d+) \|")
# 9 Kas'tan önceki çakışmalar (Ekim–3 Kas numaralaması; tarihçe, değiştirilmedi). Yeni numara bunları da tekrar kullanmaz.
OLD_DUP = {"K17", "K22", "F14", "K81", "K82", "K83", "K84"}


def title(line):
    m = re.search(r"\*\*(.+?)\*\*", line)
    return (m.group(1) if m else line.split("|")[3]).strip()[:40].lower()


def check(text):
    L = text.split("\n")
    sec = "open"; rows = []
    for i, l in enumerate(L):
        if l.startswith("## Dev'de"): sec = "dev"
        elif l.startswith("## Bitti"): sec = "done"
        m = ID.match(l)
        if m: rows.append((i + 1, m.group(1), sec, l))
    errs, warns = [], []
    by = {}
    for n, k, s, l in rows:
        by.setdefault(k, []).append((n, s, l))
    for k, v in by.items():
        ts = {title(l) for _, _, l in v}
        if k not in OLD_DUP and len(ts) > 1 and any(s != "done" for _, s, _ in v):
            errs.append(f"{k}: aynı numara {len(ts)} farklı işe verilmiş (satır {', '.join(str(n) for n, _, _ in v)})")
    for n, k, s, l in rows:
        if s != "open": continue
        cols = l.split("|"); st = cols[-4].strip().lower() if len(cols) >= 7 else ""
        if re.match(r"pkg-[a-z0-9]+'|dev'de", st):
            warns.append(f"{k} (satır {n}): durumu '{st[:40]}' → \"Dev'de, canlıyı bekliyor\"a taşı")
        elif re.match(r"(yapıldı|bitti|done)\b", st):
            warns.append(f"{k} (satır {n}): durumu '{st[:40]}' → \"Bitti\"ye taşı")
    return errs, warns


if __name__ == "__main__":
    e, w = check(open(os.path.join(ROOT, "docs/backlog.md")).read())
    for x in e: print("HATA ", x)
    for x in w: print("UYARI", x)
    print(f"{len(e)} hata · {len(w)} uyarı")
    sys.exit(1 if e else 0)
