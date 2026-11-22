"""F15 (Serhat 8 Kas, 9 Kas akşam ilk paket): görüş arşivinden (player_state.json) "oynayacağı haftanın değeri".

Tavsiye motoru (advisor/) ve takım önerileri (collectors/team_advice.py) aynı hesabı kullanır; sabit dakika / skor eşiği yok,
her şey Claude'un görüşünden: ros / ros_range, tarihli dönem (now_range / tier + window_end), senaryolar, role, return.
Kademe indeksi v11 ölçeğinde (lib/tiers: 0 Top 10 … 5 Top 150 · 6 150+); küçük = iyi.

Kurallar (her biri bir vakadan; docs/tavsiye.md → "Görüşe dayalı karar"):
  - Değer = ROS (en olası kademe). Tarihli dönem varsa ve dönem, oynayacağı haftanın en az ilk 3 gününü kapsıyorsa dönem
    kademesi ROS'tan iyiyse o sayılır (STREAM / borrowed). Kilitten önce ya da hemen sonra biten dönem sayılmaz (K234, Alijah Martin).
  - Dönem kademesi ROS'tan kötüyse (planlı dakika sınırı, ameliyat dönüşü) değer yine ROS: geçici sınır rol küçülmesi değildir
    (K224, Aldama). Son görüş dönemi bırakmış ama bir önceki (≤ 4 gün) görüşte süren bir dönem varsa o da okunur ("geçmiş görüşten").
  - role out: dönüşü (görüşün `return`'ü, yoksa ESPN) oynayacağı haftanın 3. gününden sonraysa o hafta 150+ sayılır; değilse ROS.
  - Yukarı senaryo (`scenarios`, dir up) değer değildir; yalnız spekülatif hamle gerekçesi (K237): ROS'tan 2+ kademe iyi hedef.
"""
import datetime as dt

import tiers as TR

WORST = len(TR.ORDER) - 1          # 150+
PLAY_GRACE = 3                     # oynayacağı haftanın ilk 3 günü (Pzt–Çar): dönem / dönüş bunu kapsamıyorsa o haftaya sayılmaz
HIST_DAYS = 4                      # son görüşte olmayan dönem bir önceki görüşten en çok bu kadar eskiyse okunur


def play_start(report_day):
    """Bugün (Amsterdam) yapılan eklemenin oynayacağı haftanın Pazartesi'si: Pazartesi yapılan ekleme bir sonraki Pazartesi
    (lineup o sabah kilitlenir), Pazar yapılan ertesi gün."""
    # K575 / K577 (Serhat 22 Kas 20:16): every Monday is a lineup lock, also the second Monday of a two-week matchup (W7, W17)
    return report_day + dt.timedelta(days=(7 - report_day.weekday()) % 7 or 7)


def _date(x):
    try:
        return dt.date.fromisoformat(str(x)[:10]) if x else None
    except ValueError:
        return None


def _idx(v, key):
    t = v.get(key)
    return TR.idx(t, v.get("rv")) if TR.is_tier(t) else None


def active_window(v, today):
    """(dönem kademesi, bitiş tarihi, kaynak) ya da None. Kaynak "görüş" ya da "geçmiş görüş" (son görüşte dönem yok ama bir önceki,
    en çok HIST_DAYS gün eski görüşte süren bir dönem var: v11'de 7 günden kısa kalan dönem yazılmıyor, sınır yine de sürüyor)."""
    def one(x):
        end = _date(x.get("window_end"))
        if not end or end < today:
            return None
        lo, _ = TR.rng(x, "now_range")
        now = TR.ORDER.index(x["tier"]) if (x.get("rv") or 0) >= TR.V11 and x.get("tier") in TR.ORDER else lo
        if now is None:
            return None
        return now, end
    w = one(v)
    if w:
        return w + ("görüş",)
    at = _date(v.get("at")) or today
    for h in v.get("history") or []:
        ha = _date(h.get("at"))
        if not ha or (at - ha).days > HIST_DAYS:
            continue
        if h.get("role") not in (None, v.get("role")):
            continue
        w = one(h)
        if w:
            return w + ("geçmiş görüş",)
    return None


def week_value(v, report_day, espn_return=None):
    """Görüşten oynayacağı haftanın değeri. None: görüş yok ya da kademe okunamıyor.
    {"wv": oynayacağı hafta, "ros": ROS, "lo"/"hi": ROS aralığı, "up": en iyi yukarı senaryo, "up_if": koşulu,
     "window": (kademe, bitiş, kaynak) | None, "why": kısa gerekçe (Türkçe), "role", "at"}"""
    if not v:
        return None
    lo, hi = TR.rng(v)
    ros = _idx(v, "ros")
    if ros is None:
        ros = lo if lo is not None else _idx(v, "tier")
    if ros is None:
        return None
    lo = ros if lo is None else lo
    hi = ros if hi is None else hi
    ps = play_start(report_day)
    grace = ps + dt.timedelta(days=PLAY_GRACE - 1)
    tgt = TR.label_target(v)
    up = TR.ORDER.index(tgt) if tgt else None
    up_if = next((s.get("if") for s in v.get("scenarios") or [] if (s or {}).get("tier") == tgt and s.get("dir") == "up"), None) if tgt else None
    # eski görüş (v10 ve öncesi): yukarı = upside alanı
    if up is None and TR.is_tier(v.get("upside")) and (v.get("rv") or 0) < TR.V11:
        u = TR.idx(v["upside"], v.get("rv"))
        if u is not None and u < lo:
            up, up_if = u, v.get("upside_if")
    win = active_window(v, report_day)
    out = {"wv": ros, "ros": ros, "lo": lo, "hi": hi, "up": up, "up_if": up_if, "window": win, "why": "",
           "role": v.get("role"), "at": (v.get("at") or "")[:10], "rv": v.get("rv")}
    if v.get("role") == "out":
        # 14 Kas (rapor hatası, Tobias Harris: görüşteki dönüş 11 Kas geçmişti, ESPN 19 Kas diyordu; "sakat ama ~11.11 dönüyor" diye AL çıktı):
        # ESPN'in tarihi her gün yenilenir, görüşteki yazıldığı günde kalır → ESPN varsa o; yoksa görüşteki, ama geçmişse tarih yok sayılır
        rv_, re_ = _date(v.get("return")), _date(espn_return)
        ret = re_ or (rv_ if rv_ and rv_ >= report_day else None)
        if ret is None or ret > grace:
            out["wv"] = WORST
            out["why"] = f"sakat, dönüş ~{ret.day}.{ret.month} (oynayacağı haftadan sonra)" if ret else "sakat, dönüş tarihi yok"
        else:
            out["why"] = f"sakat ama ~{ret.day}.{ret.month} dönüyor"
        return out
    if win:
        now, end, src = win
        tag = "" if src == "görüş" else " (geçmiş görüşten)"
        if now < ros:
            if end >= grace:
                out["wv"] = now
                out["why"] = f"dönem {TR.ORDER[now]} ~{end.day}.{end.month}'e kadar{tag}"
            else:     # K234: dönem kilitten önce / hemen sonra bitiyor → oynayacağı haftaya katkısı yok
                out["why"] = f"dönem ~{end.day}.{end.month}'de bitiyor, oynayacağı haftaya yetmiyor → ROS sayıldı{tag}"
        elif now > ros:   # K224: planlı sınır / geçici düşüş rol küçülmesi değildir
            out["why"] = f"geçici sınır ~{end.day}.{end.month}'e kadar (dönem {TR.ORDER[now]}), değer ROS'tan{tag}"
    return out


def text(v, w, label=None):
    """"ROS Top 100–150 · BUBBLE · dönem … · ↑ Top 60 (if …) · 9 Kas" — taslakta oyuncunun yanında görüş özeti."""
    if not w:
        return "görüş yok"
    rng = TR.range_text(v) or TR.ORDER[w["ros"]]
    parts = [f"ROS {rng}"]
    if label:
        parts.append(label)
    if w.get("why"):
        parts.append(w["why"])
    if w.get("up") is not None:
        parts.append(f"↑ {TR.ORDER[w['up']]}" + (f" ({w['up_if']})" if w.get("up_if") else ""))
    if w.get("at"):
        parts.append(f"görüş {w['at']}")
    return " · ".join(parts)
