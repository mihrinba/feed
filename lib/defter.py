"""Oyuncu defteri (KR-30, Serhat 15 Kas 2026: "oyuncu hakkında tuttuğumuz şeyler çok statik ve katı ve hataya çok açık; oyuncunun
hikâyesi olmalı, konu konu ayrılmalı; yeni bir gün olaylar o defterdeki geçmişi değil bugünün durumunu değiştirir").

Bir oyuncu = bir dosya: data/nba/<sezon>/defter/<ad>.json. Yapı ve yazma kuralları: docs/defter.md.

  sections   konu konu kalıcı bölümler (who, role, categories, health, schedule); her biri {"text", "at"}; categories ayrıca "rows"
  chapters   dönemler [{"id", "title", "from", "to", "text", "lesson", "closed"}]; kapanmış dönem bir daha değişmez
  today      bugünün durumu {"text", "at", "min", "available"}; tek değişen katman
  assumptions [{"id", "what", "value", "conf", "basis", "test"}]; her biri gerekçeli tek tahmin (KR-29)
  view       {"ros", "range", "rank_est", "line"}; line = beklenen maç başı satır (line(nb) hesaplar)
  scenarios  [{"id", "dir", "tier", "if", "p", "status", "why"}]; silinmez, durumu değişir
  changes    [{"at", "what", "why", "event"}]; görüş / varsayım değişikliği kaydı

Dış kaynakların hükmü defterde yer almaz (KR-28)."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "data", "nba", "2026-27", "defter")
SECTIONS = ("who", "role", "categories", "health", "schedule")
CATS = ("pts", "reb", "ast", "stl", "blk", "tpm", "tov", "fg", "ft")
CONF = ("high", "medium", "low")
STATUS = ("waiting", "happening", "happened", "dropped")
P = ("likely", "possible", "long shot")
TIERS = ("Top 10", "Top 20", "Top 35", "Top 60", "Top 100", "Top 150", "150+")
OUTSIDE = re.compile(r"\b(Dan|Basketball Monster|BBM|Rotowire|RotoWire|Yahoo rank|ESPN rank|experts?)\b")


def path(name):
    return os.path.join(DIR, re.sub(r"[^\w.\-' ]", "_", name) + ".json")


def load(name):
    p = path(name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def save(nb):
    os.makedirs(DIR, exist_ok=True)
    json.dump(nb, open(path(nb["player"]), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def all_names():
    if not os.path.isdir(DIR):
        return []
    return sorted(json.load(open(os.path.join(DIR, f), encoding="utf-8"))["player"] for f in os.listdir(DIR) if f.endswith(".json"))


def line(nb):
    """Beklenen maç başı satır: categories.rows'taki "per30" oranları × today.min (ya da assumptions'taki min) / 30; yüzdeler olduğu gibi."""
    rows = {r["cat"]: r for r in ((nb.get("sections") or {}).get("categories") or {}).get("rows") or []}
    m = (nb.get("today") or {}).get("min")
    if m is None:
        m = next((a.get("value") for a in nb.get("assumptions") or [] if a.get("id") == "min" and isinstance(a.get("value"), (int, float))), None)
    if not m:
        return None
    out = {"min": m}
    for c in CATS:
        r = rows.get(c)
        if not r or r.get("per30") is None:
            continue
        out[c] = round(r["per30"], 3) if c in ("fg", "ft") else round(r["per30"] * m / 30, 2)
    return out


def check(nb, prev=None):
    """→ [(seviye, kod, mesaj)]. prev: aynı oyuncunun bir önceki (commit'li) defteri; geçmişin korunmasını denetler."""
    out = []
    add = lambda lv, code, msg: out.append((lv, code, msg))
    if not nb.get("player"):
        add("HATA", "d_player", "player yok")
    S = nb.get("sections") or {}
    for k in SECTIONS:
        if not (S.get(k) or {}).get("text"):
            add("HATA", "d_section", f"bölüm boş: {k}")
    for r in (S.get("categories") or {}).get("rows") or []:
        if r.get("cat") not in CATS:
            add("HATA", "d_cat", f"bilinmeyen kategori {r.get('cat')!r}")
        if r.get("conf") not in CONF:
            add("HATA", "d_conf", f"{r.get('cat')}: güven {r.get('conf')!r} ({' / '.join(CONF)})")
        if not r.get("basis"):
            add("HATA", "d_basis", f"{r.get('cat')}: dayanak yok (her rakamın kaynağı yazılır)")
    for a in nb.get("assumptions") or []:
        if a.get("value") in (None, "", "unknown", "?"):
            add("HATA", "d_guess", f"varsayım {a.get('id')}: değer yok; en iyi tahmin yazılır (KR-29)")
        if a.get("conf") not in CONF or not a.get("basis"):
            add("HATA", "d_basis", f"varsayım {a.get('id')}: güven ya da dayanak yok")
    for c in nb.get("chapters") or []:
        if not c.get("title") or not c.get("text"):
            add("HATA", "d_chapter", f"dönem {c.get('id')}: başlık / metin yok")
    v = nb.get("view") or {}
    if v.get("ros") not in TIERS:
        add("HATA", "d_view", f"view.ros {v.get('ros')!r}")
    for s in nb.get("scenarios") or []:
        if s.get("status") not in STATUS:
            add("HATA", "d_scen", f"senaryo {s.get('id')}: durum {s.get('status')!r} ({' / '.join(STATUS)})")
        if s.get("p") not in P:
            add("HATA", "d_scen", f"senaryo {s.get('id')}: olasılık {s.get('p')!r}")
        if s.get("status") == "dropped" and not s.get("why"):
            add("HATA", "d_scen", f"senaryo {s.get('id')} düştü ama nedeni yok")
    txt = json.dumps({k: nb.get(k) for k in ("sections", "chapters", "today", "assumptions")}, ensure_ascii=False)
    if OUTSIDE.search(txt):
        add("HATA", "d_outside", f"dış kaynak defterde: \"{OUTSIDE.search(txt).group(0)}\" (KR-28: muhakeme alınır, sonuç yazılmaz)")
    if prev:
        old = {c.get("id"): c for c in prev.get("chapters") or [] if c.get("closed")}
        new = {c.get("id"): c for c in nb.get("chapters") or []}
        for i, c in old.items():
            if i not in new:
                add("HATA", "d_history", f"kapanmış dönem silindi: {i}")
            elif {k: new[i].get(k) for k in ("title", "from", "to", "text", "lesson")} != {k: c.get(k) for k in ("title", "from", "to", "text", "lesson")}:
                add("HATA", "d_history", f"kapanmış dönem değişti: {i} (geçmiş yeniden yazılmaz)")
        ns = {s.get("id") for s in nb.get("scenarios") or []}
        for s in prev.get("scenarios") or []:
            if s.get("id") not in ns:
                add("HATA", "d_scen_lost", f"senaryo silindi: {s.get('id')} ({s.get('if')}); silinmez, durumu 'dropped' + neden olur")
        pv, nv = prev.get("view") or {}, nb.get("view") or {}
        if (pv.get("ros"), pv.get("range")) != (nv.get("ros"), nv.get("range")):
            last = (nb.get("changes") or [{}])[-1]
            if not last.get("why") or last.get("at", "") <= (prev.get("at") or ""):
                add("HATA", "d_change", f"görüş değişti ({pv.get('ros')} → {nv.get('ros')}) ama changes'te yeni bir neden yok")
    return out


def rank_est(nb):
    """Defterin beklenen satırının (line) sıralamadaki yeri: projeksiyonun ROS satırları havuzunda, aynı değer hesabıyla
    (collectors/projections._score: 9 kategori z, yüzdeler deneme ağırlıklı, TO yarım). Deneme sayıları (fga / fta) projeksiyondan,
    dakikayla ölçeklenerek. → (sıra, kademe) ya da None."""
    import sys
    sys.path.insert(0, os.path.join(ROOT, "collectors"))
    import projections as pj
    L = line(nb)
    P = (json.load(open(os.path.join(ROOT, "data", "nba", "2026-27", "proj_week.json"), encoding="utf-8")).get("players") or {})
    pg = {n: dict((x.get("ros") or {}).get("pg") or {}) for n, x in P.items() if (x.get("ros") or {}).get("pg")}
    n = nb["player"]
    if not L or n not in pg:
        return None
    base, pm = pg[n], (P[n].get("min") or L["min"])
    k = L["min"] / pm if pm else 1
    me = dict(base)
    for c in CATS:
        if c in L and c not in ("fg", "ft"):
            me[c] = L[c]
    me["fga"], me["fta"] = base.get("fga", 0) * k, base.get("fta", 0) * k
    me["fgm"], me["ftm"] = me["fga"] * (L.get("fg") or base.get("fg") or 0), me["fta"] * (L.get("ft") or base.get("ft") or 0)
    pg[n] = me
    names = list(pg)
    pool = sorted(names, key=lambda x: -(P[x].get("min") or 0))[:168]
    for _ in range(3):
        v = pj._score(names, pg, pool)
        pool = sorted(names, key=lambda x: -v[x])[:168]
    v = pj._score(names, pg, pool)
    r = 1 + sum(1 for x in names if v[x] > v[n])
    tier = next(t for t, lim in zip(TIERS, (10, 20, 35, 60, 100, 150, 10 ** 6)) if r <= lim)
    return r, tier
