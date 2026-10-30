"""Takvim: haftalık sabit lineup → önemli olan GELECEK HAFTANIN maç sayısı (bu hafta alınan oyuncu bu hafta oynatılamaz)."""
from core import Evidence
from model import b2b, games_in


def compute(ctx):
    out = {}
    nw = ctx.cur_week + 1
    for k, p in ctx.players.items():
        if not p["team"]:
            continue
        n = games_in(ctx, p["team"], nw)
        if n == 0:
            continue
        txt = f"gelecek hafta {n} maç"
        bb = b2b(ctx, p["team"], nw)
        if bb >= 2:
            txt += f" ({bb} back-to-back)"
        out[k] = [Evidence("schedule", round((n - 3.3) * 0.8, 2), txt, [f"games_next:{n}"])]
    return out
