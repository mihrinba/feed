"""Claude görüşlerinin değerlendirmesi (yapay zekâ yok; take_scorecard.py'nin yerine, 3 Kas).

Bir "çağrı" (call) = bir oyuncu için yazılmış bir görüş: etiket + kademe + dönem + kural sürümü (take_log.json'daki yorumların yazıldığı
andaki görüş). Aynı görüşle yazılmış yorumlar aynı çağrıya bağlanır.

Her çalışmada her çağrı yeniden ölçülür ve sonuç değiştiyse `evals` listesine tarihli bir satır eklenir ("ne zaman değerlendirdik"):
  - Ölçüm penceresi etikete göre: Lock / Fade / Below 150 → yazıldığı günden bugüne; Rental → dönem bitene kadar (window'daki tarih
    ya da adı geçen takım arkadaşının ilk maçı); Stream → o hafta; Stash → oyuncu döndükten sonra; Radar → kademe yok (sadece upside).
  - Gerçekleşen = pencerede oynanan maçların 9-cat maç başı sırası (sitedeki yöntem, events.ranks).
  - Uzaklık = sıranın kademe aralığına uzaklığı (içindeyse 0). Not: 5 = içinde, 4 = ≤12 sıra, 3 = ≤25, 2 = ≤50, 1 = daha uzak.
  - Referanslar (aynı gün, aynı veriyle, yapay zekâsız): "naive" = o günkü sezon sırasının kademesi; "adjusted" = şansa göre düzeltilmiş
    sıranın kademesi (events.adjusted). Claude ancak bunlardan iyiyse değer katıyor.
  - Durum: waiting (< 4 maç) · provisional (4–9 maç, pencere sürüyor) · final (10+ maç ya da pencere kapandı, 4+ maç).
İki eksen (Serhat 3 Kas): ifade (nasıl yazdık; lint + Writing puanı) ve doğruluk (ne dedik; mantık lint'i + Logic puanı + burada ölçülen sonuç).
Dış kaynaklar (experts/: Dan'in board'u, BBM, Yahoo, Dan'in YouTube görüşleri) aynı yöntemle ölçülür: kim daha yakın çıktı.
OD20 (9 Kas): BBM gece yorumlarının (bbm_box) ve Dan'in X notlarının (dan_x) eylemi (action + teams) ölçülebilir hükme çevrilir
(action_eval): sonraki 3 haftanın sırası hükmü tuttu mu, bizim aynı günkü görüşümüz aynı ölçüde ne diyordu → take_summary.json
summary.actions + karnede tablo.
Çıktı: data/nba/<sezon>/evals/YYYY-MM.jsonl (değerlendirme geçmişi, sadece eklenir), take_summary.json (özetler + öneriler),
       reports/yorum_karnesi.md. Hata olursa hattı durdurmaz."""
import datetime as dt, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "collectors"))
from seasons import NBA_SEASON, BOX  # noqa: E402
from events import ranks, adjusted, load, window_date  # noqa: E402
import takestore
import tiers  # noqa: E402

OUT = os.path.join(NBA_SEASON, "take_summary.json")   # small: version / tag / source summaries + suggestions (history lives in evals/)
CAR = os.path.join(os.path.dirname(NBA_SEASON), "career.json")
LINT = os.path.join(ROOT, "reports", "lint.json")
MD = os.path.join(ROOT, "reports", "yorum_karnesi.md")
ORDER = ["Top 25", "Top 50", "Top 75", "Top 100", "Top 125", "Top 150", "Below 150"]
TIER = {"Top 25": (1, 25), "Top 50": (26, 50), "Top 75": (51, 75), "Top 100": (76, 100), "Top 125": (101, 125),
        "Top 150": (126, 150), "Below 150": (151, 9999)}
TIER_V1 = {"Top 50": (1, 50), "Top 100": (51, 100), "Top 150": (101, 150), "Below 150": (151, 9999)}   # v1 (3 Kas sabahı): 4 kademe
MIN_GP, FINAL_GP = 4, 10
STATE = os.path.join(NBA_SEASON, "player_state.json")


def rng(tier, rv):
    if (rv or 0) >= 9:                         # v9 (4 Kas) / v11 (8 Kas): kademe yazıldığı ölçekle okunur
        return tiers.bounds(tier, rv)
    return (TIER if (rv or 0) >= 2 else TIER_V1).get(tier)


def band(r, rv=8):
    return tiers.band(r, rv) if (rv or 0) >= 9 else ORDER[min(6, (r - 1) // 25)]


def dist(rank, r):
    a, b = r
    return 0 if a <= rank <= b else min(abs(rank - a), abs(rank - b))


def grade(d):
    return 5 if d == 0 else 4 if d <= 12 else 3 if d <= 25 else 2 if d <= 50 else 1


def next_monday(d):
    from weeks import next_week   # K575: the next fantasy week (two-week matchups)
    return next_week(d)[0]


def window_ranks(rows, start, end):
    """Per-game rank in a window, among players who played at least 40% of the window's most games (one big night of a
    deep bench player should not push a regular down; ranks() alone ranks everyone who played once)."""
    W = ranks(rows, start, end)
    if not W:
        return {}
    mx = max(q["gp"] for q in W.values())
    ok = sorted([n for n, q in W.items() if q["gp"] >= max(1, round(.4 * mx))], key=lambda n: -W[n]["v"])
    return {n: {**W[n], "rank": i + 1} for i, n in enumerate(ok)}


def versions_of(st):
    """{player: [current view, *history]} of player_state (to fill v11 fields an archived view was frozen without, tiers.fill_v11)."""
    return {n: [v] + list(v.get("history") or []) for n, v in (st or {}).items()}


def gp_before(by, player, d0):
    return sum(1 for r in by.get(player) or [] if r["date"] < d0)


_AGE = {}


def _age(name):
    """OD27 (8 Kas gece): player age from player_history (ESPN roster); None if unknown."""
    if not _AGE:
        _AGE.update({n: p.get("age") for n, p in ((load(os.path.join(ROOT, "data", "nba", "player_history.json"), {}) or {}).get("players") or {}).items()})
        _AGE.setdefault("", None)
    return _AGE.get(name) if name else None


def view_label(v, gp, name=None):
    """v11 action label of a view (lib/tiers.label): stored at write time, else computed from the view + games played before it."""
    if not v or (v.get("rv") or 0) < tiers.V11:
        return None
    if v.get("label"):
        return v["label"]
    try:
        return tiers.label(v, v.get("rank_now"), gp, age=_age(name))   # OD27: genç (≤ 24) STASH şartı
    except Exception:
        return None


def calls_from_log(log, VS=None, by=None):
    """{call_id: call} from the frozen views of the takes (takes/*.jsonl). call_id = player|view at (or the view's content).
    v11 (K195): the call carries the ranges (ros_range / now_range + window_end), scenarios and the label."""
    calls = {}
    VS, by = VS or {}, by or {}
    for t in sorted(log.values(), key=lambda x: x.get("first_at") or x.get("at") or ""):
        v = tiers.fill_v11(t.get("view") or {}, VS.get(t["player"]))
        if not v.get("tag") and not v.get("tier") and not v.get("role"):
            continue
        rv = v.get("rv") or t.get("rv") or 0
        cid = f"{t['player']}|{v['at']}" if v.get("at") else f"{t['player']}|{v.get('tag')}|{v.get('tier')}|{v.get('window')}|{rv}"
        c = calls.setdefault(cid, {"id": cid, "source": "claude", "player": t["player"], "tag": v.get("tag") or tiers.legacy_tag(v), "tier": v.get("tier"), "window": v.get("window"),
                                   "ros": v.get("ros"), "role": v.get("role"), "upside_p": v.get("upside_p"),
                                   "upside": v.get("upside"), "rank_now": v.get("rank_now"), "rv": rv,
                                   "at": t.get("first_at") or t.get("at"), "takes": [],
                                   **({k: v[k] for k in tiers.V11_KEYS if v.get(k)} if rv >= tiers.V11 else {})})
        if rv >= tiers.V11 and "label" not in c:
            c["label"] = view_label(v, gp_before(by, t["player"], (c["at"] or "")[:10]), t["player"])
        c["takes"].append(t["id"])
        t["call"] = cid
    return calls


def window_of(c, by, through):
    """(start, end, note) of the period the call is about, or (None, None, why) when it cannot be measured yet."""
    d0 = c["at"][:10]
    tag, w = c.get("tag"), c.get("window") or ""
    if (c.get("rv") or 0) >= tiers.V11:
        # v11: a dated short-term range is measured until its end date; otherwise the rest-of-season range since it was written
        # (an "out" view: since his return)
        if c.get("now_range") and c.get("window_end"):
            end = min(through, (dt.date.fromisoformat(c["window_end"][:10]) - dt.timedelta(days=1)).isoformat())
            return d0, end, f"short-term range, until {dt.date.fromisoformat(c['window_end'][:10]):%b %d}"
        if c.get("role") == "out":
            back = [r["date"] for r in by.get(c["player"], []) if r["date"] >= d0]
            return (back[0], through, "since his return") if back else (None, None, "not back yet")
        return d0, through, "since it was written"
    if tag == "Stash":
        back = [r["date"] for r in by.get(c["player"], []) if r["date"] >= d0]
        return (back[0], through, "since his return") if back else (None, None, "not back yet")
    if tag == "Stream":
        from weeks import next_week
        s, e = next_week(dt.date.fromisoformat(d0))
        return s.isoformat(), min(through, e.isoformat()), "the week it was for"
    if tag == "Rental":
        end, why = through, "while the window lasts"
        d = window_date(w, dt.date.fromisoformat(d0))
        if d and d.isoformat() < end:
            end, why = (d - dt.timedelta(days=1)).isoformat(), f"until {d:%b %d} (window date)"
        rs = by.get(c["player"]) or []
        team = rs[-1]["team"] if rs else ""
        for nm in re.findall(r"([A-Z][\w.'’-]+(?: [A-Z][\w.'’-]+)*)", re.sub(r"^until ", "", w)):
            ln = nm.split()[-1]
            if len(ln) < 3 or ln in ("ESPN", "OKC"):
                continue
            for m, mr in by.items():
                if m != c["player"] and ln in m.split() and mr and mr[-1]["team"] == team:
                    first = [r["date"] for r in mr if r["date"] >= d0]
                    if first and first[0] <= end:
                        end, why = (dt.date.fromisoformat(first[0]) - dt.timedelta(days=1)).isoformat(), f"until {m} returned {first[0][5:]}"
        return d0, end, why
    return d0, through, "since it was written"


def expert_calls():
    """Every stance of an outside source → a call (collectors/experts.py writes them; a stance stays until the next one)."""
    calls = {}
    for x in takestore.load_experts():
        if not (x.get("tier") or x.get("tag")):
            continue
        cid = f"{x['source']}|{x['player']}|{x['date']}"
        calls[cid] = {"id": cid, "source": x["source"], "player": x["player"], "tag": x.get("tag"), "tier": x.get("tier"),
                      "window": x.get("window"), "upside": None, "rank_now": x.get("rank"), "rv": x.get("rv") or 2, "at": x["date"] + "T12:00:00Z",
                      "note": x.get("note"), "takes": []}
    return calls


# OD20 (Serhat 7 Kas: "birkaç hafta sonra kim haklı çıktı görebilecek miyiz"): BBM gece yorumlarının ve Dan'in X notlarının
# eylemi (action + teams) ölçülebilir hükme çevrilir ve bizim aynı günkü görüşümüz aynı ölçüye çevrilir.
ACTION_SOURCES = ("bbm_box", "dan_x")
ACTION_DAYS = 21           # sonraki 3 hafta
ACTION_TEAMS = 12          # teams yazılmamışsa: BBM'in varsayılan ligi (12 takım ≈ ilk 144)
HOLD_TEAMS = 14            # hold → 14 takım sınırı (ilk 168; bizim lig)
ACTION_RULE = {            # eylem → (hüküm, açıklama); "in" = sıra ≤ sınır, "out" = sıra > sınır, "up" / "down" = o günkü sıraya göre
    "droppable": "out", "must_add": "in", "maybe_add": "in", "add": "in", "hold": "in", "buy_low": "up", "sell_high": "down",
}


def action_claim(x):
    """Bir eylem → {"kind": in | out | up | down, "cut": sıra sınırı} ya da None (stream / watch / stash ölçülmez)."""
    k = ACTION_RULE.get(x.get("action") or "")
    if not k:
        return None
    teams = HOLD_TEAMS if x["action"] == "hold" else int(x.get("teams") or ACTION_TEAMS)
    return {"kind": k, "cut": teams * 12}


def our_claim(v, claim, rank_then):
    """Bizim o günkü görüşümüz aynı ölçüye: ROS (en olası kademe; dönem varsa dönem kademesi de) sıra aralığının ortası sınırın
    içinde mi; up / down için ROS kademesi o günkü sıranın kademesinden iyi / kötü mü. Görüş yoksa None."""
    if not v or not (v.get("ros") or v.get("tier")):
        return None
    t = v.get("ros") or v.get("tier")
    b = tiers.bounds(t, v.get("rv"))
    if not b:
        return None
    mid = (b[0] + min(b[1], 250)) / 2
    if claim["kind"] in ("in", "out"):
        inside = mid <= claim["cut"]
        return inside if claim["kind"] == "in" else not inside
    if not rank_then:
        return None
    i, j = tiers.idx(t, v.get("rv")), tiers.ORDER.index(tiers.band(rank_then))
    return i < j if claim["kind"] == "up" else i > j


def our_view_on(VS, player, day):
    """Bizim o gün geçerli görüşümüz (player_state + history; o gün ya da en çok 7 gün önce yazılmış, en yenisi)."""
    ok = [x for x in VS.get(player) or [] if (x.get("at") or "")[:10] <= day and (x.get("at") or "")[:10] >= (dt.date.fromisoformat(day) - dt.timedelta(days=7)).isoformat()]
    return max(ok, key=lambda x: x.get("at") or "") if ok else None


def action_eval(rows, by, through, VS, R=None):
    """OD20: her ölçülebilir eylem için sonraki 3 haftanın maç başı sırası → kaynak haklı mı, biz haklı mıyız.
    Dönen: {"rows": [...], "by_source": {kaynak: {n, measured, them, us, both, split_them, split_us}}}."""
    R = R if R is not None else {}
    out, summ = [], {}
    for x in takestore.load_experts():
        if x.get("source") not in ACTION_SOURCES:
            continue
        cl = action_claim(x)
        if not cl:
            continue
        d0 = x["date"]
        start = (dt.date.fromisoformat(d0) + dt.timedelta(days=1)).isoformat()
        end = min(through, (dt.date.fromisoformat(d0) + dt.timedelta(days=ACTION_DAYS)).isoformat())
        o = summ.setdefault(x["source"], {"n": 0, "measured": 0, "final": 0, "them": 0, "us": 0, "both_views": 0, "split": 0, "split_them": 0, "split_us": 0})
        o["n"] += 1
        row = {"source": x["source"], "player": x["player"], "date": d0, "action": x["action"], "teams": x.get("teams"), **cl}
        lo = (dt.date.fromisoformat(d0) - dt.timedelta(days=1)).isoformat()
        if ("then", lo) not in R:
            R[("then", lo)] = ranks(rows, "0000", lo)
        row["rank_then"] = (R[("then", lo)].get(x["player"]) or {}).get("rank")
        gp = sum(1 for r in by.get(x["player"], []) if start <= r["date"] <= end) if end >= start else 0
        row.update(gp=gp, status="waiting")
        if gp >= MIN_GP:
            if (start, end) not in R:
                R[(start, end)] = window_ranks(rows, start, end)
            q = R[(start, end)].get(x["player"])
            if q:
                rk = q["rank"]
                k = cl["kind"]
                ok = rk <= cl["cut"] if k == "in" else rk > cl["cut"] if k == "out" else \
                    (row["rank_then"] and (rk < row["rank_then"] if k == "up" else rk > row["rank_then"]))
                row.update(rank=rk, them=bool(ok), status="final" if end >= (dt.date.fromisoformat(d0) + dt.timedelta(days=ACTION_DAYS)).isoformat() else "provisional")
                o["measured"] += 1
                o["final"] += row["status"] == "final"
                o["them"] += row["them"]
                mine = our_claim(our_view_on(VS, x["player"], d0), cl, row["rank_then"])
                if mine is not None:
                    row["us_agree"] = mine           # bizim görüşümüz aynı hükmü mü veriyordu
                    row["us"] = mine == row["them"]  # biz haklı mıydık (hüküm ile sonucun uyumu)
                    o["both_views"] += 1
                    o["us"] += row["us"]
                    if not mine:                     # ayrışma: kaynak X dedi, biz tersini
                        o["split"] += 1
                        o["split_them"] += row["them"]
                        o["split_us"] += not row["them"]
        out.append(row)
    return {"rows": out, "by_source": summ, "days": ACTION_DAYS}


def main():
    log = takestore.load_takes()
    rows = [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if r.get("played")]
    if not rows:
        return
    through = max(r["date"] for r in rows)
    by = {}
    for r in rows:
        by.setdefault(r["name"], []).append(r)
    for v in by.values():
        v.sort(key=lambda r: r["date"])
    car = load(CAR, {})
    calls = calls_from_log(log, versions_of(load(STATE, {}).get("players")), by)
    calls.update(expert_calls())
    old = takestore.load_evals()
    new_evals = []
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    R, RA, RW = {}, {}, {}

    def asof(d0):
        lo = (dt.date.fromisoformat(d0) - dt.timedelta(days=1)).isoformat()
        if lo not in R:
            R[lo], RA[lo] = ranks(rows, "0000", lo), adjusted(rows, car, "0000", lo)
        return R[lo], RA[lo]

    for cid, c in calls.items():
        c["evals"] = list(old.get(cid) or [])
        d0 = c["at"][:10]
        r0, ra0 = asof(d0)
        c["rank_then"] = (r0.get(c["player"]) or {}).get("rank") or c.get("rank_now")
        c["adjusted_then"] = (ra0.get(c["player"]) or {}).get("rank")
        start, end, note = window_of(c, by, through)
        e = {"call": cid, "evaluated_at": now, "through": through, "window": note}
        rr = rng(c.get("tier"), c["rv"])
        rkey = None
        if (c["rv"] or 0) >= tiers.V11:          # K195: a v11 view is measured against its range, not a single tier
            rkey = "now_range" if c.get("now_range") and c.get("window_end") else "ros_range"
            rr = tiers.range_bounds(c, rkey) or rr
            if rr:
                e.update(range=c.get(rkey) or [c.get("ros")] * 2, range_kind=rkey.split("_")[0])
        if not start or end < start:
            e.update(status="waiting", gp=0)
        else:
            gp = sum(1 for r in by.get(c["player"], []) if start <= r["date"] <= end)
            e.update(start=start, end=end, gp=gp)
            q = None
            if gp >= MIN_GP:
                W = RW.setdefault((start, end), window_ranks(rows, start, end))
                q = W.get(c["player"])     # K759: None = under the window's games threshold (window_ranks) — waiting, never a crash of the whole run
            if q is None:
                e["status"] = "waiting"
            else:
                closed = end < through
                e["status"] = "final" if gp >= FINAL_GP or closed else "provisional"
                e["rank"] = q["rank"]
                e["tier_actual"] = band(q["rank"], c["rv"])
                ub = rng(c.get("upside"), c["rv"]) if c.get("upside") else None
                if ub:
                    e["upside_reached"] = q["rank"] <= ub[1]
                if rkey:
                    e["off"] = tiers.off_tiers(q["rank"], c, rkey)
                    up = [s for s in c.get("scenarios") or [] if (s or {}).get("dir") == "up" and tiers.is_tier(s.get("tier"))]
                    if up:
                        e["up_reached"] = any(q["rank"] <= tiers.bounds(s["tier"], tiers.V11)[1] for s in up)
                    if rkey == "now_range" and closed:      # the short-term period is over: also how the rest-of-season range holds so far
                        W2 = RW.setdefault((start, through), window_ranks(rows, start, through))
                        q2 = W2.get(c["player"])
                        rb = tiers.range_bounds(c, "ros_range")
                        if q2 and rb:
                            e["ros"] = {"rank": q2["rank"], "dist": dist(q2["rank"], rb), "off": tiers.off_tiers(q2["rank"], c, "ros_range")}
                if rr:
                    dc = dist(q["rank"], rr)
                    e.update(dist=dc, grade=grade(dc))
                    for k, base in (("naive", c["rank_then"]), ("adjusted", c["adjusted_then"])):
                        if base:
                            bt = band(base, c["rv"])
                            db = dist(q["rank"], rng(bt, c["rv"]))
                            e[k] = {"tier": bt, "dist": db, "grade": grade(db), "vs": "better" if dc < db else "worse" if dc > db else "same"}
                    e["miss_dir"] = 0 if dc == 0 else (1 if q["rank"] > rr[1] else -1)   # 1 = played worse than called (too optimistic)
                    e["one_sided"] = rr[1] > 300   # K855: alt ucu 150+ olan bantta iyimser hata olamaz; iyimser / kötümser sayımı iki uçlu bantlarda
                    if c.get("tag") == "Fade" and c.get("rank_now"):
                        e["fade_fell"] = q["rank"] > c["rank_now"]
                e["verdict"] = verdict(c, e)
        last = c["evals"][-1] if c["evals"] else {}
        # store a line only when the result moves (status, or games / rank once measured): a waiting call does not add a line a day
        if not last or last.get("status") != e["status"] or (e["status"] != "waiting" and (last.get("gp"), last.get("rank")) != (e.get("gp"), e.get("rank"))):
            c["evals"].append(e)
            new_evals.append(e)
        c["latest"] = e            # always the fresh measurement (evaluated_at = this run)
    takestore.append_evals(new_evals)

    mine = {k: c for k, c in calls.items() if c["source"] == "claude"}
    old_v = {k: c for k, c in mine.items() if (c["rv"] or 0) < tiers.V11}
    summ = {"by_rv": summarize(mine, lambda c: str(c["rv"] or 1)), "by_tag": summarize(old_v, lambda c: c.get("tag") or "-"),
            "by_label": summarize({k: c for k, c in mine.items() if k not in old_v}, lambda c: (tiers.label_parts(c.get("label")) or ["-"])[-1]),   # OD33: "CORE · SELL HIGH" → SELL HIGH grubunda
            "by_source": summarize(calls, lambda c: c["source"]), "head_to_head": head_to_head(calls)}
    try:   # OD20: dış kaynakların eylemleri (BBM gece, Dan X) — hata hattı durdurmaz
        summ["actions"] = action_eval(rows, by, through, versions_of(load(STATE, {}).get("players")))
    except Exception as ex:   # noqa: BLE001
        summ["actions"] = {"error": str(ex)}
    lint = load(LINT, {})
    sugg = suggestions(mine, summ, lint)
    json.dump({"updated": now, "through": through, "summary": summ, "suggestions": sugg, "new_evals": len(new_evals)},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_md(mine, summ, sugg, through)
    sc = [c for c in mine.values() if c["latest"].get("grade")]
    print("değerlendirme:", len(mine), "çağrı +", len(calls) - len(mine), "dış kaynak ·", len(sc), "ölçüldü ·",
          sum(1 for c in sc if c["latest"]["status"] == "final"), "kesin ·", len(new_evals), "yeni satır")
    return calls


def head_to_head(calls):
    """Same player, both measured, calls made within 7 days of each other: whose tier was closer? {source: {better, same, worse, n}}
    against Claude (the newest Claude call before or near the other source's call)."""
    mine = {}
    for c in calls.values():
        if c["source"] == "claude" and c["latest"].get("grade"):
            mine.setdefault(c["player"], []).append(c)
    out = {}
    for c in calls.values():
        if c["source"] == "claude" or not c["latest"].get("grade"):
            continue
        near = [m for m in mine.get(c["player"], []) if abs((dt.date.fromisoformat(m["at"][:10]) - dt.date.fromisoformat(c["at"][:10])).days) <= 7]
        if not near:
            continue
        m = min(near, key=lambda m: abs((dt.date.fromisoformat(m["at"][:10]) - dt.date.fromisoformat(c["at"][:10])).days))
        o = out.setdefault(c["source"], {"n": 0, "claude_better": 0, "same": 0, "claude_worse": 0, "examples": []})
        o["n"] += 1
        a, b = m["latest"]["dist"], c["latest"]["dist"]
        o["claude_better" if a < b else "claude_worse" if a > b else "same"] += 1
        if a != b and len(o["examples"]) < 8:
            o["examples"].append({"player": c["player"], "claude": m["tier"], "them": c["tier"], "actual": m["latest"].get("tier_actual")})
    return out


def verdict(c, e):
    if "rank" not in e:
        return ""
    s = f"Played like #{e['rank']} ({e['tier_actual']}) over {e['gp']} games, {e['window']}."
    if e.get("range") and "grade" in e:          # v11: the range, inside or how many tiers off
        k = e.get("range_kind") or "ros"
        rt = tiers.range_text(c, k + "_range") or c.get("ros") or ""
        o = e.get("off") or 0
        s = (f"Called {'ROS' if k == 'ros' else 'now'} {rt}{' (' + c['label'] + ')' if c.get('label') else ''}. " + s
             + (" Inside the range." if not o else f" {abs(o)} tier{'s' if abs(o) > 1 else ''} {'below' if o > 0 else 'above'} the range."))
        nb = e.get("adjusted") or e.get("naive")
        if nb:
            s += {"better": f" Closer than the no-AI guess ({nb['tier']}).", "worse": f" The no-AI guess ({nb['tier']}) was closer.",
                  "same": " Same as the no-AI guess."}[nb["vs"]]
        if "up_reached" in e:
            s += f" Upside scenario {'reached' if e['up_reached'] else 'not reached'}."
        return s
    if c.get("tier") and "grade" in e:
        s = f"Called {c['tier']}. " + s
        nb = e.get("adjusted") or e.get("naive")
        if nb:
            s += {"better": f" Closer than the no-AI guess ({nb['tier']}).", "worse": f" The no-AI guess ({nb['tier']}) was closer.",
                  "same": " Same as the no-AI guess."}[nb["vs"]]
    if "upside_reached" in e:
        s += f" Upside {c['upside']} {'reached' if e['upside_reached'] else 'not reached'}."
    return s


def summarize(calls, keyf):
    out = {}
    for c in calls.values():
        k = keyf(c)
        o = out.setdefault(k, {"calls": 0, "measured": 0, "final": 0, "grade_sum": 0, "hit": 0, "optimistic": 0, "pessimistic": 0, "pessimistic_one_sided": 0,
                               "vs_naive": {"better": 0, "same": 0, "worse": 0}, "vs_adjusted": {"better": 0, "same": 0, "worse": 0},
                               "first": c["at"], "last": c["at"]})
        o["calls"] += 1
        o["first"], o["last"] = min(o["first"], c["at"]), max(o["last"], c["at"])
        e = c["latest"]
        if e.get("grade"):
            o["measured"] += 1
            o["final"] += e["status"] == "final"
            o["grade_sum"] += e["grade"]
            o["hit"] += e["dist"] == 0
            if e.get("one_sided"):           # K855: tek uçlu bant (alt ucu 150+) ayrı sayılır
                o["pessimistic_one_sided"] += e.get("miss_dir") == -1
            else:
                o["optimistic"] += e.get("miss_dir") == 1
                o["pessimistic"] += e.get("miss_dir") == -1
            for b in ("naive", "adjusted"):
                if e.get(b):
                    o["vs_" + b][e[b]["vs"]] += 1
    for o in out.values():
        o["grade"] = round(o["grade_sum"] / o["measured"], 2) if o["measured"] else None
        o["hit_pct"] = round(100 * o["hit"] / o["measured"]) if o["measured"] else None
    return out


def suggestions(calls, summ, lint):
    """Deterministic improvement hints for the dashboard (the weekly improvement round adds its own, written ones)."""
    S = []
    for tag, o in list(summ["by_tag"].items()) + [(k, o) for k, o in (summ.get("by_label") or {}).items() if k != "-"]:
        m = o["measured"]
        if m >= 5:
            if o["optimistic"] / m >= .5:
                S.append({"id": f"opt:{tag}", "severity": "high", "text": f"{tag} calls are too optimistic: {o['optimistic']} of {m} measured played below the tier.",
                          "action": f"Lower the default tier for {tag} by one unless the take names the reason."})
            if o["pessimistic"] / m >= .5:
                S.append({"id": f"pes:{tag}", "severity": "mid", "text": f"{tag} calls are too cautious: {o['pessimistic']} of {m} played above the tier.",
                          "action": f"Check whether {tag} tiers lean on old seasons too much."})
            va = o["vs_adjusted"]
            if va["worse"] > va["better"] + 2:
                S.append({"id": f"adj:{tag}", "severity": "high", "text": f"On {tag}, the luck-adjusted rank alone beat our tier {va['worse']} times vs {va['better']}.",
                          "action": "Stay on the adjusted rank's tier unless there is a named role change; say it in the take."})
    al = sum(o["measured"] for o in summ["by_rv"].values())
    if al == 0:
        S.append({"id": "wait", "severity": "info", "text": "No call has 4+ games in its window yet; accuracy numbers start about a week after a take.",
                  "action": "Nothing to do; ratings and lint still guide the rules meanwhile."})
    codes = {}
    for t in (lint.get("takes") or []):
        for it in t.get("issues") or []:
            code = it[1]
            if (t.get("at") or "") >= (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)).strftime("%Y-%m-%d"):
                codes[code] = codes.get(code, 0) + 1
    for code, n in sorted(codes.items(), key=lambda x: -x[1])[:3]:
        if n >= 5:
            S.append({"id": f"lint:{code}", "severity": "mid", "text": f"Lint '{code}' fired {n} times in the last 7 days.",
                      "action": "Add a worked example of the right sentence to the rules, or make the check an error."})
    return S


def write_md(calls, summ, sugg, through):
    os.makedirs(os.path.dirname(MD), exist_ok=True)
    L = [f"# Claude görüş karnesi: {through}", "", "Otomatik (collectors/take_eval.py). Panel: Take Tracker → Overview / Takes.", "",
         "| Kural | Çağrı | Ölçülen | Kesin | Ort. not | Kademede | Naive'e göre (iyi/aynı/kötü) | Adjusted'a göre |", "|---|---|---|---|---|---|---|---|"]
    for k, o in sorted(summ["by_rv"].items(), key=lambda x: int(x[0])):
        L.append(f"| v{k} | {o['calls']} | {o['measured']} | {o['final']} | {o['grade'] or '–'} | {str(o['hit_pct']) + '%' if o['hit_pct'] is not None else '–'} | "
                 f"{o['vs_naive']['better']}/{o['vs_naive']['same']}/{o['vs_naive']['worse']} | {o['vs_adjusted']['better']}/{o['vs_adjusted']['same']}/{o['vs_adjusted']['worse']} |")
    L += ["", "## Öneriler (otomatik)", ""] + [f"- **{s['severity']}** {s['text']} → {s['action']}" for s in sugg]
    act = (summ.get("actions") or {}).get("by_source") or {}
    if act:
        L += ["", f"## Dış kaynak eylemleri (OD20; sonraki {ACTION_DAYS} gün)", "",
              "droppable → ilk N×12 dışında · add / must / maybe → içinde · hold → ilk 168 · buy low / sell high → o günkü sıranın üstü / altı.",
              "Ayrışma = bizim aynı günkü görüşümüz tersini diyordu.", "",
              "| Kaynak | Eylem | Ölçülen | Kaynak haklı | Bizim görüş var | Biz haklı | Ayrışma | Ayrışmada kaynak / biz |", "|---|---|---|---|---|---|---|---|"]
        for k, o in sorted(act.items()):
            L.append(f"| {k} | {o['n']} | {o['measured']} | {o['them']} | {o['both_views']} | {o['us']} | {o['split']} | {o['split_them']} / {o['split_us']} |")
    worst = sorted([c for c in calls.values() if c["latest"].get("grade")], key=lambda c: c["latest"]["grade"])[:5]
    if worst:
        L += ["", "## En uzak 5 çağrı", ""] + [f"- {c['player']} (v{c['rv']}, {c.get('label') or c['tag']} · {tiers.range_text(c) if (c['rv'] or 0) >= tiers.V11 else c['tier']}): {c['latest']['verdict']}" for c in worst]
    open(MD, "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:   # never stop the pipeline
        import traceback
        traceback.print_exc()
        print("değerlendirme atlandı:", ex)
