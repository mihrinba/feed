"""Piyasa: ESPN fantasy liglerinde sahiplik % değişimi. Hızlı eklenen boştaki oyuncu = acele et."""
from core import Evidence, NameIndex


def compute(ctx):
    out = {}
    if not ctx.ownership:
        return out
    ix = NameIndex(ctx.ownership)
    for k, p in ctx.players.items():
        o = ix.get(p["name"])
        if not o:
            continue
        chg = o["chg"]
        if p["owner"] == "FA" and chg >= 3:
            tags = ["urgent"] if chg >= 8 else []
            out[k] = [Evidence("market", min(chg / 5, 2.0), f"diğer liglerde hızla ekleniyor (+%{chg:.0f}, %{o['pct']:.0f} sahipli)", tags)]
        elif p["owner"] != "FA" and chg <= -5:
            out[k] = [Evidence("market", -0.5, f"diğer liglerde bırakılıyor (%{chg:.0f})")]
    return out
