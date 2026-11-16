"""F15 (Serhat 8 Kas; 9 Kas akşam ilk paket): aday havuzu, bırakma sırası ve hamle taslağı Claude'un görüş arşivinden.

Eskiden: sinyal puanları (alma / tutma skoru) + sabit eşikler (20 dk aday eşiği, ESPN Out elemesi, max_moves 2, marj → $1/3/6).
Şimdi: sıra = görüşün oynayacağı haftaya değeri (lib/view_value.week_value); sinyaller ve hesaplar (maç sayısı, kategori karşılaştırması,
pozisyon, kalan hak, FAAB) sadece olgu / Underwood'a uygulama. Son kararı sabah raporunda Claude verir; bu dosya taslak çıkarır.

Kurallar (docs/tavsiye.md → "Görüşe dayalı karar"):
  - Havuz: boştaki (hiçbir takımda / IL'de değil) ve görüşü olan oyuncular. Görüşü olmayan aday değildir (veride hareketi varsa
    radarda "görüş yok" diye görünür).
  - Sıra: oynayacağı hafta değeri (wv) → ROS → aralığın kötü ucu → Underwood'a uyum (AST punt ağırlıklı maç başı değer).
  - Bırakma sırası: aktif kadro (IL hariç), en kötü wv önce; CORE (ROS Top 60 ve üstü) ve kadrodaki STASH bırakılmaz.
  - Hamle: aday bırakılandan en az bir kademe iyi (wv), ya da aynı haftada eşit ama ROS'u iyi (uzun vade), ya da bırakılan 150+ iken
    adayın yukarı senaryosu ROS'undan 2+ kademe iyi ve bırakılandan 2+ kademe iyi (SPEKÜLATİF; Cuma–Pazar yok).
    Güçlü kategorilerimizde (PTS, REB, 3PM, FT%, BLK, FG%) kazanç yoksa hamle değil, havuzda "kategori" notuyla kalır.
  - Hamle sayısı = bu haftanın kalan ekleme hakkı (K222; transactions.json, haftada 3). 0 ise hamle yok.
  - Sakat (wv 150+ çünkü dönüş oynayacağı haftadan sonra) aday hamle değildir; havuzda STASH notuyla görünür (IL yeri gerekir).
  - Teklif: rekabet işareti (Dan'in board'u ya da ESPN sahiplik artışı) yoksa $1–3, varsa $6–8 (skill kuralı); kalan FAAB'ı aşmaz.
"""
import datetime as dt

import tiers as TR
import view_value as VV
from core import norm

STRONG = {"sayı", "ribaund", "üçlük", "FT%", "blok", "FG%"}
POOL_SIZE = 8
CORE_MAX = TR.ORDER.index("Top 60")


def _fit(p):
    return p.get("val") if p.get("val") is not None else -3.0


def view_for(ctx, p):
    """(görüş, hafta değeri, etiket) — görüş yoksa (None, None, None)."""
    views = getattr(ctx, "views", None) or {}
    v = views.get(p["name"])
    if v is None:
        k = norm(p["name"])
        v = next((x for n, x in views.items() if norm(n) == k), None)
    if not v:
        return None, None, None
    ret = next((i.get("return") for i in ctx.injuries if norm(i["name"]) == norm(p["name"])), None)
    w = VV.week_value(v, ctx.report_day, ret)
    if not w:
        return v, None, None
    gp = ((p.get("season") or {}).get("gp")) or 0
    try:
        lb = TR.label(v, v.get("rank_now"), gp, age=(getattr(ctx, "ages", {}) or {}).get(p["name"])) if (v.get("rv") or 0) >= TR.V11 else None
    except Exception:
        lb = None
    return v, w, lb


def _bid(ctx, p, signals, faab_left):
    dan = {norm(n.strip()) for b in (ctx.dan or {}).get("board", []) for n in b["name"].replace("/", ",").split(",")}
    hot = norm(p["name"]) in dan or any(e.signal == "market" and e.score > 0 for e in signals.get(p["key"], []))
    lo, hi = (6, 8) if hot else (1, 3)
    if faab_left is not None:
        lo, hi = min(lo, faab_left), min(hi, faab_left)
    return lo, hi, ("rekabet işareti var (Dan'in board'u / ESPN sahiplik artışı)" if hot else "rekabet işareti yok")


_PR = None


def _prank(p):
    """Projection ROS rank (proj_week.json), 999 if unknown."""
    global _PR
    if _PR is None:
        import json, os
        f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "nba", "2026-27", "proj_week.json")
        try:
            _PR = {n: (x.get("ros") or {}).get("rank") or 999 for n, x in json.load(open(f, encoding="utf-8"))["players"].items()}
        except Exception:
            _PR = {}
    return _PR.get(p.get("name"), 999)


def build(ctx, signals, mine, il_tips, open_spots, adds, lineup_ok):
    """→ {"pool", "stash", "drops", "moves", "left", "play_week", "play_start", "no_view"}"""
    import explain
    P = ctx.players
    ps = VV.play_start(ctx.report_day)
    play_week = max(1, ctx.cal.week_of(ps))
    left = (adds or {}).get("left")
    faab_left = (adds or {}).get("faab_left")
    wd = ctx.report_day.weekday()
    for p in P.values():
        v, w, lb = view_for(ctx, p)
        p["view"], p["vw"], p["label"] = v, w, lb
    # ---- bırakma sırası ----
    drops, protected = [], []
    for p in mine:
        if p in il_tips:
            continue
        w = p["vw"]
        if w and (w["ros"] <= CORE_MAX or "STASH" in TR.label_parts(p["label"])):
            protected.append(p)
            continue
        drops.append(p)
    def dkey(p):
        w = p["vw"]
        if not w:        # görüş yok: sıranın başı değil sonu (bilinmeyeni bırakma); taslakta işaretlenir
            return (1, 0, 0, 0, 0, _fit(p))
        return (0, -w["wv"], -w["ros"], -w["lo"], -(w["up"] if w["up"] is not None else 9), _fit(p))
    drops.sort(key=dkey)
    # ---- havuz ----
    def cand(p):
        if p["owner"] != "FA" or not p["team"] or not p["vw"]:
            return False
        return True
    # K349 (16 Kas): within the same view tier, the projection's rank decides (Klay #112, Bey #121 were left out for #159+)
    pool = sorted([p for p in P.values() if cand(p)],
                  key=lambda p: (p["vw"]["wv"], p["vw"]["ros"], _prank(p), p["vw"]["hi"], -_fit(p)))
    healthy = [p for p in pool if p["vw"]["wv"] < VV.WORST or (p["vw"]["up"] is not None and p["vw"]["role"] != "out")]
    stash = [p for p in pool if p["vw"]["role"] == "out" and p["vw"]["wv"] == VV.WORST and p["vw"]["ros"] <= TR.ORDER.index("Top 100")]
    # ---- hamleler ----
    moves, used, notes = [], set(), {}
    free = list(drops)
    spots = open_spots
    for fa in healthy:
        a = fa["vw"]
        d = next((x for x in free if x["key"] not in used), None) if spots <= 0 else (free[0] if free else None)
        if d is None:
            notes[fa["key"]] = "bırakılacak uygun oyuncu yok (CORE / STASH korunur)"
            continue
        b = d["vw"] or {"wv": VV.WORST, "ros": VV.WORST, "lo": VV.WORST}
        gain, ros_gain = b["wv"] - a["wv"], b["ros"] - a["ros"]
        kind = None
        if gain >= 1:
            kind = "AL"
        elif gain == 0 and ros_gain >= 1:
            kind = "AL (uzun vade)"
        elif b["wv"] == VV.WORST and a["up"] is not None and a["ros"] - a["up"] >= 2 and b["wv"] - a["up"] >= 2:
            kind = "SPEKÜLATİF AL" if wd <= 3 else None
            if kind is None:
                notes[fa["key"]] = "yalnız yukarı senaryo var; Cuma–Pazar spekülatif ekleme yok (kilitten önce görülemez)"
                continue
        if kind is None:
            notes[fa["key"]] = f"{d['name']}'den iyi değil (görüşe göre)"
            continue
        gains, losses = explain.compare(ctx, fa, d)
        if not set(gains) & STRONG:
            notes[fa["key"]] = f"{d['name']} yerine güçlü kategorilerimizde kazanç yok (kazandırdığı: {', '.join(gains) or '—'})"
            continue
        mine_after = [p for p in mine if p is not d] + [fa]
        def ord_(p):
            return (p["vw"]["wv"] if p.get("vw") else VV.WORST, -_fit(p))
        if not lineup_ok(sorted(mine_after, key=ord_)[:10]) and lineup_ok(sorted(mine, key=ord_)[:10]):
            notes[fa["key"]] = "pozisyon dengesini bozuyor (yeterli G/F/C kalmıyor)"
            continue
        if left is not None and len(moves) >= left:
            notes[fa["key"]] = (f"bu haftanın {'tek' if left == 1 else 'kalan'} ekleme hakkı {', '.join(m.get('add', {}).get('name', '?') if isinstance(m.get('add'), dict) else str(m.get('add', '?')) for m in moves)} için kullanıldı (K349)") if left else \
                "bu hafta ekleme hakkı kalmadı (K222)"
            continue
        drop_for = d
        if spots > 0:
            spots -= 1
            drop_for = None
        else:
            used.add(d["key"])
        lo, hi, comp = _bid(ctx, fa, signals, faab_left)
        evs = signals.get(fa["key"], [])
        txt = (f"{d['name']} yerine alırsak kazandırdığı: {', '.join(gains[:3])}" + (f"; kaybettirdiği: {', '.join(losses[:2])}" if losses else "")
               + f". Görüş: {TR.ORDER[a['wv']]} (oynayacağı hafta) vs {TR.ORDER[b['wv']]}" + (f"; ROS {TR.ORDER[a['ros']]} vs {TR.ORDER[b['ros']]}" if a["ros"] != b["wv"] or b["ros"] != b["wv"] else "")
               + (f". Spekülatif: ↑ {TR.ORDER[a['up']]} ({a['up_if'] or 'koşul yok'})" if kind == "SPEKÜLATİF AL" else "") + ".")
        why, context = explain.why_radar(ctx, fa, evs)
        moves.append({"add": fa, "drop": drop_for, "cmp": d, "kind": kind, "text": txt, "why": why, "context": context,
                      "bid": lo, "bid_range": (lo, hi), "bid_why": comp, "gain": gain, "ros_gain": ros_gain,
                      "games": _games(ctx, fa, play_week), "drop_games": _games(ctx, d, play_week)})
    for fa in pool:
        fa["pool_note"] = notes.get(fa["key"], "")
    picked = {m["add"]["key"] for m in moves}
    pool_out = [p for p in healthy if p["key"] not in picked][:POOL_SIZE]
    return {"pool": pool_out, "stash": stash[:3], "drops": drops, "protected": protected, "moves": moves, "left": left,
            "play_week": play_week, "play_start": ps, "all_pool": pool}


def _games(ctx, p, week):
    from model import games_in
    return games_in(ctx, p["team"], week) if p.get("team") else 0
