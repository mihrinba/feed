"""Karar gerekçeleri: skorları cümleye çevirir.
- why_radar   : oyuncu NEDEN dikkat çekti (dakika sürprizi, ilk 5, normalinin üstünde üretim, piyasa, Dan) ve bunun NEDENİ
                (o maçta kim yoktu → geçici mi, yoksa rol değişikliği mi)
- compare     : boştaki oyuncu, bırakılacak oyuncuya göre hangi kategorileri kazandırır/kaybettirir
- horizon     : kısa vadeli (sakatlık dolgusu) mu, uzun vadeli mi → gelecek haftanın maç sayısı ne kadar önemli
(F15, 9 Kas: eski `verdict` — AL / BEKLE / ALMA kararı — kaldırıldı; karar görüş arşivinden, advisor/pool.py + Claude)
"""
from core import cat_z, short_line, value

CAT_TR = {"pts": "sayı", "reb": "ribaund", "stl": "top çalma", "blk": "blok", "tpm": "üçlük", "fg": "FG%", "ft": "FT%", "tov": "top kaybı", "ast": "asist"}


def _absent_teammates(ctx, p, date):
    """O maçta normalde oynayan (beklenen 18+ dk) ama oynamayan takım arkadaşları."""
    out = []
    for q in ctx.players.values():
        if q is p or q["team"] != p["team"]:
            continue
        exp = q.get("exp_min") or 0
        if exp < 18:
            continue
        r = next((r for r in q["all_rows"] if r["date"] == date), None)
        if r is None or not r["played"]:
            out.append(q["name"])
    return out


def why_radar(ctx, p, evs):
    """[(kısa gerekçe, tür)] tür: minutes / start / production / market / expert / role / opportunity"""
    out, context = [], None
    last = p["rows"][-1] if p["rows"] else None
    if last and last["date"] == ctx.last_game_date:
        exp_m = p.get("exp_min")
        bo = abs(last.get("margin") or 0) >= 20      # K225: fark açık maç (model.BLOWOUT) — çöp dakika rol artışı sayılmaz
        if exp_m is not None and last["min"] - exp_m >= 6 and bo:
            out.append((f"{last['min']:.0f}dk (beklenen ~{exp_m:.0f}) ama maç {abs(last['margin']):.0f} farkla bitti: çöp dakika olabilir", "garbage"))
        elif exp_m is not None and last["min"] - exp_m >= 6:
            out.append((f"beklenenden çok dakika aldı: {last['min']:.0f}dk (beklenen ~{exp_m:.0f})", "minutes"))
        elif exp_m is None and last["min"] >= 24:
            out.append((f"rotasyondaki yeri belirsizdi (projeksiyonu yok), {last['min']:.0f}dk oynadı", "minutes"))
        if last["starter"] and (exp_m or 0) < 24:
            out.append(("ilk 5'te başladı (normalde yedek)", "start"))
        v = value(last, ctx.cfg["category_weights"])
        ev = p.get("exp_val")
        if v >= 3 and (ev is None or v - ev >= 3):
            z = cat_z(last)
            top = [CAT_TR[c] for c, x in sorted(z.items(), key=lambda t: -t[1]) if x >= 1.0 and c not in ("ast", "tov")][:3]
            out.append((f"normalinin çok üstünde üretti ({', '.join(top) or 'genel'})", "production"))
        if last["starter"] and (exp_m or 0) >= 26 and not any(t in ("minutes", "start") for _, t in out):
            out.append((f"düzenli ilk 5 oyuncusu (~{exp_m:.0f}dk rol)", "established"))
        absent = _absent_teammates(ctx, p, last["date"])
        if absent and any(t in ("minutes", "start") for _, t in out):
            context = f"o maçta {', '.join(absent[:3])} oynamadı → büyük ihtimalle onların dakikası"
            out.append(("", "fill"))
        elif any(t in ("minutes", "start") for _, t in out):
            context = "takımda eksik yoktu → gerçek rol değişikliği olabilir"
            out.append(("", "rolechange"))
        elif any(t == "established" for _, t in out):
            context = "rolü zaten büyük; tek gecelik şans değil, oyuncunun kendi seviyesi önemli"
        elif any(t == "production" for _, t in out):
            context = "dakikası normal; isabet/şans kaynaklı olabilir"
            out.append(("", "fluke"))
    for e in evs:
        if e.signal == "market" and e.score > 0:
            out.append((e.text + " — nedeni veride yok, habere bak", "market"))
        elif e.signal == "expert" and e.text.startswith("Dan:"):
            out.append((e.text, "expert"))
        elif e.signal == "role" and e.score > 0:
            out.append((e.text, "role"))
        elif e.signal == "opportunity":
            out.append((e.text, "opportunity"))
    return out, context


def visible(why):
    return [w for w, t in why if w]


def compare(ctx, fa, other):
    """Kategori bazında: fa, other'a göre neyi artırır/azaltır (maç başı harmanlanmış çizgi, AST hariç)."""
    a, b = fa.get("line"), other.get("line")
    if not a or not b:
        return [], []
    za, zb = cat_z(a), cat_z(b)
    w = ctx.cfg["category_weights"]
    diff = {c: (za[c] - zb[c]) * w.get(c, 1) for c in za if w.get(c, 1) > 0}
    lab_g = dict(CAT_TR, tov="daha az top kaybı")
    lab_l = dict(CAT_TR, tov="daha çok top kaybı")
    gains = [lab_g[c] for c, d in sorted(diff.items(), key=lambda t: -t[1]) if d >= 0.35]
    losses = [lab_l[c] for c, d in sorted(diff.items(), key=lambda t: t[1]) if d <= -0.35]
    return gains, losses


def horizon(fa, why, context):
    kinds = {t for _, t in why}
    if "opportunity" in kinds or "fill" in kinds:
        return "kısa vade", "sakat oyuncunun yerini dolduruyor; değeri gelecek haftanın maç sayısına ve sakatlığın süresine bağlı"
    if (fa.get("val_proj") is not None and fa["val_proj"] >= 0) or "established" in kinds:
        return "uzun vade", "sezon başı projeksiyonu da iyi; maç sayısı sadece ince ayar"
    if kinds & {"role", "rolechange"}:
        return "uzun vade (rol kalıcıysa)", "rol kalıcıysa sezonluk; maç sayısı ikinci planda"
    return "belirsiz", "tek sinyal; kalıcılığı belli değil"


