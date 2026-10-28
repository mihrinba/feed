"""Karar gerekçeleri: skorları cümleye çevirir.
- why_radar   : oyuncu NEDEN dikkat çekti (dakika sürprizi, ilk 5, normalinin üstünde üretim, piyasa, Dan) ve bunun NEDENİ
                (o maçta kim yoktu → geçici mi, yoksa rol değişikliği mi)
- compare     : boştaki oyuncu, bırakılacak oyuncuya göre hangi kategorileri kazandırır/kaybettirir
- horizon     : kısa vadeli (sakatlık dolgusu) mu, uzun vadeli mi → gelecek haftanın maç sayısı ne kadar önemli
- verdict     : AL / SPEKÜLATİF AL / BEKLE / ALMA + insan-okur gerekçe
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


def _ret(ctx, name):
    """ESPN tahmini dönüş tarihi (yoksa None)."""
    import datetime as dt
    i = next((i for i in ctx.injuries if i["name"] == name), None)
    try:
        return dt.date.fromisoformat(i["return"]) if i and i.get("return") else None
    except ValueError:
        return None


def why_radar(ctx, p, evs):
    """[(kısa gerekçe, tür)] tür: minutes / start / production / market / expert / role / opportunity"""
    out, context = [], None
    last = p["rows"][-1] if p["rows"] else None
    if last and last["date"] == ctx.last_game_date:
        exp_m = p.get("exp_min")
        if exp_m is not None and last["min"] - exp_m >= 6:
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


def verdict(ctx, fa, worst, evs, why, context, report_weekday):
    """('AL'|'SPEKÜLATİF AL'|'BEKLE'|'ALMA', cümle)"""
    d = ctx.cfg["decision"]
    if any("injury" in e.tags for e in evs):
        return "ALMA", "kendisi sakat."
    opp = [e for e in evs if e.signal == "opportunity"]
    kinds0 = {t for _, t in why}
    if opp and all("ends_before_lineup" in e.tags for e in opp) and not kinds0 & {"role", "rolechange", "expert", "established"}:
        return "ALMA", ("açılan dakikalar sakat oyuncunun dönüşüyle gelecek hafta başlamadan kapanıyor; "
                        "haftalık lineup'ta bu oyuncuyu ancak gelecek hafta oynatabiliriz.")
    if {t for w, t in why if w} <= {"market"}:
        return "BEKLE", ("sadece diğer liglerdeki ilgi var; kendi maçlarında dakika/rol artışı ya da sakatlık fırsatı yok. "
                         "Piyasa tek başına alım sebebi değil.")
    if "fluke" in kinds0 and not kinds0 & {"opportunity", "start", "minutes", "established", "expert"}:
        return "BEKLE", ("öne çıkaran şey son maçtaki isabet; o maçta dakikası normaldi. Dakika artışı tek maça dayanıyor — "
                         "normal dakikasında 2–3 maç daha aynı üretimi görürsek al.")
    if "fill" in kinds0 and not kinds0 & {"rolechange", "expert", "established"}:   # dakika artışı zaten eksiklerden
        ab = _absent_teammates(ctx, fa, ctx.last_game_date) if fa["rows"] else []
        rets = [_ret(ctx, n) for n in ab]
        import datetime as _dt
        end = ctx.cal.week_range(ctx.cur_week)[1] + _dt.timedelta(days=2)   # gelecek haftanın ilk 2 gününe kadar dönüyorsa dolgu biter
        if ab and all(r is not None and r <= end for r in rets):
            return "ALMA", (f"dakikaları {', '.join(ab[:3])} yokluğundan geliyor ve hepsinin gelecek hafta başlamadan dönmesi bekleniyor; "
                            "haftalık lineup'ta ancak gelecek hafta oynatabiliriz.")
    if "role" in kinds0 and not kinds0 & {"rolechange", "expert", "established", "fill"}:
        # dakika artışı son birkaç maça yayılmış: o maçlarda kim eksikti, gelecek haftadan önce dönüyorlar mı?
        recent = fa["rows"][-3:]
        cnt = {}
        for r in recent:
            for n in _absent_teammates(ctx, fa, r["date"]):
                cnt[n] = cnt.get(n, 0) + 1
        ab = [n for n, c in cnt.items() if c >= max(1, (len(recent) + 1) // 2)]
        import datetime as _dt
        end = ctx.cal.week_range(ctx.cur_week)[1] + _dt.timedelta(days=2)
        inj_names = {i["name"] for i in ctx.injuries}
        # sakatlık listesinden çıkmış eksik = zaten döndü (28 Eki: Ausar döndü ama Jenkins hâlâ 'dakikası arttı' diye AL çıkıyordu);
        # listede olup dönüş tarihi olmayan belirsizdir, sayılmaz (takas edilen zaten aynı takımda görünmez)
        known = [(n, ctx.today if n not in inj_names else _ret(ctx, n)) for n in ab]
        known = [(n, r) for n, r in known if r is not None]
        ab = [n for n, _ in known]
        if known and all(r <= end for _, r in known):
            return "ALMA", (f"son maçlardaki dakika artışı {', '.join(ab[:3])} yokluğuna denk geliyor ve hepsinin gelecek hafta "
                            "başlamadan dönmesi bekleniyor; haftalık lineup'ta ancak gelecek hafta oynatabiliriz.")
    gp = (fa["season"] or {}).get("gp", 0)
    gains, losses = compare(ctx, fa, worst)
    margin = fa.get("pickup", 0) - worst["keep"]
    temp = [e for e in opp if "ends_before_lineup" in e.tags]
    if temp and len(temp) == len(opp):
        base = _normal_role(ctx, fa)
        adj = margin - sum(e.score for e in temp) - (base[1] if base else 0)
        if adj < d["move_margin"]:
            who = ", ".join(e.text.split(" yokken")[0] for e in temp)
            nl = f" (o maçlarda {short_line(base[0])})" if base else ""
            return "ALMA", (f"fazla dakikası {who} yokluğundan ve gelecek hafta başlamadan kapanıyor; normal rolüyle{nl} "
                            f"{worst['name']}'den belirgin iyi değil.")
        margin = adj
    hz, hz_txt = horizon(fa, why, context)
    cmp_txt = (f"{worst['name']} yerine alırsak kazandırdığı: {', '.join(gains[:3]) or 'belirgin bir kategori yok'}"
               + (f"; kaybettirdiği: {', '.join(losses[:2])}" if losses else ""))
    worst_txt = f"{worst['name']} ({short_line(worst.get('l7') or worst.get('season')) if worst.get('rows') else 'henüz az veri, projeksiyonla değerlendirildi'})"
    if margin < d["move_margin"]:
        why_not = "fark küçük" if margin > 0 else f"{worst['name']} hâlâ daha değerli"
        return "ALMA", f"{cmp_txt}; ama genel olarak {why_not} — bırakacağımız en zayıf oyuncu {worst_txt}. Ufuk: {hz} ({hz_txt})."
    strong = {CAT_TR[c] for c in ("pts", "reb", "tpm", "ft", "blk", "fg")}
    if not set(gains) & strong:         # sadece TO/STL kazancı: bizim güçlü kategorilerimize somut katkı yok
        return "BEKLE", f"{cmp_txt}; genel skoru yüksek ama bize somut bir kategori kazandırmıyor. Ufuk: {hz}."
    if gp >= 2:
        return "AL", f"{cmp_txt}. Ufuk: {hz} ({hz_txt})."
    # tek maç: kural esnetilebilir mi?
    urgent = any("urgent" in e.tags for e in evs)
    kinds = {t for _, t in why}
    real_signal = bool(kinds & {"minutes", "start", "role", "opportunity", "expert", "rolechange", "fill", "established"})
    if not real_signal:
        return "BEKLE", (f"{cmp_txt}; ama sadece tek maçlık isabetli bir gece — dakikası/rolü değişmedi. "
                         f"Piyasanın ilgisi tek başına yeterli değil; rolü büyürse al. Ufuk: {hz}.")
    weak_drop = worst["keep"] <= d.get("weak_drop_keep", -2.5) or any("injury_long" in e.tags for e in ctx_signals(ctx, worst))
    early = report_weekday <= d.get("speculative_last_weekday", 3)     # Pzt=0 … Per=3
    if (urgent or weak_drop or margin >= 2 * d["move_margin"]) and early:
        why_ = "diğer liglerde hızla alınıyor, beklersek kaçabilir" if urgent else (
            f"{worst['name']} zaten çok zayıf, risk düşük" if weak_drop else "fark büyük")
        return "SPEKÜLATİF AL", (f"{cmp_txt}; tek maç verisi ama {why_}. Hafta ortası olduğu için lineup kilidinden önce "
                                  f"en az bir maç daha izleyip pazartesi oynatıp oynatmamaya karar verebiliriz. Ufuk: {hz}.")
    if not early:
        return "BEKLE", (f"{cmp_txt}; ama tek maç verisi ve hafta sonuna geldik — alırsak pazartesi kilidinden önce "
                         f"yeterince görmeden oynatmak zorunda kalabiliriz. Ufuk: {hz}.")
    return "BEKLE", f"{cmp_txt}; ama tek maç verisi. Bir maç daha benzer dakika alırsa al. Ufuk: {hz} ({hz_txt})."


def _normal_role(ctx, fa):
    """Gelecek hafta dönen eksiklerle birlikte oynadığı maçlar: (ortalama çizgi, değer farkı) — en az 2 maç yoksa None."""
    from core import avg as _avg
    absent = set()
    for q in ctx.players.values():
        if q["team"] == fa["team"] and q is not fa:
            r = _ret(ctx, q["name"])
            if r is not None:
                absent |= set(q["missed_team_dates"])
    rows = [r for r in fa["rows"] if r["date"] not in absent]
    if len(rows) < 2 or len(rows) == len(fa["rows"]):
        return None
    w = ctx.cfg["category_weights"]
    a, allr = _avg(rows), _avg(fa["rows"])
    n, k = len(fa["rows"]), ctx.cfg["decision"]["prior_games"]
    return a, (value(allr, w) - value(a, w)) * n / (n + k)     # harmanlanmış skora etkisi


_SIG = {}


def ctx_signals(ctx, p):
    return _SIG.get(p["key"], [])
