"""Form: maç başı 9-cat değer (AST punt ağırlıklarıyla), sezon başında BBM projeksiyonuyla harmanlanmış."""
from core import Evidence, short_line


def compute(ctx):
    out = {}
    for k, p in ctx.players.items():
        if p["season"]:
            n = p["season"]["gp"]
            base = p["l7"] or p["season"]
            txt = f"son {min(n, base['gp'])} maç: {short_line(base)}"
        elif p["proj"]:
            txt = f"henüz maç yok; projeksiyon {short_line(dict(p['proj'], gp=0, starts=0))}"
        else:
            continue
        out[k] = [Evidence("form", p["val"], txt)]
    return out
