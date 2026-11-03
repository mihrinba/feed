"""F37 · Claude yorumlarının yazım sonrası kontrolü (yapay zekâ yok). Claude yorum görevi advice.json'u yazdıktan sonra, push'tan önce çalıştırır:

    python3 collectors/check_takes.py            # son 24 saatte yazılanlar
    python3 collectors/check_takes.py --all      # hepsi

Kontroller (HATA = düzeltmeden push yok, UYARI = bak, gerekiyorsa düzelt):
  HATA   sakat takım arkadaşı: yorum, ESPN listesinde Out olan bir oyuncuya dakika / rol kayacağını söylüyor
         (ör. "minutes lean toward Suggs" — Suggs sakat; 2 Kas Anthony Black vakası).
  HATA   üslup: "Why:" gibi etiketle başlayan cümle; 5+ cümle (game / injury / trade / review en çok 4).
  UYARI  veride olmayan sayı: yorumdaki bir sayı o olayın events.json kaydında (ya da sakatlık / takvim bağlamında) yok.
  HATA   görüş yok: yorumda durum etiketi (Lock / Rental / Stream / Stash / Radar / Fade) geçmiyor (3 Kas'tan sonra yazılanlar).
  UYARI  uzun çizgi (—): üslup sabit olsun diye cümleler noktayla ayrılır.
Çıkış kodu: hata varsa 1."""
import datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import NBA_SEASON, RAW  # noqa: E402

ADV = os.path.join(NBA_SEASON, "advice.json")
EV = os.path.join(NBA_SEASON, "events.json")
GAIN = re.compile(r"\b(minutes?|role|touches|usage|shots?|starts?|starting|backcourt|frontcourt)\b[^.]{0,60}\b(to|toward|towards|for|lean|shift|go|goes|flow)\b", re.I)
NOT_GAIN = re.compile(r"\b(out|injur\w*|sidelined|returns?|back|without|absen\w*|miss\w*|sits|sitting|until)\b", re.I)
LABEL = re.compile(r"(^|\.\s+)[A-Z][a-z]+(?: [a-z]+)?:\s")
NUM = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(?![\w])")


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def sentences(t):
    return [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z])", t.strip()) if x]


def nums_in(obj):
    """Every number written anywhere in the event's data, in the forms a sentence may use (12, 12.0, 12.5, .45 → 45%, 45)."""
    s = json.dumps(obj, ensure_ascii=False)
    out = set()
    for x in re.findall(r"-?\d+(?:\.\d+)?", s):
        f = abs(float(x))
        out |= {x.lstrip("-"), str(int(f)) if f.is_integer() else x.lstrip("-"), f"{f:.1f}", str(round(f)), str(int(f))}
        if f < 1:                                   # shooting: .482 → 48.2 / 48
            out |= {f"{f * 100:.1f}", str(round(f * 100)), str(int(f * 100))}
    for d in re.findall(r"\d{4}-(\d{2})-(\d{2})", s):          # dates → day numbers ("around Nov 10")
        out |= {str(int(d[1])), str(int(d[0]))}
    return out


def main():
    allx = "--all" in sys.argv
    adv = load(ADV, {}).get("players") or {}
    ev = load(EV, {})
    E = {e["id"]: e for e in ev.get("events") or []}
    T = ev.get("teams") or {}
    out_names = {i["name"]: t for t, v in T.items() for i in v.get("injuries", []) if i.get("status") in ("Out", "Suspension")}
    for i in load(os.path.join(RAW, "espn_injuries.json"), []):
        if i.get("status") in ("Out", "Suspension"):
            out_names.setdefault(i["name"], "")
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    err, warn, n = [], [], 0
    for player, L in adv.items():
        for x in L:
            if not allx and x.get("at", "") < since:
                continue
            n += 1
            t, tag = x.get("text", ""), f"{player} [{x.get('id', '')}]"
            ss = sentences(t)
            if len(ss) > 4:
                err.append(f"{tag}: {len(ss)} cümle (en çok 4)")
            if LABEL.search(t):
                err.append(f"{tag}: etiketli cümle ({LABEL.search(t).group(0).strip()})")
            if x.get("kind") in ("game", "injury", "trade", "review", None) and x.get("at", "") >= "2026-11-03T10" and \
                    not re.search(r"\b(Lock|Rental|Stream|Stash|Radar|Fade)\b", t):
                err.append(f"{tag}: görüş cümlesi yok (etiket + kademe + dönem: \"Still a Lock around the Top 150 for the season.\")")
            if "—" in t:
                warn.append(f"{tag}: uzun çizgi (—)")
            me = set(player.replace("-", " ").split())
            for snt in ss:
                for m in out_names:
                    p_ = m.split(); last = p_[-1] if p_[-1] not in ("Jr.", "Sr.", "II", "III") else p_[-2]
                    if m == player or last in me:
                        continue
                    nm_ = r"(?:" + re.escape(m) + r"|(?<![\w-])" + re.escape(last) + r"(?![\w-]))"
                    for g in re.finditer(r"\b(toward|towards|to|lean|leans|shift|shifts|go|goes|flow|flows)\b([^.;]{0,50}?)" + nm_, snt, re.I):
                        if GAIN.search(snt[:g.end()]) and not NOT_GAIN.search(g.group(2)) and not NOT_GAIN.search(snt[g.end():g.end() + 40]):
                            err.append(f"{tag}: {m} sakat (Out) ama cümle ona dakika / rol veriyor: \"{snt[:140]}\"")
                            break
            e = E.get(x.get("id", ""))
            if e:
                ok = nums_in(e) | nums_in(T.get(e.get("team", ""), {}))
                for v in NUM.findall(t):
                    if v not in ok and float(v) > 3 and not re.fullmatch(r"20\d\d", v):
                        warn.append(f"{tag}: {v} veride yok")
    for x in err:
        print("HATA ", x)
    for x in warn:
        print("UYARI", x)
    print(f"{n} yorum kontrol edildi · {len(err)} hata · {len(warn)} uyarı")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
