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
  UYARI  (v11, OD23, toplu) aynı çalışmadaki v11 görüşlerin %90+'ı (en az 10) aynı aralık genişliğinde: aralık oyuncuya göre (check_range_spread).
v8 (STRICT_V): bulanık görüş, dönen cümle, karışık cümle ve dönüş tarihi olmayan Out adı HATA olur (rv ≥ 8 yazılanlarda).
Çıkış kodu: hata varsa 1 (--report ile her zaman 0). --json PATH: panel için kodlu özet (reports/lint.json).
Fonksiyonlar: check_take / check_view (collectors/lab.py ve testler de kullanır)."""
import datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import NBA_SEASON, RAW  # noqa: E402
import tiers as TR  # noqa: E402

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
    return [m.group(0) for m in TOP_N.finditer(t or "") if int(m.group(1)) not in (10, 20, 25, 35, 50, 60, 75, 80, 100, 120, 125, 150, 160)]   # v9 adds 10 / 80 / 120 / 160; v11 20 / 35 / 60


NOT_TIER = re.compile(r"\bnot (?:a |the |even )?Top[- ](?:10|20|25|35|50|60|75|80|100|120|125|150|160)\b(?:,? (?:or|nor) (?:the )?Top[- ](?:10|20|25|35|50|60|75|80|100|120|125|150|160)\b)?", re.I)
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
        if m not in t and re.search(r"\b[A-Z][a-z'’.]+ " + re.escape(last) + r"\b", t or ""):
            continue          # another player with the same surname is named in full ("Ziaire Williams" is not "Grant Williams")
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


# Two axes (Serhat 3 Kas): how we said it (ifade / style) and whether what we said holds up (mantık / logic). Outcome accuracy is
# the third measure, later, in take_eval.py. Every check code belongs to one axis; the dashboard and the lab gate count them apart.
AXIS = {
    "v9_tag": "logic", "v9_role": "logic", "v9_ros": "logic", "v9_now": "logic", "v9_borrowed_window": "logic", "v9_out_window": "logic",
    "v9_upside": "logic", "v9_upside_p": "logic", "v9_upside_low": "logic", "v9_tag_word": "style",
    "v10_now_why": "style", "v10_same_twice": "style", "v10_now_word": "style", "v10_now_why_len": "style", "v10_low_ceiling": "logic", "v10_suppress": "logic", "v10_returning_mate": "logic", "v10_split_no_date": "logic", "v10_late_trend": "logic", "v11_range": "logic", "v11_range_order": "logic", "v11_range_wide": "logic", "v11_ros_in_range": "logic", "v11_tier_in_range": "logic", "v11_window_date": "logic", "v11_window_short": "logic", "v11_scen_n": "style", "v11_scen": "logic", "v11_scen_side": "logic", "v11_scen_len": "style", "v11_scen_own_miss": "logic", "v11_label": "logic", "v11_old_field": "style", "v11_old_tier": "style", "v11_range_same": "logic",
    "proj_w": "logic", "proj_b2b": "logic", "proj_min": "logic", "proj_why": "style",
    # ifade: how it reads
    "sentences": "style", "top_n": "style", "opener": "style", "not_tier": "style", "range": "style", "long": "style", "vague": "style",
    "turn": "style", "label": "style", "dash": "style", "repeat_basis": "style", "ruled_out": "style", "no_rv": "style",
    "window_len": "style", "window_self": "style", "tier_unknown": "style",
    # mantık: what it claims
    "no_view": "logic", "no_return_date": "logic", "return_dir": "logic", "injured_gain": "logic", "num_not_in_data": "logic",
    "tier_vs_adjusted": "logic", "stash_short": "logic", "rental_link": "logic", "below_last_season": "logic",
    "upside_unrecorded": "logic", "fade_no_last_season": "logic", "radar_no_upside": "logic", "short_upside": "logic",
    "rental_window": "logic", "below150_tag": "logic", "role_from_returning": "logic", "flip_no_new_data": "logic",
}
MAX_CHARS = 600   # OD13 (Serhat 8 Kas): 2280 yorumda p99 = 489 karakter (en uzun 666) → güvenli sınır 500 + 100
STRICT_V = 8   # v8: the most frequent v7 warnings become errors (vague view, turning sentence, long sentence, Out name without return)


def check_take(player, x, E, T, out_names, strict=None):
    """One take → [(level, code, message)]. level: "HATA" / "UYARI". Used by main(), collectors/lab.py and tests.
    E: events by id (for the data behind the take), T: team context, out_names: {name: team} of Out / Suspension players."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    t, rv = x.get("text", ""), x.get("rv") or 0
    hard = (strict if strict is not None else rv) >= STRICT_V
    ss = sentences(t)
    if len(t) > MAX_CHARS:   # OD13 (Serhat 8 Kas): cümle sayısı yerine karakter sınırı
        add("HATA", "sentences", f"{len(t)} karakter (en çok {MAX_CHARS})")
    if (x.get("rv") or 0) >= TR.V11:   # v11 (8 Kas): kademe adları 10 / 20 / 35 / 60 / 100 / 150 / 150+
        old = [m.group(0) for m in TOP_N.finditer(t) if int(m.group(1)) in (25, 50, 75, 80, 120, 125, 160)] + re.findall(r"\b160\+|outside the Top 160", t)
        if old:
            add("HATA", "v11_old_tier", f"eski kademe adı {', '.join(old[:3])} (v11: Top 10 / 20 / 35 / 60 / 100 / 150 / 150+)")
    if bad_top_n(t):
        add("HATA", "top_n", f"kademe olmayan sıra ifadesi {', '.join(bad_top_n(t))} (\"ranked 51st\" / \"#51\" de)")
    if x.get("at", "9") >= "2026-11-03T17" and OPENER.search(t):
        add("HATA", "opener", f"kalıp açılış (\"{OPENER.search(t).group(0).strip()}\"); soruyu cevapla")
    rn = rote_not_tiers(t)
    if len(rn) >= 2:
        add("HATA", "not_tier", f"komşu kademe kalıbı ({' / '.join(rn)}); kademenin nedenini söyle (v6)")
    for kind_, det in v7_issues(t):
        lv = "HATA" if (kind_ == "range" and rv >= 7) or (hard and kind_ in ("vague", "turn", "long")) else "UYARI"
        add(lv, kind_, f"v7 {V7_MSG[kind_]}: {det}")
    ev6 = E.get(x.get("id", "")) or {}
    nd = names_out_without_date(t, out_names, player, ev6.get("team") or (ev6.get("ctx") or {}).get("team") or x.get("team"))
    if nd:
        add("HATA" if hard else "UYARI", "no_return_date", f"{', '.join(nd[:4])} Out ama yorumda dönüş tahmini yok (v6)")
    if LABEL.search(t):
        add("HATA", "label", f"etiketli cümle ({LABEL.search(t).group(0).strip()})")
    if (x.get("rv") or 0) >= 9 and re.search(r"\((Lock|Rental|Stream|Stash|Radar|Fade)\)|\b(Lock|Rental|Stash|Radar)\b", t):
        add("HATA", "v9_tag_word", "v9'da etiket kelimesi yok (Lock / Rental / Stash / Radar / Fade)")
    if (x.get("rv") or 0) >= 9 and x.get("kind") in ("game", "injury", "trade", "review", "status", None) and \
            not re.search(r"\bTop (10|20|25|35|50|60|80|100|120|150|160)\b|1[56]0\+|outside the Top 1[56]0", t):
        add("HATA", "no_view", "görüş cümlesi yok (v9: \"Expect a Top 50 player for the rest of the season.\")")
    elif (x.get("rv") or 0) < 9 and x.get("kind") in ("game", "injury", "trade", "review", None) and x.get("at", "9") >= "2026-11-03T10" and \
            not re.search(r"\b(Lock|Rental|Stream|Stash|Radar|Fade|Below 150|Below the Top 150)\b", t):
        add("HATA", "no_view", "görüş cümlesi yok (\"Expect a Top 150 player for the rest of the season (Lock).\")")
    if x.get("at", "9") >= "2026-11-03T13:30" and not x.get("rv"):
        add("UYARI", "no_rv", "rv (kural sürümü) yok")
    for snt in ss:
        if RET_LOOK.search(snt):
            add("UYARI", "return_dir", f"dönüş yönü? \"{snt[:120]}\" (dönüş yedeğin dakikasını düşürür)")
    if ev6.get("kind") == "review":
        sv = {f"{v:.1f}" for v in ((ev6.get("ctx") or {}).get("season") or {}).values() if isinstance(v, (int, float))}
        rep_ = [v for v in NUM.findall(t) if v in sv]
        if len(rep_) >= 3:
            add("UYARI", "repeat_basis", f"dayanak tekrarı (ortalamalar üstte yazıyor): {', '.join(rep_)}")
    if "—" in t:
        add("UYARI", "dash", "uzun çizgi (—)")
    me = set(player.replace("-", " ").split())
    for snt in ss:
        for m in out_names:
            p_ = m.split(); last = p_[-1] if p_[-1] not in ("Jr.", "Sr.", "II", "III") else p_[-2]
            if m == player or last in me:
                continue
            nm_ = r"(?:" + re.escape(m) + r"|(?<![\w-])" + re.escape(last) + r"(?![\w-]))"
            for g in re.finditer(r"\b(toward|towards|to|lean|leans|shift|shifts|go|goes|flow|flows)\b([^.;]{0,50}?)" + nm_, snt, re.I):
                if GAIN.search(snt[:g.end()]) and not NOT_GAIN.search(g.group(2)) and not NOT_GAIN.search(snt[g.end():g.end() + 40]):
                    add("HATA", "injured_gain", f"{m} sakat (Out) ama cümle ona dakika / rol veriyor: \"{snt[:140]}\"")
                    break
    if ev6:
        ok = nums_in(ev6) | nums_in(T.get(ev6.get("team", ""), {}))
        tiers_in_text = {m.group(1) for m in TOP_N.finditer(t)} | ({"150"} if re.search(r"\bBelow (?:the )?(?:Top )?150\b", t) else set()) | ({"160", "150"} if re.search(r"\b1[56]0\+|outside the Top 1[56]0", t) else set())   # tiers are not data claims
        for v in NUM.findall(t):
            if v not in ok and v not in tiers_in_text and float(v) > 3 and not re.fullmatch(r"20\d\d", v):
                add("UYARI", "num_not_in_data", f"{v} veride yok")
    return out


OWN_MISS = re.compile(r"^\s*(if|when)?\s*(he|his)\b[^,;]*\b(miss(es|ing)?|sits?|rests?|injur\w*|out)\b", re.I)


def check_v11(pn, v, cx, last_text):
    """v11 görüş kaydı: aralık, senaryolar, kısa dönem, etiket (claude_yorum.md "v11 — görüş kartı")."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    O = TR.ORDER
    for key in ("ros_range", "now_range"):
        r = v.get(key)
        if key == "ros_range" and not r:
            add("HATA", "v11_range", "ros_range yok ([en iyi, en kötü] kademe)")
            continue
        if r is None:
            continue
        if not (isinstance(r, list) and len(r) == 2 and all(x in O for x in r)):
            add("HATA", "v11_range", f"{key} iki v11 kademesi olmalı: {r}")
            continue
        a, b = O.index(r[0]), O.index(r[1])
        if a > b:
            add("HATA", "v11_range_order", f"{key} önce iyi kademe: {r}")
        if abs(b - a) > 2:
            add("HATA", "v11_range_wide", f"{key} en çok 3 kademe: {r}")
    lo, hi = TR.rng(v)
    if v.get("ros") in O and lo is not None and not (lo <= O.index(v["ros"]) <= hi):
        add("HATA", "v11_ros_in_range", f"ros {v['ros']} ros_range {v.get('ros_range')} içinde değil")
    if v.get("tier") in O and v.get("now_range"):
        nlo, nhi = TR.rng(v, "now_range")
        if nlo is not None and not (nlo <= O.index(v["tier"]) <= nhi):
            add("HATA", "v11_tier_in_range", f"tier {v['tier']} now_range {v.get('now_range')} içinde değil")
    # kısa dönem en az bir hafta (Serhat 8 Kas)
    we = v.get("window_end")
    if v.get("now_range") and v.get("role") != "out":
        try:
            d = (dt.date.fromisoformat(we) - dt.date.fromisoformat((v.get("at") or "")[:10])).days if we else None
        except ValueError:
            d = None
        if d is None:
            add("HATA", "v11_window_date", "now_range var ama window_end yok: kısa dönem sadece tarihli olayla")
        elif d < TR.WINDOW_MIN_DAYS:
            add("HATA", "v11_window_short", f"kısa dönem {d} gün (en az {TR.WINDOW_MIN_DAYS}): bir iki maçlık yokluk grafiğe girmez, now_range yazma")
    # senaryolar: en çok 2, hedef bandın dışında ve yönüne uygun, koşul maç başı değeri değiştirebilecek bir şey
    sc = v.get("scenarios") or []
    if len(sc) > 2:
        add("HATA", "v11_scen_n", f"{len(sc)} senaryo (en çok 2)")
    for x in sc:
        d_, t_, c_ = (x or {}).get("dir"), (x or {}).get("tier"), ((x or {}).get("if") or "").strip()
        if d_ not in ("up", "down") or t_ not in O or not c_:
            add("HATA", "v11_scen", f"senaryo dir (up / down), tier (v11) ve if gerekli: {x}")
            continue
        if lo is not None and ((d_ == "up" and O.index(t_) >= lo) or (d_ == "down" and O.index(t_) <= hi)):
            add("HATA", "v11_scen_side", f"senaryo {d_} → {t_} bandın ({v.get('ros_range')}) dışında ve yönünde değil")
        if len(c_) > 40:
            add("UYARI", "v11_scen_len", f"senaryo koşulu {len(c_)} karakter (en çok 40): \"{c_}\"")
        if OWN_MISS.search(c_):
            add("HATA", "v11_scen_own_miss", f"\"{c_}\": maç kaçırmak maç başı değeri değiştirmez; koşul dakika / rol / isabet / kullanım olmalı")
    # etiket koddan hesaplanır; yazdıysa tutarlı olmalı
    rk = (cx or {}).get("rank") or {}
    rs, gp = rk.get("season"), (cx or {}).get("gp", 0)
    lb = TR.label(v, rs, gp, rk.get("last14"))
    if v.get("label") and v["label"] != lb:
        add("UYARI", "v11_label", f"label {v['label']} ama veriden {lb}: etiketi yazma ya da aralığı düzelt")
    for k in ("upside", "upside_p", "upside_if"):
        if v.get(k):
            add("HATA", "v11_old_field", f"v11'de {k} yok: senaryolara taşı")
    return out


RANGE_SAME_SHARE, RANGE_SAME_MIN = 0.9, 10   # OD23: toplu kontrol eşiği (en az 10 v11 görüş, %90+ aynı genişlik)


def check_range_spread(views):
    """OD23 (8 Kas review): görüş aralığı oyuncuya göre (yıldız / rolü sabit 1 kademe, normal 2, dönüş / rol belirsiz / çaylak 3).
    Tek görüşte değil, aynı çalışmada yazılanların toplamında bakılır: `views` = {oyuncu: görüş}; v11 görüşlerin RANGE_SAME_SHARE+'ı
    aynı genişlikteyse [("UYARI", "v11_range_same", mesaj)] (317 görüşün 317'si 2 kademeydi: mor bant belirsizlik farkı göstermiyordu)."""
    from collections import Counter
    w = Counter()
    for v in (views or {}).values():
        if (v or {}).get("rv", 0) >= TR.V11:
            lo, hi = TR.rng(v)
            if lo is not None and v.get("ros_range"):
                w[hi - lo + 1] += 1
    n = sum(w.values())
    if n < RANGE_SAME_MIN:
        return []
    k, c = w.most_common(1)[0]
    if c / n < RANGE_SAME_SHARE:
        return []
    dist = " · ".join(f"{x} kademe {w[x]}" for x in sorted(w))
    return [("UYARI", "v11_range_same", f"{n} görüşün {c}'i (%{round(100 * c / n)}) {k} kademe genişliğinde ({dist}): aralık oyuncuya göre "
             "(yıldız / rolü sabit 1, normal 2, dönüş / rol belirsiz / çaylak 3)")]


def check_view(pn, v, cx, last_text, team_inj=None):
    """One saved view (player_state.json) → [(level, code, message)]. cx: the player's event ctx (or {}), last_text: his newest take."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    w, tg, tr = v.get("window") or "", v.get("tag"), v.get("tier")
    v9 = (v.get("rv") or 0) >= 9
    OR = TR.order(v.get("rv"))
    if v9:     # v9 (4 Kas): no tags; role own / borrowed / out stands in for the old Lock / Rental / Stash in the checks below
        OR = TR.order(v.get("rv"))
        O, bd, tg = OR, (lambda r: OR.index(TR.band(r, v.get("rv")))), TR.legacy_tag(v)
    else:
        O, bd = ORDER, band
    p_ = pn.split(); ln = p_[-1] if p_[-1] not in ("Jr.", "Sr.", "II", "III") else p_[-2]
    if len(w) > 28:
        add("HATA", "window_len", f"window {len(w)} karakter (en çok 28): \"{w}\"")
    if re.search(r"(?<![\w-])" + re.escape(ln) + r"(?![\w-])", w):
        add("HATA", "window_self", f"window'da kendi adı: \"{w}\"")
    if tr and (tr not in OR if v9 else tr not in TIERS):
        add("HATA", "tier_unknown", f"tanımsız kademe {tr}")
    if v9:
        if v.get("tag"):
            add("HATA", "v9_tag", f"v9'da etiket yok (tag: {v['tag']})")
        if v.get("role") not in TR.ROLES:
            add("HATA", "v9_role", f"role own / borrowed / out olmalı: {v.get('role')}")
        if v.get("ros") not in OR:
            add("HATA", "v9_ros", f"ros kademesi yok ya da tanımsız: {v.get('ros')}")
        if not tr and v.get("role") != "out":
            add("HATA", "v9_now", "Şimdi (tier) yok; sadece role out'ta boş olur")
        if v.get("role") == "borrowed" and not re.search(r"(returns?|back)\b|~\s*(Nov|Dec|Jan|Feb|Mar|Apr)", w):
            add("HATA", "v9_borrowed_window", f"ödünç rolün dönemi kim / ne zaman belli değil: \"{w}\"")
        if v.get("role") == "out" and not (w or v.get("return")):
            add("HATA", "v9_out_window", "sakat ama dönüş (window / return) yok")
        if v.get("upside"):
            if v["upside"] not in OR:
                add("HATA", "v9_upside", f"upside kademesi tanımsız: {v['upside']}")
            if v.get("upside_p") not in TR.UPSIDE_P or not (v.get("upside_if") or "").strip():
                add("HATA", "v9_upside_p", "upside için upside_p (low / mid / high) ve upside_if (ne olursa) gerekli")
            ref = v.get("ros") or tr
            if v["upside"] in OR and ref in OR and OR.index(v["upside"]) >= OR.index(ref):
                add("HATA", "v9_upside_low", f"upside {v['upside']}, ROS {ref}'tan iyi değil")
    if re.search(r"\bTop \d+( player)? (right )?now\b", last_text or ""):   # 6 Kas: dönem söylenir
        add("UYARI", "v10_now_word", "\"Top N now\": dönemi söyle (\"until X returns (~tarih)\" / \"for the next two weeks\")")
    if re.search(r"now and (for )?the rest of the season|\bExpect (an? (Top|player)|him outside)", last_text or ""):   # 6 Kas (Serhat): Şimdi = ROS ise tek ifade
        add("UYARI", "v10_same_twice", "\"now and for the rest of the season\" / \"Expect a … player\": aynıysa tek ifade (\"A Top 50 player.\", \"Outside the Top 160.\")")
    if (v.get("rv") or 0) >= 10:   # v10 (5 Kas)
        nw = (v.get("now_why") or "").strip()
        if not nw:
            add("UYARI", "v10_now_why", "now_why yok (Quick catch-up'taki \"neden şimdi\" cümlesi)")
        elif len(nw) > 110:
            add("UYARI", "v10_now_why_len", f"now_why {len(nw)} karakter (en çok 110)")
        car = [c[3] for c in (((cx or {}).get("history") or {}).get("career") or [])[:3] if len(c) > 3 and isinstance(c[3], int)]
        ros = v.get("ros")
        if car and ros in OR and OR.index(ros) <= OR.index(OR[4]) and min(car) > TR.scale(v.get("rv"))[1][OR[4]][1] \
                and not re.search(r"role|start|minutes|usage|rotation", last_text or "", re.I):
            add("UYARI", "v10_low_ceiling", f"ROS {ros} ama son üç sezonun en iyisi #{min(car)}; rol büyüdüyse yorumda söyle (v10-2)")
        rs = ((cx or {}).get("rank") or {}).get("season")
        if rs and tr in OR and (cx or {}).get("gp", 0) >= 7 and v.get("role") == "own" \
                and OR.index(tr) - OR.index(TR.band(rs, v.get("rv"))) >= 2:
            add("UYARI", "v10_suppress", f"7+ maç gerçek rolde #{rs} ({TR.band(rs, v.get("rv"))}) ama Şimdi {tr}: sürdürülemez sayıyı adıyla söyle (v10-1)")
    if (v.get("rv") or 0) >= 10 and v.get("role") == "own" and tr in OR and v.get("ros") in OR and tr != v.get("ros") \
            and not (v.get("window") or v.get("window_end")):   # kural 13 (Serhat 6 Kas): ayrımı sadece tarihli olay yapar
        add("UYARI", "v10_split_no_date", f"kısa vade {tr} ≠ ROS {v.get('ros')} ama dönem / tarih yok: sadece şans farkıysa tek kademe (kural 13)")
    if (v.get("rv") or 0) >= 10 and cx:   # 6 Kas (podcast karşılaştırması)
        # kural 10 (OD10): 14 gün içinde dönen, aynı mevkide rotasyon oyuncusu (18+ dk) yorumda adıyla geçer
        mypos = set((cx.get("pos") or "").replace("-", "")) or None
        for x in (((cx.get("team_ctx") or {}).get("returns_14d")) or []):
            nm, pos_, mp = x[0], (x[3] if len(x) > 3 else "") or "", (x[4] if len(x) > 4 else None) or 0
            if mp < 18 or (mypos and pos_ and not (set(pos_) & mypos)):
                continue
            q = nm.split(); l2 = q[-1] if q[-1] not in ("Jr.", "Sr.", "II", "III") else q[-2]
            if not re.search(r"\b" + re.escape(l2) + r"\b", (last_text or "") + " " + (v.get("window") or "") + " " + (v.get("changes") or "")):
                add("UYARI", "v10_returning_mate", f"{nm} ({pos_}, {mp} dk) {x[2]} dönüyor; yorumda ya da dönemde yok (kural 10)")
        # kural 11 (OD2): geçen sezonun son 3 ayı kariyerden 3+ puan aşağıdaysa "kariyerine döner" demeden önce o seviyeye bak
        late = ((((cx.get("history") or {}).get("seasons") or {}).get("2025-26") or {}).get("late") or {})
        if late and re.search(r"career", last_text or "", re.I) and re.search(r"(come|bounce|climb|return|revert|regress)s? back|should (rise|return)|back (up|toward)", last_text or "", re.I):
            fg = late.get("fg") or [None, None]
            tp = late.get("tp") or [None, None]
            if (fg[0] and fg[1] and fg[0] - fg[1] >= .03) or (tp[0] and tp[1] and tp[0] - tp[1] >= .04):
                add("UYARI", "v10_late_trend", f"geçen sezonun son 3 ayı düşük (FG {fg}, 3P {tp}); dönüş hedefi kariyer değil o seviye (kural 11)")
    ra = ((cx or {}).get("rank") or {}).get("adjusted")
    if ra and tr in O and tg not in ("Stash", "Fade") and abs(O.index(tr) - bd(ra)) >= 2:
        add("UYARI", "tier_vs_adjusted", f"kademe {tr} ama düzeltilmiş sıra #{ra} ({O[bd(ra)]}); nedenini yorumda söyle ya da kademeyi düzelt")
    if tg == "Stash" and re.search(r"~?\s*(Nov|Dec|Jan|Feb|Mar|Apr)\s+\d+", w or ""):
        m_ = re.search(r"(Nov|Dec|Jan|Feb|Mar|Apr)\s+(\d+)", w)
        mo = {"Nov": 11, "Dec": 12, "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4}[m_.group(1)]
        td = dt.date.fromisoformat(v["at"][:10]) if v.get("at") else dt.date.today()   # judged on the day it was written
        yr = td.year + (1 if mo < td.month and mo <= 4 else 0)
        try:
            if (dt.date(yr, mo, int(m_.group(2))) - td).days < 7:
                add("HATA", "stash_short", f"{'out' if v9 else 'Stash'} ama dönüş 7 günden yakın ({w}); kısa yokluk Şimdi'yi boşaltmaz (role own + yorumda kısa yokluk)" if v9 else f"Stash ama dönüş 7 günden yakın ({w}); Stash en az ~1 hafta dışarıda olana (v3)")
        except ValueError:
            pass
    if tg == "Rental":
        li = rental_link_issue(w, (cx or {}).get("with_without"))
        if li:
            add("UYARI", "rental_link", f"Rental bağlantısı zayıf: {li}")
    sea = (cx or {}).get("seasons") or []
    if tr in O and tg in ("Lock", "Rental") and sea and isinstance(sea[0][-1], int) and O.index(tr) - bd(sea[0][-1]) >= 2:
        if not re.search(r"last season|last year|\b20\d\d-\d\d\b", last_text, re.I):
            add("UYARI", "below_last_season", f"kademe {tr}, geçen sezon #{sea[0][-1]}; neden daha aşağı, yorumda söylenmeli")
    if upside_unrecorded(last_text, v):
        add("UYARI", "upside_unrecorded", "yorum tavandan söz ediyor ama kayıtta upside yok (v6)")
    if tg == "Fade" and last_text and not re.search(r"last season|last year|\b20\d\d-\d\d\b", last_text, re.I):
        add("UYARI", "fade_no_last_season", "Fade ama yorum geçen sezonla karşılaştırmıyor (v6)")
    if tg == "Radar" and (v.get("rv") or 0) >= 7 and not v.get("upside"):
        add("UYARI", "radar_no_upside", "Radar ama upside yok (v7)")
    if tg in ("Rental", "Stream") and v.get("upside") and not v9:   # v9: a borrowed role may carry an upside (with its probability)
        add("HATA", "short_upside", f"{tg} tek kademe; upside yazılmaz (v4)")
    pj = v.get("proj")      # F32 (4 Kas): projection weights Claude writes with the view
    if pj is not None:
        w_ = pj.get("w") if isinstance(pj, dict) else None
        if not isinstance(w_, dict) or not w_ or any(k not in ("season", "l14", "l7", "prev") or not isinstance(x, (int, float)) or x < 0 for k, x in w_.items()) \
                or sum(w_.values()) <= 0:
            add("HATA", "proj_w", f"proj.w sayısal ağırlıklar olmalı (season / l14 / l7 / prev, ≥ 0, toplam > 0): {w_}")
        if isinstance(pj, dict) and pj.get("b2b") not in (None, "plays", "rests"):
            add("HATA", "proj_b2b", f"proj.b2b \"plays\" ya da \"rests\" olmalı: {pj.get('b2b')}")
        if isinstance(pj, dict) and pj.get("min") is not None and not (isinstance(pj["min"], (int, float)) and 0 < pj["min"] <= 48):
            add("HATA", "proj_min", f"proj.min 0–48 arası sayı olmalı: {pj.get('min')}")
        if isinstance(pj, dict) and not (pj.get("why") or "").strip():
            add("HATA", "proj_why", "proj.why boş")
    if tg == "Rental" and not re.search(r"(returns?|back)\b|~\s*(Nov|Dec|Jan|Feb|Mar|Apr)", w or ""):
        add("HATA", "rental_window", f"Rental dönemi kim / ne zaman belli değil: \"{w}\"")
    # 4 Kas (Jalen Smith: Lock · Top 125, oysa rolü Claxton'ın yokluğundan ve Claxton o hafta dönüyordu): geçmişinin 2+ kademe üstünde
    # sezonluk bir görüş, takımda birkaç gün içinde dönecek bir eksik varken kanıt ister.
    best = min((bd(x[-1]) for x in sea[:3] if isinstance(x[-1], int)), default=None)
    if tr in O and tg == "Lock" and best is not None and best - O.index(tr) >= 2 and v.get("at"):
        d0 = dt.date.fromisoformat(v["at"][:10])
        soon = [i["name"] for i in (team_inj or []) if i.get("name") != pn and i.get("status") in ("Out", "Suspension", "Day-To-Day")
                and i.get("return") and 0 <= (dt.date.fromisoformat(i["return"][:10]) - d0).days <= 7]
        if soon:
            add("UYARI", "role_from_returning", f"{tr} sezon boyu, ama son sezonlarda en iyi {O[best]}; {', '.join(soon[:3])} 7 gün içinde dönüyor: rol o eksikten mi geliyor? (Jalen Smith dersi)")
    # 4 Kas (pilot v7 ile başlangıç aynı veriyle 23 oyuncunun 9'unda farklı kademe verdi): yeni maç yokken görüş değişiyorsa nedeni yazılmalı.
    pv = (cx or {}).get("view") or {}
    if pv.get("tier") in O and tr in O and pv.get("tier") != tr and pv.get("at") and not (v9 and (pv.get("rv") or 0) < 9):   # a v8 → v9 rewrite changes the scale
        new_games = [m for m in (cx or {}).get("minutes") or [] if m and f"{pv['at'][:4]}-{m[0]}" > pv["at"][:10]]
        if not new_games:
            add("UYARI", "flip_no_new_data", f"{pv['tier']} → {tr} ama önceki görüşten beri maç yok: neyin değiştiğini yorumda söyle (yeni haber, düzeltme) ya da önceki görüşte kal")
    if tr == "Below 150" and tg in ("Lock", "Rental", "Stream", "Stash"):
        add("HATA", "below150_tag", f"{tg} + Below 150 olmaz (etiket yok, Radar ya da Fade)")
    if (v.get("rv") or 0) >= TR.V11:   # v11 (Serhat 8 Kas, görüş kartı P8)
        out.extend(check_v11(pn, v, cx, last_text))
    return out


def context():
    """Everything check_take / check_view need from disk."""
    ev = load(EV, {})
    E = {e["id"]: e for e in ev.get("events") or []}
    T = ev.get("teams") or {}
    out_names = {i["name"]: t for t, v in T.items() for i in v.get("injuries", []) if i.get("status") in ("Out", "Suspension")}
    for i in load(os.path.join(RAW, "espn_injuries.json"), []):
        if i.get("status") in ("Out", "Suspension"):
            out_names.setdefault(i["name"], "")
    return E, T, out_names


LOG_KINDS = {"injury", "return", "role", "minutes", "trade", "blowout", "foul", "hot", "cold", "news", "rest", "milestone", "ejection", "personal", "lesson"}


def check_dossier(v, facts):
    """F40 v8: the player file is long and structured (docs/claude_yorum.md → Oyuncu dosyası). Only v8+ files are held to it."""
    if (v.get("rv") or 0) < 8:
        return []
    out = []
    st = v.get("story") or ""
    if len([x for x in re.split(r"(?<=[.!?])\s+", st.strip()) if x]) < 3:
        out.append("story 3 cümleden kısa (v8: 3–6 cümle)")
    for x in v.get("log") or []:
        if not (isinstance(x, dict) and x.get("date") and x.get("text") and x.get("kind") in LOG_KINDS):
            out.append(f"log satırı eksik / tanımsız kind: {str(x)[:60]}")
            break
    if len(v.get("log") or []) > 60:
        out.append(f"log {len(v['log'])} satır (en çok 60)")
    if facts and facts.get("opportunity") and not v.get("opportunity"):
        out.append("veride fırsat var (ctx.facts.opportunity) ama dosyada opportunity yok")
    for x in v.get("opportunity") or []:
        if isinstance(x, dict) and not x.get("again"):
            out.append(f"opportunity '{x.get('when', '?')}': again (bir dahaki sefere ne beklenir) yok")
            break
    if not (v.get("profile") or {}).get("role"):
        out.append("profile.role yok")
    return out


def main():
    """--all: every take (default: last 24 h) · --store: the whole archive instead of advice.json · --json PATH: write a summary for the dashboard · --report: never exit 1 (hat)."""
    allx = "--all" in sys.argv
    jpath = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    adv = load(ADV, {}).get("players") or {}
    E, T, out_names = context()
    src = adv
    if "--store" in sys.argv:          # every take ever written (takes/*.jsonl), for the dashboard's per-version comparison
        import takestore
        src = {}
        for t in takestore.load_takes().values():
            src.setdefault(t["player"], []).append(t)
        # 4 Kas (Saddiq Bey "Murray"): judge each stored take against what it saw when written (inputs/), not today's events.json
        for i in takestore.load_inputs().values():
            if i["id"] not in E and i.get("ctx"):
                tm = i["ctx"].get("team")
                E[i["id"]] = {"id": i["id"], "kind": i["id"].split(":")[0], "player": i["player"], "team": tm, "ctx": i["ctx"]}
                T.setdefault(tm, {"injuries": i.get("team_injuries") or []})
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    err, warn, n, per = [], [], 0, []
    for player, L in src.items():
        for x in L:
            if not allx and x.get("at", "") < since:
                continue
            n += 1
            res = check_take(player, x, E, T, out_names)
            per.append({"id": x.get("id"), "player": player, "rv": x.get("rv"), "at": x.get("at"),
                        "issues": [[lv, code, msg, AXIS.get(code, "style")] for lv, code, msg in res]})
            for lv, code, msg in res:
                (err if lv == "HATA" else warn).append(f"{player} [{x.get('id', '')}]: {msg}")
    E_ctx = {e["player"]: e.get("ctx") or {} for e in E.values()}
    FACTS = load(os.path.join(NBA_SEASON, "player_facts.json"), {}).get("players") or {}
    for pn, v in (load(os.path.join(NBA_SEASON, "player_notes.json"), {}).get("players") or {}).items():
        if not allx and v.get("at", "") < since:
            continue
        for k in ("story", "question"):
            if bad_top_n(v.get(k)):
                warn.append(f"{pn} dosya ({k}): kademe olmayan sıra ifadesi {', '.join(bad_top_n(v.get(k)))}")
        warn.extend(f"{pn} dosya: {m}" for m in check_dossier(v, FACTS.get(pn)))
    views, seen = [], {}
    for pn, v in (load(STATE, {}).get("players") or {}).items():
        if (v.get("rv") or 0) < 2 or (not allx and v.get("at", "") < since):
            continue
        seen[pn] = v
        lt = max((y for y in adv.get(pn) or []), key=lambda y: y.get("at", ""), default={}).get("text", "")
        tm = (E_ctx.get(pn) or {}).get("team")
        res = check_view(pn, v, E_ctx.get(pn), lt, (T.get(tm) or {}).get("injuries") if tm else None)
        views.append({"player": pn, "rv": v.get("rv"), "issues": [[lv, c, m, AXIS.get(c, "logic")] for lv, c, m in res]})
        for lv, code, msg in res:
            (err if lv == "HATA" else warn).append(f"{pn} görüş: {msg}")
    batch = [[lv, c, m, AXIS.get(c, "logic")] for lv, c, m in check_range_spread(seen)]   # OD23: toplu kontrol
    warn.extend(f"görüşler (toplu): {m}" for _, _, m, _ in batch)
    for x in err:
        print("HATA ", x)
    for x in warn:
        print("UYARI", x)
    print(f"{n} yorum kontrol edildi · {len(err)} hata · {len(warn)} uyarı")
    if jpath:
        os.makedirs(os.path.dirname(jpath) or ".", exist_ok=True)
        json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "takes": per, "views": views, "batch": batch,
                   "errors": len(err), "warnings": len(warn)}, open(jpath, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    sys.exit(1 if err and "--report" not in sys.argv else 0)


if __name__ == "__main__":
    main()
