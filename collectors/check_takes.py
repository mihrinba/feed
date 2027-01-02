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
  UYARI  (v11, OD26) v11_scen_mate: senaryo koşulu bir takım arkadaşının yokluğuna bağlı ama veride (with_without, bu + geçen sezon) o yokken
         +4 dk ya da +3 kullanım yok · v11_why_mate: now_why'da aynı sahte neden · q_last_reason: geçen sezon 2+ kademe iyi, anılıyor ama neden yok.
  UYARI  (v11, OD28) v11_scen_unlikely: senaryo koşulunda "unlikely" (hedef Top 60'tan aşağıysa) · v11_scen_small: 150+ oyuncuda hedef bandın tek kademe üstü.
  UYARI  (v11, OD23, toplu) aynı çalışmadaki v11 görüşlerin %90+'ı (en az 10) aynı aralık genişliğinde: aralık oyuncuya göre (check_range_spread).
  v11.1 (8 Kas, yorum kalitesi; claude_yorum.md "v11.1"): q_opener (OD19 / K192 "Nothing changes" / "Still" açılışı, UYARI) ·
         q_streak (K183 "third straight start" / "minutes fall every game" ctx.minutes'a karşı, HATA) · q_normal_min (K185 "his normal 24"
         ortalamadan 3+ uzak, UYARI) · q_min_range (OD17 olağandışı dakika ±8, beklenen dakika yok, UYARI) · q_tier_text (K187 hüküm
         cümlesindeki kademe görüşle çelişiyor, HATA) · görüş: q_merge_down (OD14) · q_expected / q_rank_gap (OD15) · q_last_season
         (OD16) · q_window_same (OD18) · q_capacity (OD15 ek, rapor) — hepsi UYARI. "--" de uzun çizgi gibi (K185).
  v11.1 eki (8 Kas gece): v11_scen_len ≤ 24 karakter / 4 kelime (F74) · v11_scen_mech (OD26: kişiye bağlı senaryoda mekanizma yok) ·
         v11_scen_unlikely metinde de (OD28) · q_scen_expect (OD30: dakika eşiği var, beklenen dakika yok) · q_compare (OD31: çıplak
         "against 25") · q_verdict_first / q_games_twice / q_reasons (OD34) — hepsi UYARI.
  KR-91 (21 Ara): k865_jump HATA — ROS'tan 4+ kademe yukarı senaryo p "long shot" değilse.
  v12.1 (9 Kas akşam; claude_yorum.md "v12.1"; görüşte V121_AT sonrası): v12_scen_p (OD35: senaryo p likely / possible / long shot;
         yok UYARI, geçersiz HATA) · q_scen_p_text (olasılık yorumda yok) · q_usage_who (kullanım senaryosunda team_ctx.usage'dan ad yok) ·
         q_one_game_flip (önceki senaryo tek maçla gerçekleşmiş sayılmış) · q_trigger_window (maç notu eşiği son 5 ortalamasıyla söylemiyor) ·
         q_recover_view (düzelme bekleniyor ama ROS bugünkü sıradan iyi değil) · v12_change_why (değişen görüşte sebep yok / > 40 karakter) ·
         v11_rookie_range (K238: çaylakta < 3 kademe) · q_dense (K240) · q_start_count (K232: "N straight starts" box.jsonl ilk-5 serisine
         karşı; v12+ HATA) — diğerleri UYARI.
v8 (STRICT_V): bulanık görüş, dönen cümle, karışık cümle ve dönüş tarihi olmayan Out adı HATA olur (rv ≥ 8 yazılanlarda).
Çıkış kodu: hata varsa 1 (--report ile her zaman 0). --json PATH: panel için kodlu özet (reports/lint.json).
Fonksiyonlar: check_take / check_view (collectors/lab.py ve testler de kullanır)."""
import collections, datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from seasons import NBA_SEASON, RAW  # noqa: E402
import tiers as TR  # noqa: E402
import expected as EXP  # noqa: E402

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
        if m not in t and not (out_names[m] and (team is None or out_names[m] == team) and team is not None):
            continue          # K191 (main, 8 Kas): takımı bilinmeyen Out oyuncusu sadece soyadla eşleşmez (LaRavia "Williams" ≠ Grant Williams)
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
    "tf_mode": "logic", "tf_absence": "logic", "tf_absence_stale": "logic", "ps_return_stale": "logic", "k440_future_at": "logic", "tf_return": "logic", "tf_short": "logic", "tf_role": "logic", "tf_mate_sure": "logic",
    "v9_tag": "logic", "v9_role": "logic", "v9_ros": "logic", "v9_now": "logic", "v9_borrowed_window": "logic", "v9_out_window": "logic",
    "v9_upside": "logic", "v9_upside_p": "logic", "v9_upside_low": "logic", "v9_tag_word": "style",
    "v10_now_why": "style", "v10_same_twice": "style", "v10_now_word": "style", "v10_now_why_len": "style", "v10_low_ceiling": "logic", "v10_suppress": "logic", "v10_returning_mate": "logic", "v10_split_no_date": "logic", "v10_late_trend": "logic", "v11_range": "logic", "v11_range_order": "logic", "v11_range_wide": "logic", "v11_ros_in_range": "logic", "v11_tier_in_range": "logic", "v11_window_date": "logic", "v11_window_short": "logic", "v11_scen_n": "style", "v11_scen": "logic", "v11_scen_side": "logic", "v11_scen_len": "style", "v11_scen_own_miss": "logic", "v11_label": "logic", "v11_old_field": "style", "v11_old_tier": "style", "v11_range_same": "logic", "v11_scen_mate": "logic", "v11_scen_unlikely": "logic", "v11_scen_small": "logic", "v11_why_mate": "logic", "q_last_reason": "logic",
    "q_opener": "style", "q_streak": "logic", "q_oneoff_trend": "logic", "q_normal_min": "logic", "q_min_range": "logic", "q_tier_text": "logic", "q_merge_down": "logic",
    "q_expected": "logic", "q_rank_gap": "logic", "q_last_season": "logic", "q_window_same": "logic", "q_capacity": "logic",
    "v11_scen_mech": "logic", "q_scen_expect": "logic", "q_compare": "style", "q_template_open": "style", "q_games_twice": "style", "q_reasons": "style",
    "f100_missing": "logic", "f100_mate_missing": "logic", "reeval_as_return": "logic", "v12_mate_window": "logic", "f100_text": "style", "f100_len": "style", "f100_date": "logic", "f100_open": "style", "f100_deps": "logic", "f100_out": "logic", "f100_mate": "logic",
    "q_start_count": "logic", "q_trigger_window": "logic", "v12_scen_p": "logic", "q_scen_p_text": "style", "q_usage_who": "logic",
    "v12_change_why": "style", "q_one_game_flip": "logic", "q_recover_view": "logic", "v11_rookie_range": "logic", "q_dense": "style", "v12_mate_out_long": "logic", "k791_window_mate": "logic", "q_future_claim": "logic", "q_internal": "style", "q_tail_repeat": "style", "k799_exit_cause": "logic", "k809_espn_date": "logic", "k925_stale_out": "logic", "k927_mate_unlinked": "logic", "k802_window_tier": "logic", "k804_lever_scenario": "logic", "k796_absence_name": "logic", "q_jargon": "style", "q_vague_lever": "logic", "q_min_cause": "logic", "q_long_absence_role": "logic", "q_rotation_link": "logic", "k858_claim": "logic", "k860_nowwhy": "logic",
    "f113_verdict": "logic", "k412_add": "logic", "k419_repeat": "style", "k420_watch": "logic", "k600_watch": "logic", "kr58_watch": "logic", "f113_bottom": "style", "f113_missing": "style", "f113_owned": "logic", "k350_watch": "logic", "k368_watch": "logic", "rule_note": "style", "k533_review_note": "style", "k536_review_after_game": "style", "k537_return_repeat": "style", "k537_bottom_date": "style", "k539_far_mate": "logic", "k545_short_trigger": "logic", "k549_no_news": "style", "k660_range_up": "logic", "k865_jump": "logic", "k554_result": "logic", "k555_schedule": "style", "k553_blowout": "logic", "k553_fouls": "logic", "k500_min_back": "logic", "k500_no_mate": "logic", "k500_last_season": "logic", "k500_min_low": "logic", "f161_dates": "style", "repeats_outlook": "style",
    "proj_w": "logic", "proj_trust": "logic", "ros_vs_proj": "logic", "proj_b2b": "logic", "proj_min": "logic", "proj_why": "style",
    "proj_dtd": "logic", "proj_ramp": "logic", "proj_mate": "logic", "proj_mate_dep": "logic", "proj_gp_rate": "logic", "proj_prior_off": "logic", "proj_tier_gap": "logic",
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


# ---- v11.1 — yorum kalitesi (8 Kas; OD14–OD19, K183, K185, K187) ------------------------------------------------------------
Q_OPENER = re.compile(r"^\s*(?:Nothing (?:has )?changes?|No change|Still)\b")
_W = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
      "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10}
_NW = r"(?P<n>\d+(?:st|nd|rd|th)?|" + "|".join(_W) + r")"
STREAK = re.compile(r"(?P<pre>\bstart(?:ed|s)? (?:for the |(?:the|his) last |each of the last )?)?\b" + _NW + r"\s+(?:straight|consecutive)\s+"
                    r"(?P<what>starts?|games?(?: (?:off the bench|off it|as a starter|in the starting (?:five|lineup)|as a reserve|on the bench))?)", re.I)
MIN_EVERY = re.compile(r"\b(?:minutes|playing time)\b[^.;]{0,40}\b(?:every|each) (?:game|night|outing)\b|\bminutes (?:keep|kept|have kept) (?:falling|dropping|shrinking|rising|climbing|growing)", re.I)
ONEOFF_MIN = re.compile(r"\b(?:blowout (?:cut|minutes|night|loss|win)|garbage time|not a benching|one-off|one-night|back (?:near|to|up to) his (?:usual|normal|regular|typical))\b", re.I)   # v12 / K236 (Ware)
NORMAL_MIN = re.compile(r"\b(?:normal|usual|typical|regular)\s+(\d{1,2})(?:-minute\b|\s+minutes?\b|\s+min\b|(?=\s*(?:--|[.,;)]|$)))", re.I)
MIN_EXPECT = re.compile(r"\bexpect\w*\b|\b(?:plays|averag\w+|is at|stays at|back to|returns? to)\s+(?:about |around |near )?\d{1,2}\b|\b\d{1,2}-minute (?:season )?(?:average|load|role|workload)|\b\d{1,2}(?: minutes)? in close games|\b\d{1,2} to \d{1,2}\b|\b\d{1,2}\s*(?:to|–|-)\s*\d{1,2}\s+minutes|\b(?:about|around|near|roughly|back to|closer to|toward|under|over)\s+\d{1,2}\s+(?:minutes|a night|a game)|\b\d{1,2}\+? minutes (?:a night|a game|going forward|from here)", re.I)
REASON = re.compile(r"\b(role|start\w*|bench|minutes|usage|shots?|rotation|age|\d{2}-year-old|injur\w*|surgery|return\w*|luck\w*|shoot\w*|"
                    r"FG|3P|FT|rookie|trade\w*|career|last season|last year|ranked|percent)\b|%", re.I)
LAST_SEASON_TXT = re.compile(r"\blast (?:season|year)\b|\b2025-26\b|\branked \d+(?:st|nd|rd|th)\b|\b\d+(?:st|nd|rd|th) last\b", re.I)
HELD_REASON = re.compile(r"\b(role|start\w*|bench|minutes|usage|shots?|rotation|age|\d{2}-year-old|injur\w*|surgery|luck\w*|shoot\w*|"
                         r"FG|3P|FT|trade\w*|percent|touches|ball|crowded|behind|next to|alongside|fell|dropped|down from)\b|%", re.I)   # OD26
COMMON_START = {"a", "an", "the", "he", "his", "it", "that", "this", "still", "nothing", "outside", "with", "without", "back", "overtime",
                "blocks", "steals", "minutes", "threes", "one", "two", "three", "after", "since", "both", "so", "for", "at", "in", "on", "only"}
NAME_STOP = {"Top", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "Oct", "ESPN", "FG", "FT", "NBA", "He", "His", "The", "A", "An", "It", "That",
             "This", "Expect", "Outside", "Still", "Nothing", "With", "Without", "If", "Until", "Then", "Up", "Down", "And", "But", "In", "On", "At"}


def _others_before(snt, end, player):
    """Is another (capitalized) name in the sentence before position `end`? Then the claim may be about him, not `player`."""
    me = set(player.replace("-", " ").split())
    toks = re.findall(r"(?<=\s)[A-Z][a-z'’.]+", " " + snt[:end])
    if toks and re.match(r"[A-Z][a-z]+$", toks[0]) and toks[0].lower() in COMMON_START:
        toks = toks[1:]
    return any(t_.rstrip(".") not in me and t_.rstrip(".") not in NAME_STOP and not re.match(r"(Twenty|Thirty|Forty|Ten|Eleven|Twelve|Thirteen|Fourteen|Fifteen|Sixteen|Seventeen|Eighteen|Nineteen|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)", t_)
               for t_ in toks if t_)


def view_at(v, at):
    """The view (current or from its history) that stood when a take was written: latest one dated on or before the take's day."""
    if not v:
        return None
    cands = [v] + [h for h in (v.get("history") or []) if isinstance(h, dict)]
    day = (at or "9")[:10]
    ok = [c for c in cands if (c.get("at") or "")[:10] <= day]
    return max(ok, key=lambda c: c.get("at") or "") if ok else None


def _tier_claims(t):
    """Hüküm cümlesindeki kademe iddiaları (K187): [("in" | "out", "Top N")]; senaryo cümlecikleri (if / unless / would) hariç."""
    ss = sentences(t or "")
    if not ss:
        return []
    out = []
    for cl in re.split(r"[;,:]|\bbut\b|\band\b", ss[0]):
        if re.search(r"\b(if|unless|would|could|when|once|possible|chance|risk|upside|ceiling|case|from|was|were|last|needs?)\b", cl, re.I):
            continue
        for m in re.finditer(r"\b(outside(?: of)? the|not (?:a |the |even )?)?\s*Top (\d+)\b|\b(1[56]0)\+", cl, re.I):
            if m.group(3):
                out.append(("out", "Top " + m.group(3)))
            elif m.group(1):
                out.append(("out", "Top " + m.group(2)))
            else:
                out.append(("in", "Top " + m.group(2)))
    return out



# K273 / K274 yardımcıları
FUT_LIST = re.compile(r"\b(?:not |isn't |is not )?(?:listed|projected|expected) (?:to start|as (?:a |the )?starter|starting|in the starting (?:five|lineup))\b|\bnot listed\b", re.I)
NEXT_OPP = re.compile(r"\bnext game (?:against|vs\.?|at|versus) (?:the )?([A-Z][A-Za-z.]+(?: [A-Z][A-Za-z]+)?)")
TEAM_ALIAS = {"ATL": ["Hawks", "Atlanta"], "BOS": ["Celtics", "Boston"], "BKN": ["Nets", "Brooklyn"], "CHA": ["Hornets", "Charlotte"], "CHI": ["Bulls", "Chicago"],
              "CLE": ["Cavaliers", "Cavs", "Cleveland"], "DAL": ["Mavericks", "Mavs", "Dallas"], "DEN": ["Nuggets", "Denver"], "DET": ["Pistons", "Detroit"],
              "GS": ["Warriors", "Golden State"], "GSW": ["Warriors", "Golden State"], "HOU": ["Rockets", "Houston"], "IND": ["Pacers", "Indiana"],
              "LAC": ["Clippers"], "LAL": ["Lakers"], "MEM": ["Grizzlies", "Memphis"], "MIA": ["Heat", "Miami"], "MIL": ["Bucks", "Milwaukee"],
              "MIN": ["Timberwolves", "Wolves", "Minnesota"], "NO": ["Pelicans", "New Orleans"], "NOP": ["Pelicans", "New Orleans"], "NY": ["Knicks", "New York"],
              "NYK": ["Knicks", "New York"], "OKC": ["Thunder", "Oklahoma"], "ORL": ["Magic", "Orlando"], "PHI": ["76ers", "Sixers", "Philadelphia"],
              "PHX": ["Suns", "Phoenix"], "POR": ["Trail Blazers", "Blazers", "Portland"], "SAC": ["Kings", "Sacramento"], "SA": ["Spurs", "San Antonio"],
              "SAS": ["Spurs", "San Antonio"], "TOR": ["Raptors", "Toronto"], "UTA": ["Jazz", "Utah"], "UTAH": ["Jazz", "Utah"], "WAS": ["Wizards", "Washington"],
              "WSH": ["Wizards", "Washington"]}
_SCHED = None
def next_opponent(team, day):
    """ESPN programından (raw/espn_schedule_cache.json) takımın `day` ya da sonrasındaki ilk oynanmamış maçının rakibi."""
    global _SCHED
    if _SCHED is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "nba", "2026-27", "raw", "espn_schedule_cache.json")
        try:
            _SCHED = json.load(open(p))
        except Exception:
            _SCHED = {}
    d0 = (day or "").replace("-", "")
    for d in sorted(_SCHED):
        if d < d0:
            continue
        for g in _SCHED[d] or []:
            if team in (g.get("home"), g.get("away")) and not g.get("done"):
                return g["away"] if g.get("home") == team else g.get("home")
    return None
def _last(n):
    q = n.split(); return q[-1] if q[-1] not in ("Jr.", "Sr.", "II", "III") else q[-2]

# v13.2 (2 Ara): okur için yazım kalıpları
TAIL_REPEAT = re.compile(r"^(?:(?:the\s+)?(?:top \d+|150\+)(?:\s+view)?\s+(?:holds|stays|stands|remains)|nothing changes(?:\s+at\s+(?:top \d+|150\+))?|(?:he|it)\s+stays\s+(?:a\s+)?(?:top \d+|150\+)(?:\s+player)?)\.?$", re.I)
JARGON = re.compile(r"\b(?:usage\s+(?:of\s+)?\d+(?:\.\d+)?|\d+(?:\.\d+)?\s+usage)\b|\bper 36\b", re.I)
VAGUE_LEVER = re.compile(r"\bif (?:his )?(?:usage|role|shot share|minutes) (?:climbs?|grows?|rises?|increases?|improves?)\b(?!\s+(?:to|toward|back to)\s+\d)|\bmore shots would lift\b", re.I)
Q_INTERNAL = re.compile(r"\b(?:watch(?:es)?(?:\s+condition)?\s+(?:(?:is|are|was|were|has been|have been)\s+)?(?:met|hit|held|holds|reached|triggered|fired|came true)|(?:the|our|his|that|both|two|all)\s+(?:[\w.%-]+\s+){0,2}(?<!\bto )watch(?:es)?\b(?!\s+(?:list|him|for))|trigger(?:ed)?\b|we wanted|as we asked|our view|the view\b|the condition\b)", re.I)


def check_quality(player, x, cx, view, ev=None):
    """v11.1 yorum metni kontrolleri (rv ≥ 11). cx: olayın ctx'i (yazıldığı an), view: o anki görüş (view_at), ev: olay (game / line)."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    t = x.get("text") or ""
    ev, cx = ev or {}, cx or {}
    # K766 (Serhat 1 Ara 10:54, Herro "the free-throw watch hit": "it does not mean anything for the user"; Reaves "the 30 we wanted"):
    # our own bookkeeping (watch / trigger / condition / "we wanted", "the view") is not what the reader knows — write the fact itself.
    # HATA for texts written from 1 Dec on, UYARI for older ones (the archive is not rewritten).
    m_ = Q_INTERNAL.search(t)
    if m_:
        add("HATA" if str(x.get("at") or "") >= "2026-12-01" else "UYARI", "q_internal", f"\"{m_.group(0)}\": iç kavram; okuyucu bilmez, olgunun kendisini yaz (K766)")
    # K809 (Serhat 4 Ara 19:12, Powell: "keeps him out another week" from ESPN's ~Dec 10 alone): a return date whose only source is ESPN's
    # injury table is an estimate — say "ESPN estimates a return around …", not a firm "another week" / "out until". UYARI, texts from 5 Dec on.
    if str(x.get("at") or "") >= "2026-12-05":
        c = check_k809(player, t)
        if c:
            add("UYARI", "k809_espn_date", c)
    # K799 (Thybulle 2 Ara: "back trouble ended his night"; the exit came from a Zion elbow to the ribs, the report only said "won't return"):
    # a note that gives a body part as the cause of an in-game exit needs a news line about that exit naming the same part; the pre-game
    # status line ("(back) questionable") is not the cause of the exit. UYARI, texts from 3 Dec on.
    if str(x.get("at") or "") >= "2026-12-03" and ev.get("date"):
        c = check_k799(player, t, ev.get("date"))
        if c:
            add("UYARI", "k799_exit_cause", c)
    # K925 (Serhat 31 Ara 12:01): a week-old "ruled out" written as current — HATA for texts from 2 Jan 2027 on, UYARI before
    c = check_k925(player, t, str(x.get("at") or "")[:10] or ev.get("date"))
    if c:
        add("HATA" if str(x.get("at") or "") >= "2027-01-02" else "UYARI", "k925_stale_out", c)
    # v13.2 (2 Ara, Dan karşılaştırması "nasıl söylüyoruz"; claude_yorum.md kural 11–15): okur için yazım — UYARI, 3 Ara'dan sonraki metinler
    if str(x.get("at") or "") >= "2026-12-03":
        last = [z for z in re.split(r"(?<=[.!?])\s+", t.strip()) if z][-1:] or [""]
        if TAIL_REPEAT.match(last[0].strip()):
            add("UYARI", "q_tail_repeat", f"\"{last[0].strip()[:60]}\": değişmeyen kademeyi tekrar ederek bitiyor; ya anma ya neyin değiştireceğini söyle (v13.2-12)")
        if JARGON.search(t):
            add("UYARI", "q_jargon", f"\"{JARGON.search(t).group(0)}\": jargon; sonucunu yaz (\"smallest shot share of the season\") (v13.2-15)")
        if VAGUE_LEVER.search(t):
            add("UYARI", "q_vague_lever", f"\"{VAGUE_LEVER.search(t).group(0)}\": gözlenemeyen tetik; olay ya da sayıyla yaz (v13.2-11)")
    # K273 (v12-M, 10 Kas, Jenkins "not listed starting the next game against the Knicks"): ilk beş listesi verimizde yok;
    # sıradaki maçın rakibi ESPN programından denetlenir.
    if FUT_LIST.search(t):
        add("UYARI", "q_future_claim", f"\"{FUT_LIST.search(t).group(0)}\": ilk beş / kadro listesi verimizde yok; gelecekteki ilk beş iddiası yazma (K273)")
    m_ = NEXT_OPP.search(t)
    if m_ and cx.get("team"):
        nx = next_opponent(cx["team"], (x.get("at") or "")[:10])
        said = m_.group(1).lower()
        if nx and not any(said in a.lower() or a.lower() in said for a in TEAM_ALIAS.get(nx, [nx])):
            add("UYARI", "q_future_claim", f"\"{m_.group(0)}\": programda sıradaki rakip {nx} (K273)")
    # K274 (v12-N, 10 Kas, Detroit Jenkins / Collins): takım dosyasındaki rotasyon sorusunda adı geçen oyuncunun yorumu rakibini adıyla anar
    for rq in ((cx.get("team_notes") or {}).get("rotation_questions") or []):
        if not isinstance(rq, dict):          # 14 Kas: an old MIA note kept its questions as plain text
            continue
        pl = [p for p in (rq.get("players") or []) if p != player]
        if player in (rq.get("players") or []) and pl and not any(re.search(r"\b" + re.escape(_last(p)) + r"\b", t) for p in pl):
            add("UYARI", "q_rotation_link", f"rotasyon sorusu \"{(rq.get('q') or '')[:60]}\": yorum {', '.join(pl)} adını anmıyor (K274)")
    # OD19 / K192: maç notu (ve yorum) "Nothing changes" / "Still" ile açılmaz: hüküm + tek neden
    if Q_OPENER.search(t):
        add("UYARI", "q_opener", f"kalıp açılış \"{Q_OPENER.search(t).group(0).strip()}\": en önemli şeyle başla (ne oldu, ne değişti), kalıpla değil (KR-18)")
    mins = [m for m in (cx.get("minutes") or []) if isinstance(m, list) and len(m) > 3]
    # K183: seri iddiaları ctx.minutes'a karşı ([tarih, dk, rakip, S/B, fark, faul], son 6 maç)
    for snt in sentences(t):
        for m in STREAK.finditer(snt):
            if not mins or _others_before(snt, m.start(), player):
                continue
            w = m.group("what").lower()
            bench = "bench" in w or "reserve" in w or ("off it" in w and "bench" in snt.lower())
            start = w.startswith("start") or "starter" in w or "starting" in w or bool(m.group("pre"))
            if not (bench or start):
                continue
            n_raw = m.group("n").lower()
            n = _W.get(n_raw) or int(re.sub(r"\D", "", n_raw) or 0)
            want = "B" if bench else "S"
            k = 0
            for r in reversed(mins):
                if r[3] != want:
                    break
                k += 1
            if (k < len(mins) and n != k) or (k == len(mins) and n < k):
                add("HATA", "q_streak", f"\"{m.group(0).strip()}\" ama veride son {k} maç {'yedek' if bench else 'ilk 5'} ({', '.join(r[0] + r[3] for r in mins)})")
        for m in MIN_EVERY.finditer(snt):
            cl0 = max(snt.rfind(c_, 0, m.start()) for c_ in (",", ";", ":", "--"))   # dakika serisi: sadece aynı cümlecikteki özne
            if len(mins) < 3 or _others_before(snt[cl0 + 1:], m.start() - cl0 - 1, player):
                continue
            seq = [r[1] for r in mins[-4:]]
            down = re.search(r"fall|drop|shrink|lost|los|down|fewer|cut", snt, re.I)
            up = re.search(r"ris|climb|grow|gain|more|up\b", snt, re.I)
            ok_down = all(b < a for a, b in zip(seq, seq[1:]))
            ok_up = all(b > a for a, b in zip(seq, seq[1:]))
            if (down and not up and not ok_down) or (up and not down and not ok_up):
                add("HATA", "q_streak", f"\"{m.group(0).strip()}\" ama son maçların dakikası {seq}")
    out.extend(check_start_count(player, x, cx, skip=any(c == "q_streak" for _, c, _ in out)))   # K232
    out.extend(check_trigger_window(player, x, cx, view, ev))   # v12.1 / OD35 #3
    # K185: "his normal / usual N minutes" ortalamayla (±3) uyuşmalı; başka oyuncunun dakikasıysa o maçın takım kutusuyla
    gm, line = ev.get("game") or {}, ev.get("line") or {}
    for snt in sentences(t):
        for m in NORMAL_MIN.finditer(snt):
            n = int(m.group(1))
            refs = []
            if _others_before(snt, m.start(), player):
                for b in gm.get("team_box") or []:
                    if re.search(r"\b" + re.escape(b[0].split()[-1]) + r"\b", snt[:m.start()]) and b[2]:
                        refs = [b[2]]
                        who = b[0]
                if not refs:
                    continue
            else:
                who = player
                refs = [r_ for r_ in ((cx.get("season") or {}).get("min"), gm.get("min_avg_before"),
                                     (sum(r[1] for r in mins[-5:]) / len(mins[-5:]) if mins else None)) if r_]
            if refs and all(abs(n - r_) > 3 for r_ in refs):
                add("UYARI", "q_normal_min", f"\"{m.group(0)}\": {who} ortalaması {', '.join(f'{r_:.1f}' for r_ in refs)} (±3 değil)")
    # v12 / K236 (Ware 8 Kas: "blowout cut, not a benching … back near his usual 18"; dakika 24/17/16/13/9): düşüşü tek seferlik
    # sebebe bağlamadan önce son maçlar: son 4 maç (bu gece dahil) sürekli düşüyorsa trend adıyla söylenir
    if x.get("kind") == "game" and len(mins) >= 4:
        seq = [r[1] for r in mins[-4:]]
        own = [snt for snt in sentences(t) if ONEOFF_MIN.search(snt) and not _others_before(snt, ONEOFF_MIN.search(snt).start(), player)]
        if own and all(b < a for a, b in zip(seq, seq[1:])) and seq[0] - seq[-1] >= 6 \
                and not re.search(r"\b(?:trend|slide|sliding|falling|fallen|dropping|shrinking|straight game|fourth|four games|each game|every game)\b", t, re.I):
            add("HATA" if (x.get("rv") or 0) >= 12 else "UYARI", "q_oneoff_trend",
                f"dakika düşüşü tek seferlik sebebe bağlanmış ama son 4 maç sürekli düşüyor ({seq}): trendi adıyla söyle (v12)")
    # OD17: olağandışı dakika (önceki ortalamadan ±8) → sebep + bundan sonra beklenen dakika
    if x.get("kind") == "game" and line.get("min") is not None:
        avg_b = gm.get("min_avg_before")
        if avg_b is None and (cx.get("gp") or 0) >= 4 and (cx.get("season") or {}).get("min"):
            avg_b = (cx["season"]["min"] * cx["gp"] - line["min"]) / (cx["gp"] - 1)
        exit_ = line["min"] < (avg_b or 0) and re.search(r"\b(left|exited|ended his night|injur\w*|hurt|ejected)\b", t, re.I)   # erken çıkış: sebep yeter
        if avg_b is not None and (cx.get("gp") or 0) >= 4 and abs(line["min"] - avg_b) >= 8 and not MIN_EXPECT.search(t) and not exit_:
            add("UYARI", "q_min_range", f"{int(line['min'])} dk (ortalama {avg_b:.1f}): sebep ve bundan sonra beklenen dakika (\"expect 26 to 30 minutes\") yok")
    # K770 (Serhat 1 Ara 12:15, Collins 30 Kas: 30 dk / 33 sayı, Reed DNP + Cunningham yok; not yalnız istatistik sayıyordu): dakika ya da sayı
    # belirgin saptıysa ve o gece oynamayan bir rotasyon oyuncusu varsa (game.absent_tonight) notta en az birinin adı geçer — neden önce
    if x.get("kind") == "game" and gm.get("absent_tonight") and line.get("min") is not None:
        avg_b = gm.get("min_avg_before")
        sp = (cx.get("season") or {}).get("pts")
        odd = (avg_b is not None and abs(line["min"] - avg_b) >= 4) or (sp is not None and (line.get("pts") or 0) >= sp + 10)
        if odd and not any(re.search(r"\b" + re.escape(a_[0].split()[-1]) + r"\b", t) for a_ in gm["absent_tonight"]):
            add("HATA" if str(x.get("at") or "") >= "2026-12-01" else "UYARI", "q_min_cause",
                f"{int(line['min'])} dk / {int(line.get('pts') or 0)} sayı olağandışı; o gece yoktu: {', '.join(a_[0] for a_ in gm['absent_tonight'][:4])} — nedeni (kimin dakikası / şutu) ilk cümlede yaz (K770)")
    # K187: hüküm cümlesindeki kademe, o anki görüşle çelişmesin
    if view and (view.get("rv") or 0) >= TR.V11:
        O = TR.ORDER
        names = [view.get(k) for k in ("tier", "ros")] + list(view.get("ros_range") or []) + list(view.get("now_range") or [])
        have = {n_ for n_ in names if n_ in O}
        cur = [O.index(n_) for n_ in (view.get("tier"), view.get("ros")) if n_ in O]
        for kind_, tn in _tier_claims(t):
            if tn not in O and tn != "Top 150":
                continue
            if kind_ == "in" and tn not in have:
                add("HATA", "q_tier_text", f"metin \"{tn}\" diyor ama görüş {view.get('tier')} / ROS {view.get('ros')} {view.get('ros_range') or ''}")
            elif kind_ == "out" and cur and all(i <= O.index(tn) for i in cur):
                add("HATA", "q_tier_text", f"metin \"outside the {tn}\" diyor ama görüş {view.get('tier')} / ROS {view.get('ros')}")
    return out


def check_view_quality(pn, v, cx, last_text):
    """v11.1 görüş kontrolleri (rv ≥ 11): OD14 birleşme yönü, OD15 beklenen seviye ve bugünkü sıra, OD16 geçen sezon, OD18 boş dönem."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    O, cx, lt = TR.ORDER, cx or {}, last_text or ""
    ros = v.get("ros")
    if ros not in O:
        return out
    ri = O.index(ros)
    # K772 (Serhat 1 Ara 12:25, Dieng: Turner ~6 hafta yok, iki maçtır 28 / 31 dk; görüş 150+ / 150+, senaryo yok → etiket yok): bir takım
    # arkadaşı uzun süre yokken (team_ctx.out_long, 20+ dk) son iki maçın dakikası sezon ortalamasının 8+ üstündeyse görüş bu dönemi
    # tarihli dönem (now_range / window_end) ya da yukarı senaryoyla söyler; "iki maç trend değil" deyip geçmek yetmez
    ol_ = [x for x in ((cx.get("team_ctx") or {}).get("out_long") or []) if isinstance(x, (list, tuple)) and len(x) >= 5 and (x[4] or 0) >= 20]
    mins_ = [m_[1] for m_ in (cx.get("minutes") or [])[-2:] if isinstance(m_, (list, tuple)) and len(m_) > 1]
    smin_ = (cx.get("season") or {}).get("min")
    if ol_ and len(mins_) == 2 and smin_ and sum(mins_) / 2 - smin_ >= 8 and not v.get("now_range") and not v.get("window_end") \
            and not any((sc or {}).get("dir") == "up" for sc in v.get("scenarios") or []):
        add("HATA" if str(v.get("at") or "") >= "2026-12-01" else "UYARI", "q_long_absence_role",
            f"{', '.join(x[0] for x in ol_[:2])} uzun süre yok ve son iki maç {mins_} dk (sezon {smin_:.0f}): görüşe tarihli dönem (now_range, window_end, mate_out) ya da yukarı senaryo yaz (K772)")
    # OD14: önceki görüş ayrıksa (Şimdi ≠ ROS) ve yeni görüş tek kademeyse, varsayılan ROS; ROS'tan aşağı inmek veri ister
    pv = cx.get("view") or {}
    if pv.get("tier") and pv.get("ros") and pv["tier"] != pv["ros"] and not v.get("now_range") and (pv.get("rv") or 0) < TR.V11:
        pb = TR.bounds(pv["ros"], pv.get("rv"))     # yeni kademe önceki ROS'un sıra aralığının tamamen altındaysa iniş (Top 120 → Top 150 değil)
        if pb and TR.BOUNDS[ros][0] > pb[1] and not re.search(r"\b(role|minutes|usage|start\w*|bench|rotation|shots?)\b", lt, re.I):
            add("UYARI", "q_merge_down", f"önceki görüş {pv['tier']} / ROS {pv['ros']} ayrıktı; birleşince {ros} (ROS'un altı): ROS'u düşüren rol / dakika / kullanım yorumda yok (OD14)")
    if v.get("role") == "out":
        return out
    # OD15: beklenen seviye (üç sezon + yaş) ile 2+ kademe fark → yorumda neden
    ex = cx.get("expected") or EXP.expected(cx.get("history"))
    if ex and abs(ri - ex["idx"]) >= 2 and not REASON.search(lt):
        add("UYARI", "q_expected", f"ROS {ros}, beklenen {ex['tier']} (sezonlar {ex['seasons']}, yaş {ex['age']}, {ex['curve']}): neden yok (OD15)")
    rs, gp = ((cx.get("rank") or {}).get("season")), cx.get("gp", 0)
    lo, hi = TR.rng(v)
    if rs and gp >= 7 and lo is not None:
        bi = O.index(TR.band(rs))
        gap = lo - bi if bi < lo else (bi - hi if bi > hi else 0)
        if gap >= 2 and not REASON.search(lt):
            add("UYARI", "q_rank_gap", f"bugün #{rs} ({O[bi]}) ama aralık {v.get('ros_range')}: 2+ kademe fark, yorumda neden yok (OD15)")
    # OD16: geçen tam sezon (40+ maç) tavanımızdan iyiyse yorum onu anar
    car = [c for c in ((cx.get("history") or {}).get("career") or []) if len(c) > 3 and isinstance(c[3], int) and str(c[0]) < "2026-27"]
    if car and lo is not None:
        c0 = max(car, key=lambda c: str(c[0]))
        if (c0[1] or 0) >= 40 and O.index(TR.band(c0[3])) < lo and not LAST_SEASON_TXT.search(lt):
            add("UYARI", "q_last_season", f"geçen sezon #{c0[3]} ({c0[1]} maç) = {TR.band(c0[3])}, aralığın en iyisi {O[lo]}: yorum geçen sezonu anmıyor (OD16)")
        elif (c0[1] or 0) >= 40 and lo - O.index(TR.band(c0[3])) >= 2 and not HELD_REASON.search(lt):   # OD26: anıyor ama nedeni yok
            add("UYARI", "q_last_reason", f"geçen sezon #{c0[3]} ({TR.band(c0[3])}), aralığın en iyisi {O[lo]}: bu sezon onu neyin aşağıda "
                "tuttuğu yazmıyor (dakika, kullanım, rol, şut, sakatlık, yaş; OD26)")
    # OD18: dönem kademesi = ROS ise dönem anlamsız
    if v.get("now_range") and list(v.get("now_range")) == list(v.get("ros_range") or []) and v.get("tier") == ros:
        add("UYARI", "q_window_same", f"now_range {v['now_range']} = ros_range: dönem bir şey değiştirmiyor, now_range / window yazma (OD18)")
    return out


_K858 = {}


def check_claim_k858(pn, v):
    """K858 (Serhat 18 Ara 12:14, Grayson Allen: an outlook passed here at 06:10 and the 06:22 hat flagged it with the same data → "outdated" at
    birth): the hat's category-claim check (events.claim_check) runs on the outlook at write time too; what it would flag is a HATA here."""
    if not str(v.get("outlook") or "").strip():
        return []
    if not _K858:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import events as _EV
        by = {}
        p = os.path.join(NBA_SEASON, "box.jsonl")
        if os.path.exists(p):
            for l in open(p):
                try:
                    r = json.loads(l)
                except ValueError:
                    continue
                by.setdefault(r.get("name"), []).append(r)
        hj = load(os.path.join(os.path.dirname(NBA_SEASON), "player_history.json"), {}) or {}
        _K858.update(ev=_EV, by=by, hist=hj.get("players") or {})
    try:
        why = _K858["ev"].claim_check(pn, v, _K858["by"], _K858["hist"], dt.date.today())
    except Exception:
        return []
    return [("HATA", "k858_claim", f"hattın iddia kontrolü bu Outlook'u bayat sayar: {why}; cümleyi verinin söylediği pencereyle yaz (K858)")] if why else []


def check_k860(pn, v):
    """K860 (Serhat 18 Ara 23:14, "ridiculous comments", Curry: role out, now_why still "Back from the abdominal tear … off the injury
    report"): a view whose role is out must not say in now_why that he is back / off the report."""
    nw = str(v.get("now_why") or "")
    if v.get("role") != "out" or not nw:
        return []
    rest = re.sub(r"off the injury report|back from (the |an? |his )?[\w\s-]{0,30}?(tear|injury|sprain|strain|surgery)", " ", nw, flags=re.I)
    if re.search(r"\b(off the injury report|back from|is back|returned|cleared to play)\b", nw, re.I) and not re.search(
            r"\b(out|miss(es|ed)?|sidelined|questionable|doubtful|sore|injur\w*|ruled)\b", rest, re.I):
        return [("HATA", "k860_nowwhy", "rol out ama now_why 'döndü / raporda değil' diyor; now_why bugünkü durumu (sakatlık) söylesin (K860)")]
    return []


def capacity(views, slack=10):
    """OD15 ek (7 Kas: Top 160'a kadar 175 oyuncu): kümülatif kademe sayısı kademe sınırını slack'ten fazla aşarsa UYARI."""
    out = []
    n = [0] * len(TR.ORDER)
    for v in views:
        if (v.get("rv") or 0) >= TR.V11 and v.get("ros") in TR.ORDER and v.get("role") != "out":
            n[TR.ORDER.index(v["ros"])] += 1
    c = 0
    for i, tn in enumerate(TR.ORDER[:-1]):
        c += n[i]
        cap = TR.BOUNDS[tn][1]
        if c > cap + slack:
            out.append(("UYARI", "q_capacity", f"ROS {tn} ve üstü {c} oyuncu (sınır {cap} + {slack})"))
    return out


# ---- v11.1 eki (8 Kas gece; OD26 / OD28 / OD30 / OD31 / OD34 / F74 yazım tarafı) -------------------------------------------------
SCEN_IF_MAX, SCEN_IF_WORDS = 24, 4      # F74 (Serhat 8 Kas gece, karar a): grafikte en çok 3–4 kelime (baştaki if / when sayılmaz), ≤ 24 karakter
MECH = re.compile(r"\b(minutes?|usage|shots?|attempts?|touches|the ball|ball[- ]handl\w*|creator|creat\w+|play[- ]?mak\w*|rebound\w*|assists?|"
                  r"possessions?|looks?)\b", re.I)
UNLIKELY_TXT = re.compile(r"\b(unlikely|long shot|remote|doubtful|improbable|no sign|slim chance|small chance|not expected)\b", re.I)
THRESH = re.compile(r"(?:\b(?:under|below|over|above|past|to|at|reach\w*|of)\s+)?(?<![\w.])(\d{2})\+?(?=\s*(?:\+|min\b|minutes?\b|mpg\b|$))", re.I)
MIN_NUM = re.compile(r"(?<![\w.#])(\d{2})(?:\+)?(?=\s*(?:minutes?\b|min\b|mpg\b|-minute\b|a night\b|a game\b))", re.I)
EXPECT = re.compile(r"\b(expect\w*|should (?:play|get|stay|settle)|projects? (?:to|for)|likely (?:to )?(?:play|stay|get)|settles? (?:at|near|around))\b", re.I)
COMPARE = re.compile(r"\b(?P<w>against|versus|vs\.?|compared (?:with|to)|up from|down from)\s+(?P<pre>(?:his |a |the |about |around |roughly |nearly |only |just )*)"
                     r"(?P<n>\d+(?:\.\d+)?%?)(?P<post>[^.;:]{0,40})", re.I)
WHEN = re.compile(r"\b(last (?:season|year|spring|month|week|\w+ games?|\w+ seasons|\w+ years)|usual|normal|typical|today|now|so far|expected|projected|when|if|in (?:the )?games|on (?:his|the)|for (?:his|the)|in [A-Z]\w+|this season|(?:in|over|for|during) (?:the |his )?(?:last|first|previous|past) |"
                  r"20\d\d(?:-\d\d)?|a (?:year|season) (?:ago|earlier)|career|before|earlier|previous|prior|since|in (?:Oct\w*|Nov\w*|Dec\w*|Jan\w*|Feb\w*|Mar\w*|Apr\w*)|"
                  r"(?:with|without|beside|next to|as a (?:starter|reserve)|off the bench|as the starter|in (?:Boston|\w+ games))\b|at [A-Z]\w+|league average|average)", re.I)
GAMES_CT = re.compile(r"\b(?:missed|sat out|sat|played|appeared in|in(?: only| just)?|over|across|of)\s+(?:only |just )?(\d{1,2}|" + "|".join(_W) + r")\s+(?:\w+\s+)?games?\b", re.I)


def scen_if_issue(c):
    """F74: senaryo `if` metni grafikte okunur: ≤ SCEN_IF_MAX karakter ve baştaki if / when hariç ≤ SCEN_IF_WORDS kelime. Sorun yoksa None."""
    c = (c or "").strip()
    w = len(re.sub(r"^(if|when|once)\s+", "", c, flags=re.I).split())
    if len(c) > SCEN_IF_MAX or w > SCEN_IF_WORDS:
        return f"{len(c)} karakter, {w} kelime (en çok {SCEN_IF_MAX} karakter / {SCEN_IF_WORDS} kelime; ayrıntı yorumda)"
    return None


def check_scenario_text(pn, v, text):
    """v11.1 eki (rv ≥ 11), görüş + o görüşle yazılan yorum metni:
    OD26 v11_scen_mech: senaryo bir takım arkadaşının yokluğu / dönüşüne bağlıysa mekanizma (dakika, kullanım, şut, top) ya koşulda ya da
         yorumda o adın geçtiği cümlede · OD28 v11_scen_unlikely (metin): "unlikely" / "no sign" denen senaryo, hedef Top 60'tan aşağıysa
         · OD30 q_scen_expect: koşulda dakika eşiği varsa yorumda eşik ile beklenen dakika (eşikten farklı bir sayı) aynı cümlede."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    O, t = TR.ORDER, text or ""
    ss = sentences(t)
    for x in v.get("scenarios") or []:
        d_, t_, c_ = (x or {}).get("dir"), (x or {}).get("tier"), ((x or {}).get("if") or "").strip()
        if t_ not in O or not c_:
            continue
        mates = mate_names(c_, pn) if ABSENT.search(c_) else []
        if mates and not MECH.search(c_):
            ok = any(MECH.search(s) and (ABSENT.search(s) or re.search(r"\b(absence|without)\b", s, re.I)) and
                     any(re.search(r"(?<![\w'’])" + re.escape(m) + r"(?![\w])", s) for m in mates) for s in ss)
            if not ok:
                add("UYARI", "v11_scen_mech", f"\"{c_}\": {', '.join(mates)} yokluğu / dönüşü neyi değiştiriyor? Yorumda o adla aynı cümlede "
                    "dakika / kullanım / şut yaz (\"with Giannis out last season he played 34 minutes\") ya da koşulu mekanizmayla yaz (OD26)")
        big = d_ == "up" and O.index(t_) <= O.index(STASH_CEIL)
        if d_ == "up" and not big and not UNLIKELY.search(c_):
            if any(UNLIKELY_TXT.search(s) and re.search(r"\b" + re.escape(t_) + r"\b", s) for s in ss):
                add("UYARI", "v11_scen_unlikely", f"yorum {t_} senaryosunu düşük ihtimalli diyor: hedef {STASH_CEIL}'tan aşağıysa senaryo yazılmaz (OD28)")
        th = {int(m.group(1)) for m in THRESH.finditer(c_) if 10 <= int(m.group(1)) <= 48}
        if th and re.search(r"\bmin", c_, re.I):
            good = False
            # K240 (9 Kas): beklenti ve eşik aynı cümlede ya da art arda iki cümlede ("Expect 26 to 28 minutes. Under 24 he falls …")
            for s in ss + [a + " " + b for a, b in zip(ss, ss[1:])]:
                nums = {int(n) for n in MIN_NUM.findall(s)} | {int(n) for n in re.findall(r"(?<![\w.#])(\d{2})\b", s) if 10 <= int(n) <= 48 and re.search(r"\bmin", s, re.I)}
                if (nums & th) and ((nums - th) or EXPECT.search(s)):
                    good = True
                    break
            if not good:
                add("UYARI", "q_scen_expect", f"\"{c_}\": eşik {', '.join(map(str, sorted(th)))} dk; yorumda eşik ile beklenen dakika aynı cümlede yok "
                    "(\"Expect 29 minutes as the starter; under 26 he falls outside the Top 150.\") (OD30)")
    return out


def check_style(player, x):
    """v11.1 eki (rv ≥ 11), yorum metni: OD31 q_compare (çıplak kıyas "against 25") · OD34 q_verdict_first (ilk cümlede kademe yok, sonra var)
    · q_games_twice (aynı yorumda iki ayrı maç sayısı: "in only 39 games … missed 41 games") · q_reasons (yorumda 6+ cümle)."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    t = x.get("text") or ""
    for m in COMPARE.finditer(t):
        pre_ctx = t[max(0, m.start() - 60):m.start()]
        if WHEN.search(m.group("pre") or "") or WHEN.search(m.group("post") or ""):
            continue
        if re.search(r"\b(?:last season|20\d\d-\d\d|career)\b[^.;]{0,25}$", pre_ctx, re.I) and m.group("w").lower().startswith(("up", "down")):
            continue
        add("UYARI", "q_compare", f"\"{m.group(0).strip()[:50]}\": kıyas neyle? \"against 25 last season\", \"up from 22 before the trade\" (OD31)")
    ss = sentences(t)
    TIER_TXT = r"\bTop (?:10|20|35|60|100|150)\b|150\+|outside the Top 150"
    # KR-18 (Serhat 13 Kas: "her mesaja 'A Top 60 player' gibi başlamamıza gerek yok; o oyuncu için en önemli şeyle başlayalım"): kademe
    # ilk cümlede olmak zorunda değil (kartın başlığı zaten söylüyor); kalıp açılış uyarıdır. Eski q_verdict_first (OD34) kalktı.
    if ss and re.match(r"\s*(?:An? (?:Top (?:10|20|35|60|100|150)|150\+) player\b|Outside the Top 150\b|(?:Still |Now )?(?:a |an )?Top (?:10|20|35|60|100|150)\b[^.]{0,12}[.:])", ss[0], re.I):
        add("UYARI", "q_template_open", f"kalıp açılış \"{ss[0][:40]}\": o oyuncu için en önemli şeyle başla (ne oldu / ne değişti); kademe yalnız değiştiyse ya da cümlenin akışında gerekiyorsa (KR-18)")
    g = [m.group(0) for m in GAMES_CT.finditer(t)]
    if len(g) >= 2 and re.search(r"\b(missed|sat out|sat)\b", " ".join(g), re.I):
        add("UYARI", "q_games_twice", f"maç sayısı iki kez ({' / '.join(g[:3])}): oynadığı ve kaçırdığı maçı ayrı ayrı sayma, birini yaz (OD34)")
    if x.get("kind") == "review" and len(ss) >= 6:
        add("UYARI", "q_reasons", f"{len(ss)} cümle: hüküm + 2–3 neden (+ senaryo / dönüş) yeter; en zayıf nedeni at (OD34)")
    return out


VERDICTS = ("Add", "Stream", "Watch", "Hold", "Nobody")   # KR-56 (23 Kas): "Spec add" went (KR-31 replaced) — the up-scenario says it


def _scen_rank(player, proj):
    try:
        import sys as _s
        _s.path.insert(0, os.path.join(ROOT, "tools"))
        import senaryo
        m = (proj or {}).get("min")
        return senaryo.scenario(player, float(m)) if m else None
    except Exception:
        return None


_OWN = None


def note_pairs_same_run(L, since=""):
    """K427: notes (game / news / injury / status) of one player written in the same run (< 30 min apart), from 18 Nov on."""
    N = sorted([x for x in L if x.get("kind") in ("game", "news", "injury", "status") and x.get("at", "") >= max(since, "2026-11-18T12")], key=lambda x: x["at"])
    ts = lambda x: dt.datetime.fromisoformat(x["at"].replace("Z", "+00:00"))
    return [(a, b) for a, b in zip(N, N[1:]) if (ts(b) - ts(a)).total_seconds() < 1800]


def _owned():
    global _OWN
    if _OWN is None:
        R = load(os.path.join(ROOT, "data", "league", "2026-27", "rosters.json"), {}) or {}
        _OWN = {p: t for t, ps in list((R.get("teams") or {}).items()) + list((R.get("il") or {}).items()) for p in ps if isinstance(p, str)}
    return _OWN


def check_take(player, x, E, T, out_names, strict=None, view=None):
    """One take → [(level, code, message)]. level: "HATA" / "UYARI". Used by main(), collectors/lab.py and tests.
    E: events by id (for the data behind the take), T: team context, out_names: {name: team} of Out / Suspension players."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    t, rv = x.get("text", ""), x.get("rv") or 0
    hard = (strict if strict is not None else rv) >= STRICT_V
    out += check_k819(player, x)
    # F113 / KR-25 (Serhat 15 Kas): the News card's result line: verdict (one of five) + bottom (one sentence, ≤ 20 words)
    if x.get("verdict") is not None and x.get("verdict") not in VERDICTS:
        add("HATA", "f113_verdict", f"verdict {x.get('verdict')!r} ({' / '.join(VERDICTS)})")
    if x.get("bottom") and len(str(x["bottom"]).split()) > 20:
        add("UYARI", "f113_bottom", f"bottom {len(str(x['bottom']).split())} kelime (en çok 20)")
    # S147 / K351 (Serhat 16 Kas 09:01, Hayes: "Stream" on his own starter; Huerter: Analysis repeats the Outlook)
    if x.get("at", "") >= "2026-11-16T08":
        if x.get("verdict") and x["verdict"] != "Hold" and player in _owned():
            add("HATA", "f113_owned", f"{player} kadroda ({_owned()[player]}): sonuç etiketi yalnız boştakiler için; kadrodakine yalnız Hold ya da hiç")
        if x.get("verdict") == "Watch" and player not in _owned() and x.get("at", "") >= "2026-11-16T13":
            r = _scen_rank(player, (view or {}).get("proj"))
            if r and r[0] <= 150:
                add("HATA", "k350_watch", f"{player} boşta ve satırı #{r[0]} (Top 150 içinde): etiket Add (K350); Watch yalnız tarihli / ölçülebilir tetikle ve Top 150 dışı için")
        # KR-58 (Serhat 24 Kas 22:54, Sensabaugh: "Watch diyeceğim adam için daha iyi bir upside beklerim; beklediğimizi yaparsa anca Top 150"):
        # a free agent's Watch needs an up-scenario of Top 100 or better in the view — the payoff if the trigger hits
        if x.get("verdict") == "Watch" and player not in _owned() and x.get("at", "") >= "2026-11-24T22":
            ups = [s_.get("tier") for s_ in ((view or {}).get("scenarios") or []) if isinstance(s_, dict) and s_.get("dir") == "up" and s_.get("tier") in TIER_ORDER]
            if not any(TIER_ORDER.index(u) <= TIER_ORDER.index("Top 100") for u in ups):
                add("HATA", "kr58_watch", f"{player}: Watch ama görüşte Top 100 ya da daha iyi yukarı senaryo yok; tetik tutunca ancak Top 150 olan oyuncu Nobody (KR-58)")
        # K412 (Serhat 17 Kas 22:34, Wiggins: Outlook 150+, card says ADD): Add is a free agent worth a roster spot — the view's ROS is Top 150 or better (KR-35)
        if x.get("verdict") == "Add" and player not in _owned() and x.get("at", "") >= "2026-11-17T21":
            ros_ = (view or {}).get("ros")
            if ros_ in TIER_ORDER and TIER_ORDER.index(ros_) > TIER_ORDER.index("Top 150"):
                add("HATA", "k412_add", f"{player}: sonuç Add ama görüş ROS {ros_}; Add yalnız ROS Top 150 ve üstü (KR-35); kısa pencere Stream, değilse Watch / Nobody")
        # K420 (Serhat 18 Kas 07:45, Kornet: Watch "only a Wembanyama absence…", Wembanyama healthy): a Watch whose trigger is a healthy
        # teammate missing games is Nobody — every backup could carry it
        if x.get("verdict") == "Watch" and player not in _owned() and x.get("at", "") >= "2026-11-18":
            bt = str(x.get("bottom") or "") + " " + t
            for m in re.finditer(r"\b([A-Z][a-z'A-Z]+)(?:'s)? (?:absence|misses|missing|is out|sits)\b|\bif ([A-Z][a-z'A-Z]+) (?:misses|is out|sits)\b", bt):
                nm_ = m.group(1) or m.group(2)
                if nm_ and not any(nm_ in o for o in out_names):
                    add("HATA", "k420_watch", f"{player}: Watch'ın tetiği sağlıklı {nm_}'in yokluğu (raporda yok): etiket Nobody; Watch yalnız şu an var olan bir duruma (K420)")
                    break
        # K600 (Serhat 23 Kas 09:44, Jordan / Hardaway / Graves): a Watch whose own text says the role is closed is Nobody
        if x.get("verdict") == "Watch" and player not in _owned() and x.get("at", "") >= "2026-11-23T09":
            bt = str(x.get("bottom") or "") + " " + t
            if re.search(r"\b(no path|out of the rotation|no route to (minutes|a role)|no (regular|real) (minutes|role)|back on the bench|coach's decision most nights)", bt, re.I):
                add("HATA", "k600_watch", f"{player}: Watch ama metin rolün kapandığını söylüyor; hüküm Nobody (K600). Watch yalnız açık bir yol ve bugünkü değerin henüz geçmediği bir eşikle")
        # K368 (Serhat 16 Kas 15:38, Herbert Jones: Watch + "not worth adding"): a Watch that says "not worth" is Nobody; a Watch needs a dated / measurable trigger
        if x.get("verdict") == "Watch" and player not in _owned() and x.get("at", "") >= "2026-11-16T15":
            bt = str(x.get("bottom") or "")
            if re.search(r"\b(not worth|no add|not an add|not rosterable|nothing to add|no (fantasy|roster) value|not a roster)", bt, re.I):
                add("HATA", "k368_watch", f"{player}: Watch ama alt satır değmez diyor; etiket Nobody (Opportunities'e girmez)")
            elif not re.search(r"(\b(Nov|Dec|Jan|Feb|Mar|Apr)\b\.? ?\d|~|\d+\+? minutes|\d+%|\bif (he )?(starts|minutes)|\bonce \w+ (returns|is back))", bt):
                add("UYARI", "k368_watch", f"{player}: Watch'ın tetiği tarihli / ölçülebilir değil (\"{bt[:60]}\")")
        # K554 (BBM box 22 Kas: BOS 96 @ SAC 97 — four Sacramento notes said "one-point loss"): the game note's result matches the game's margin
        if x.get("kind") == "game" and t and x.get("at", "") >= "2026-11-22T16":
            mg = ((E.get(x.get("id")) or {}).get("line") or {}).get("margin")
            if isinstance(mg, (int, float)) and mg != 0:
                lost = re.search(r"\b(loss|lost|defeat)\b", t, re.I) and not re.search(r"\blost (the|his|a) (start|job|spot|minutes|role)\b", t, re.I)
                won = re.search(r"\b(win|won|victory)\b", t, re.I)
                if (mg > 0 and lost and not won) or (mg < 0 and won and not lost):
                    add("HATA", "k554_result", f"{player}: not maçı {'kayıp' if mg > 0 else 'galibiyet'} diye yazıyor ama sonuç {'+' if mg > 0 else ''}{int(mg)} (K554)")
        # K555 (BBM yorumları 22 Kas: "4-game week", "good schedule" as the reason to hold): with the weekly lock next week's game count decides a
        # borderline player — a note on a borderline player (ROS Top 150 / 150+, or a free agent called Add / Watch) says it when the week is light or heavy
        if x.get("kind") in ("game", "review") and t and x.get("at", "") >= "2026-11-22T16":
            nw = (((E.get(x.get("id")) or {}).get("ctx") or {}).get("projection") or {}).get("next_week") or {}
            sch, ros = nw.get("scheduled"), (view or {}).get("ros")
            border = ros in ("Top 150", "150+") and (player in _owned() or x.get("verdict") in ("Add", "Watch"))
            if border and isinstance(sch, int) and (sch >= 4 or sch <= 2) and not re.search(r"\b(next week|(two|three|four|five|2|3|4|5)[- ]game week|schedule|games? (next|this) week)\b", t, re.I):
                add("UYARI", "k555_schedule", f"{player}: gelecek hafta {sch} maç; sınırdaki oyuncunun notu takvimi anmıyor (K555)")
        # K553 (BBM box 22 Kas: NOR@SAS blowout — 5 of 15 notes silent; Wagler / Flagg foul trouble unmentioned): when the game's margin or the
        # player's fouls explain his minutes, the game note says so
        if x.get("kind") == "game" and t and x.get("at", "") >= "2026-11-22T16":
            ev = E.get(x.get("id")) or {}; ln = ev.get("line") or {}; sm = ((ev.get("ctx") or {}).get("season") or {}).get("min")
            mg, mn, pf = ln.get("margin"), ln.get("min"), ln.get("pf")
            if isinstance(mg, (int, float)) and abs(mg) >= 20 and mn is not None and sm and abs(mn - sm) >= 5 and not re.search(r"\b(blowout|rout|lopsided|garbage|\d{2}-point (loss|win|game)|decided early|out of reach)\b", t, re.I):
                add("UYARI", "k553_blowout", f"{player}: {int(abs(mg))} sayı farklı maçta {int(mn)} dk (ortalama {sm:.0f}); not farkı anmıyor (K553)")
            if isinstance(pf, (int, float)) and pf >= 4 and mn is not None and sm and mn <= sm - 4 and not re.search(r"\bfoul", t, re.I):
                add("UYARI", "k553_fouls", f"{player}: {int(pf)} faul ve {int(mn)} dk (ortalama {sm:.0f}); not faulü anmıyor (K553)")
        # K549 (Serhat 22 Kas 14:46, K. Towns: "an illness kept him out… nothing about his role changed, so he stays a Top 20 center"): a note
        # whose news is "nothing changed" is not written — a missed game or a quiet night that leaves the view as it was says nothing; a note
        # explains a non-change only when the data looked like a change (e.g. two games at 20 minutes)
        if x.get("at", "") >= "2026-11-22T14" and t and x.get("kind") in ("game", "injury", "news", "status", "review"):
            if re.search(r"\b(nothing (about (his|the) role )?(has )?changed?|does(n't| not) change (his|the) (role|view|outlook)|no change (to|in) (his|the) (role|view)|(role|view) (is|stays) (the same|unchanged))\b", t, re.I) \
                    and not re.search(r"\b\d{1,2} (minutes|min)\b.*\b(but|although|despite|even though)\b|\b(but|although|despite|even though)\b.*\b\d{1,2} (minutes|min)\b", t, re.I):
                add("HATA", "k549_no_news", f"{player}: not \"değişen bir şey yok\" diyor; görüşü değiştirmeyen kaçırılmış maç / sakin gece için not yazılmaz (K549) — yalnız veri değişiklik gibi göründüyse (ör. iki maç 20 dk) neden değişmediği yazılır")
        # K545 (Serhat 22 Kas 13:35, Tre Jones: Watch "through Powell's Nov 22-23 back-to-back"): with the weekly lineup lock a free agent
        # added now plays next week, so a one- or two-game absence is no trigger; a Watch trigger lasts at least a fantasy week
        if x.get("verdict") == "Watch" and player not in _owned() and x.get("at", "") >= "2026-11-22T13":
            bt = str(x.get("bottom") or "")
            if re.search(r"(back-to-back|\bB2B\b|\bquestionable\b|\bprobable\b|\bday-to-day\b|\bDTD\b|\btonight\b|\bthis weekend\b|\b(one|two|1|2)[- ]games?\b|\b(Oct|Nov|Dec|Jan|Feb|Mar|Apr) \d{1,2}[-–]\d{1,2}\b)", bt, re.I):
                add("HATA", "k545_short_trigger", f"{player}: Watch tetiği bir haftadan kısa bir olay (\"{bt[:60]}\"); haftalık kilitte tetik en az bir fantasy haftası sürecek yokluk / rol değişikliği olur ve Outlook'taki senaryo koşuluyla aynıdır (K545)")
        # F161 (Serhat 21 Kas 04:55, J. Collins: "analiz maçı konuşmak yerine hâlâ sakatlık cart curt diyor"): a game note talks about the game;
        # teammates' return dates belong to the Outlook (deps → the site's chips and Short term box)
        if x.get("kind") == "game" and x.get("at", "") >= "2026-11-21" and re.search(r"(\bback ~|\(~(Nov|Dec|Jan|Feb|Mar|Apr)\b)", t or ""):
            add("UYARI", "f161_dates", "maç notunda dönüş tarihi: tarih Outlook'un işi (deps / çip), not maçı anlatır")
        # K537 / K539 (Serhat 22 Kas 12:39 / 12:41): the injury card already shows "Out · ESPN return ~Dec 3" — a note does not repeat the
        # player's own return date, the ROSTER / ADD line says the decision, not "two more weeks out"; a teammate back long before the player is not named
        if x.get("at", "") >= "2026-11-22T13":
            own = ((view or {}).get("return") or "")[:10]
            def _md(m, d):
                mo = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].index(m[:3]) + 1
                return f"{2026 if mo >= 9 else 2027}-{mo:02d}-{int(d):02d}"
            MD = r"\b(Oct|Nov|Dec|Jan|Feb|Mar|Apr)[a-z]*\.? (\d{1,2})\b"
            if own and t and x.get("kind") in ("injury", "news", "status", "review"):
                if any(_md(m.group(1), m.group(2)) == own for m in re.finditer(MD, t)) or (own >= "2027-02-15" and re.search(r"\b(early|mid|late)-?\s?(March|April|Mar|Apr)\b", t) and re.search(r"\bESPN\b", t)):
                    add("HATA", "k537_return_repeat", f"{player}: not oyuncunun kendi dönüş tarihini ({own[5:]}) tekrar ediyor; kartta durum satırı zaten gösteriyor: not yalnız etkisini söyler (K537)")
            bt = str(x.get("bottom") or "")
            if bt and re.search(r"\b(weeks? (more )?out|more weeks|out (into|until|through)|back (in|by|around) )|" + MD, bt):
                add("UYARI", "k537_bottom_date", f"{player}: alt satır dönüş zamanını söylüyor (\"{bt[:50]}\"); alt satır karar söyler (K537)")
            if own and t:
                for m in re.finditer(r"([A-Z][\w.'’-]+(?: [A-Z][\w.'’-]+)+),? \(?(?:due back |back )?~" + MD, t):
                    try:
                        far = (dt.date.fromisoformat(own) - dt.date.fromisoformat(_md(m.group(2), m.group(3)))).days
                    except ValueError:
                        continue
                    if far >= 14 and m.group(1) != player:
                        add("HATA", "k539_far_mate", f"{player}: {m.group(1)} ({m.group(2)} {m.group(3)}) oyuncudan {far} gün önce dönüyor; rolünü etkilemeyen takım arkadaşı anılmaz (K539)")
        if re.search(r":v\d+[a-z]*$", x.get("id") or "") and len(sentences(t)) > 1:
            add("HATA", "rule_note", "kural güncellemesi notu: açıklama Outlook'ta; not ya boş ya tek cümle \"ne değişti\" (S147)")
        # K533 (Serhat 22 Kas 11:06, N. Traore: game note 08:01, Outlook + analysis 08:59): a review that rewrites the Outlook writes no separate note —
        # the Outlook (and its change_why) is the review; a note in the same run only repeats it
        if x.get("kind") == "review" and t and x.get("at", "") >= "2026-11-22T11":
            oa = (view or {}).get("outlook_at") or (view or {}).get("at") or ""
            try:
                same = oa and abs((dt.datetime.fromisoformat(oa.replace("Z", "+00:00")) - dt.datetime.fromisoformat(x["at"].replace("Z", "+00:00"))).total_seconds()) < 3 * 3600
            except ValueError:
                same = False
            if same:
                add("HATA", "k533_review_note", f"{player}: Outlook aynı turda yeniden yazıldı; ayrı review notu yazılmaz (ne değiştiği change_why'da)")
        ol = ((view or {}).get("outlook") or "") if isinstance((view or {}).get("outlook"), str) else ""
        if ol and t and x.get("kind") != "review":
            tri = lambda z: {tuple(w[i:i + 3]) for w in [re.findall(r"[a-z0-9']+", z.lower())] for i in range(len(w) - 2)}
            a3, b3 = tri(t), tri(ol)
            if a3 and len(a3 & b3) / len(a3) >= .3:
                add("HATA", "repeats_outlook", f"not Outlook'u tekrar ediyor (%{round(100 * len(a3 & b3) / len(a3))} ortak): not yalnız yeni olanı ve görüşe etkisini söyler (S147)")
            # K419 (Serhat 18 Kas 07:43, M. Thomas: Outlook and the game note written in one run, the same facts in other words) — the note
            # repeats the Outlook's facts: the same teammate, the same return date and the same tier phrase
            # K427 (Serhat 18 Kas 12:32, Ja'Kobe Walter): a teammate / injury / news note written with the Outlook repeats it too — every note kind
            elif x.get("kind") in ("game", "news", "injury", "status") and x.get("at", "") >= "2026-11-18":
                oa = (view or {}).get("outlook_at") or (view or {}).get("at") or ""
                same_run = oa and abs((dt.datetime.fromisoformat(oa.replace("Z", "+00:00")) - dt.datetime.fromisoformat(x["at"].replace("Z", "+00:00"))).total_seconds()) < 3 * 3600
                dates = lambda z: set(re.findall(r"\b(?:Oct|Nov|Dec|Jan|Feb|Mar|Apr)\.? ?\d{1,2}\b", z))
                tiers = lambda z: set(re.findall(r"Top (?:10|20|35|60|100|150)\b|150\+", z))
                mates = lambda z: {w for w in re.findall(r"\b([A-Z][a-z]+(?:[A-Z][a-z]+)?)\b", z) if len(w) > 3} - {player.split()[-1], player.split()[0]}
                hit = sum(bool(f(t) & f(ol)) for f in (dates, tiers, mates))
                if same_run and hit >= 2 and not (len(sentences(t)) == 1 and len(t) <= 140 and not tiers(t)):   # K427: one short "what changed" sentence (no tier) is fine
                    add("HATA", "k419_repeat", "not, aynı çalışmada yazılan Outlook'un olgularını (takım arkadaşı / tarih / kademe) tekrar ediyor: not yalnız maçın olgusu + görüşe etkisi, en çok 2 cümle (K419)")
    if x.get("kind") == "injury" and x.get("at", "") >= "2026-11-15T16" and not x.get("verdict"):
        add("UYARI", "f113_missing", "injury notunda verdict / bottom yok (News kartının sonuç satırı)")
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
    if "—" in t or re.search(r"\s--\s|\w--\w", t):   # K185: ASCII "--" de uzun çizgi gibi
        add("UYARI", "dash", "uzun çizgi (— / --)")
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
    if rv >= TR.V11:   # v11.1 yorum kalitesi
        out.extend(check_quality(player, x, ev6.get("ctx") or {}, view_at(view, x.get("at")) if view else None, ev6))
        out.extend(check_style(player, x))   # v11.1 eki: OD31 / OD34
        if (x.get("at") or "9") >= V121_AT:   # v12.1: K240
            out.extend(check_dense(x))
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
        elif d < TR.WINDOW_MIN_DAYS and not _k834_long(v):   # K834: a long absence whose ESPN date rolls a game at a time is no "one or two games"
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
        if scen_if_issue(c_):   # F74 (8 Kas gece): ≤ 24 karakter / 3–4 kelime (eski sınır 40)
            add("UYARI", "v11_scen_len", f"senaryo koşulu {scen_if_issue(c_)}: \"{c_}\"")
        if OWN_MISS.search(c_):
            add("HATA", "v11_scen_own_miss", f"\"{c_}\": maç kaçırmak maç başı değeri değiştirmez; koşul dakika / rol / isabet / kullanım olmalı")
    # etiket koddan hesaplanır; yazdıysa tutarlı olmalı
    rk = (cx or {}).get("rank") or {}
    rs, gp = rk.get("season"), (cx or {}).get("gp", 0)
    lb = TR.label(v, rs, gp, rk.get("last14"), age=((cx or {}).get("history") or {}).get("age"))   # OD27: genç (≤ 24) şartı
    if v.get("label") and v["label"] != lb:
        add("UYARI", "v11_label", f"label {v['label']} ama veriden {lb}: etiketi yazma ya da aralığı düzelt")
    for k in ("upside", "upside_p", "upside_if"):
        if v.get(k):
            add("HATA", "v11_old_field", f"v11'de {k} yok: senaryolara taşı")
    return out


# ---- OD26 / OD28 (8 Kas review): senaryo koşulu gerçek mekanizma, düşük ihtimalli senaryo yazılmaz ----------------------------
MATE_MIN_GAIN, MATE_USE_GAIN = 4, 3      # OD26: takım arkadaşı yokken en az +4 dk ya da +3 kullanım (36 dk'da) = bağlantının kanıtı
ABSENT = re.compile(r"\b(out|sits?|sitting|miss(?:es|ing)?|injur\w*|hurt|returns?|back|stays? out|keeps? him out|is out|rests?)\b|'s (?:return|hamstring|injury)", re.I)
MATE_NAME = re.compile(r"(?<![\w'’])([A-Z][a-z]+(?:['’][A-Za-z]+)?(?:-[A-Z][a-z]+)?)\b")
NAME_SKIP = NAME_STOP | {"Jr", "Sr", "III", "II", "IV", "Dec", "Sep", "Warriors", "Celtics", "Lakers", "Knicks", "Heat", "Bucks", "Nets", "Bulls",
                         "Cavs", "Cavaliers", "Pistons", "Pacers", "Hawks", "Hornets", "Magic", "Wizards", "Raptors", "Sixers", "Thunder",
                         "Nuggets", "Jazz", "Suns", "Kings", "Clippers", "Spurs", "Rockets", "Grizzlies", "Pelicans", "Mavericks", "Mavs",
                         "Blazers", "Timberwolves", "Wolves", "Two", "When", "Once", "Or", "Both"}
UNLIKELY = re.compile(r"\b(unlikely|long shot|remote|doubtful|improbable)\b", re.I)
STASH_CEIL = TR.STASH_CEIL                # OD27 / OD28: "çok büyük tavan" = Top 60 ve üstü


def mate_evidence(cx, season=None):
    """OD26: {ad parçası: (dk farkı, kullanım farkı)} — takım arkadaşı yokken oyuncunun kazancı; bu sezon (ctx.with_without ve
    history) ve bir önceki sezon (history.seasons.<sezon>.with_without). Ad parçası = soyadı ve ilk ad (Jr. / III hariç)."""
    cx = cx or {}
    ev = {}

    def put(name, dm, du):
        for tok in re.split(r"\s+", (name or "").replace(".", "")):
            if tok and tok not in ("Jr", "Sr", "II", "III", "IV"):
                a, b = ev.get(tok, (None, None))
                hi = lambda p, q: q if p is None else p if q is None else max(p, q)
                ev[tok] = (hi(a, dm), hi(b, du))
    for w in cx.get("with_without") or []:
        if w.get("with") is not None and w.get("without") is not None:
            put(w.get("teammate"), w["without"] - w["with"], None)
    ss = ((cx.get("history") or {}).get("seasons") or {})
    for s in sorted(ss, reverse=True)[:2]:     # bu sezon + geçen sezon (eski sezonların arkadaşları çoğu zaman başka takımda)
        for w in (ss[s] or {}).get("with_without") or []:
            m, u = w.get("min") or [None, None], w.get("usage36") or [None, None]
            put(w.get("mate"), (m[1] - m[0]) if None not in m[:2] else None, (u[1] - u[0]) if None not in u[:2] else None)
    return ev


DAYS = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday", "January", "February", "March", "April",
        "October", "November", "December", "Sept"}
WHY_MATES = re.compile(r"\b(?:with|while)\s+((?:[A-Z][\w'’.-]+\s*(?:,\s*|\s+and\s+)?)+?)\s+(?:is\s+|are\s+)?(?:out|sidelined|injured|hurt)\b")


def mate_names(text, player=""):
    """Bir koşul / cümlede adı geçen başka oyuncular (büyük harfli ad parçaları, iyelik eki atılır; kademe, gün, ay, takım adları hariç)."""
    me = set(re.split(r"[\s.]+", player))
    out = []
    for t in MATE_NAME.findall(text or ""):
        t = re.sub(r"['’]s$", "", t)
        if t not in NAME_SKIP and t not in DAYS and t not in me and t not in out:
            out.append(t)
    return out


def unproven_mates(text, player, cx, need_data=False):
    """OD26: metin bir takım arkadaşının yokluğuna bağlıyor ama veride o yokken anlamlı kazanç yok → o adlar.
    need_data=True: yalnız veride ölçülmüş (with_without'ta olan) ve kazancı küçük adlar; False: veride hiç olmayanlar da."""
    if not ABSENT.search(text or ""):
        return []
    ev = mate_evidence(cx)
    out = []
    for n in mate_names(text, player):
        if n not in ev and need_data:
            continue
        dm, du = ev.get(n, (None, None))
        if not ((dm is not None and dm >= MATE_MIN_GAIN) or (du is not None and du >= MATE_USE_GAIN)):
            out.append(n)
    return out


def check_scenario_logic(pn, v, cx):
    """OD26 / OD28 (rv ≥ 11): senaryo koşulu takım arkadaşına bağlıysa veride kanıt; düşük ihtimalli senaryo; now_why'da sahte neden."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    O = TR.ORDER
    lo, _ = TR.rng(v)
    ros_i = O.index(v["ros"]) if v.get("ros") in O else lo
    have_cx = bool(cx) and ("with_without" in cx or "history" in cx)
    for x in v.get("scenarios") or []:
        d_, t_, c_ = (x or {}).get("dir"), (x or {}).get("tier"), ((x or {}).get("if") or "").strip()
        if t_ not in O or not c_:
            continue
        big = d_ == "up" and O.index(t_) <= O.index(STASH_CEIL)
        if have_cx:
            bad = unproven_mates(c_, pn, cx)
            if bad:
                add("UYARI", "v11_scen_mate", f"\"{c_}\": {', '.join(bad)} yokken veride dakika / kullanım kazancı yok (+{MATE_MIN_GAIN} dk ya da "
                    f"+{MATE_USE_GAIN} kullanım): koşulu mekanizmayla yaz (\"if his minutes rise to 32+\", \"if his usage climbs\"), kişi ancak tek nedense (OD26)")
        if d_ == "up" and not big:
            if UNLIKELY.search(c_):
                add("UYARI", "v11_scen_unlikely", f"\"{c_}\": düşük ihtimalli senaryo yazılmaz; ancak hedef {STASH_CEIL} ya da üstüyse (OD28)")
            elif lo is not None and ros_i == O.index("150+") and O.index(t_) == lo - 1:
                add("UYARI", "v11_scen_small", f"150+ oyuncuda senaryo {t_}: bandın tek kademe üstü; oturma / rol ihtimali gerçek değilse yazma (OD28)")
    nw = v.get("now_why") or ""
    if have_cx:   # "with X out" / "while X is out": X veride ölçülmüş ve yokken kazancı küçükse sahte neden
        bad = [n for m in WHY_MATES.finditer(nw) for n in unproven_mates(m.group(1) + " out", pn, cx, need_data=True)]
        if bad:
            add("UYARI", "v11_why_mate", f"now_why \"{nw[:60]}\": {', '.join(bad)} yokken veride kazanç yok; neden o değilse adını neden gibi yazma (OD26)")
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


F102_AT = "2026-11-14"          # projeksiyon sırası / kademe denetimi bu tarihten sonra yazılan görüşlerde
_PJW = None


def proj_rank(pn):
    """Oyuncunun sezon sonu projeksiyon sırası (collectors/projections.py → proj_week.json); yoksa None."""
    global _PJW
    if _PJW is None:
        try:
            _PJW = json.load(open(os.path.join(NBA_SEASON, "proj_week.json"), encoding="utf-8")).get("players") or {}
        except Exception:
            _PJW = {}
    return ((_PJW.get(pn) or {}).get("ros") or {}).get("rank")


def check_proj_f102(pn, v, pj):
    """F102 (docs/projeksiyon.md B4–B8, D3): proj'un yeni alanları ve kademe ↔ projeksiyon sırası."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    d = pj.get("dtd")
    if d is not None and not (isinstance(d, dict) and d.get("call") in ("probable", "questionable", "doubtful", "out") and isinstance(d.get("games", 1), int) and 1 <= d.get("games", 1) <= 4 and (d.get("why") or "").strip()):
        add("HATA", "proj_dtd", "proj.dtd: {\"call\": probable / questionable / doubtful / out, \"games\": 1–4, \"why\": neden} olmalı")
    r = pj.get("ramp")
    if r is not None and not (isinstance(r, list) and 1 <= len(r) <= 6 and all(isinstance(x, (int, float)) and 0 < x <= 48 for x in r)):
        add("HATA", "proj_ramp", "proj.ramp: oynayacağı ilk maçların dakikaları, 1–6 sayı (ör. [18, 22, 26])")
    m = pj.get("mate")
    if m is not None and not (isinstance(m, dict) and m.get("p") and m.get("p") != pn and all(isinstance(m.get(k), (int, float)) and 0 < m[k] <= 48 for k in ("min_out", "min_back"))):
        add("HATA", "proj_mate", "proj.mate: {\"p\": takım arkadaşının tam adı, \"min_out\": o yokken dakika, \"min_back\": dönünce dakika} olmalı")
    if isinstance(m, dict) and m.get("p") and not any(isinstance(x, dict) and x.get("k") == "mate_out" and x.get("p") == m["p"] for x in v.get("deps") or []):
        add("UYARI", "proj_mate_dep", f"proj.mate {m['p']} diyor ama deps'te aynı oyuncu için mate_out yok (Outlook ile projeksiyon aynı olguya bağlanmalı)")
    g = pj.get("gp_rate")
    if g is not None and not (isinstance(g, (int, float)) and .3 <= g <= 1):
        add("HATA", "proj_gp_rate", "proj.gp_rate 0.3–1 arası olmalı (oynayacağı maçların payı)")
    po = pj.get("prior_off")
    if po is not None and not (isinstance(po, list) and po and all(x in ("ft", "p2", "p3", "vol", "all") for x in po)):
        add("HATA", "proj_prior_off", "proj.prior_off: [\"ft\" / \"p2\" / \"p3\" / \"vol\" / \"all\"] listesi olmalı (nedeni why'da)")
    # D3: kademe projeksiyon sırasından bir kademeden fazla ayrılıyorsa nedeni yazılır (proj.gap)
    rk, ros = proj_rank(pn), v.get("ros")
    if rk and ros in TR.ORDER and (v.get("at") or "") >= F102_AT and v.get("role") != "out":
        pt = next((t for t in TR.ORDER if TR.BOUNDS[t][0] <= rk <= TR.BOUNDS[t][1]), "150+")
        if abs(TR.ORDER.index(pt) - TR.ORDER.index(ros)) > 1 and not (pj.get("gap") or "").strip():
            add("UYARI", "proj_tier_gap", f"görüş {ros}, projeksiyon sırası {rk} ({pt}): bir kademeden fazla fark var; nedeni proj.gap'e tek cümleyle yaz ya da görüşü / ayarı düzelt")
    return out


F100_AT = "2026-11-14"          # durum metni (outlook) bu tarihten sonra yazılan her görüşte beklenir
OUTLOOK_DEPS = ("mate_out", "out", "starter", "min", "team", "b2b_rest")   # b2b_rest: K338


_RV, _VS = None, None


def vstate(n):
    global _VS
    if _VS is None:
        _VS = (load(os.path.join(NBA_SEASON, "player_state.json"), {}) or {}).get("players", {})
    return _VS.get(n) if n else None


WORDN = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "a": 1}


def reeval_of(n):
    """K299: latest news "re-evaluated in N weeks / days" → that date (None if no such news)."""
    global _RV
    if _RV is None:
        import glob
        _RV = {}
        for f in sorted(glob.glob(os.path.join(NBA_SEASON, "news_log", "*.jsonl"))):
            for l in open(f, encoding="utf-8"):
                try:
                    x = json.loads(l)
                except Exception:
                    continue
                m = re.search(r"re-?evaluat\w*\s+(?:again\s+)?in\s+(\w+)(?:\s+to\s+\w+)?\s+(week|day)s?", x.get("t") or "", re.I)
                if m and x.get("player"):
                    k = int(m.group(1)) if m.group(1).isdigit() else WORDN.get(m.group(1).lower())
                    if k:
                        d0 = dt.date.fromisoformat(x["at"][:10])
                        _RV[x["player"]] = d0 + dt.timedelta(days=k * (7 if m.group(2).lower() == "week" else 1))
    return _RV.get(n)


_PROJ = None
def proj_rank(pn):
    global _PROJ
    if _PROJ is None:
        try:
            _PROJ = json.load(open(os.path.join(ROOT, "data", "nba", "2026-27", "proj_week.json"), encoding="utf-8")).get("players") or {}
        except Exception:
            _PROJ = {}
    return ((_PROJ.get(pn) or {}).get("ros") or {}).get("rank")


TIER_ORDER = ["Top 10", "Top 20", "Top 35", "Top 60", "Top 100", "Top 150", "150+"]
def tier_of_rank(r):
    for t, hi in zip(TIER_ORDER, (10, 20, 35, 60, 100, 150)):
        if r <= hi:
            return t
    return "150+"


def check_proj_gap(pn, v):
    """K319 (15 Kas: Gary Trent Jr. görüş Top 150, projeksiyon #334): görüşün ROS kademesi ile projeksiyon sırası 2+ kademe ayrıysa yeniden bak."""
    r, ros = proj_rank(pn), v.get("ros")
    if not r or ros not in TIER_ORDER or v.get("role") == "out":
        return []
    g = TIER_ORDER.index(tier_of_rank(r)) - TIER_ORDER.index(ros)
    HI = dict(zip(TIER_ORDER, (10, 20, 35, 60, 100, 150)))
    if abs(g) >= 2 or (ros in HI and r > HI[ros] * 1.5):
        return [("UYARI", "ros_vs_proj", f"görüş ROS {ros}, projeksiyon #{r} ({tier_of_rank(r)}): {abs(g)} kademe fark; görüşü ya da projeksiyon ayarını (proj) yeniden yaz")]
    return []


_K500 = {}


def _k500_box():
    """K500: this season's played games per player (date, team, minutes) and who played each team-date."""
    if not _K500:
        by, on, rows = collections.defaultdict(list), collections.defaultdict(set), []
        pts = collections.Counter()
        p = os.path.join(NBA_SEASON, "box.jsonl")
        if os.path.exists(p):
            for l in open(p):
                try:
                    r = json.loads(l)
                except ValueError:
                    continue
                pts[(r.get("gid"), r.get("team"))] += r.get("pts") or 0
                if r.get("played") and (r.get("min") or 0) > 0:
                    rows.append(r)
        # K692 (Serhat 25 Kas, Jalen Smith): a blowout (25+ points) is not his role's minutes
        tm = collections.defaultdict(list)
        for (g, t), v in pts.items():
            tm[g].append(v)
        blow = {g for g, v in tm.items() if len(v) == 2 and abs(v[0] - v[1]) >= 25}
        for r in rows:
            by[r["name"]].append((r["date"], r["min"], r.get("gid") in blow)); on[r["name"]].add(r["date"])
        for v in by.values():
            v.sort()
        _K500.update(by=by, on=on)
    return _K500


def check_k500(pn, v):
    """K500 (Serhat 22 Kas 13:54, "yap"; BBM 21 Kas: our written minutes 4–10 below the season for 30 players): the minutes in the view's
    projection follow this season's games — (1) `mate.min_back` is not 4+ below his minutes in this season's games WITH that teammate (5+ games);
    (2) a `why` that says the minutes drop when someone is back / healthy needs `mate` (else the low minutes start today, for the whole season);
    (3) `min` 4+ below both the season and the last 5 games without `mate` / `ramp` needs a dated event, and "last season" is no anchor after 8+ games."""
    # K692 (Serhat 25 Kas 11:05, Jalen Smith: min_back 22, the last five games with Wilson 27–30): (1) is checked on every view, old ones too
    # (events.py makes a failing view a review), against the LAST 5 games with that teammate outside blowouts — his current role, not the
    # season's average with a 7-minute blowout in it; the text rules (2), (3) stay for views written after them
    pj = v.get("proj") or {}
    if not pj.get("min") or v.get("role") == "out":
        return []
    B = _k500_box(); g = B["by"].get(pn) or []
    if len(g) < 5:
        return []
    out, sm, l5 = [], sum(x[1] for x in g) / len(g), sum(x[1] for x in g[-5:]) / len(g[-5:])
    mt, why = pj.get("mate") or {}, str(pj.get("why") or "")
    new = (pj.get("at") or "") >= "2026-11-22T14"
    if mt.get("p") and mt.get("min_back") is not None:
        w = [x[1] for x in g if x[0] in B["on"].get(mt["p"], set()) and not x[2]][-5:]
        if len(w) >= 4 and mt["min_back"] <= sum(w) / len(w) - 4:
            out.append(("HATA", "k500_min_back", f"{pn}: mate.min_back {mt['min_back']} ama {mt['p']} ile oynadığı son {len(w)} maçta (fark maçları hariç) {sum(w) / len(w):.1f} dk; dönüş dakikası bu maçlardan (K500, K692)"))
    if not new:
        return out
    if mt.get("p") and mt.get("min_back") is not None:
        pass
    elif re.search(r"\b(once|when|after|with) [A-Z][\w.'’-]+(?: [A-Z][\w.'’-]+)* (is |are )?(back|healthy|returns?)\b|\b(back|healthy) again\b", why):
        out.append(("HATA", "k500_no_mate", f"{pn}: proj.why takım arkadaşının dönüşüyle düşen dakika diyor ama `mate` yok — düşük dakika bugünden sezon sonuna uygulanıyor; mate {{p, min_out, min_back}} yaz (K500)"))
    if not mt and not pj.get("ramp") and pj["min"] <= sm - 4 and pj["min"] <= l5 - 4:
        if len(g) >= 8 and re.search(r"\blast season|\bprevious season|\bcareer\b", why, re.I):
            out.append(("HATA", "k500_last_season", f"{pn}: dakika {pj['min']}, bu sezon {sm:.1f} / son 5 maç {l5:.1f}; {len(g)} maçtan sonra geçen sezon çapa olmaz (K500)"))
        elif not re.search(r"\b(Oct|Nov|Dec|Jan|Feb|Mar|Apr)\b\.? ?\d|\blast (two|three|four|\d) games\b|\bsince\b", why):
            out.append(("HATA", "k500_min_low", f"{pn}: dakika {pj['min']}, bu sezon {sm:.1f} / son 5 maç {l5:.1f}; 4+ düşük dakika için tarihli olay ya da maçlarda görülen rotasyon değişikliği yaz (K500)"))
    return out


def check_dates(pn, v):
    """K299 / K300 (15 Kas): re-evaluation ≠ return; a long-absent teammate's stretch needs its own dated tier."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    # K299 (Serhat 15 Kas, Nurkic → Hayes): "re-evaluated in N weeks" is not a return date
    rv_ = reeval_of(pn)
    for who, rd_ in ([(pn, v.get("return"))] + [(d.get("p"), (vstate(d.get("p")) or {}).get("return")) for d in v.get("deps") or [] if isinstance(d, dict) and d.get("k") == "mate_out"]):
        r_ = reeval_of(who) if who != pn else rv_
        if r_ and rd_:
            try:
                if dt.date.fromisoformat(str(rd_)[:10]) < r_ + dt.timedelta(days=7):
                    add("UYARI", "reeval_as_return", f"{who}: haber {r_:%d %b} civarı yeniden değerlendirme diyor, dönüş {str(rd_)[:10]} yazılmış; değerlendirme ≠ dönüş, en erken +7 gün (K299)")
            except ValueError:
                pass
    # K300 (Dan karşılaştırması 15 Kas, Powell): long-absent teammate, bigger role meanwhile, but no dated tier
    pm = (v.get("proj") or {}).get("mate") if isinstance((v.get("proj") or {}).get("mate"), dict) else None
    if pm and not v.get("tier") or (pm and v.get("tier") == v.get("ros")):
        mr = (vstate(pm.get("p")) or {}).get("return")
        try:
            far_ = mr and (dt.date.fromisoformat(str(mr)[:10]) - dt.date.today()).days >= 14
        except ValueError:
            far_ = False
        if far_ and (pm.get("min_out") or 0) - (pm.get("min_back") or 0) >= 4:
            add("UYARI", "v12_mate_window", f"{pm.get('p')} ~{str(mr)[:10]}'e kadar yok, dakika {pm.get('min_out')} → {pm.get('min_back')}: o döneme ayrı kademe (tier + window) yaz (K300)")
    return out


K927_BACK = re.compile(r"\b([A-Z][\w'’.-]+(?:\s+[A-Z][\w'’.-]+){0,2})\s+(?:is\s+due\s+back|is\s+close\s+to\s+returning|returns\b|comes\s+back|will\s+return|is\s+back)|\b(?:once|when|after)\s+([A-Z][\w'’.-]+(?:\s+[A-Z][\w'’.-]+){0,2})\s+(?:is\s+back|returns|comes\s+back)")


def check_k927(pn, v):
    """K927 (Serhat 2 Oca 10:31, Murray-Boyles: "Scottie Barnes is due back soon" with no mate_out dependency, so the projection never modelled
    the return): the Outlook names a teammate's return but deps (and proj.mate) carry no link to him → UYARI."""
    ol = v.get("outlook") or ""
    if not ol or (v.get("at") or "") < "2027-01-02":
        return []
    linked = {str(d.get("p") or "") for d in (v.get("deps") or []) if isinstance(d, dict) and d.get("k") in ("mate_out", "mate")}
    pj = v.get("proj") or {}
    linked |= {str((pj.get(k) or {}).get("p") or "") for k in ("mate", "mate2", "fill") if isinstance(pj.get(k), dict)}
    last = {[t for t in x.split() if t not in ("Jr.", "Jr", "Sr.", "II", "III", "IV")][-1] for x in linked if x}
    me = set(pn.split())
    out = []
    for m in K927_BACK.finditer(ol):
        nm = (m.group(1) or m.group(2) or "").strip()
        toks = [t for t in nm.split() if t not in ("He", "She", "The", "His")]
        if not toks or set(toks) & me or toks[-1] in DAYS:
            continue
        if toks[-1] not in last:
            out.append(("UYARI", "k927_mate_unlinked", f"\"{m.group(0)[:60]}\": metin {nm}'ın dönüşünü anıyor ama deps'te mate_out yok; rol ödünçse role: borrowed + mate_out yaz ki projeksiyon dönüşü hesaplasın (K927)"))
    if not linked and re.search(r"\b(co-starter|starter ahead of him|teammate|the (?:star|starting) \w+)\b[^.]{0,25}\b(is due back|returns|is back|comes back)\b", ol, re.I):
        out.append(("UYARI", "k927_mate_unlinked", "metin bir takım arkadaşının dönüşünü anıyor ama deps'te mate_out yok; rol ödünçse role: borrowed + mate_out yaz (K927)"))
    return out


def check_outlook(pn, v):
    """F100 (Serhat 13 Kas; claude_yorum.md "v12-P"): görüşün durum metni (`outlook`) ve dayandığı olgular (`deps`).
    Metin kartın üstünde tek başına durur ve olguları bozulunca gizlenir; bu yüzden olgular alan olarak yazılır, tarih / maç sayısı metne girmez."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    ol, deps = v.get("outlook"), v.get("deps")
    if ol is None and deps is None:
        if (v.get("at") or "") >= F100_AT and (v.get("rv") or 0) >= 12:
            add("UYARI", "f100_missing", "görüşte durum metni (outlook + deps) yok")
        return out
    if not isinstance(ol, str) or not ol.strip():
        add("HATA", "f100_text", "outlook boş ya da metin değil")
        return out
    ns = len([x for x in re.split(r"(?<=[.!?])\s+", ol.strip()) if x])
    if len(ol) > 420 or ns > 4:
        add("HATA", "f100_len", f"outlook {len(ol)} karakter / {ns} cümle (en çok 420 / 4)")
    if re.search(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}\b|\b\d{4}-\d\d-\d\d\b|\b\d+ (more )?games?\b", ol):
        add("HATA", "f100_date", "outlook'ta takvim tarihi / maç sayısı var: bunlar alanlardan (return, window_end, deps) gelir, site yazar")
    if re.match(r"\s*(An? |Still |Outside the )?(Top \d+|150\+)", ol):
        add("UYARI", "f100_open", "outlook kademe kalıbıyla başlıyor (KR-18): rolü ve neye bağlı olduğunu söyleyerek başla")
    if not isinstance(deps, list) or len(deps) > 4:
        add("HATA", "f100_deps", "deps liste değil ya da 4'ten uzun")
        return out
    for d in deps:
        k = d.get("k") if isinstance(d, dict) else None
        if k not in OUTLOOK_DEPS:
            add("HATA", "f100_deps", f"deps: bilinmeyen tür {k!r} ({' / '.join(OUTLOOK_DEPS)})")
        elif k == "mate_out" and (not d.get("p") or d.get("p") == pn):
            add("HATA", "f100_deps", "deps mate_out: takım arkadaşının tam adı (p) yok")
        elif k == "min" and not (isinstance(d.get("lo"), (int, float)) and isinstance(d.get("hi"), (int, float)) and 0 < d["lo"] <= d["hi"] <= 48 and d["hi"] - d["lo"] <= 8):
            add("HATA", "f100_deps", "deps min: lo / hi dakika aralığı yok ya da 8 dakikadan geniş")
        elif k == "starter" and not isinstance(d.get("v"), bool):
            add("HATA", "f100_deps", "deps starter: v true / false olmalı")
        elif k == "team" and not re.fullmatch(r"[A-Z]{2,4}", str(d.get("v") or "")):
            add("HATA", "f100_deps", "deps team: v NBA takım kısaltması olmalı")
    ks = [d.get("k") for d in deps if isinstance(d, dict)]
    if v.get("role") == "out" and "out" not in ks:
        add("HATA", "f100_out", "oyuncu out (role) ama deps'te {\"k\": \"out\"} yok: dönünce metin bayat kalır")
    if v.get("role") != "out" and "out" in ks:
        add("HATA", "f100_out", "deps'te out var ama role out değil")
    NM = r"[A-Z][\w.'’-]+(?: [A-Z][\w.'’-]+)*(?: and [A-Z][\w.'’-]+(?: [A-Z][\w.'’-]+)*)?"
    if re.search(r"\b(?i:while|until|with|because|as long as) " + NM + r" (is|are|remains?|remain) (out|sidelined|away)|\b(?i:when|once|until) " + NM + r" (returns?|is back|are back|comes? back)|" + NM + r"'s (?:long |extended )?(?:\w+ )?absence (?:keeps|gives|opens|pushes|lifts|raises|means)", ol) and "mate_out" not in ks and v.get("role") != "out":
        # KR-77 / K768 (Serhat 1 Ara, Allen: "stream until Kon is back mi?"): without mate_out + a dated window the label cannot see the borrowed role
        add("HATA" if str(v.get("at") or "") >= "2026-12-01" else "UYARI", "f100_mate", "outlook bir takım arkadaşının yokluğuna bağlanıyor ama deps'te mate_out (ve tarihli dönem) yok: etiket süreli rolü göremez (KR-77)")
    return out


_INJ748 = None


def check_k748(pn, v, inj=None):
    """K748 (Serhat 29 Kas, D. Jenkins: 36 minutes as a starter while Duren is out, written role own / 150+, label DROP): a view whose
    projection hangs on a teammate (proj.mate, min_out 6+ above min_back) while that teammate is still Out is a borrowed role with a window —
    now is the min_out line, rest of season the min_back line. Role own there makes the card say "150+ next weeks" at 36 minutes."""
    global _INJ748
    m = (v.get("proj") or {}).get("mate")
    if v.get("role") != "own" or not isinstance(m, dict) or not m.get("p"):
        return []
    if inj is None:
        if _INJ748 is None:
            _INJ748 = {i["name"]: i for i in load(os.path.join(RAW, "espn_injuries.json"), []) if isinstance(i, dict)}
        inj = _INJ748
    ps = [m["p"]] if isinstance(m["p"], str) else list(m["p"])
    out_ = [x for x in ps if (inj.get(x) or {}).get("status") == "Out"]
    if out_ and (m.get("min_out") or 0) - (m.get("min_back") or 0) >= 6:
        return [("HATA", "k748_own_mate", f"rol own ama projeksiyon {', '.join(out_)} yokluğuna bağlı ({m.get('min_out')} dk → dönünce {m.get('min_back')}) "
                 f"ve o hâlâ Out: role borrowed + window (\"until {out_[0].split()[-1]} returns\"), Şimdi min_out çizgisinden, ROS min_back çizgisinden")]
    return []


_ROS791 = None


K799_EXIT = re.compile(r"\b(ended his (?:night|game)|left (?:the game|after|early|in the)|did not return|didn't return|won't return|did not finish|exited|forced him out|knocked him out)\b", re.I)
K799_PART = ("ankle", "knee", "back", "rib", "ribs", "hamstring", "calf", "groin", "hip", "foot", "shoulder", "wrist", "hand", "finger", "thumb",
             "elbow", "neck", "head", "concussion", "achilles", "quad", "quadriceps", "toe", "eye", "illness", "abdominal", "oblique", "chest", "heel", "shin")
_NEWS799 = None
_INJ799 = None


def check_k799(pn, text, date, news=None, inj=None):
    """K799: the in-game exit's cause in a note must come from a news line about the exit (not the pre-game status). Returns a message or ''."""
    global _NEWS799
    if not K799_EXIT.search(text or ""):
        return ""
    low = (text or "").lower()
    parts = [w for w in K799_PART if re.search(r"\b" + w + r"\b", low)]
    if not parts:
        return ""
    if news is None:
        if _NEWS799 is None:
            _NEWS799 = {}
            d0 = os.path.join(os.path.dirname(RAW), "news_log")
            for f in sorted(os.listdir(d0)) if os.path.isdir(d0) else []:
                for line in open(os.path.join(d0, f), encoding="utf-8"):
                    try:
                        r = json.loads(line)
                    except ValueError:
                        continue
                    _NEWS799.setdefault(r.get("player"), []).append(r)
        news = _NEWS799.get(pn, [])
    nxt = (dt.date.fromisoformat(date) + dt.timedelta(days=2)).isoformat()
    ex = [str(r.get("t") or "") for r in news if date <= str(r.get("at") or "")[:10] <= nxt and K799_EXIT.search(str(r.get("t") or ""))]
    if not ex and inj is None:   # the exit line often lives only in the injury report's note (news_log keeps the pre-game status)
        global _INJ799
        if _INJ799 is None:
            _INJ799 = {i.get("name"): i for i in load(os.path.join(RAW, "espn_injuries.json"), []) if isinstance(i, dict)}
        inj = _INJ799
    if not ex and inj:
        i = inj.get(pn) or {}
        nt = " ".join(str(i.get(k) or "") for k in ("short", "long", "note", "comment")) if date <= str(i.get("date") or "")[:10] <= nxt else ""
        if K799_EXIT.search(nt):
            ex = [nt]
    if not ex:
        return ""
    said = " ".join(ex).lower()
    bad = [w for w in parts if not re.search(r"\b" + w.rstrip("s") + r"s?\b", said)]
    if len(bad) == len(parts):
        return (f"oyundan çıkışın nedeni \"{bad[0]}\" yazılmış, çıkış haberi bunu söylemiyor (\"{ex[0][:80]}\"): maç öncesi durum çıkışın nedeni değil; "
                "haber neden vermiyorsa \"left after N minutes, cause not reported\" yaz (K799)")
    return ""


K925_OUT = re.compile(r"\b(ruled (?:him )?out|rules? him out|(?:is|was|remains) out (?:for|of|with)|will miss|(?:keeps?|kept) him out|out of (?:\w+'s |the )?(?:\w+ )?game|no return (?:date|timeline))\b", re.I)
_K925_INJ = None


def check_k925(pn, text, date):
    """K925 (Serhat 31 Ara 12:01, Herro: a week-old "ruled him out of Wednesday's game" written as today's news): a note that says the player
    is / was ruled out, while he has played within the 5 days before the note and the injury report no longer lists him. Returns a message or ''."""
    global _K925_INJ
    if not date or not K925_OUT.search(text or ""):
        return ""
    g = [d for d, m, b in (_k500_box()["by"].get(pn) or []) if d < date]
    if not g:
        return ""
    last = g[-1]
    if (dt.date.fromisoformat(date) - dt.date.fromisoformat(last)).days > 5:
        return ""
    if _K925_INJ is None:
        _K925_INJ = {i.get("name"): i for i in load(os.path.join(RAW, "espn_injuries.json"), []) if isinstance(i, dict)}
    i = _K925_INJ.get(pn) or {}
    if i and str(i.get("date") or "")[:10] >= last:
        return ""          # a new injury after his last game: the sentence can be current
    m = K925_OUT.search(text).group(0)
    return (f"\"{m}\": oyuncu {last} tarihinde oynadı ve sakatlık raporunda yeni bir kayıt yok; bu sakatlık haberi eski (K925). "
            "Güncel durumu yaz ya da cümleyi çıkar")


K809_FIRM = re.compile(r"\b(another (?:week|two weeks|few days)|keeps? him out (?:until|through|for)|out until|(?:will|should) be back (?:on|by)|returns? on)\b", re.I)
K809_EST = re.compile(r"\b(ESPN (?:estimates?|projects?|lists?)|estimated|estimate)\b", re.I)
_K809 = {}


def check_k809(pn, text):
    """K809: a firm return phrase while the date's only source is ESPN's injury table (view return == ESPN return, no return_src)."""
    if not K809_FIRM.search(text or "") or K809_EST.search(text or ""):
        return ""
    if not _K809:
        _K809["inj"] = {i.get("name"): i for i in load(os.path.join(RAW, "espn_injuries.json"), []) if isinstance(i, dict)}
        _K809["pst"] = (load(os.path.join(os.path.dirname(RAW), "player_state.json"), {}) or {}).get("players") or {}
    i, v = _K809["inj"].get(pn) or {}, _K809["pst"].get(pn) or {}
    er = str(i.get("return") or "")[:10]
    if not er or v.get("return_src") not in (None, "", "espn") or (v.get("return") and str(v["return"])[:10] != er):
        return ""
    m = K809_FIRM.search(text)
    return (f"\"{m.group(0)}\" kesin bir dönüş diyor ama tarihin tek kaynağı ESPN'in tahmini ({er}): "
            f"\"ESPN estimates a return around …\" yaz ya da haberdeki kaynağı `return_src`'e koy (K809)")


def check_k791(pn, v, inj=None, team=None):
    """K791 (Serhat 2 Ara 21:34, Poole "STREAM · 24-min role" while the view says "until Murray returns"): a window that names a teammate who is
    on the injury report, without a mate_out for him in deps, is a borrowed role the label cannot see (KR-77: it shows the minutes cap
    instead of "until <ad> back"). Names are matched by full name or by a last name unique on his team."""
    global _INJ748, _ROS791
    w = str(v.get("window") or "")
    if not w or v.get("role") == "out":
        return []
    if inj is None:
        if _INJ748 is None:
            _INJ748 = {i["name"]: i for i in load(os.path.join(RAW, "espn_injuries.json"), []) if isinstance(i, dict)}
        inj = _INJ748
    if team is None:
        if _ROS791 is None:
            _ROS791 = {k: (x or {}).get("team") for k, x in (load(os.path.join(RAW, "espn_rosters.json"), {}) or {}).items()}
        team = _ROS791
    tm = team.get(pn) or next((d.get("v") for d in v.get("deps") or [] if isinstance(d, dict) and d.get("k") == "team"), None)
    if not tm:
        return []
    mates = [m for m, t in team.items() if t == tm and m != pn]
    have = {d.get("p") for d in v.get("deps") or [] if isinstance(d, dict) and d.get("k") == "mate_out"}
    miss = []
    for m in mates:
        last = m.split()[-1]
        uniq = sum(1 for x in mates if x.split()[-1] == last) == 1
        if (m in w or (uniq and re.search(r"\b" + re.escape(last) + r"\b", w))) and m in inj and m not in have:
            miss.append(m)
    if miss:
        return [("HATA" if str(v.get("at") or "") >= "2026-12-03" else "UYARI", "k791_window_mate",
                 f"window \"{w}\" {', '.join(miss)} adını veriyor (sakatlık raporunda) ama deps'te onun için mate_out yok: etiket ödünç rolü göremez, "
                 f"dakika ekini gösterir (KR-77). deps'e {{\"k\": \"mate_out\", \"p\": \"{miss[0]}\"}} ekle")]
    return []


_K729 = re.compile(r"\bwhile [A-Z][\w'.-]+(?: [A-Z][\w'.-]+)? (?:is|remains|stays) out\b|\bstarts while\b|\buntil [A-Z][\w'.-]+(?: [A-Z][\w'.-]+)? (?:is back|returns)\b")


def check_k729(pn, v):
    """K729 (KR-72 c, 28 Kas): a view whose outlook ties the role to an absence ("while X is out", "starts while", "until X returns") is a
    borrowed role with a window; role own without window_end there is the Jenkins case (K748) in words."""
    o = str(v.get("outlook") or "") + " " + str(v.get("now_why") or "")
    if v.get("role") in ("borrowed", "out") or v.get("window_end") or not _K729.search(o):
        return []
    return [("UYARI", "k729_window", "outlook ties the role to an absence (" + _K729.search(o).group(0) + ") but role is own and there is no window_end: "
             "role borrowed + window, Now from this role, ROS from after")]


_TIERS = ["Top 10", "Top 20", "Top 35", "Top 60", "Top 100", "Top 150", "150+"]
_TLIM = [10, 20, 35, 60, 100, 150, 10 ** 6]


def check_k731(pn, v, cx):
    """K731 (KR-72 a): a rewritten view whose band is still 2+ tiers from his season and last-14 rank (ctx) needs the reason in the outlook."""
    rk = (cx or {}).get("rank") or {}
    a, b = rk.get("season"), rk.get("last14")
    rg = v.get("now_range") if v.get("window_end") and v.get("now_range") else v.get("ros_range")
    if not a or not b or not rg or len(rg) != 2 or rg[0] not in _TIERS or rg[1] not in _TIERS:
        return []
    t = lambda r: next(i for i, x in enumerate(_TLIM) if r <= x)
    i0, i1, ta, tb = _TIERS.index(rg[0]), _TIERS.index(rg[1]), t(a), t(b)
    gap = min(ta - i1, tb - i1) if ta > i1 and tb > i1 else min(i0 - ta, i0 - tb) if ta < i0 and tb < i0 else 0
    if gap < 2 or re.search(r"usage|role|minutes|structural|injur|shooting|returns?|back from|trade", str(v.get("outlook") or ""), re.I):
        return []
    return [("UYARI", "k731_band", f"season #{a}, last 14 days #{b}: {gap} tiers from the band {rg[0]}–{rg[1]}; the outlook must say why the band holds")]


def check_k802(pn, v):
    """K802 (Serhat 3 Ara 23:01, Hield: STREAM label, "150+ next weeks"): a view that projects a different role for a teammate's absence
    (proj.fill minutes or proj.mate.min_out 5+ above proj.min) that runs 7+ days must give that window its own tier (now_range +
    window_end); HATA for views written from 4 Dec on, UYARI before."""
    pr = v.get("proj") or {}
    pm = pr.get("min")
    alt = max([x for x in (((pr.get("fill") or {}).get("min")), ((pr.get("mate") or {}).get("min_out"))) if isinstance(x, (int, float))] or [0])
    we, at = str(v.get("window_end") or "")[:10], str(v.get("at") or "")[:10]
    if not isinstance(pm, (int, float)) or alt < pm + 5 or not we or not at or v.get("now_range") or v.get("role") == "out":
        return []
    try:
        days = (dt.date.fromisoformat(we) - dt.date.fromisoformat(at)).days
    except ValueError:
        return []
    if days < 7:
        return []
    return [("HATA" if at >= "2026-12-04" else "UYARI", "k802_window_tier",
             f"görüş {alt:g} dakikalık bir dönem rolü yazıyor ({days} gün, {we}'e kadar) ama now_range yok: dönemin kademesini o dakikadaki çizgiden yaz (tools/senaryo.py), "
             f"yoksa etiket formdan başka şey söyler (K802)")]


K804_LEVER = re.compile(r"\b(a repeat|another start|if he keeps (?:starting|the start|that role)|keeps the start|(?:would|could) (?:lift|move|push|bring|change|put) (?:him|that|it))\b", re.I)


def check_k804(pn, v):
    """K804 (Serhat 3 Ara 23:02, Maluach: "only a repeat with 25-plus minutes would change that", no scenario, no label): an outlook that
    names what would change the view needs that path as a scenario (the label reads scenarios, not text)."""
    m = K804_LEVER.search(str(v.get("outlook") or ""))
    if not m or v.get("scenarios"):
        return []
    at = str(v.get("at") or "")[:10]
    return [("HATA" if at >= "2026-12-04" else "UYARI", "k804_lever_scenario",
             f"Outlook \"{m.group(0)}\" ile bir yol söylüyor ama scenarios boş: aynı yolu senaryo olarak yaz (dir, tier, if) ya da Outlook'tan çıkar (K804)")]


K796_PRON = re.compile(r"\bthe (?:veteran|starting|young|rookie|lead|backup|other|injured|star|regular|usual|second-year|first-option)? ?(?:guard|forward|center|big|wing|starter|point guard|scorer)'s (?:absence|return|injury)\b", re.I)


def check_k796(pn, v):
    """K796 (Serhat 3 Ara 14:53, S. Henderson: "The veteran guard's absence lifted him" — meant Lillard, read as Ja): an absence or return
    names the teammate. UYARI when the Outlook speaks of "the <role>'s absence / return" and a teammate the view depends on (mate_out) is not named."""
    ol = str(v.get("outlook") or "")
    m = K796_PRON.search(ol)
    if not m:
        return []
    mates = [d.get("p") for d in v.get("deps") or [] if isinstance(d, dict) and d.get("k") == "mate_out" and d.get("p")]
    if mates and all(str(x).split()[-1] in ol for x in mates):
        return []
    return [("UYARI", "k796_absence_name", f"Outlook \"{m.group(0)}\" diyor, kimin olduğu yazmıyor{(' (' + ', '.join(mates) + ')') if mates else ''}: yokluğu / dönüşü adıyla söyle (K796)")]


K823_LAB = {"ROSTER", "BUBBLE", "DROP", "STASH", "STREAM", "WATCH", "SELL HIGH", "BUY LOW"}
K823_EVT = re.compile(r"\d|\b(start|starts|starting|bench|back|return|returns|traded|trade|sits|out)\b|[A-Z][a-z]+", re.I)


K847_GOOD = ("Top 10", "Top 20", "Top 35", "Top 60", "Top 100")
K847_INJ = re.compile(r"\b(return date|misses?|missed|still out|not back|is not cleared|re-?evaluat|setback|surgery|injur|out (past|beyond|after|by|when|through)|ruled out|back by|returns? (after|past|later))", re.I)


def check_k823(pn, v):
    """K823 (Serhat 6 Ara 02:51, Dan "what changes the call"): every view written from 6 Dec carries `trigger` {"if", "then"}: the one
    observable thing (a number or a named event) that changes the call, and the label it changes to (not the current one)."""
    if str(v.get("at") or "") < "2026-12-06":
        return []
    t = v.get("trigger")
    good = v.get("ros") in K847_GOOD
    if not t and v.get("ros") in ("Top 10", "Top 20", "Top 35", "Top 60"):
        return []   # K847: no near event changes a star's call — no trigger needed
    if not t:
        return [("UYARI", "k823_trigger", f"{pn}: görüşte `trigger` yok — kararı neyin değiştireceği: {{\"if\": \"falls under 22 min once Duren is back\", \"then\": \"DROP\"}} (K823)")]
    out = []
    th, cond = str(t.get("then") or "").upper(), str(t.get("if") or "")
    # K847 (Serhat 11 Ara 17:51–18:11, LaVine "DROP if misses the Dec 16 return date"; "olunca yazmalıyız"): an injury / return date is no
    # trigger — a real setback brings its own news and the comment then decides; and a Top 100-or-better player is not dropped on a trigger
    if K847_INJ.search(cond) and not re.match(r"[A-Z][a-z'.]+ (misses|is out|sits|returns|is back)", cond):   # a teammate's absence is a named event, not his own injury
        out.append(("HATA", "k847_inj_trigger", f"{pn}: trigger \"{cond}\" sakatlık / dönüş tarihine bağlı: bu tetik yazılmaz (olay olunca yorum karar verir); dakika / rol koşulu yaz ya da trigger'ı kaldır"))
    if good and th == "DROP":
        out.append(("HATA", "k847_drop_good", f"{pn}: ROS {v.get('ros')} oyuncuya DROP tetiği: rol koşulu (en az 5 maç) → BUBBLE; ROS Top 60 ve üstünde trigger yazmamak da olur"))
    if th not in K823_LAB:
        out.append(("HATA", "k823_trigger", f"{pn}: trigger.then \"{th}\" etiket değil ({', '.join(sorted(K823_LAB))})"))
    if not cond or len(cond) > 70:
        out.append(("UYARI", "k823_trigger", f"{pn}: trigger.if boş ya da uzun ({len(cond)} > 70 karakter): tek gözlenebilir koşul"))
    elif not re.search(r"\d", cond) and not re.search(r"\b[A-Z][a-z]+\b", cond[1:]) and not re.search(r"\b(start|bench|back|return|traded|sits)\w*", cond, re.I):
        out.append(("UYARI", "k823_trigger", f"{pn}: trigger.if \"{cond}\" ölçülebilir değil: sayı (dakika, yüzde) ya da adlı olay (dönüş, ilk beş, takas) yaz"))
    return out


def _k834_long(v):
    """K834: a mate_out teammate who had missed 4+ of the team's games in a row when the view was written."""
    at = str(v.get("at") or "")[:10]
    team = next((d.get("v") for d in v.get("deps") or [] if isinstance(d, dict) and d.get("k") == "team"), None)
    for d in v.get("deps") or []:
        if isinstance(d, dict) and d.get("k") == "mate_out" and d.get("p") and team:
            lastp = max((r["date"] for r in _box_rows(d["p"]) if r["date"] <= at and (r.get("min") or 0) > 0), default="")
            td = {r["date"] for L in _BOX.values() for r in L if r.get("team") == team and lastp < r["date"] <= at}
            if len(td) >= 4:
                return True
    return False


def check_k834(pn, v):
    """K834 (Serhat 6 Ara 04:35, Hield / Powell): `proj.fill` is a short absence (the games a teammate also sits). A teammate who had missed
    4+ of the team's games in a row when the view was written is a long absence — ESPN rolls his return a game at a time — and goes in
    `proj.mate` with a window. HATA from 6 Dec."""
    f = (v.get("proj") or {}).get("fill") or {}
    at = str(v.get("at") or "")[:10]
    if not f.get("p") or at < "2026-12-06":
        return []
    mine = _box_rows(pn)
    team = (mine[-1] if mine else {}).get("team")
    if not team:
        return []
    tdates = sorted({r["date"] for L in _BOX.values() for r in L if r.get("team") == team and r["date"] <= at})
    lastp = max((r["date"] for r in _box_rows(f["p"]) if r["date"] <= at and (r.get("min") or 0) > 0), default="")
    miss = sum(1 for d in tdates if d > lastp)
    if miss >= 4:
        return [("HATA", "k834_fill_long", f"{pn}: proj.fill {f['p']} ama {f['p']} görüş yazıldığında üst üste {miss} maçtır yoktu (son maçı {lastp[5:] or '—'}): "
                                         f"uzun yokluk — proj.mate (min_out / min_back) + now_range + window_end yaz (K834)")]
    return []


def check_view(pn, v, cx, last_text, team_inj=None, view_text=None):
    """One saved view (player_state.json) → [(level, code, message)]. cx: the player's event ctx (or {}), last_text: his newest take."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    w, tg, tr = v.get("window") or "", v.get("tag"), v.get("tier")
    out += check_outlook(pn, v)
    out += check_k927(pn, v)
    out += check_dates(pn, v)
    out += check_proj_gap(pn, v)
    out += check_k500(pn, v)
    out += check_k748(pn, v)
    out += check_k791(pn, v)
    out += check_k802(pn, v)
    out += check_k804(pn, v)
    out += check_k796(pn, v)
    out += check_k823(pn, v)
    out += check_k834(pn, v)
    out += check_k729(pn, v)
    out += check_k731(pn, v, cx)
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
                lv = "HATA" if (v.get("rv") or 0) >= 12 and v.get("ros") in ("Top 100", "Top 150", "150+") else "UYARI"   # v12: rolü hassas kademeler
                add(lv, "v10_returning_mate", f"{nm} ({pos_}, {mp} dk) {x[2]} dönüyor; yorumda ya da dönemde yok (kural 10)")
        # K272 (v12-L, 10 Kas, Allen / Knueppel): 18+ dk'lık takım arkadaşı 2+ hafta out ve oyuncunun son 3 maç dakikası sezon
        # ortalamasından 6+ fazla → görüşte tarihli dönem (now_range + window_end) olmalı; yoksa yokluk görüşe girmemiş.
        m3 = ((cx.get("last3") or {}).get("min") or 0) - ((cx.get("season") or {}).get("min") or 0)
        if m3 >= 6 and not (v.get("now_range") and v.get("window_end")):
            for x in (((cx.get("team_ctx") or {}).get("out_long")) or []):
                mp = (x[4] if len(x) > 4 else None) or 0
                if mp >= 18:
                    add("UYARI", "v12_mate_out_long", f"{x[0]} ({mp} dk) uzun süre out (dönüş {x[2] or 'yok'}), son 3 maçta dakika +{m3:.0f}: "
                        f"görüşte tarihli dönem (now_range + window_end) yok (K272)")
                    break
        # K293 (14 Kas, Wilson → Powell): 26+ dk'lık takım arkadaşı 2+ hafta out ve durum metni onu anmıyor
        if v.get("outlook") and (v.get("at") or "") >= "2026-11-14T16":
            dp = {d.get("p") for d in v.get("deps") or [] if isinstance(d, dict)}
            for x in (((cx.get("team_ctx") or {}).get("out_long")) or []):
                mp = (x[4] if len(x) > 4 else None) or 0
                far = True
                try:
                    far = not x[2] or (dt.date.fromisoformat(str(x[2])[:10]) - dt.date.today()).days >= 14
                except ValueError:
                    pass
                ln_ = [w for w in x[0].split() if w.rstrip(".") not in ("Jr", "Sr", "II", "III", "IV")][-1]
                if mp >= 26 and far and x[0] != pn and x[0] not in dp and ln_ not in v["outlook"]:
                    add("UYARI", "f100_mate_missing", f"{x[0]} ({mp} dk) uzun süre out (dönüş {x[2] or 'yok'}) ama durum metni onu anmıyor: etkisini (ya da etkisi olmadığını) adıyla yaz (K293)")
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
        # KR-33 (16 Kas, projeksiyon v4): `w` is gone (one rule for everyone); a moved balance is `trust` = {cats, since, now, why}, with a reason
        tr = pj.get("trust") if isinstance(pj, dict) else None
        if isinstance(pj, dict) and pj.get("w") and (v.get("at") or "") >= "2026-11-17":
            add("UYARI", "proj_w", "proj.w artık kullanılmıyor (KR-33): denge sabit kural; sapma yalnız proj.trust ile")
        if tr is not None:
            ok_c = {"reb", "ast", "stl", "blk", "tov", "vol", "fga2", "tpa", "fta", "p2", "p3", "ft"}
            if not isinstance(tr, dict) or not str(tr.get("why") or "").strip():
                add("HATA", "proj_trust", "proj.trust yazılı bir sebep (why) olmadan olmaz (KR-33): takas / takım arkadaşı sakatlığı (adıyla) / rookie / yapısal")
            elif not tr.get("cats") or any(c not in ok_c for c in tr.get("cats") or []):
                add("HATA", "proj_trust", f"proj.trust.cats etkilenen kategoriler olmalı ({' / '.join(sorted(ok_c))}): {tr.get('cats')}")
            elif tr.get("now") is not None and not (isinstance(tr["now"], (int, float)) and 0 <= tr["now"] <= 2):
                add("HATA", "proj_trust", f"proj.trust.now 0–2 arası çarpan (< 1 = bu döneme daha çok güven): {tr.get('now')}")
            elif tr.get("since") and not re.match(r"^20\d\d-\d\d-\d\d$", str(tr["since"])):
                add("HATA", "proj_trust", f"proj.trust.since tarih (YYYY-MM-DD): {tr.get('since')}")
            elif any(c in ("p2", "p3", "ft") for c in tr.get("cats") or []) and not re.search(r"\b(shot|shooting|three|3|form|mechanic|injur|hand|wrist|finger|thumb)", str(tr.get("why")), re.I):
                add("UYARI", "proj_trust", "yüzde (2P / 3P / FT) rol değişimiyle oynanmaz (KR-33); şut profili ya da el sakatlığı gibi bir sebep yaz")
        if isinstance(pj, dict) and pj.get("b2b") not in (None, "plays", "rests"):
            add("HATA", "proj_b2b", f"proj.b2b \"plays\" ya da \"rests\" olmalı: {pj.get('b2b')}")
        if isinstance(pj, dict) and pj.get("min") is not None and not (isinstance(pj["min"], (int, float)) and 0 < pj["min"] <= 48):
            add("HATA", "proj_min", f"proj.min 0–48 arası sayı olmalı: {pj.get('min')}")
        if isinstance(pj, dict) and not (pj.get("why") or "").strip():
            add("HATA", "proj_why", "proj.why boş")
        if isinstance(pj, dict):
            out += check_proj_f102(pn, v, pj)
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
        out.extend(check_v121(pn, v, cx, view_text or last_text))   # v12.1 (9 Kas akşam): OD35, change_why, K238
        out.extend(check_v11(pn, v, cx, last_text))
        out.extend(check_scenario_logic(pn, v, cx))
        out.extend(check_view_quality(pn, v, cx, view_text or last_text))
        out.extend(check_claim_k858(pn, v))
        out.extend(check_k860(pn, v))
        out.extend(check_scenario_text(pn, v, view_text or last_text))   # v11.1 eki: OD26 / OD28 / OD30
    return out


# ---- v12.1 (9 Kas akşam; OD35, change_why, K232, K238, K240) --------------------------------------------------------------
# Kural sürümü 12 kaldı (yeniden yazım tetiklenmesin): görüş kontrolleri bu andan sonra yazılan görüşlere (ya da "at"ı olmayan,
# henüz birleşmemiş parça görüşlerine, tools/check_chunk.py) uygulanır.
V121_AT = "2026-11-09T20:00:00Z"
SCEN_P = ("likely", "possible", "long shot")          # OD35 #1, ortak sözleşme (x1 ↔ w1): scenarios[i].p
CHANGE_WHY_MAX = 40                                   # ortak sözleşme: change_why ≤ 40 karakter, İngilizce, sıfatsız
CHANGE_KEYS = ("tier", "ros", "ros_range", "now_range")
P_TXT = re.compile(r"\b(likely|unlikely|possible|possibly|long shot|probabl\w*|chance|real path|odds)\b", re.I)
RECOVER = re.compile(r"\b(bounce[sd]? back|should (?:recover|rebound|improve|rise|climb|come back|return|normali[sz]e|regress)|"
                     r"will (?:recover|improve|come back|rise|normali[sz]e)|due for|regress(?:ion)? (?:up|upward|toward)|"
                     r"expect(?:ed|s)? (?:a |him to )?(?:recover|rebound|bounce|improve)|(?:shooting|percentages?|luck) (?:should|will) (?:turn|return|recover|normali[sz]e))\b", re.I)
WINDOW_TXT = re.compile(r"\b(average|averag\w+|5-game|five-game|last five|over five|past five|across five|5 games)\b", re.I)
_NU = _NW.replace("?P<n>", "")
START_N = re.compile(r"\b(" + _NU + r")\s+(?:straight |consecutive )?starts? in a row\b|\b(" + _NU + r")\s+(?:straight|consecutive)\s+starts?\b|"
                     r"\bstarted (?:the|his) (?:last|past) (" + _NU + r")\s+games\b|\b(" + _NU + r")\s+starts? (?:of|this) (?:the )?season\b", re.I)
_BOX = {}
BOX_FALLBACK = False   # main() açar: ctx'te start_streak yoksa (eski olay) seri box.jsonl'dan, yorumun tarihine göre sayılır


def _box_rows(player):
    if not _BOX:
        _BOX[""] = []
        try:
            for l in open(os.path.join(NBA_SEASON, "box.jsonl"), encoding="utf-8"):
                if l.strip():
                    r = json.loads(l)
                    if r.get("played"):
                        _BOX.setdefault(r["name"], []).append(r)
            for L in _BOX.values():
                L.sort(key=lambda r: r["date"])
        except OSError:
            pass
    return _BOX.get(player) or []


K819_WO = re.compile(r"\b(?:games?|nights?) without ((?:[A-Z][\w'.-]+ ?){1,3}|him)|\bwith ((?:[A-Z][\w'.-]+ ?){1,3}) (?:out|sidelined|missing)\b")
K819_NM = re.compile(r"\b([A-Z][\w'.-]+ [A-Z][\w'.-]+(?: Jr\.)?)")


def check_k819(player, x):
    """K819 (Serhat 5 Ara 16:58, Caruso: "in the two games without Mitchell he played 28" — Mitchell played all four recent games; the 2 games
    were Nov 11 / 13, a season split read as the last games): a note that says he played "without X" / "with X out" needs X to have sat at
    least one of the player's last 4 games before the note (box.jsonl). UYARI (a coming game or one X left early reads the same)."""
    t, at = str(x.get("text") or ""), str(x.get("at") or "")[:10]
    if not t or not at:
        return []
    mine = [r["date"] for r in _box_rows(player) if r["date"] <= at][-4:]
    if len(mine) < 2:
        return []
    out = []
    for m in K819_WO.finditer(t):
        nm = (m.group(1) or m.group(2) or "").strip()
        if nm == "him":   # "without him": the last full name before it that is not the player (Caruso: "Ajay Mitchell is day to day, … without him")
            nms = [n for n in K819_NM.findall(t[:m.start()]) if n.split()[-1] != player.split()[-1]]
            nm = nms[-1] if nms else ""
        last = nm.split()[-1] if nm else ""
        if not last or last == player.split()[-1]:
            continue
        team = (_box_rows(player)[-1] or {}).get("team")
        mates = {r["name"] for L in _BOX.values() for r in L[-30:] if r.get("team") == team and r["name"].split()[-1] == last and r["name"] != player}
        if len(mates) != 1:
            continue
        md = {r["date"] for r in _box_rows(mates.pop())}
        if all(d in md for d in mine):
            out.append(("UYARI", "k819_without_played",   # UYARI: "with X out" is also said of a coming game or a game X left early
                        f"\"{m.group(0).strip()}\" ama {nm} oyuncunun son {len(mine)} maçının hepsinde oynadı ({mine[0][5:]}–{mine[-1][5:]}): "
                        f"onsuz maçlar başka tarihteyse tarihini yaz (ctx.with_without.without_dates), yoksa cümleyi çıkar (K819)"))
    return out


def start_facts(player, x, cx):
    """K232: (seri ["S" | "B", n], sezonda ilk 5 sayısı) yorumun yazıldığı ana göre: ctx.start_streak (events.py, box.jsonl starter);
    yoksa ve BOX_FALLBACK açıksa box.jsonl'dan (maç notu: o maç dahil; diğerleri: yazıldığı günden önceki maçlar). Bilinmiyorsa (None, None)."""
    cx = cx or {}
    if cx.get("start_streak"):
        return cx["start_streak"][:2], cx.get("starts")
    if not BOX_FALLBACK:
        return None, None
    if x.get("kind") == "game":   # maç notu: o maç dahil
        d = (x.get("date") or "")[:10]
        rs = [r for r in _box_rows(player) if r["date"] <= d] if d else []
    else:                          # review / haber: yazıldığı günden önceki maçlar (ABD gecesi maçı UTC ertesi gün biter)
        d = (x.get("at") or x.get("date") or "")[:10]
        rs = [r for r in _box_rows(player) if r["date"] < d] if d else []
    if not rs:
        return None, None
    want, n = bool(rs[-1].get("starter")), 0
    for r in reversed(rs):
        if bool(r.get("starter")) != want:
            break
        n += 1
    return ["S" if want else "B", n], sum(1 for r in rs if r.get("starter"))


def check_start_count(player, x, cx, skip=False):
    """K232 (Burries, 9 Kas): yorumdaki "N straight starts" / "Nth start in a row" / "started the last N games" / "Nth start of the
    season" sayısı ctx'teki ilk-5 serisiyle (box.jsonl starter) aynı olmalı. v12+ HATA, öncesi UYARI. skip: q_streak zaten yakaladı."""
    out = []
    if skip:
        return out
    t = x.get("text") or ""
    st, season_n = start_facts(player, x, cx)
    if not st:
        return out
    lv = "HATA" if (x.get("rv") or 0) >= 12 else "UYARI"
    for snt in sentences(t):
        for m in START_N.finditer(snt):
            if _others_before(snt, m.start(), player) or re.search(r"\b(bench|reserve)\b", snt[max(0, m.start() - 20):m.end() + 20], re.I):
                continue
            raw = next(g for g in m.groups() if g)
            n = _W.get(raw.lower()) or int(re.sub(r"\D", "", raw) or 0)
            if not n:
                continue
            if "season" in m.group(0).lower():
                if season_n is not None and n != season_n:
                    out.append((lv, "q_start_count", f"\"{m.group(0).strip()}\" ama veride sezonda {season_n} kez ilk 5 (box.jsonl)"))
                continue
            k = st[1] if st[0] == "S" else 0
            if n != k:
                out.append((lv, "q_start_count", f"\"{m.group(0).strip()}\" ama veride ilk-5 serisi {k} maç (box.jsonl starter; sayı ctx'ten, dosyadan değil)"))
    return out


def check_trigger_window(player, x, cx, view, ev):
    """OD35 #3 (Collins): senaryo eşiği (dakika / kullanım) tek maçla değil son 5 maçın ortalamasıyla ölçülür. Maç notu, gecenin
    değeri eşiği geçtiyse ama son 5 ortalaması geçmediyse ilerlemeyi ortalamayla söyler ("usage 17 tonight, 5-game average 14.1 of
    the 16 needed"). q_trigger_window UYARI: not ortalamayı anmıyor."""
    out = []
    if x.get("kind") != "game" or not view or (x.get("at") or "9") < V121_AT:
        return out
    l5 = (cx or {}).get("last5") or {}
    gm, line = (ev or {}).get("game") or {}, (ev or {}).get("line") or {}
    t = x.get("text") or ""
    for s in view.get("scenarios") or []:
        if (s or {}).get("dir") != "up":
            continue
        c_ = (s.get("if") or "")
        th = [int(m.group(1)) for m in THRESH.finditer(c_) if 10 <= int(m.group(1)) <= 48]
        if not th:
            continue
        metric = "usage36" if re.search(r"usage", c_, re.I) else "min" if re.search(r"\bmin", c_, re.I) else None
        tonight = gm.get("usage36") if metric == "usage36" else line.get("min")
        avg5 = l5.get(metric) if metric else None
        if metric and tonight is not None and avg5 is not None and tonight >= th[0] > avg5 and not WINDOW_TXT.search(t):
            out.append(("UYARI", "q_trigger_window", f"senaryo \"{c_}\": bu gece {tonight}, son 5 ortalaması {avg5} (eşik {th[0]}): "
                        "tek maç tetik değil; ilerlemeyi ortalamayla söyle (\"5-game average 14.1 of the 16 needed\"), görüş değişmez (OD35)"))
    return out


def _prev_view(v, cx):
    h = [x for x in (v.get("history") or []) if isinstance(x, dict)]
    return h[0] if h else ((cx or {}).get("view") or None)


def view_changed(v, prev):
    """change_why için: görüş bir öncekinden farklı mı (kademe, ROS, aralık, dönem). Önceki eski ölçekteyse (v11 öncesi) her zaman farklı."""
    if not prev:
        return False
    if (prev.get("rv") or 0) < TR.V11:
        return True
    return any((v.get(k) or None) != (prev.get(k) or None) for k in CHANGE_KEYS)


def check_v121(pn, v, cx, text):
    """v12.1 görüş kontrolleri (claude_yorum.md "v12.1"): OD35 senaryo olasılığı (p), kim alıyor (usage), tek maçla değişim,
    düzelme beklentisi görüşte; change_why; K238 çaylak aralığı. Hepsi UYARI (geçersiz p HATA)."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    if (v.get("rv") or 0) < TR.V11 or (v.get("at") or "9") < V121_AT:
        return out
    O, t, cx = TR.ORDER, text or "", cx or {}
    sc = [s for s in v.get("scenarios") or [] if isinstance(s, dict)]
    # OD35 #1: olasılık kelimesi
    for s in sc:
        p = s.get("p")
        if p is None:
            add("UYARI", "v12_scen_p", f"senaryo \"{s.get('if')}\": p (likely / possible / long shot) yok (OD35)")
        elif p not in SCEN_P:
            add("HATA", "v12_scen_p", f"senaryo p \"{p}\": yalnız likely / possible / long shot")
        elif p == "long shot" and s.get("dir") == "up" and s.get("tier") in O and O.index(s["tier"]) > O.index(STASH_CEIL):
            add("UYARI", "v11_scen_unlikely", f"\"{s.get('if')}\" long shot ve hedef {s['tier']}: düşük ihtimalli senaryo ancak hedef {STASH_CEIL} ya da üstüyse yazılır (OD28)")
    # K865 / KR-91 (Serhat 21 Ara, Bassey: 150+ yedek pivot, tek ilk-5 maçı → "Top 35 if he keeps starting", possible): ROS'tan 4+ kademe
    # yukarı senaryo ancak "long shot" olabilir; daha olası diyorsan sıçramayı taşıyan kalıcı rol yazılı olmalı (ROS'u yükselt)
    ro_ = v.get("ros")
    for s in sc:
        if s.get("dir") == "up" and ro_ in O and s.get("tier") in O and O.index(ro_) - O.index(s["tier"]) >= 4 and s.get("p") != "long shot":
            add("HATA", "k865_jump", f"senaryo {ro_} → {s['tier']} ({O.index(ro_) - O.index(s['tier'])} kademe) \"{s.get('if')}\" p {s.get('p')}: "
                "bu sıçrama ancak long shot; rol kalıcıysa ROS'u yükselt, geçiciyse senaryoyu sil (KR-91)")
    if sc and t and not P_TXT.search(t):
        add("UYARI", "q_scen_p_text", "senaryonun olasılığı yorumda gerekçesiyle yok (\"possible: his usage was 15.8 last season\") (OD35)")
    # OD35 #2: kullanım sebepse kim alıyor
    tu = [u for u in ((cx.get("team_ctx") or {}).get("usage") or []) if u and u[0] != pn]
    if tu and any(re.search(r"usage", s.get("if") or "", re.I) for s in sc):
        lasts = [u[0].split()[-1] if u[0].split()[-1] not in ("Jr.", "Sr.", "II", "III") else u[0].split()[-2] for u in tu]
        if not any(re.search(r"(?<![\w'’])" + re.escape(l_) + r"(?![\w])", t) for l_ in lasts):
            add("UYARI", "q_usage_who", f"kullanım senaryosu ama yorum kimin aldığını söylemiyor (team_ctx.usage: "
                f"{', '.join(f'{u[0]} {u[1]}' for u in tu[:3])}) (OD35)")
    # change_why
    prev = _prev_view(v, cx)
    cw = (v.get("change_why") or "").strip()
    if view_changed(v, prev):
        if not cw:
            add("UYARI", "v12_change_why", f"görüş değişti ({prev.get('tier')} / ROS {prev.get('ros')} → {v.get('tier')} / ROS {v.get('ros')}) ama change_why yok "
                "(≤ 40 karakter, İngilizce, sıfatsız: \"Duren hurt\", \"starting since Nov 2\")")
    elif cw and prev:
        add("UYARI", "v12_change_why", "görüş değişmedi ama change_why var: yalnız değişen görüşe yazılır")
    if cw and (len(cw) > CHANGE_WHY_MAX or re.search(r"[çğıöşüÇĞİÖŞÜ]", cw)):
        add("UYARI", "v12_change_why", f"change_why \"{cw}\": en çok {CHANGE_WHY_MAX} karakter, İngilizce")
    # OD35 #3: tek maçla senaryo gerçekleşmiş sayılmaz
    if prev and (prev.get("rv") or 0) >= TR.V11 and v.get("ros") in O and prev.get("ros") in O and O.index(v["ros"]) < O.index(prev["ros"]) \
            and not v.get("now_range"):
        hit = [s for s in prev.get("scenarios") or [] if isinstance(s, dict) and s.get("dir") == "up" and s.get("tier") == v["ros"]]
        pat = (prev.get("at") or "")[:10]
        new_g = [m for m in cx.get("minutes") or [] if m and pat and f"{pat[:4]}-{m[0]}" > pat]
        if hit and len(new_g) <= 1:
            add("UYARI", "q_one_game_flip", f"önceki senaryo \"{hit[0].get('if')}\" → ROS {v['ros']}, ama önceki görüşten beri {len(new_g)} maç: "
                "tetik son 5 maçın ortalamasıyla ölçülür, tek iyi maçta görüş değişmez (OD35)")
    # OD35 #4: "düzelme bekleniyor" görüşe yazılır
    rk = cx.get("rank") or {}
    rs = rk.get("season")
    if rs and cx.get("gp", 0) >= TR.LABEL_MIN_GP and v.get("ros") in O and v.get("role") != "out":
        rec = [s for s in sentences(t) if RECOVER.search(s) and not re.search(r"\b(if|unless)\b", s, re.I)]
        if rec and O.index(v["ros"]) >= O.index(TR.band(rs)):
            add("UYARI", "q_recover_view", f"yorum düzelme bekliyor (\"{RECOVER.search(rec[0]).group(0)}\") ama ROS {v['ros']} bugünkü #{rs}'den "
                "iyi değil: beklenen düzelme görüşe yazılır (ROS bugünkü sıranın üstünde → etiket BUY LOW), etikete değil (OD35)")
    # K238 (v11-9): çaylak en az 3 kademe
    h = cx.get("history") or {}
    rookie = h.get("exp") == 0 or (h.get("exp") is None and "history" in cx and not h.get("career"))
    lo, hi = TR.rng(v)
    if rookie and lo is not None and hi - lo < 2 and v.get("role") != "out":
        add("UYARI", "v11_rookie_range", f"çaylak (NBA'de ilk sezonu) ama ros_range {v.get('ros_range')} {hi - lo + 1} kademe: en az 3 kademe; "
            "belirsizlik bandla anlatılır, küçük tavan için ok değil (v11-9, K238)")
    # K660 (Serhat 24 Kas, Lawal STASH): aralığın iyi ucu ROS'tan 2+ kademe yukarıdaysa bunu taşıyan yukarı senaryo gerekir
    # (çaylak hariç: bandı geniş tutması kural, K238); yalnız bu kuraldan sonra yazılan görüşler
    if not rookie and lo is not None and v.get("ros") in O and O.index(v["ros"]) - lo >= 2 and (v.get("at") or "") >= "2026-11-24T08" \
            and not any((x or {}).get("dir") == "up" for x in (v.get("scenarios") or [])):
        add("HATA", "k660_range_up", f"ros_range {v.get('ros_range')} iyi ucu ROS {v['ros']}'tan 2+ kademe yukarıda ama yukarı senaryo yok: "
            "ya bandı daralt ya da o ucu taşıyan senaryoyu (koşuluyla) yaz (K660)")
    return out


def check_dense(x):
    """K240 (Holmgren, 9 Kas): Q8 / Q12 / Q13 üst üste binince tek cümle ağırlaşıyor. Bir cümle tek iş yapar: beklenti + eşik (Q12) bir
    cümle, kıyas (Q8 / Q13) ayrı cümle. q_dense UYARI: kademe dışı 4+ sayı ve aynı cümlede hem kıyas hem eşik / senaryo."""
    out = []
    for s in sentences(x.get("text") or ""):
        nums = [n for n in re.findall(r"(?<![\w.#])(\d+(?:\.\d+)?)", re.sub(r"\bTop \d+\b|\b1[56]0\+", "", s))]
        if len(nums) >= 4 and COMPARE.search(s) and re.search(r"\b(if|under|below|unless|falls? to|drops? to)\b", s, re.I):
            out.append(("UYARI", "q_dense", f"tek cümlede beklenti, kıyas ve eşik ({len(nums)} sayı): \"{s[:70]}…\"; kıyası ayrı cümleye al ya da at (K240)"))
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


MODES = ("contend", "playoff", "play-in", "tank", "reset")


def return_stale(PS, inj, today=None):
    """K439 (Serhat 19 Kas, Grimes / Reaves): a view's return date that has passed while ESPN still lists the player Out. The dated windows of
    his teammates closed on the old date ("period ended") though he never came back — the view is rewritten with the new date or "no date"."""
    today = today or dt.date.today().isoformat()
    st = {i.get("name"): i for i in inj or [] if isinstance(i, dict)}
    out = []
    for p, v in (PS or {}).items():
        r = (v.get("return") or "")[:10]
        i = st.get(p) or {}
        if r and r < today and i.get("status") == "Out":
            out.append(("HATA", "ps_return_stale", f"{p}: görüşteki dönüş {r} geçti, ESPN hâlâ Out ({(i.get('return') or 'tarih yok')[:10]}); görüşü yeni tarihle yeniden yaz, takım arkadaşlarının tarihli penceresi de"))
    return out


def window_mate_return(PS, inj):
    """K490 (Serhat 21 Kas, Hayes: "until Dec 4" on the label, "back ~Nov 29" on the chip): a window that lasts while a teammate is out
    (deps mate_out) ends on that teammate's ESPN return date; 3+ days apart → the view is rewritten with the table's date (the site uses it)."""
    st = {i.get("name"): (i.get("return") or "")[:10] for i in inj or [] if isinstance(i, dict) and i.get("return")}
    out = []
    for p, v in (PS or {}).items():
        we = (v.get("window_end") or "")[:10]
        mo = next((d for d in v.get("deps") or [] if isinstance(d, dict) and d.get("k") == "mate_out" and d.get("p")), None)
        r = st.get(mo["p"]) if mo else None
        if we and r and v.get("role") != "out" and abs((dt.date.fromisoformat(we) - dt.date.fromisoformat(r)).days) >= 3:
            out.append(("UYARI", "window_mate_return", f"{p}: dönem sonu {we}, {mo['p']} ESPN dönüşü {r}; window_end'i tablodan al (K490)"))
    return out


def team_file_issues(teams, PS, today=None):
    """F129 / K396 (17 Kas, Murray / Porzingis / Nurkic): the team file's structured parts against the player views.
    absences [{p, reason, until, sure}]: a valid reason; a date not in the past; the player's own view agrees (return date; a trade /
    personal / retired absence is not a one-game dtd); teammates' proj.mate does not claim certainty the team file does not have."""
    today = today or dt.date.today().isoformat()
    REASONS = ("injury", "trade", "personal", "suspension", "retired", "rest", "coach")
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    for tm, x in (teams or {}).items():
        x = x or {}
        if x.get("mode") and x["mode"] not in MODES:
            add("UYARI", "tf_mode", f"{tm}: mode \"{x['mode']}\" ({' / '.join(MODES)})")
        for a in x.get("absences") or []:
            if not isinstance(a, dict) or not a.get("p"):
                add("HATA", "tf_absence", f"{tm}: absences girdisi {{p, reason, until, sure}} değil"); continue
            p, r, u = a["p"], a.get("reason"), (a.get("until") or "")[:10]
            if r not in REASONS:
                add("HATA", "tf_absence", f"{tm} {p}: reason \"{r}\" ({' / '.join(REASONS)})")
            if u and u <= today:
                add("UYARI", "tf_absence_stale", f"{tm} {p}: until {u} geçti; oynadıysa satırı sil, oynamadıysa tarihi yenile")
            v = PS.get(p) or {}
            pr = (v.get("return") or "")[:10]
            if u and pr and pr != u:
                add("UYARI", "tf_return", f"{p}: oyuncu görüşünde dönüş {pr}, takım dosyasında {u} ({tm}); tek tarih")
            d = (v.get("proj") or {}).get("dtd")
            if r in ("trade", "personal", "retired", "suspension") and isinstance(d, dict) and (d.get("games") or 1) <= 2:
                add("HATA", "tf_short", f"{p}: takım dosyasında {r} yokluğu, oyuncu görüşünde {d.get('games') or 1} maçlık dtd (K396)")
            if r != "injury" and re.search(r"same role|returns? to (his|the) (starting )?role", " ".join(str(v.get(k) or "") for k in ("text", "why", "outlook")), re.I):
                add("UYARI", "tf_role", f"{p}: {r} yokluğu varken görüş \"aynı role döner\" diyor (K396)")
            for q, w in PS.items():
                m = (w.get("proj") or {}).get("mate")
                if isinstance(m, dict) and m.get("p") == p and m.get("back_sure") is not None and bool(m["back_sure"]) != bool(a.get("sure")) and u:
                    add("UYARI", "tf_mate_sure", f"{q}: proj.mate.back_sure {m['back_sure']} ama takım dosyasında {p} sure={bool(a.get('sure'))}; motor takım dosyasını kullanır")
    return out


def main():
    """--all: every take (default: last 24 h) · --store: the whole archive instead of advice.json · --json PATH: write a summary for the dashboard · --report: never exit 1 (hat)."""
    global BOX_FALLBACK
    BOX_FALLBACK = True   # K232: eski olayların ctx'inde start_streak yok → seri box.jsonl'dan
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
                E[i["id"]] = {"id": i["id"], "kind": i["id"].split(":")[0], "player": i["player"], "team": tm, "ctx": i["ctx"],
                              "line": i.get("line"), "game": i.get("game")}
                T.setdefault(tm, {"injuries": i.get("team_injuries") or []})
    PS = load(STATE, {}).get("players") or {}
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    err, warn, n, per = [], [], 0, []
    for player, L in src.items():
        for x in L:
            if not allx and x.get("at", "") < since:
                continue
            n += 1
            res = check_take(player, x, E, T, out_names, view=PS.get(player))
            # K536 (Serhat 22 Kas 12:35, Queta / Herro: game note 07:56, "weekly review" note 09:00 told the same game): a review
            # within 24 hours after the player's game note writes no note; the game note already says what happened
            if x.get("kind") == "review" and (x.get("text") or "").strip() and x.get("at", "") >= "2026-11-22T12":
                try:
                    xa = dt.datetime.fromisoformat(x["at"].replace("Z", "+00:00"))
                    gn = [g for g in L if g.get("kind") == "game" and g.get("at") and 0 <= (xa - dt.datetime.fromisoformat(g["at"].replace("Z", "+00:00"))).total_seconds() < 24 * 3600]
                except ValueError:
                    gn = []
                if gn:
                    res = list(res) + [("HATA", "k536_review_after_game", f"{player}: {gn[0]['at'][:16]} maç notu var; review not yazmaz, görüş / Outlook'u yeniler (K536)")]
            # K440 (19 Kas: notes stamped 07:20 in a run committed at 07:02): a note's time is when it was written, never ahead of now
            if (x.get("at") or "") > (dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ"):
                res = list(res) + [("HATA", "k440_future_at", f"saat {x.get('at')} ileride; `date -u` ile yazma anı")]
            per.append({"id": x.get("id"), "player": player, "rv": x.get("rv"), "at": x.get("at"),
                        "issues": [[lv, code, msg, AXIS.get(code, "style")] for lv, code, msg in res]})
            for lv, code, msg in res:
                (err if lv == "HATA" else warn).append(f"{player} [{x.get('id', '')}]: {msg}")
        # K427 (Serhat 18 Kas, Ja'Kobe Walter: a game note and a teammate note at the same 08:01): one note per player per run
        for a, b in note_pairs_same_run(L, since if not allx else ""):
            err.append(f"{player} [{b.get('id', '')}]: aynı çalışmada ikinci not ({a.get('id', '')} ile): bir çalışmada bir oyuncuya en çok bir not, maç + haber birleşir (K427)")
    E_ctx = {e["player"]: e.get("ctx") or {} for e in E.values()}
    FACTS = load(os.path.join(NBA_SEASON, "player_facts.json"), {}).get("players") or {}
    for pn, v in (load(os.path.join(NBA_SEASON, "player_notes.json"), {}).get("players") or {}).items():
        if not allx and v.get("at", "") < since:
            continue
        for k in ("story", "question"):
            if bad_top_n(v.get(k)):
                warn.append(f"{pn} dosya ({k}): kademe olmayan sıra ifadesi {', '.join(bad_top_n(v.get(k)))}")
        warn.extend(f"{pn} dosya: {m}" for m in check_dossier(v, FACTS.get(pn)))
        # K630 (Serhat 23 Kas 15:38, Burries: the note said "28+ minutes", the rule measured 26+): the newest minutes watch rule matches the
        # newest Watch note's own number — what we tell the reader is what the machine checks
        # K785 (Serhat 2 Ara, LaVine "plays 6 of the next 6"): a games-played rule repeats the injury report; it is closed silently
        if any(isinstance(w, dict) and w.get("metric") == "gp" and str(w.get("since") or "") >= "2026-12-03" for w in v.get("watch_rules") or []):
            warn.append(f"{pn} dosya: oynadığı maç sayısını ölçen izleme kuralı (gp) yazılmaz; sağlığı sakatlık raporu söyler, kural etiketi değiştirecek bir şeyi ölçer (K785)")
        mr = [w for w in v.get("watch_rules") or [] if isinstance(w, dict) and w.get("metric") == "min" and w.get("value") is not None]
        wt = max((y for y in adv.get(pn) or [] if y.get("verdict") == "Watch"), key=lambda y: y.get("at", ""), default=None)
        if mr and wt and wt.get("at", "") >= "2026-11-23T15":   # from this rule on (older notes stay as written)
            w = max(mr, key=lambda w: str(w.get("since") or ""))
            gap = abs((dt.date.fromisoformat(str(w.get("since") or wt["at"])[:10]) - dt.date.fromisoformat(wt["at"][:10])).days) if w.get("since") else 0
            nums = {int(n) for n in re.findall(r"(\d{2})\+\s*(?:minutes|min)\b", str(wt.get("bottom") or ""))}
            if gap <= 1 and nums and int(float(w["value"])) not in nums:
                err.append(f"{pn} dosya: izleme kuralı {w.get('value')}+ dk ama Watch notu {'/'.join(map(str, sorted(nums)))}+ dk diyor; aynı sayı olmalı (K630)")
    views, seen = [], {}
    for lv, code, msg in capacity(PS.values()):
        warn.append(f"kademe kapasitesi: {msg}")
    for pn, v in PS.items():
        if (v.get("rv") or 0) < 2 or (not allx and v.get("at", "") < since):
            continue
        seen[pn] = v
        lt = max((y for y in adv.get(pn) or []), key=lambda y: y.get("at", ""), default={}).get("text", "")
        tm = (E_ctx.get(pn) or {}).get("team")
        vt = " ".join(y.get("text", "") for y in adv.get(pn) or [] if y.get("at", "")[:10] >= (v.get("at") or "")[:10])   # v11.1: görüşle yazılan yorumlar
        res = check_view(pn, v, E_ctx.get(pn), lt, (T.get(tm) or {}).get("injuries") if tm else None, view_text=vt)
        views.append({"player": pn, "rv": v.get("rv"), "issues": [[lv, c, m, AXIS.get(c, "logic")] for lv, c, m in res]})
        for lv, code, msg in res:
            (err if lv == "HATA" else warn).append(f"{pn} görüş: {msg}")
    for lv, code, msg in team_file_issues(load(os.path.join(NBA_SEASON, "team_notes.json"), {}).get("teams") or {}, PS):
        (err if lv == "HATA" else warn).append(f"takım dosyası: {msg}")
    for lv, code, msg in return_stale(PS, load(os.path.join(RAW, "espn_injuries.json"), [])):
        (err if lv == "HATA" else warn).append(f"görüş: {msg}")
    for lv, code, msg in window_mate_return(PS, load(os.path.join(RAW, "espn_injuries.json"), [])):
        (err if lv == "HATA" else warn).append(f"görüş: {msg}")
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
