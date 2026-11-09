"""Çıktılar: brief.md (sabah raporunun taslağı — kısa), brief.json (makine-okur), detail.md (ihtiyaç olursa diye ham tablo)."""
import datetime as dt, os

from core import REPORTS, save_json, short_line
from model import games_in
import view_value as VV


def ev(p, sig):
    """Oyuncunun sinyal satırı (form / schedule) — D'de saklanan sinyallerden."""
    return next((e.text for e in _SIG.get(p["key"], []) if e.signal == sig), "")


_SIG = {}

GUN = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
AY = ["", "Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def tr_date(d):
    return f"{d.day} {AY[d.month]} {GUN[d.weekday()]}"


def adds_left(team, day):
    """K24 (6 Kas): bu haftanın (Pzt–Paz; Yahoo: ekleme yapıldığı haftaya sayılır) kullanılan / kalan ekleme hakkı ve kalan FAAB,
    transactions.json → moves'tan (Yahoo API olmadan; dosyaya işlenmemiş hamleler sayılmaz)."""
    import json, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
    from seasons import LEAGUE
    try:
        st = json.load(open(os.path.join(LEAGUE, "settings.json"), encoding="utf-8"))
        mv = json.load(open(os.path.join(LEAGUE, "transactions.json"), encoding="utf-8")).get("moves") or []
    except (OSError, ValueError):
        return None
    w1 = dt.date.fromisoformat(st["week1_end"])
    if day <= w1:
        wk, a, b = 1, None, w1
    else:
        wk = 2 + (day - w1 - dt.timedelta(days=1)).days // 7
        a = w1 + dt.timedelta(days=1 + 7 * (wk - 2)); b = a + dt.timedelta(days=6)
    adds = [m for m in mv if m.get("team") == team and m.get("type") == "add"]
    used = sum(1 for m in adds if (a is None or m["date"] >= a.isoformat()) and m["date"] <= b.isoformat())
    lim, faab = st.get("adds_per_week"), st.get("faab_total")
    upd = max((m.get("date", "") for m in mv), default="")
    return {"week": wk, "start": a.isoformat() if a else None, "end": b.isoformat(), "used": used, "limit": lim,
            "left": (lim - used) if lim is not None else None, "faab_left": (faab - sum(m.get("faab") or 0 for m in adds)) if faab is not None else None,
            "faab_unknown": sum(1 for m in adds if m.get("faab") is None), "moves_through": upd}


def who(p):
    return f"{p['name']} ({p['team'] or '?'})"


def brief_md(ctx, D, now):
    report_day = (now + dt.timedelta(hours=2)).date()
    me = ctx.cfg["my_team"]
    L = [f"# Sabah raporu — {tr_date(report_day)}", f"_Son maç günü: {ctx.last_game_date or '-'}_", ""]
    ad = adds_left(me, report_day)
    if ad:
        D["adds"] = ad
        L += [f"**Ekleme hakkı:** H{ad['week']} ({ad['start'] or '…'} – {ad['end']}): {ad['used']}/{ad['limit']} kullanıldı, **{ad['left']} kaldı**"
              + (f" · FAAB kalan ${ad['faab_left']}" + (f" (en çok; {ad['faab_unknown']} alımın tutarı bilinmiyor)" if ad['faab_unknown'] else "") if ad['faab_left'] is not None else "")
              + f" · hamle kaydı {ad['moves_through']} tarihine kadar (sonrası dosyada yoksa sayılmadı)", ""]

    # 1) Karar
    mv, worst = D["moves"], D["worst"]
    L.append("## 1. Hamle taslağı (görüş arşivinden; son karar Claude'un)")
    def _ret(name):
        i = next((i for i in ctx.injuries if i["name"] == name), None)
        try:
            return dt.date.fromisoformat(i["return"]) if i and i.get("return") else None
        except ValueError:
            return None
    for p in D.get("il_tips", []):
        r = _ret(p["name"])
        L.append(f"- **IL: {p['name']}'i IL'e koy** (Out, IL yeri boş) → kimseyi bırakmadan bir ekleme yapabilirsin; "
                 "bırakma kararı o dönene kadar ertelenir" + (f" (dönüşü ~{r.day}.{r.month})." if r else "."))
    cand = worst[0]["name"] if worst else "?"
    for p in D.get("on_il", []):
        if p in D.get("il_back", []):
            L.append(f"- ⚠️ **IL'deki {p['name']} artık Out değil → kadro donuk**: Yahoo onu aktif edene kadar hiçbir işlem yaptırmaz; "
                     f"aktif etmek için birini bırak (aday: {cand}). Pazar'a kadar aktif etmezsen gelecek hafta oynamaz.")
        else:
            r = _ret(p["name"])
            if r:
                L.append(f"- IL'de {p['name']} (dönüşü ~{r.day}.{r.month}): ek hamleleri o tarihten önce yap; döndüğü gün kadro donar, "
                         f"aktif etmek için birini bırakmak gerekir (aday: {cand}).")
    pw = D.get("play_week")
    left = (D.get("adds") or {}).get("left")
    if left == 0:
        nxt = D["play_start"]
        L.append(f"- **Bu hafta ekleme hakkı kalmadı ({ad['used']}/{ad['limit']}): bugün hamle yok** (K222). "
                 f"Sonraki ekleme {nxt.day}.{nxt.month} Pazartesi'den itibaren o haftanın hakkından sayılır ve bir sonraki hafta (H{pw + 1}) oynar.")
    if mv:
        for m in mv:
            drop_txt = f"{m['drop']['name']} bırak" if m["drop"] else "kimseyi bırakma (boş yer)"
            lo, hi = m["bid_range"]
            L.append(f"- **{m['kind']}: {m['add']['name']} ({m['add']['team']}) al, {drop_txt}** — teklif ${lo}–{hi} ({m['bid_why']})")
            L.append(f"  - Görüş: {m['add']['name']}: {VV.text(m['add']['view'], m['add']['vw'], m['add'].get('label'))}"
                     + f" | {m['cmp']['name']}: {VV.text(m['cmp'].get('view'), m['cmp'].get('vw'), m['cmp'].get('label'))}")
            L.append(f"  - Gerekçe: {m['text']}")
            if m["why"] and any(w for w, _ in m["why"]):
                L.append(f"  - Veride: {'; '.join(w for w, _ in m['why'] if w)}" + (f" ({m['context']})" if m["context"] else ""))
            af = ev(m["add"], "form")
            L.append(f"  - {m['add']['name']}: {af} · H{pw} {m['games']} maç" + (f" | {m['cmp']['name']}: H{pw} {m['drop_games']} maç" if m["cmp"] else ""))
    elif left != 0:
        L.append("- **Görüşe göre hamle yok:** boştakilerin hiçbiri bırakma sırasının başından oynayacağı hafta (H"
                 f"{pw}) için daha iyi değil (aday havuzu ve nedenleri aşağıda).")
    if D.get("drops"):
        L.append("- Bırakma sırası (görüşe göre, en zayıftan): " + "; ".join(
            f"{p['name']} ({VV.text(p.get('view'), p.get('vw'), p.get('label'))})" for p in D["drops"][:3]))
    if D.get("protected"):
        L.append("- Bırakılmaz (CORE / STASH): " + ", ".join(p["name"] for p in D["protected"]))
    L.append("")
    L.append(f"## 1b. Aday havuzu — boştakiler, görüşe göre (H{pw} değeri → ROS); hamle olmayanın nedeni")
    if D.get("pool"):
        for p in D["pool"]:
            note = p.get("pool_note") or ""
            L.append(f"- **{who(p)}** — {VV.text(p['view'], p['vw'], p.get('label'))} · H{pw} {games_in(ctx, p['team'], pw)} maç · {ev(p, 'form')}"
                     + (f" — {note}" if note else ""))
    else:
        L.append("- Görüşü olan boştaki aday yok.")
    if D.get("stash"):
        L.append("- Sakat ama tutmaya değer (IL yeri gerekir): " + "; ".join(
            f"{p['name']} ({VV.text(p['view'], p['vw'], p.get('label'))})" for p in D["stash"]))
    L.append("")

    # 2) Dan'in burger board'u — sadece boştakiler ve yeniler ayrıntılı
    dan = ctx.dan or {}
    L.append(f"## 2. Dan'in Injury Replacement Board'u {dan.get('board_updated', '')} (sadece kontrol: karar puanına girmez)")
    try:
        from signals.expert import board_age
        _age = board_age(dan, now.date())
        if _age is not None and _age > 3:
            L.append(f"⚠️ Board {_age} gün önce güncellenmiş: bölümlerde fikir değişmiş olabilir (ör. Claxton döndü → Jalen Smith). Ağırlığı azaltıldı; podcast'te güncel görüşe bak.")
    except Exception:
        pass
    rows = D["dan"]
    show = [r for r in rows if r.get("any_fa", r["owner"] == "FA") or r["new"]]
    for r in show:
        b = r["b"]
        cat = b["category"] + (f" ({b['note']})" if b["note"] else "")
        L.append(f"- {'🆕 ' if r['new'] else ''}**{b['name']}** — {cat} · sahibi: {r['owner']} · karar: {r['verdict']}" +
                 (f" · {r['form']}" if r["form"] else ""))
    rest = [r for r in rows if r not in show]
    if not rows:
        L.append("- Board'da oyuncu yok.")
    elif not [r for r in rows if r.get("any_fa", r["owner"] == "FA")]:
        L.append("- Boşta oyuncu yok" + (f" (sahipli: {', '.join(r['b']['name'] + ' – ' + r['owner'] for r in rest)})" if rest else "."))
    rem = (D["diff"] or {}).get("dan_removed", [])
    if rem:
        L.append(f"- Board'dan çıkanlar: {', '.join(rem)}")
    L.append("")

    # 3) Sakatlık haberleri — yeni/değişen, ligimizle ilgili
    since = (D["diff"] or {}).get("since")
    L.append("## 3. Sakatlık haberleri (sadece yeni ve bizi ilgilendiren: kadrom ya da boştakilere dakika açan)")
    if D["news"]:
        for n in D["news"]:
            opps = {ctx.cfg["opponents"].get(str(ctx.cur_week)): "bu haftaki rakip", D["next"].get("opp"): "lineup haftasının rakibi"}
            who_ = "BENİM" if n["owner"] == me else n["owner"] + (f" — {opps[n['owner']]}" if n["owner"] in opps else "")
            ben = f" → dakika açılabilir: {', '.join(n['beneficiaries'])}" if n["beneficiaries"] else ""
            L.append(f"- {'🆕 ' if n['new'] and since else ''}**{n['name']}** ({n['team']}, {who_}) {n['status']}: {n['text']}{ben}")
    else:
        L.append("- Yeni bir şey yok.")
    cleared = (D["diff"] or {}).get("inj_cleared", [])
    mine_cleared = [c for c in cleared if ctx.owner.get(c, "FA") != "FA"]
    if mine_cleared:
        L.append(f"- Sakatlık listesinden çıkanlar (sahipli): {', '.join(mine_cleared[:8])}")
    L.append("")

    # 4) Radar
    L.append("## 4. Radar — boştakilerde veri hareketi (olgu; karar değil, görüşü yoksa Claude bakar)")
    if D["radar"]:
        for r in D["radar"]:
            L.append(f"- **{who(r['p'])}** — {VV.text(r['p'].get('view'), r['view'], r['p'].get('label'))}" + (f" — {r['kind']}" if r["kind"] not in ("havuzda", "görüş yok") else ""))
            L.append(f"  - Veride: {'; '.join(r['why'])}" + (f" — {r['context']}" if r["context"] else ""))
            L.append(f"  - {r['form']} · {r['sched']}")
    else:
        L.append("- Kayda değer bir gelişme yok.")
    L.append("")

    # 5) Kadrom
    L.append("## 5. Kadrom")
    if D["alerts"]:
        for a in D["alerts"]:
            icon = "ℹ️" if all("faul" in t or "planlı dakika" in t for t in a["texts"]) else "⚠️"
            L.append(f"- {icon} {a['p']['name']}: {'; '.join(a['texts'])}")
    from core import value as _v
    w8 = ctx.cfg["category_weights"]
    nights = [p for p in D["mine"] if p["rows"] and p["rows"][-1]["date"] == ctx.last_game_date]
    good = [p for p in nights if _v(p["rows"][-1], w8) >= 3]
    bad = [p for p in nights if _v(p["rows"][-1], w8) <= -3 and p["rows"][-1].get("pf", 0) < 5]
    if good:
        L.append("- Dün gece iyi: " + " · ".join(f"{p['name']} {short_line(dict(p['rows'][-1], gp=1, starts=0))}" for p in good))
    if bad:
        L.append("- Dün gece kötü: " + " · ".join(f"{p['name']} {short_line(dict(p['rows'][-1], gp=1, starts=0))}" for p in bad))
    if not D["alerts"] and not nights:
        L.append("- Dikkat gerektiren bir şey yok.")
    L.append("")

    # 6) Hafta
    L.append("## 6. Hafta")
    mu = D["matchup"]
    if mu:
        L.append(f"- Bu hafta vs {mu['opp']} (şimdiye kadar, kilitli ilk 10'larla): önde {', '.join(mu['lead']) or '—'} · geride {', '.join(mu['trail']) or '—'} · oynanan maç {mu['gp'][0]}–{mu['gp'][1]}" + (f" · kalan maç {mu['left'][0]}–{mu['left'][1]}" if mu.get("left") else ""))
    nx = D["next"]
    lab = "Bu hafta — lineup bugün kilitleniyor" if nx.get("this_week") else "Gelecek hafta"
    if nx["opp"]:
        theirs = f" vs {nx['opp']} {nx['theirs']}" if nx["theirs"] is not None else ""
        L.append(f"- {lab} (H{nx['week']}, {nx['opp']}): benim ilk 10 {nx['mine']} maç{theirs}")
    if D["lineup"]:
        def _pn(p):
            return p["name"] + ("†" if p.get("pos_src") != "yahoo" else "")
        st = ", ".join(f"{_pn(p)} {games_in(ctx, p['team'], nx['week'])}" for p in D["lineup"]["start"])
        bn = ", ".join(f"{_pn(p)} {games_in(ctx, p['team'], nx['week'])}" for p in D["lineup"]["bench"])
        L.append(f"- H{nx['week']} önerilen ilk 10: {st} · yedek: {bn}")
        unv = [p for p in D["lineup"]["start"] + D["lineup"]["bench"] if p.get("pos_src") != "yahoo"]
        if unv:
            L.append("- † pozisyon Yahoo'dan doğrulanmadı (K226), tahmin: " + ", ".join(
                f"{p['name']} {'/'.join(sorted(p['pos']))} ({p.get('pos_src') or '?'})" for p in unv)
                + " — Yahoo ekranında bir kez bak, rosters.json → positions'a yazılsın.")
    mp = D.get("mu_proj")
    if mp:
        def grp(lo, hi):
            return [c for c, v in mp["cats"].items() if c not in mp["punt"] and lo <= v < hi]
        L.append(f"- {mp['opp']}'a karşı tahmin (bu lineup'la): rahat önde {', '.join(grp(0.8, 1.01)) or '—'} · "
                 f"çekişmeli {', '.join(grp(0.2, 0.8)) or '—'} · geride {', '.join(grp(0, 0.2)) or '—'}"
                 + (f" · punt: {', '.join(mp['punt'])} ({int(mp['cats'][mp['punt'][0]] * 100)}%)" if mp["punt"] else ""))
        sw = mp.get("closest_swap")
        if sw:
            ch = ", ".join(f"{c} {v:+.0%}" for c, v in sw[3].items() if abs(v) >= 0.03) or "fark yok"
            L.append(f"- En yakın alternatif: {sw[1]} ↔ {sw[2]} ({ch})")
    L.append("")
    ck = D.get("checks") or []
    fails = [c for c in ck if c["bad"]]
    L.append("## Kontrol (docs/tavsiye.md)")
    if fails:
        for c in fails:
            L.append(f"- ❌ {c['text']}: {', '.join(c['bad'])}")
        L.append(f"- Geçen: {len(ck) - len(fails)}/{len(ck)}")
    elif ck:
        L.append(f"- ✅ {len(ck)}/{len(ck)} kural geçti")
    L.append("")
    if ctx.notes:
        L.append("_Not: " + " · ".join(ctx.notes) + "_")
    return "\n".join(L) + "\n"


def detail_md(ctx, D, signals):
    L = [f"# Detay — son maç günü {ctx.last_game_date}", "", "## Kadrom (görüş + sinyal olguları)"]
    for p in D["mine"]:
        evs = signals.get(p["key"], [])
        L.append(f"- {who(p)} · {VV.text(p.get('view'), p.get('vw'), p.get('label'))} · " + " · ".join(e.text for e in evs))
    L += ["", "## Görüş arşivi: boştaki ilk 25 (oynayacağı hafta değeri → ROS)"]
    for p in D.get("all_pool", [])[:25]:
        L.append(f"- {who(p)} · {VV.text(p['view'], p['vw'], p.get('label'))}" + (f" — {p['pool_note']}" if p.get("pool_note") else ""))
    L += ["", "## Eski sinyal tablosu (olgu; karar puanı değil): boştaki ilk 25"]
    for p in D["cands"][:25]:
        evs = signals.get(p["key"], [])
        L.append(f"- {p['pickup']:+.1f} {who(p)} · " + " · ".join(e.text for e in evs))
    if ctx.last_game_date:
        L += ["", f"## {ctx.last_game_date} gecesi boştakilerden öne çıkanlar"]
        night = [(p, r) for p in ctx.players.values() if p["owner"] == "FA" for r in p["rows"] if r["date"] == ctx.last_game_date]
        from core import value
        for p, r in sorted(night, key=lambda x: -value(x[1], ctx.cfg["category_weights"]))[:10]:
            L.append(f"- {who(p)} {'ilk5' if r['starter'] else 'yedek'}: {short_line(dict(r, gp=1, starts=0))}")
    nw = ctx.cur_week + 1
    L += ["", f"## Gelecek hafta (H{nw}) takım maç sayıları"]
    by_n = {}
    for t, ds in ctx.week_games.get(nw, {}).items():
        by_n.setdefault(len(ds), []).append(t)
    for n in sorted(by_n, reverse=True):
        L.append(f"- {n} maç: {', '.join(sorted(by_n[n]))}")
    dan = ctx.dan or {}
    if dan.get("board"):
        L += ["", f"## Dan'in burger board'u {dan.get('board_updated', '')}"]
        for b in dan["board"]:
            L.append(f"- {b['name']} — {b['category']} — sahibi: {ctx.owner.get(b['name'], 'FA')}")
    return "\n".join(L) + "\n"


def to_json(D):
    def pj(p):
        return {"name": p["name"], "team": p["team"], "owner": p["owner"], "pos": sorted(p["pos"]),
                "pos_verified": p.get("pos_src") == "yahoo"}

    def vj(p):
        w = p.get("vw")
        if not w:
            return None
        O = VV.TR.ORDER
        win = w.get("window")
        return {"week": O[w["wv"]], "ros": O[w["ros"]], "range": [O[w["lo"]], O[w["hi"]]], "up": O[w["up"]] if w.get("up") is not None else None,
                "up_if": w.get("up_if"), "why": w.get("why"), "label": p.get("label"), "role": w.get("role"), "at": w.get("at"),
                "window": {"tier": O[win[0]], "end": win[1].isoformat(), "source": win[2]} if win else None}
    return {
        "source": "views",          # F15 (9 Kas): aday / bırakma sırası görüş arşivinden; eski sinyal skorları yalnız detail.md'de
        "play_week": D.get("play_week"), "play_start": D["play_start"].isoformat() if D.get("play_start") else None,
        "moves": [{"kind": m["kind"], "add": dict(pj(m["add"]), view=vj(m["add"])),
                   "drop": dict(pj(m["drop"]), view=vj(m["drop"])) if m["drop"] else None,
                   "compared_with": m["cmp"]["name"], "bid": m["bid"], "bid_range": list(m["bid_range"]), "bid_why": m["bid_why"],
                   "gain_tiers": m["gain"], "ros_gain_tiers": m["ros_gain"], "text": m["text"],
                   "games": m["games"], "drop_games": m["drop_games"]} for m in D["moves"]],
        "pool": [dict(pj(p), view=vj(p), note=p.get("pool_note") or "") for p in D.get("pool", [])],
        "stash": [dict(pj(p), view=vj(p)) for p in D.get("stash", [])],
        "drops": [dict(pj(p), view=vj(p)) for p in D.get("drops", [])],
        "protected": [p["name"] for p in D.get("protected", [])],
        "alerts": [{"player": pj(a["p"]), "texts": a["texts"]} for a in D["alerts"]],
        "matchup": D["matchup"], "next": D["next"], "checks": D.get("checks", []), "adds": D.get("adds"),
        "lineup": {"start": [p["name"] for p in D["lineup"]["start"]], "bench": [p["name"] for p in D["lineup"]["bench"]]} if D["lineup"] else None,
        "my_roster": [{"name": p["name"], "view": vj(p)} for p in D["mine"]],
        "top_candidates": [{"name": p["name"], "team": p["team"], "view": vj(p)} for p in D.get("all_pool", [])[:10]],
    }


def write(ctx, D, signals, now, out_dir=None):
    _SIG.clear(); _SIG.update(signals)
    b = brief_md(ctx, D, now)
    out_dir = out_dir or REPORTS
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "brief.md"), "w") as f:
        f.write(b)
    with open(os.path.join(out_dir, "detail.md"), "w") as f:
        f.write(detail_md(ctx, D, signals))
    save_json(os.path.join(out_dir, "brief.json"), dict(to_json(D), generated_utc=now.isoformat(timespec="seconds"),
                                                     last_game_date=ctx.last_game_date, notes=ctx.notes))
    return b
