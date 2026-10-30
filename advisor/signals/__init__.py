"""Sinyal kayıt defteri. Yeni bir sinyal eklemek için: bu klasöre `compute(ctx) -> {oyuncu_key: [Evidence]}`
fonksiyonu olan bir modül yaz ve aşağıdaki listeye ekle. Karar motoru tüm sinyallerin skorlarını toplar."""
from . import form, role, opportunity, injury, schedule, market, expert, night

REGISTRY = [form, role, opportunity, injury, schedule, market, expert, night]


def run_all(ctx):
    out = {}
    for mod in REGISTRY:
        try:
            res = mod.compute(ctx)
        except Exception as e:                       # bir sinyal bozulursa diğerleri çalışmaya devam etsin
            ctx.notes.append(f"sinyal '{mod.__name__.split('.')[-1]}' hata verdi: {e}")
            continue
        for k, evs in res.items():
            out.setdefault(k, []).extend(evs)
    return out
