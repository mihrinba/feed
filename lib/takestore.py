"""Claude yorumlarının ve değerlendirmelerinin kalıcı arşivi (3 Kas 2026): aylık, sadece eklenen JSONL dosyaları.

  data/nba/<sezon>/takes/YYYY-MM.jsonl   bir satır = bir yorum (id, oyuncu, yazıldığı an, kural sürümü, metin, o anki görüş, çağrı).
                                          Aynı id yeniden yazılırsa yeni satır eklenir; okuyan son satırı alır (first_at korunur).
  data/nba/<sezon>/evals/YYYY-MM.jsonl   bir satır = bir çağrının bir değerlendirmesi (sonuç değiştiğinde eklenir).
  data/nba/<sezon>/experts/<kaynak>/YYYY-MM.jsonl   dış kaynakların görüşleri (Dan, BBM, Yahoo; collectors/experts.py).

Neden: tek büyük JSON her hat çalışmasında baştan yazılıyordu (git her seferinde bütün dosyayı saklar). Eklenen satırlar küçük fark
olarak saklanır. Saklama: sezon boyunca hepsi (backtest ve panel için); sezon sonunda arşiv etiketi, yeni sezon boş başlar."""
import glob, json, os

from seasons import NBA_SEASON

TAKES = os.path.join(NBA_SEASON, "takes")
EVALS = os.path.join(NBA_SEASON, "evals")
EXPERTS = os.path.join(NBA_SEASON, "experts")


def _read(d):
    out = []
    for f in sorted(glob.glob(os.path.join(d, "*.jsonl"))):
        with open(f, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try:
                        out.append(json.loads(line))
                    except ValueError:
                        pass
    return out


def _append(d, items, when):
    os.makedirs(d, exist_ok=True)
    by = {}
    for x in items:
        by.setdefault((when(x) or "0000-00")[:7], []).append(x)
    for m, xs in by.items():
        with open(os.path.join(d, f"{m}.jsonl"), "a", encoding="utf-8") as fh:
            for x in xs:
                fh.write(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n")


def load_takes():
    """{id: take}; the last line of an id wins, its first `at` is kept as first_at."""
    out = {}
    for t in _read(TAKES):
        old = out.get(t["id"])
        if old:
            t = {**old, **t, "first_at": old.get("first_at") or old.get("at")}
        out[t["id"]] = t
    return out


def append_takes(items):
    _append(TAKES, items, lambda x: x.get("at"))


def load_evals():
    """{call_id: [eval, …]} in the order written."""
    out = {}
    for e in _read(EVALS):
        out.setdefault(e["call"], []).append(e)
    return out


def append_evals(items):
    _append(EVALS, items, lambda x: x.get("evaluated_at"))


def load_experts(source=None):
    """[stance, …] of one source (or all), oldest first."""
    if source:
        return _read(os.path.join(EXPERTS, source))
    out = []
    for d in sorted(glob.glob(os.path.join(EXPERTS, "*"))):
        out += _read(d)
    return sorted(out, key=lambda x: x.get("date", ""))


def append_experts(source, items):
    _append(os.path.join(EXPERTS, source), [dict(x, source=source) for x in items], lambda x: x.get("date"))


# 4 Kas (Serhat: "bir hata varsa kaynağını görebilmek için"): yorumun dayandığı girdi ve oyuncu dosyasının o anki hali.
INPUTS = os.path.join(NBA_SEASON, "inputs")   # bir satır = bir yorumun gördüğü bağlam (events.json'daki ctx + takımın sakatları), id ile
NOTES = os.path.join(NBA_SEASON, "notes")     # bir satır = bir oyuncu dosyasının bir sürümü (değiştikçe eklenir)


def load_inputs():
    return {x["id"]: x for x in _read(INPUTS)}


def append_inputs(items):
    _append(INPUTS, items, lambda x: x.get("at"))


def load_notes():
    """{player: [version, …]} oldest first."""
    out = {}
    for x in _read(NOTES):
        out.setdefault(x["player"], []).append(x)
    return out


def append_notes(items):
    _append(NOTES, items, lambda x: x.get("at"))
