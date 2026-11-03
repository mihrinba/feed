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
  HATA   görüş kaydı (player_state.json, kural v2+): window > 28 karakter (K59) · window'da oyuncunun kendi adı (K58) ·
         Lock / Rental / Stream + Below 150 (K54) · tanımsız kademe (K55: Top 25/50/75/100/125/150, Below 150).
  UYARI  dayanak tekrarı (K50): yorum olayın sezon ortalamalarından 3+ sayıyı tekrar ediyor.
  UYARI  dönüş yönü (K57): aynı cümlede bir dönüş ve "worth a look / add / pick up" (dönüş yedeğin dakikasını düşürür).
  UYARI  rv yok: kural sürümü yazılmamış yorum / görüş (v2'den sonra).
  HATA   (v5) kademe olmayan "Top N": yorumda / dosyada "Top 51", "Top 88" gibi (Ware, Bey): sıra "51st" / "#51", kademe sadece 25/50/…/150.
  HATA   (v5) kalıp açılış: yorum "X's question is…" ile başlıyor (v2 dersi; soruyu cevapla).
  UYARI  (v5) Rental bağlantısı: window'daki eksik oyuncu with_without'ta yok, 3'ten az maçla ya da başka bir eksikle aynı bölünme (ayrılamaz; Bey–Missi).
  UYARI  (v5) kademe geçen sezondan 2+ kademe düşük ve yorum nedenini ("last season") söylemiyor (Reaves: #27 → Top 100).
  HATA   (v6) komşu kademe kalıbı: bir yorumda iki ya da daha çok "not Top N" (Powell / Hayes / Markkanen: ezber "not Top 100 … not Top 50").
  UYARI  (v6) dönüş tarihi yok: yorum Out bir oyuncunun adını anıyor ama hiçbir dönüş tahmini / "no return date" yok (McCain).
  UYARI  (v6) upside kayıtta yok: son yorum bir tavandan söz ediyor ("Top 25 upside") ama görüş kaydında upside yok (Markkanen).
  UYARI  (v6) Fade geçen sezonla karşılaştırmıyor: yorumda "last season" / "last year" yok (Wiggins).
  HATA   (v7) sıra aralığı: "#85-88", "108th-129th" (Bey); tek sıra ya da kademe yaz. Kural v7 ve sonrası yazılanlarda HATA, öncekilerde UYARI.
  UYARI  (v7) karışık cümle: 50+ kelime ya da 8+ sayı tek cümlede (Reaves: 52 kelime, 11 sayı).
  UYARI  (v7) bulanık görüş: "Lock around the Top 150", "near Top 75", "Top 75 range" (Bey); "Expect a Top 150 player … (Lock)".
  UYARI  (v7) dönen cümle: "even though" / "although" (Ware); önce sonuç, neden ayrı cümlede.
  UYARI  (v7) elenen bağlantı: "too few to separate", "than with …" (Bey–Missi); elediğin oyuncuyu anma.
  UYARI  (v7) Radar'da upside yok (Ware): yüksek tavan kayda yazılır ve yorumda net söylenir.
Çıkış kodu: hata varsa 1."""
import datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import NBA_SEASON, RAW  # noqa: E402

ADV = os.path.join(NBA_SEASON, "advice.json")
STATE = os.path.join(NBA_SEASON, "player_state.json")
ORDER = ["Top 25", "Top 50", "Top 75", "Top 100", "Top 125", "Top 150", "Below 150"]
band = lambda r: min(6, (r - 1) // 25)
TIERS = {"Top 25", "Top 50", "Top 75", "Top 100", "Top 125", "Top 150", "Below 150"}
RET_LOOK = re.compile(r"\b(return\w*|back)\b.{0,80}\b(worth a (look|flier|add)|pick him up|add him)\b|\b(worth a (look|flier|add)|pick him up)\b.{0,80}\b(returns?|back)\b", re.I)
EV = os.path.join(NBA_SEASON, "events.json")
GAIN = re.compile(r"\b(minutes?|role|touches|usage|shots?|starts?|starting|backcourt|frontcourt)\b[^.]{0,60}\b(to|toward|towards|for|lean|shift|go|goes|flow)\b", re.I)
NOT_GAIN = re.compile(r"\b(out|injur\w*|sidelined|returns?|back|without|absen\w*|miss\w*|sits|sitting|until)\b", re.I)
LABEL = re.compile(r"(^|\.\s+)[A-Z][a-z]+(?: [a-z]+)?:\s")
NUM = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(?![\w])")
TOP_N = re.compile(r"\bTop[- ](\d+)\b", re.I)
OPENER = re.compile(r"^\s*[A-Z][\w.'’ -]{0,40}?['’]s? (?:main |big |real )?question (?:is|remains)\b")


def bad_top_n(t):
    """v5 (Ware "Top 51", Bey "Top 88"): "Top N" sadece kademe sayılarıyla; başka sayı sıra olarak yazılır ("51st", "#51")."""
    return [m.group(0) for m in TOP_N.finditer(t or "") if int(m.group(1)) not in (25, 50, 75, 100, 125, 150)]


NOT_TIER = re.compile(r"\bnot (?:a |the |even )?Top[- ](?:25|50|75|100|125|150)\b(?:,? (?:or|nor) (?:the )?Top[- ](?:25|50|75|100|125|150)\b)?", re.I)
DATE_HINT = re.compile(r"\b(Nov|Dec|Jan|Feb|Mar|Apr|May|October|November|December|January|February|March|April)\.?\s*\d+|~\s*\w|"
                       r"\bESPN\b|no return date|without a (?:return )?date|out for the season|season-ending|indefinitely|day-to-day|"
                       r"(?:this|next) week|tomorrow|tonight|in \w+ weeks?", re.I)
UPSIDE_TXT = re.compile(r"\bTop[- ](?:25|50|75|100|125)\b[^.]{0,12}\bupside\b|\bupside\b[^.]{0,30}\bTop[- ](?:25|50|75|100|125)\b", re.I)


RANK_RANGE = re.compile(r"#\d+\s*[-–]\s*#?\d+\b|\b\d+(?:st|nd|rd|th)\s*[-–]\s*\d+(?:st|nd|rd|th)\b")
VAGUE = re.compile(r"\b(?:around|near|close to) (?:the )?Top[- ](?:25|50|75|100|125|150)\b|\bTop[- ](?:25|50|75|100|125|150) (?:range|territory)\b", re.I)
TURN = re.compile(r"\b(even though|although)\b", re.I)
RULED_OUT = re.compile(r"\b(too few to separate|can'?t separate|cannot separate|than with [A-Z]|rather than [A-Z][a-z]+ [A-Z])", re.I)


def v7_issues(t):
    """v7 (Reaves / Bey / Ware): sade yazım kontrolleri. [(tür, ayrıntı)] — tür: range / long / vague / turn / ruled_out."""
    out = [("range", m.group(0)) for m in RANK_RANGE.finditer(t or "")]
    for snt in sentences(t or ""):
        w, n = len(snt.split()), len(NUM.findall(snt))
        if w >= 50 or n >= 8:
            out.append(("long", f"{w} kelime, {n} sayı: \"{snt[:80]}…\""))
    out += [("vague", m.group(0)) for m in VAGUE.finditer(t or "")]
    out += [("turn", m.group(0)) for m in TURN.finditer(t or "")]
    out += [("ruled_out", m.group(0)) for m in RULED_OUT.finditer(t or "")]
    return out


V7_MSG = {"range": "sıra aralığı (tek sıra ya da kademe yaz)", "long": "karışık cümle (bir cümle bir fikir)",
          "vague": "bulanık görüş (\"Expect a Top 150 player … (Lock)\")", "turn": "dönen cümle (önce sonuç, neden ayrı cümlede)",
          "ruled_out": "elenen bağlantı anılmış (sadece asıl sebebi yaz)"}


def rote_not_tiers(t):
    """v6 (Powell / Hayes / Markkanen): iki yönlü "not Top X … not Top Y" ezberi. Eşleşen ifadeler (2+ = kalıp)."""
    out = []
    for m in NOT_TIER.finditer(t or ""):
        out += [x.group(0) for x in TOP_N.finditer(m.group(0))]    # "not Top 25 or Top 50" = iki
    return out


def names_out_without_date(t, out_names, player="", team=None):
    """v6 (McCain): yorumda adı geçen Out oyuncular; metinde hiçbir dönüş ipucu yoksa listelenir (yoksa boş)."""
    if DATE_HINT.search(t or ""):
        return []
    me = set(player.replace("-", " ").split())
    hit = []
    for m in out_names:
        p_ = m.split()
        last = p_[-1] if p_[-1] not in ("Jr.", "Sr.", "II", "III") or len(p_) < 2 else p_[-2]
        if m == player or last in me or len(last) < 4 or (team and out_names[m] and out_names[m] != team):
            continue
        if re.search(r"(?<![\w-])" + re.escape(m if m in t else last) + r"(?![\w-])", t or ""):
            hit.append(m)
    return hit


def upside_unrecorded(t, view):
    """v6 (Markkanen): yorumda tavan var ("Top 25 upside") ama kayıtta upside yok."""
    return bool(UPSIDE_TXT.search(t or "")) and (view or {}).get("tag") in ("Lock", "Radar", "Stash") and not (view or {}).get("upside")


def rental_link_issue(window, ww):
    """v5 (Bey–Missi): Rental dönemindeki eksik oyuncu with_without'ta kanıtlı mı? Sorun metni ya da None."""
    m = re.search(r"until ([A-Z][\w.'’-]+(?: [A-Z][\w.'’-]+)*) returns", window or "")
    if not m or ww is None:
        return None
    who = m.group(1).split()[-1]
    hit = [w for w in ww if who in (w.get("teammate") or "").split()]
    if not hit:
        return f"{m.group(1)} with_without'ta yok (dakika farkı kanıtı yok)"
    h = hit[0]
    if (h.get("games_with") or 0) < 3:
        return f"{h['teammate']} varken sadece {h.get('games_with')} maç (kanıt zayıf)"
    same = [w["teammate"] for w in ww if w is not h and (w.get("with"), w.get("without")) == (h.get("with"), h.get("without"))]
    if same:
        return f"{h['teammate']} bölünmesi {', '.join(same)} ile aynı (aynı maçlar; hangisi etkili ayrılamaz)"
    return None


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
            if bad_top_n(t):
                err.append(f"{tag}: kademe olmayan sıra ifadesi {', '.join(bad_top_n(t))} (\"ranked 51st\" / \"#51\" de, kademe 25/50/75/100/125/150)")
            if x.get("at", "") >= "2026-11-03T17" and OPENER.search(t):
                err.append(f"{tag}: kalıp açılış (\"{OPENER.search(t).group(0).strip()}\"); soruyu cevapla")
            rn = rote_not_tiers(t)
            if len(rn) >= 2:
                err.append(f"{tag}: komşu kademe kalıbı ({' / '.join(rn)}); kademenin nedenini söyle, komşu sadece tartışmalıysa ve tek yönde (v6)")
            for kind_, det in v7_issues(t):
                (err if kind_ == "range" and (x.get("rv") or 0) >= 7 else warn).append(f"{tag}: v7 {V7_MSG[kind_]}: {det}")
            ev6 = E.get(x.get("id", "")) or {}
            nd = names_out_without_date(t, out_names, player, ev6.get("team") or (ev6.get("ctx") or {}).get("team") or x.get("team"))
            if nd:
                warn.append(f"{tag}: {', '.join(nd[:4])} Out ama yorumda dönüş tahmini yok (ESPN ~tarih ya da \"no return date yet\", v6)")
            if LABEL.search(t):
                err.append(f"{tag}: etiketli cümle ({LABEL.search(t).group(0).strip()})")
            if x.get("kind") in ("game", "injury", "trade", "review", None) and x.get("at", "") >= "2026-11-03T10" and \
                    not re.search(r"\b(Lock|Rental|Stream|Stash|Radar|Fade|Below 150|Below the Top 150)\b", t):
                err.append(f"{tag}: görüş cümlesi yok (etiket + kademe + dönem: \"Expect a Top 150 player for the rest of the season (Lock).\")")
            if x.get("at", "") >= "2026-11-03T13:30" and not x.get("rv"):
                warn.append(f"{tag}: rv (kural sürümü) yok")
            for snt in ss:
                if RET_LOOK.search(snt):
                    warn.append(f"{tag}: dönüş yönü? \"{snt[:120]}\" (dönüş yedeğin dakikasını düşürür)")
            ev_ = E.get(x.get("id", ""))
            if ev_ and ev_.get("kind") == "review":
                sv = {f"{v:.1f}" for v in ((ev_.get("ctx") or {}).get("season") or {}).values() if isinstance(v, (int, float))}
                rep_ = [v for v in NUM.findall(t) if v in sv]
                if len(rep_) >= 3:
                    warn.append(f"{tag}: dayanak tekrarı (ortalamalar üstte yazıyor): {', '.join(rep_)}")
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
    E_ctx = {e["player"]: e.get("ctx") or {} for e in E.values()}
    for pn, v in (load(os.path.join(NBA_SEASON, "player_notes.json"), {}).get("players") or {}).items():
        if (not allx and v.get("at", "") < since):
            continue
        for k in ("story", "question"):
            if bad_top_n(v.get(k)):
                warn.append(f"{pn} dosya ({k}): kademe olmayan sıra ifadesi {', '.join(bad_top_n(v.get(k)))}")
    for pn, v in (load(STATE, {}).get("players") or {}).items():
        if (v.get("rv") or 0) < 2 or (not allx and v.get("at", "") < since):
            continue
        w, tg, tr = v.get("window") or "", v.get("tag"), v.get("tier")
        p_ = pn.split(); ln = p_[-1] if p_[-1] not in ("Jr.", "Sr.", "II", "III") else p_[-2]
        if len(w) > 28:
            err.append(f"{pn} görüş: window {len(w)} karakter (en çok 28): \"{w}\"")
        if re.search(r"(?<![\w-])" + re.escape(ln) + r"(?![\w-])", w):
            err.append(f"{pn} görüş: window'da kendi adı: \"{w}\" (Stash → \"from his return ~<tarih>\")")
        if tr and tr not in TIERS:
            err.append(f"{pn} görüş: tanımsız kademe {tr}")
        ra = ((E_ctx.get(pn) or {}).get("rank") or {}).get("adjusted")
        if ra and tr in ORDER and tg not in ("Stash", "Fade") and abs(ORDER.index(tr) - band(ra)) >= 2:
            warn.append(f"{pn} görüş: kademe {tr} ama düzeltilmiş sıra #{ra} ({ORDER[band(ra)]}); nedenini yorumda söyle ya da kademeyi düzelt")
        if tg == "Stash" and re.search(r"~?\s*(Nov|Dec|Jan|Feb|Mar|Apr)\s+\d+", w or ""):
            import datetime as _d
            m_ = re.search(r"(Nov|Dec|Jan|Feb|Mar|Apr)\s+(\d+)", w)
            mo = {"Nov": 11, "Dec": 12, "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4}[m_.group(1)]
            yr = _d.date.today().year + (1 if mo < _d.date.today().month and mo <= 4 else 0)
            try:
                if (_d.date(yr, mo, int(m_.group(2))) - _d.date.today()).days < 7:
                    err.append(f"{pn} görüş: Stash ama dönüş 7 günden yakın ({w}); Stash en az ~1 hafta dışarıda olana (v3)")
            except ValueError:
                pass
        cx = E_ctx.get(pn) or {}
        if tg == "Rental":
            li = rental_link_issue(w, cx.get("with_without"))
            if li:
                warn.append(f"{pn} görüş: Rental bağlantısı zayıf: {li}")
        sea = cx.get("seasons") or []
        if tr in ORDER and tg in ("Lock", "Rental") and sea and isinstance(sea[0][-1], int) and \
                ORDER.index(tr) - band(sea[0][-1]) >= 2:
            lt = max((y for y in adv.get(pn) or []), key=lambda y: y.get("at", ""), default={}).get("text", "")
            if not re.search(r"last season|last year|\b20\d\d-\d\d\b", lt, re.I):
                warn.append(f"{pn} görüş: kademe {tr}, geçen sezon #{sea[0][-1]}; neden daha aşağı, yorumda söylenmeli")
        lt6 = max((y for y in adv.get(pn) or []), key=lambda y: y.get("at", ""), default={}).get("text", "")
        if upside_unrecorded(lt6, v):
            warn.append(f"{pn} görüş: yorum tavandan söz ediyor ama kayıtta upside yok (v6)")
        if tg == "Fade" and lt6 and not re.search(r"last season|last year|\b20\d\d-\d\d\b", lt6, re.I):
            warn.append(f"{pn} görüş: Fade ama yorum geçen sezonla karşılaştırmıyor (v6: sıra, dakika, isabet, kategoriler)")
        if tg == "Radar" and (v.get("rv") or 0) >= 7 and not v.get("upside"):
            warn.append(f"{pn} görüş: Radar ama upside yok (v7, Ware): tetik gelirse hangi kademe, kayda yaz")
        if tg in ("Rental", "Stream") and v.get("upside"):
            err.append(f"{pn} görüş: {tg} tek kademe; upside yazılmaz (v4)")
        if tg == "Rental" and not re.search(r"(returns?|back)\b|~\s*(Nov|Dec|Jan|Feb|Mar|Apr)", w or ""):
            err.append(f"{pn} görüş: Rental dönemi kim / ne zaman belli değil: \"{w}\" (until X returns ~tarih)")
        if tr == "Below 150" and tg in ("Lock", "Rental", "Stream", "Stash"):
            err.append(f"{pn} görüş: {tg} + Below 150 olmaz (etiket yok, Radar ya da Fade)")
    for x in err:
        print("HATA ", x)
    for x in warn:
        print("UYARI", x)
    print(f"{n} yorum kontrol edildi · {len(err)} hata · {len(warn)} uyarı")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
