"""Görüş kademeleri.

  v11 (Serhat 8 Kas, görüş kartı P8): Top 10 · Top 20 · Top 35 · Top 60 · Top 100 · Top 150 · 150+
       eşit satır ≈ eşit değer adımı (üç sezonda kademe başına ~0.15 v; R² 0.9996)
  v9–v10: Top 10 · Top 25 · Top 50 · Top 80 · Top 120 · Top 160 · 160+
  eski (v1–v8): Top 25 · Top 50 · Top 75 · Top 100 · Top 125 · Top 150 · Below 150

Bir görüş yazıldığı ölçekle okunur (`rv`); karşılaştırmalar sıra aralığının ortasıyla v11 ölçeğine eşlenir.
Dikkat: "Top 100" ve "Top 150" hem v11'de hem eski ölçekte var (aralıkları farklı) → her zaman `rv` ile oku.
"""

ORDER = ["Top 10", "Top 20", "Top 35", "Top 60", "Top 100", "Top 150", "150+"]
BOUNDS = {"Top 10": (1, 10), "Top 20": (11, 20), "Top 35": (21, 35), "Top 60": (36, 60), "Top 100": (61, 100),
          "Top 150": (101, 150), "150+": (151, 9999)}
V9_ORDER = ["Top 10", "Top 25", "Top 50", "Top 80", "Top 120", "Top 160", "160+"]
V9_BOUNDS = {"Top 10": (1, 10), "Top 25": (11, 25), "Top 50": (26, 50), "Top 80": (51, 80), "Top 120": (81, 120),
             "Top 160": (121, 160), "160+": (161, 9999)}
LEGACY = {"Top 25": (1, 25), "Top 50": (26, 50), "Top 75": (51, 75), "Top 100": (76, 100), "Top 125": (101, 125),
          "Top 150": (126, 150), "Below 150": (151, 9999)}
LEGACY_ORDER = ["Top 25", "Top 50", "Top 75", "Top 100", "Top 125", "Top 150", "Below 150"]
ROLES = ("own", "borrowed", "out")
UPSIDE_P = ("low", "mid", "high")
LABELS = ("CORE", "ROSTER", "BUBBLE", "STREAM", "WATCH", "STASH", "SELL HIGH", "BUY LOW")
V11 = 11
STASH_CEIL = "Top 60"    # OD27 / OD28 (8 Kas review): "çok büyük tavan" = yukarı senaryo Top 60 ve üstü; düşük ihtimalli senaryo ancak böyleyse yazılır.
                         # OD27 seçenek 2 (8 Kas gece): sakat olmayana STASH için Top 60 yalnız gençte (≤ 24) yeter, diğerine STASH_TOP (Top 35)
WINDOW_MIN_DAYS = 7      # v11: tarihli kısa dönem en az bir hafta (Serhat 8 Kas: bir iki maçlık yokluk grafiğe girmez)


def scale(rv):
    """(order, bounds) of the scale a view with rules version `rv` was written in."""
    rv = rv or 0
    if rv >= V11:
        return ORDER, BOUNDS
    if rv >= 9:
        return V9_ORDER, V9_BOUNDS
    return LEGACY_ORDER, LEGACY


def order(rv=V11):
    return scale(rv)[0]


def band(rank, rv=V11):
    """Rank → tier name (v11 by default)."""
    O, B = scale(rv)
    for t in O:
        if rank <= B[t][1]:
            return t
    return O[-1]


def bounds(name, rv=V11):
    """(lo, hi) of a tier name in the scale of `rv`; unknown in that scale → any scale that knows it."""
    B = scale(rv)[1]
    return B.get(name) or BOUNDS.get(name) or V9_BOUNDS.get(name) or LEGACY.get(name)


def idx(name, rv=V11):
    """Index on the v11 scale (0 = best); names of older scales map by the middle of their range."""
    b = bounds(name, rv)
    if not b:
        return None
    mid = (b[0] + min(b[1], 200)) // 2
    return ORDER.index(band(mid))


def is_tier(name):
    return name in BOUNDS or name in V9_BOUNDS or name in LEGACY


def legacy_tag(v):
    """For code that still reasons by the old tag (window ends, evaluation windows, next-week value): role → old tag."""
    if not v:
        return None
    if v.get("tag"):
        return v["tag"]
    r = v.get("role")
    return {"borrowed": "Rental", "out": "Stash", "own": "Lock"}.get(r)


def rng(v, key="ros_range"):
    """(best_idx, worst_idx) of a v11 range field on the v11 scale; falls back to the single tier."""
    r = v.get(key) or []
    if len(r) == 2 and all(x in BOUNDS for x in r):
        a, b = ORDER.index(r[0]), ORDER.index(r[1])
        return min(a, b), max(a, b)
    t = v.get("ros") if key == "ros_range" else v.get("tier")
    i = idx(t, v.get("rv")) if is_tier(t) else None
    return (i, i) if i is not None else (None, None)


LABEL_MIN_GP = 8         # OD22 (8 Kas): SELL HIGH / BUY LOW için sezon maç sayısı eşiği (7 sezon toplamı için azdı)


STASH_TOP = "Top 35"     # OD27 seçenek 2 (Serhat 8 Kas gece): sakat olmayana STASH yalnız hedef Top 35 ve üstüyse …
SHORT_OUT_DAYS = 5      # K698 / K596 (KR-62): out for at most this many days (≈ 3 games) → ROSTER, not STASH
YOUNG_AGE = 24           # … ya da oyuncu genç (≤ 24) ve hedef STASH_CEIL (Top 60) ve üstüyse
WATCH_CEIL = "Top 100"   # OD32 (Hezonja "WATCH ↑ Top 150"): WATCH yalnız hedef Top 100 ve üstüyse
MARKET = ("SELL HIGH", "BUY LOW")
SEP = " · "              # OD33: birleşik etiket "CORE · SELL HIGH"


def label_parts(lb):
    """OD33: birleşik etiket → parçalar ("CORE · SELL HIGH" → ["CORE", "SELL HIGH"]; None → [])."""
    return [x for x in (lb or "").split(SEP) if x]


SEASON_END = "2027-04-11"   # OD35 (McDaniels): sezon toplamı değeri için normal sezonun son günü (dönem sonrası payı)


def season_value(v, today=None):
    """OD35 düzeltmesi (9 Kas, McDaniels): görüşün sezonun kalanı için **değeri** (v11 kademe indeksi, ondalıklı).
    Tarihli dönem (now_range + window_end, bugünden sonra) varsa dönem kademesi (`tier`) dönemin günleriyle, sonrası `ros` kalan
    günlerle ağırlıklı (gün ≈ maç sayısı): McDaniels ~6 hafta Top 60 + ~16 hafta Top 100 → 3.7 ≈ Top 100. Dönem yoksa None
    (karşılaştırma bandın iyi ucuyla yapılır, eskisi gibi)."""
    import datetime as _dt
    if not v or not (v.get("now_range") and v.get("window_end")) or v.get("tier") not in ORDER or not is_tier(v.get("ros")):
        return None
    t0 = today or _dt.date.today()
    try:
        we = _dt.date.fromisoformat(str(v["window_end"])[:10])
        end = _dt.date.fromisoformat(SEASON_END)
    except ValueError:
        return None
    dp = max(0, (min(we, end) - t0).days)
    dr = max(0, (end - max(we, t0)).days)
    if dp <= 0 or dp + dr <= 0:
        return None
    return (ORDER.index(v["tier"]) * dp + idx(v["ros"], v.get("rv")) * dr) / (dp + dr)


def label(v, rank_now=None, gp=0, rank_l14=None, age=None, today=None, proj_rank=None):
    """v11 action label (Serhat 8 Kas, P8; kurallar OD21, OD27, OD32, OD33). Herkese aynı: oyuncuyu anlatır, okuyan takımına uygular.

    rank_now = bugünkü sezon sırası (maç başı), gp = sezon maç sayısı, rank_l14 = son 14 günün sırası, age = yaş (player_history
    "age", ESPN kadro; yoksa genç şartı atlanır). Site her derlemede güncel sırayı verir (OD22); görüş yazılırken kaydedilen rank_now
    eskir. Eski çağrı `label(v, r, gp)` çalışır (rank_l14 yoksa o şart atlanır).
    Hedef = label_target(v) (en iyi geçerli yukarı senaryonun kademesi). Kademe indeksi: 0 Top 10 · 1 Top 20 · 2 Top 35 · 3 Top 60 ·
    4 Top 100 · 5 Top 150 · 6 150+.

    Dönen dize: asıl etiket (CORE / ROSTER / BUBBLE / STREAM / STASH / WATCH ya da yok) ve piyasa etiketi (SELL HIGH / BUY LOW) varsa
    birleşik: "CORE · SELL HIGH" (OD33). Asıl etiket yoksa tek başına "SELL HIGH". Parçalar için label_parts(); karşılaştırmada
    `lb == "SELL HIGH"` değil `"SELL HIGH" in label_parts(lb)`.

    Asıl etiket (ilk tutan kazanır):
      STASH      role out ve aralığın iyi ucu Top 150 içinde (sakat, tutmaya değer) ya da hedef Top 60 ve üstü. Out + 150+ ve
                 küçük hedef → WATCH (hedef Top 100 ve üstüyse), yoksa yok.
      STREAM     tarihli dönem (now_range + window_end) ROS'tan en az bir kademe iyi ve dönemde en az Top 150; ROS Top 150 ya da
                 aşağı (ROS Top 100 ve üstü zaten tutulur: CORE / ROSTER). Hayes: ROS Top 150, dönem Top 100 → STREAM.
      STASH      (OD27 seçenek 2, Serhat 8 Kas gece; Kel'el Ware) şimdi değeri yok ama elde tutmaya değer: ROS Top 150 ya da 150+ ve
                 hedef Top 35 ve üstü, ya da oyuncu genç (≤ 24) ve hedef Top 60 ve üstü. Hedefi Top 60 olan yaşlı / yaşı bilinmeyen
                 oyuncu STASH değil: aşağıdaki sıraya düşer (ROS Top 150 → BUBBLE, ROS 150+ → WATCH).
      CORE       ROS Top 60 ve üstü.
      BUBBLE     gerçekten sınırda: ROS Top 150 (#101–150; 14 takımın kadro sınırı ~168) ya da ROS Top 100 ama aralık 150+'ya iniyor.
      ROSTER     ROS Top 100 (#61–100).
      WATCH      ROS 150+ ve hedef Top 100 ve üstü (OD32: 150+ oyuncuya tek kademe yukarı "↑ Top 150" WATCH vermez; Hezonja).
      None       ROS 150+ ve hedef yok ya da Top 150: kadroluk değil.
    Piyasa etiketi (sakat olmayana, LABEL_MIN_GP+ maç):
      SELL HIGH  bugünkü sıra Top 60 içinde (alıcısı olan, satılabilir oyuncu) ve bandın (ros_range) en az bir kademe üstünde;
                 son 14 gün de bandın üstünde (tek bir sıcak hafta değil). Caruso #99 / Reed #63 gibi ~100. sıradakiler çıkmaz.
                 OD35 (9 Kas, McDaniels): tarihli dönem varsa karşılaştırma bandla değil sezon toplamı değeriyle (season_value:
                 dönem + sonrası, gün sayısıyla ağırlıklı, en yakın kademeye yuvarlanır): bugünkü sıra (ve son 14 gün) ondan en az bir
                 kademe iyiyse SELL HIGH, dönem bandının içinde olsa bile. KR-1: asıl etiketle birlikte ("ROSTER · SELL HIGH").
      BUY LOW    simetrik: ROS (en olası) en az Top 100, bugünkü sıra bandın en az bir kademe altında, son 14 gün de altında
                 (toparlanmaya başladıysa fırsat kapanmıştır)."""
    if not v:
        return None
    lo, hi = rng(v)
    if lo is None:
        return None
    O = ORDER.index
    ros_i = idx(v.get("ros"), v.get("rv")) if is_tier(v.get("ros")) else lo
    tgt = label_target(v)
    ti = O(tgt) if tgt is not None else None
    watch = ti is not None and ti <= O(WATCH_CEIL)                      # OD32
    if v.get("role") == "out":
        # KR-42 (Serhat 21 Kas 05:08, Champagnie: "Şubat sonuna kadar bekleyeceksem baya iyi adam olması lazım"): the longer the absence, the
        # better he must be to hold a roster spot — out up to ~3 weeks: the range's good end Top 150 (as before); 3–8 weeks: ROS Top 100 or a
        # Top 60 ceiling; longer: ROS Top 60 or a Top 35 ceiling; else WATCH if the ceiling is worth watching, or nothing
        import datetime as _dt
        wk = None
        try:
            r = str(v.get("return") or "")[:10]
            if r:
                wk = (_dt.date.fromisoformat(r) - (today or _dt.date.today())).days / 7
        except ValueError:
            wk = None
        if wk is None or wk <= 3:
            ok = (ros_i <= O("Top 150") and lo <= O("Top 150")) or (ti is not None and ti <= O(STASH_CEIL))   # Serhat 25 Kas 04:52 (Lawal #437: STASH from a Top 100–150+ range): the most likely ROS too
        elif wk <= 8:
            ok = ros_i <= O("Top 100") or (ti is not None and ti <= O(STASH_CEIL))
        else:
            ok = ros_i <= O("Top 60") or (ti is not None and ti <= O(STASH_TOP))
        # K698 / K596 (KR-62, Serhat 27 Kas): a short absence (return within SHORT_OUT_DAYS days, about 3 games) is no stash decision — the player is
        # already on the roster and back soon: the label is ROSTER (the absence itself is shown by the O mark / return date), STASH only for long absences
        if ok and wk is not None and wk * 7 <= SHORT_OUT_DAYS:
            return "ROSTER"
        return "STASH" if ok else ("WATCH" if watch else None)
    mk = None
    if rank_now and gp >= LABEL_MIN_GP:
        ri = O(band(rank_now))
        r14 = O(band(rank_l14)) if rank_l14 else None
        sv = season_value(v, today)                                     # OD35: dönem + sonrası, ağırlıklı
        ref = int(sv + .5) if sv is not None else lo
        # K727 (KR-72, 28 Kas: #62, last 14 days #20, ROS Top 150 had no SELL HIGH): the reference is the most likely ROS tier, not the range's
        # best end; a player just past Top 60 counts when the last 14 days are Top 40 (the market sees the hot run)
        if sv is None:
            ref = ros_i
        sellable = rank_now <= BOUNDS["Top 60"][1] or (rank_l14 is not None and rank_l14 <= 40 and rank_now <= BOUNDS["Top 100"][1])
        # K884 (Serhat 26 Ara 19:06 / 19:53, LaVine #45 against our own ROS projection #53): the market label also needs the projection's
        # rest-of-season rank on the same side — a view band more cautious than the projection is a review matter, not a sale
        pi = O(band(proj_rank)) if proj_rank else None
        if ri < ref and sellable and (r14 is None or r14 < ref) and (pi is None or ri < pi):
            mk = "SELL HIGH"
        elif ri > hi and ros_i <= O("Top 100") and (r14 is None or r14 > hi) and (pi is None or ri > pi):
            mk = "BUY LOW"
    base = _base(v, lo, hi, ros_i, ti, watch, age)
    return SEP.join(x for x in (base, mk) if x) or None


def _base(v, lo, hi, ros_i, ti, watch, age):
    """label()'ın asıl etiketi (sakat olmayan oyuncu; SELL HIGH / BUY LOW'dan bağımsız)."""
    O = ORDER.index
    if v.get("now_range") and v.get("window_end"):
        n_lo, _ = rng(v, "now_range")
        now_i = O(v["tier"]) if v.get("tier") in ORDER else n_lo
        if now_i is not None and ros_i >= O("Top 150") and now_i < ros_i and now_i <= O("Top 150"):
            return "STREAM"
    young = age is not None and age <= YOUNG_AGE
    if ros_i >= O("Top 150") and ti is not None and (ti <= O(STASH_TOP) or (young and ti <= O(STASH_CEIL))):
        return "STASH"
    if ros_i <= O("Top 60"):
        return "CORE"
    if ros_i == O("Top 150") or (ros_i == O("Top 100") and hi >= O("150+")):
        return "BUBBLE"
    if ros_i == O("Top 100"):
        return "ROSTER"
    return "WATCH" if watch else None


def label_target(v):
    """OD29 (8 Kas review): etiketin yanında gösterilecek hedef = en iyi yukarı senaryonun v11 kademesi ("Top 60"); yoksa None.
    Site WATCH / STASH'ın yanında gösterir ("WATCH → Top 60"): çok sayıda WATCH arasında hangisinin daha kıymetli olduğu buradan okunur.
    Bandın içinde ya da altında kalan (geçersiz) yukarı senaryo sayılmaz."""
    if not v:
        return None
    lo, _ = rng(v)
    best = None
    for s in v.get("scenarios") or []:
        t = (s or {}).get("tier")
        if (s or {}).get("dir") == "up" and t in ORDER and (lo is None or ORDER.index(t) < lo):
            best = t if best is None or ORDER.index(t) < ORDER.index(best) else best
    return best


V11_KEYS = ("ros_range", "now_range", "window_end", "scenarios", "return")


def fill_v11(v, versions, hours=2):
    """K195: an archived v11 view (frozen before take_export kept the v11 fields) → the missing range fields from the matching
    saved view (current + history of player_state): newest v11 version not later than the view (+`hours`) with the same ros / tier.
    Returns a new dict; never invents a range (no match → unchanged)."""
    if not v or (v.get("rv") or 0) < V11 or v.get("ros_range"):
        return v
    import datetime as _dt
    at = v.get("at") or ""
    try:
        lim = (_dt.datetime.fromisoformat(at.replace("Z", "+00:00")) + _dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        lim = "9"
    ok = [x for x in versions or [] if (x.get("rv") or 0) >= V11 and x.get("ros_range") and x.get("at", "") <= lim
          and all(x.get(k) == v.get(k) for k in ("ros", "tier", "role") if v.get(k) is not None)]
    if not ok:
        return v
    src = max(ok, key=lambda x: x.get("at", ""))
    return {**v, **{k: src[k] for k in V11_KEYS if src.get(k) not in (None, "", []) and v.get(k) in (None, "", [])}}


def range_bounds(v, key="ros_range"):
    """(best_rank, worst_rank) a v11 range field covers, e.g. ["Top 20", "Top 60"] → (11, 60); None when the view has no range."""
    lo, hi = rng(v, key)
    if lo is None:
        return None
    return BOUNDS[ORDER[lo]][0], BOUNDS[ORDER[hi]][1]


def range_text(v, key="ros_range"):
    """"Top 20–60" / "Top 150–150+" / "Top 10" for a v11 range field (single tier when both ends are the same)."""
    lo, hi = rng(v, key)
    if lo is None:
        return ""
    return ORDER[lo] if lo == hi else f"{ORDER[lo]}–{ORDER[hi].replace('Top ', '')}"


def off_tiers(rank, v, key="ros_range"):
    """How many v11 tiers a rank is outside a range: 0 inside, + worse than the range, − better."""
    lo, hi = rng(v, key)
    if lo is None or not rank:
        return None
    i = ORDER.index(band(rank))
    return i - hi if i > hi else i - lo if i < lo else 0


# K499 (Serhat 21 Kas 20:44–20:46, "etiketler bir türlü olmuyor, hepsini yap"): the label the site shows is made HERE, once — the site used to
# translate CORE / BUBBLE / KEEP in JavaScript on top of this module's label (KR-36, KR-40, KR-41 patches). One place, one rule set:
#   KR-52 (Serhat 22 Kas 20:31, "kadro durumundan bağımsız olsun, oyuncu neyse o"): the same rules whoever owns him —
#   ROS Top 100 or better → ROSTER; ROS Top 150 gray zone → ROSTER / WATCH / nothing by form (last 5, last 14, minutes trend, upside);
#   a short window (STREAM) at Top 130 pace for 10+ more days → ROSTER · until <date>; STREAM / STASH / WATCH / SPEC ADD as made by label();
#   the market part (SELL HIGH / BUY LOW) stays. ADD is gone (a free agent's ROSTER = worth adding). CORE, KEEP and BUBBLE are never shown.
#   `owned` is kept in the signature for callers; only DROP (site/build.py, KR-50) still looks at who owns him.
def _md(d):
    import datetime as _dt
    try:
        x = _dt.date.fromisoformat(str(d)[:10])
        return x.strftime("%b ") + str(x.day)
    except ValueError:
        return ""


def final_label(lb, v, owned=False, l5=None, l14=None, mt=None, we=None, today=None, rank=None, gp_rate=None, role=None):
    """The shown label from label()'s output (lb). we = the window's end (the injury table's date when the window hangs on a teammate, K490)."""
    import datetime as _dt
    if not lb:
        # K779 / KR-79 (Serhat 1 Ara 15:49, Hield: "önündeki adamların dönüş tarihi belirsizken ve bu adam çok iyi oynarken oraya bir stream gibi
        # bir şey koymamız lazım"): a borrowed role (a teammate out) played well (last 5 in the Top 100) gets a short stream label, whatever the
        # return date says (ESPN's dates have no source) — named after the teammate whose absence gave the role (the fill, else the first)
        # K814 / KR-87 (Serhat 4 Ara 23:45 "tamam", C. Anderson: view 150+ in the role, last 5 #87 → STREAM): the form trigger is gone — the label
        # comes from the view (KR-84/85); a borrowed role played better than the view says opens a review (events.py k802), the new view labels him
        mates = []
        if mates and v.get("role") != "out" and (v.get("role") == "borrowed" or v.get("window_end")) and l5 is not None and l5 <= 100:
            fill = ((v.get("proj") or {}).get("fill") or {}).get("p")
            who = fill if fill in mates else mates[0]
            return f"STREAM · until {who.split()[-1]} back"
        return lb
    ps = label_parts(lb)
    m, rest = ps[0], ps[1:]
    t0 = today or _dt.date.today()
    rk = v.get("ros") or ""
    tN = int(rk.split()[1]) if rk.startswith("Top ") and rk.split()[1].isdigit() else 999
    W = "ROSTER"   # KR-52: one word for everyone
    base = ["CORE", "ROSTER", "BUBBLE", "STREAM"]
    days = None
    if we:
        try:
            days = (_dt.date.fromisoformat(str(we)[:10]) - t0).days
        except ValueError:
            days = None

    def gray():
        sc = 0
        a, b, c = l5 or 999, l14 or 999, mt or 0
        sc += 2 if a <= 100 else 1 if a <= 140 else -1 if a > 180 else 0
        sc += 1 if b <= 110 else -1 if b > 180 else 0
        sc += 1 if c >= 3 else -1 if c <= -3 else 0
        sc += 1 if (v.get("upside") or "") in ("Top 10", "Top 20", "Top 35", "Top 60", "Top 100") else 0
        return W if sc >= 2 else "WATCH" if sc >= 0 else None

    def gray59():
        # KR-59 (Serhat 24 Kas 22:48 "bağlayalım", 25 Kas 04:53 R. Williams: "konuşmuştuk, yapmamışsın"): the Top 101–150 zone by the role, not the
        # form — ROSTER when a better tier is realistically in reach (the range's best end, an up-scenario that is not a long shot, or the
        # upside tier at Top 100 or better) AND he plays (85%+ of his team's games); else BUBBLE (on the edge: holdable, replaceable),
        # whoever owns him. The form only breaks ties: a cold one turns ROSTER into BUBBLE, a very cold one BUBBLE into nothing.
        rr = v.get("ros_range") or []
        best = [rr[0]] if rr and rr[0] in ORDER else []
        best += [x.get("tier") for x in v.get("scenarios") or [] if isinstance(x, dict) and x.get("dir") == "up" and x.get("tier") in ORDER
                 and "long" not in str(x.get("p") or "").lower()]
        best += [v.get("upside")] if v.get("upside") in ORDER else []
        ceil_ok = any(ORDER.index(b) <= ORDER.index("Top 100") for b in best)
        plays = gp_rate is None or gp_rate >= .80   # KR-66 (Serhat 28 Kas 00:41, Collins 0.84): 80–85% alone does not make ROSTER a BUBBLE
        sc = 0
        a, b, c = l5 or 999, l14 or 999, mt or 0
        sc += 2 if a <= 100 else 1 if a <= 140 else -1 if a > 180 else 0
        sc += 1 if b <= 110 else -1 if b > 180 else 0
        sc += 1 if c >= 3 else -1 if c <= -3 else 0
        if ceil_ok and plays:
            # K727 tried (30 Kas): requiring the season rank ≤ 160 for ROSTER moved 51 labels and 16 of them away from what happened, none
            # closer (eval_rules --before) — the form-based upgrade was right; kept as it was
            return W if sc >= 0 else "BUBBLE"
        if not ceil_ok and sc >= 2:   # K599 / KR-53 kept (Serhat 25 Kas 05:03, Hunter: "tam ona uygundu"): Top 150 at best but hot — a stream while it lasts
            # K768 / KR-77 (Serhat 1 Ara 11:12–11:18, Caruso / Allen: "sebebi while hot değil, 25 dakika oynaması"): the suffix names what caps him —
            # the projected minutes of his role — not the form that only decides STREAM over WATCH
            pm = (v.get("proj") or {}).get("min")
            # K791 (Serhat 2 Ara 21:34, Poole "24-min role" while the view says "until Murray returns"): a role borrowed from a teammate's absence
            # (mate_out + a window) names him — the role ends with his return (KR-77's dated period), the minutes are not the cap
            ms = [d.get("p") for d in (v.get("deps") or []) if isinstance(d, dict) and d.get("k") == "mate_out" and d.get("p")]
            if ms and (v.get("window") or v.get("window_end") or v.get("role") == "borrowed"):
                fill = ((v.get("proj") or {}).get("fill") or {}).get("p") or ((v.get("proj") or {}).get("mate") or {}).get("p")
                who = fill if fill in ms else ms[0]
                return f"STREAM · until {who.split()[-1]} back"
            return f"STREAM · {round(pm)}-min role" if isinstance(pm, (int, float)) and pm > 0 else "STREAM · while hot"
        return "BUBBLE" if sc >= -1 else None

    def upside():   # K599 / KR-53: a better tier is in reach — the range's best end above Top 150, an up-scenario, or an upside tier
        rr = v.get("ros_range") or []
        best = rr[0] if rr and rr[0] in ORDER else None
        return (best is not None and ORDER.index(best) < ORDER.index("Top 150")) \
            or any(isinstance(x, dict) and x.get("dir") == "up" for x in v.get("scenarios") or []) \
            or (v.get("upside") or "") in ("Top 10", "Top 20", "Top 35", "Top 60", "Top 100")

    # K769 (Serhat 1 Ara 11:50, Ware "dönem bitince de rosterable ise roster olsun"; KR-52'nin "uzun dönem ROSTER · until"ini daraltır, KR-78):
    # "· until <date>" only when he is not worth a spot once the window is over — rest of season Top 100, or Top 101–150 that KR-59 keeps as ROSTER
    after_ok = lambda: tN <= 150   # KR-78 / KR-88: a Top 101–150 rest of season (BUBBLE) is still holdable — no "· until"
    nt = v.get("tier") or ""
    nN = int(nt.split()[1]) if nt.startswith("Top ") and nt.split()[1].isdigit() else 999
    nw = None
    if m in base and tN <= 150:
        if tN <= 100:
            nw = W
        else:   # K815 / K597 / KR-88 (Serhat 4 Ara 23:45 "tamam yap", Burries ROSTER at #181 last 5): the gray zone (ROS Top 101–150) is BUBBLE,
            # from the view alone — the form no longer turns it into ROSTER / STREAM / nothing (KR-59's tie-break, KR-53); replaces gray59()
            # a dated window better than that (the view's tier Top 100 or better) makes him ROSTER (Ware, Spencer)
            # (KR-78: still holdable after the window — BUBBLE — so no "· until")
            nw = W if m == "STREAM" and nN <= 100 and we and (days or 0) > 0 else "BUBBLE"
        if nw is None:
            return SEP.join(rest) or None          # a gray-zone free agent the form does not back: no word (KR-41)
    elif m == "STREAM" and role is not None:
        # KR-65 (Serhat 27 Kas 23:48, replaces KR-53 (2) for a window that hangs on a teammate): the role must be shown on the court —
        # no role game yet → WATCH (the up-tier says what it may be worth); 1–3 role games → STREAM only if most of the nights were Top 100 of the night
        # (one big night does not carry it: Graves #2 / #117 / #150), else WATCH; 4+ → ROSTER · until when his last 5 role games rank Top 130
        # and the window runs 10+ more days, else STREAM on most such nights, else WATCH
        n, good, r5 = role.get("n") or 0, role.get("good") or 0, role.get("r5")
        most = n > 0 and good * 2 > n
        if n == 0:
            m = "WATCH"
        elif n <= 3:
            m = "STREAM" if most else "WATCH"
        elif r5 is not None and r5 <= 130 and days is not None and days >= 10:
            nw = W if after_ok() else f"{W} · until {_md(we)}"
        else:
            m = "STREAM" if most else "WATCH"
        if m == "WATCH" and not nw:
            return SEP.join(["WATCH", *rest])
    elif m == "STREAM" and ((v.get("rank_now") or 999) <= 130 or nN <= 100) and days is not None and days >= 10:
        nw = W if after_ok() else f"{W} · until {_md(we)}"      # K599 / KR-53: the window's own tier counts (Bassey: #157 season with bench games, Top 100 as a starter)
    if nw:
        return SEP.join([nw, *rest])
    # KR-45 (Serhat 21 Kas 20:55): STREAM only for a player who is at least Top 150 this season or over the last 14 days — a #203 / #245 player
    # is not worth starting even for a short window (Simons, Sensabaugh, Nesmith)
    if m == "STREAM" and not ((rank or 999) <= 150 or (l14 or 999) <= 150):
        return SEP.join(rest) or None
    if m in ("CORE", "KEEP"):          # KR-52: never shown; worth a spot = ROSTER (BUBBLE is shown since KR-59)
        m = "ROSTER"
    return SEP.join([m, *rest])


def label_why(lb, v, rank=None, l14=None, l5=None):
    """K499: one line saying where the label comes from — the numbers it was worked out from."""
    if not lb:
        return ""
    bits = []
    if rank: bits.append(f"#{rank} season")
    if l14: bits.append(f"#{l14} last 14 days")
    if l5: bits.append(f"#{l5} last 5")
    if v.get("ros"): bits.append(f"ROS {v['ros']}")
    if lb.startswith("STREAM") and not v.get("window_end"):   # K768: why only a stream — the range's best end is Top 150 (no upside)
        rr = v.get("ros_range") or []
        bits.append(f"ceiling {rr[0] if rr else v.get('ros')}" + (f" at ~{round(v['proj']['min'])} min" if isinstance((v.get('proj') or {}).get('min'), (int, float)) else ""))
    if v.get("window_end") and "until" not in lb: bits.append(f"window to {_md(v['window_end'])}")
    return " · ".join(bits)
