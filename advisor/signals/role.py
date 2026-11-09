"""Rol değişimi: dakika trendi, ilk beşe giriş/çıkış, hücum payı (kullanım) değişimi."""
from core import Evidence, value


def usage(a):
    return (a["fga"] + 0.44 * a["fta"] + a["tov"]) / a["min"] if a and a["min"] > 0 else 0


def compute(ctx):
    out = {}
    for k, p in ctx.players.items():
        # faulle kısalan maçları dakika trendinden çıkar (rol değişikliği sanılmasın)
        # K225 (8 Kas, Stirtz: 29 dk'sı 39 farkla biten maçtan): fark açık maçlar da trendden çıkar (çöp dakika rol değil)
        from model import blowout
        clean = [r for r in p["rows"] if r.get("pf", 0) < 5 and not blowout(r)]
        from core import avg as _avg
        l3 = _avg(clean[-3:]) if clean else None
        if not l3:
            continue
        ref = p["prior"]
        if ref and len(clean) > 3:
            ref = _avg(clean[:-3])
        if l3["gp"] < 2:
            exp = (p["proj"] or {}).get("min")
            if exp and l3["min"] <= exp - 8:
                out[k] = [Evidence("role", -1.0, f"faulsüz maçta sadece {l3['min']:.0f}dk (beklenen {exp:.0f}); rol küçülmüş olabilir — bir maç daha izle", ["role_down"])]
            continue
        ref_min = ref["min"] if ref else (p["proj"]["min"] if p["proj"] else None)
        evs = []
        if ref_min:
            d = l3["min"] - ref_min
            src = "önceki maçlar" if ref else "beklenen"
            if d >= 5:
                evs.append(Evidence("role", min(d / 4, 2.5), f"dakikası arttı: son {l3['gp']} maç {l3['min']:.0f}dk ({src} {ref_min:.0f})"))
            elif d <= -5:
                evs.append(Evidence("role", max(d / 4, -2.5), f"dakikası düştü: son {l3['gp']} maç {l3['min']:.0f}dk ({src} {ref_min:.0f})", ["role_down"]))
        if ref and ref["gp"] >= 3:
            was = ref["starts"] / ref["gp"]
            now = l3["starts"] / l3["gp"]
            if now >= 0.66 and was <= 0.34:
                evs.append(Evidence("role", 1.0, "ilk beşe girdi"))
            elif now <= 0.34 and was >= 0.66:
                evs.append(Evidence("role", -1.0, "ilk beşten çıktı", ["role_down"]))
            u0, u1 = usage(ref), usage(l3)
            if u0 and u1 / u0 >= 1.25 and l3["min"] >= 20:
                evs.append(Evidence("role", 0.5, "hücumda daha fazla top alıyor"))
        # yeni dakikasında üretimi hâlâ ortalamanın altındaysa dakika/ilk beş artışı az şey ifade eder
        # (2 Kas: Kenrich Williams 21dk'da 7 sayı FG %35 — rol sinyalleri +4 verip onu AL'a taşıyordu)
        if evs and l3["min"] >= 15 and value(l3, ctx.cfg["category_weights"]) < -2.5:
            evs = [Evidence(e.signal, e.score * 0.3, e.text + " (ama bu dakikada üretimi zayıf)", e.tags + ["role_poor"])
                   if e.score > 0 else e for e in evs]
        if evs:
            out[k] = evs
    return out
