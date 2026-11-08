"""Panel (Take Tracker) dışa aktarımı (yapay zekâ yok).

  1. advice.json → data/nba/<sezon>/takes/YYYY-MM.jsonl: yeni ya da yeniden yazılan yorumlar eklenir (lib/takestore.py; advice.json
     oyuncu başına 5 tutar, arşivde hepsi kalır), yazıldığı andaki görüşle (etiket, kademe, dönem, upside, görüşün `at`'i).
  2. take_eval.py: bütün çağrılar (bizim + dış kaynaklar) yeniden ölçülür → evals/YYYY-MM.jsonl, take_summary.json.
  3. reports/take_export.json (repoya girmez, .gitignore): son 60 günün yorumları + değerlendirme geçmişi + lint (reports/lint.json,
     iki eksen: ifade / mantık) + kural sürümleri + kapsam + öneriler + laboratuvar + dış kaynaklar + maliyet.
İlk çalıştırmada eski take_log.json'u taşır. Hata olursa hattı durdurmaz."""
import datetime as dt, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "collectors"))
import takestore  # noqa: E402
import tiers  # noqa: E402
from seasons import NBA_SEASON, BOX, RAW, LEAGUE  # noqa: E402
from events import ranks, load, KEYS  # noqa: E402

ADV = os.path.join(NBA_SEASON, "advice.json")
STATE = os.path.join(NBA_SEASON, "player_state.json")
LOG = os.path.join(NBA_SEASON, "take_log.json")          # eski tek dosya; ilk çalıştırmada takes/*.jsonl'e taşınır, sonra silinir
RUNS = os.path.join(NBA_SEASON, "take_runs.json")
OUT = os.path.join(ROOT, "reports", "take_export.json")
EVALS = os.path.join(NBA_SEASON, "take_summary.json")
LINT = os.path.join(ROOT, "reports", "lint.json")
SUGG = os.path.join(ROOT, "reports", "oneriler.json")          # written suggestions from the improvement round (status open / applied / rejected)
LAB_RES = os.path.join(NBA_SEASON, "lab", "results.json")
ARCH = os.path.join(NBA_SEASON, "player_state_archive.json")
RULES = os.path.join(ROOT, "docs", "claude_yorum.md")
CAND = os.path.join(ROOT, "docs", "claude_yorum_aday.md")
DAYS = 60


def merge(log, adv):
    """Add / refresh takes from one advice.json version (same id rewritten → newest text, first `at` kept as `first_at`)."""
    tn = {x["id"]: x["text"] for v in (adv.get("teams") or {}).values() for x in v if x.get("id")}
    for n, L in (adv.get("players") or {}).items():
        for x in L:
            k = x.get("id")
            if not k:
                continue
            old = log.get(k)
            e = {"id": k, "player": n, "kind": x.get("kind", ""), "date": x.get("date", ""), "at": x.get("at", ""),
                 "text": x.get("text", ""), **({"rv": x["rv"]} if x.get("rv") else {}), **({"team_text": tn[x["group"]]} if x.get("group") in tn else {})}
            if old:
                e["first_at"] = old.get("first_at") or old.get("at")
                if old.get("view") and not x.get("at", "") > old.get("at", ""):
                    e["view"] = old["view"]
            log[k] = {**(old or {}), **e}


def backfill(log):
    shas = subprocess.run(["git", "-C", ROOT, "log", "--format=%H", "--reverse", "--", os.path.relpath(ADV, ROOT)],
                          capture_output=True, text=True).stdout.split()
    for h in shas:
        r = subprocess.run(["git", "-C", ROOT, "show", f"{h}:{os.path.relpath(ADV, ROOT)}"], capture_output=True, text=True)
        try:
            merge(log, json.loads(r.stdout))
        except Exception:
            pass


VIEW_KEYS = ("tag", "tier", "role", "window", "window_end", "ros", "upside", "upside_p", "rank_now", "changes", "rv", "at",
             "ros_range", "now_range", "scenarios", "return")     # K195 (8 Kas): + the v11 fields (ranges, scenarios, return date)


def view_at(st, at, gp=0, name=None):
    """The view the take was written with: the newest of (current + history) not later than the take (+2 h).
    v11: the action label (lib/tiers.label, from the view + games played before it) is frozen with it."""
    if not st:
        return None
    lim = (dt.datetime.fromisoformat(at.replace("Z", "+00:00")) + dt.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ") if at else "9"
    vs = sorted([st] + list(st.get("history") or []), key=lambda v: v.get("at", ""))
    ok = [v for v in vs if v.get("at", "") <= lim]
    v = ok[-1] if ok else None
    # 6 Kas: arşivde ROS / rol / upside ihtimali / dönem sonu da tutulur (görüş geçmişi ve karne ROS'u da ölçebilsin)
    if not v:
        return None
    out = {k: v.get(k) for k in VIEW_KEYS if v.get(k) not in (None, [], "")}
    lb = label_of(out, gp, name)
    return {**out, "label": lb} if lb else out


_AGE = {}


def age_of(name):
    """OD27 (8 Kas gece): player age (player_history "age", ESPN roster) for the label's young (≤ 24) STASH rule; None if unknown."""
    if not _AGE:
        _AGE.update({n: p.get("age") for n, p in ((load(os.path.join(ROOT, "data", "nba", "player_history.json"), {}) or {}).get("players") or {}).items()})
        _AGE.setdefault("", None)
    return _AGE.get(name) if name else None


def label_of(v, gp=0, name=None):
    """v11 action label of a view: the stored one, else lib/tiers.label (rank_now counts only with 8+ games; `name` → age, OD27)."""
    if not v or (v.get("rv") or 0) < tiers.V11:
        return None
    if v.get("label"):
        return v["label"]
    try:
        return tiers.label(v, v.get("rank_now"), gp, age=age_of(name))
    except Exception:
        return None


_GP = {}


def games_before(player, d0):
    """Games the player played before day d0 (box score; loaded once)."""
    if not _GP:
        _GP["_"] = 1
        for l in open(BOX, encoding="utf-8") if os.path.exists(BOX) else []:
            try:
                r = json.loads(l)
            except ValueError:
                continue
            if r.get("played"):
                _GP.setdefault(r["name"], []).append(r["date"])
    return sum(1 for d in _GP.get(player) or [] if d < d0)


def rules_info():
    """Active rules version + its history (docs/claude_yorum.md) + the candidate waiting in the lab (docs/claude_yorum_aday.md)."""
    def ver(p):
        try:
            m = re.search(r"Kural sürümü:\s*(\d+)", open(p, encoding="utf-8").read())
            return int(m.group(1)) if m else None
        except Exception:
            return None
    hist = []
    try:
        t = open(RULES, encoding="utf-8").read()
        sec = t.split("## Sürüm geçmişi", 1)[1].split("\n## ", 1)[0]
        for m in re.finditer(r"^- v(\d+) \(([^)]*)\):\s*(.+)$", sec, re.M):
            hist.append({"v": int(m.group(1)), "at": m.group(2), "text": m.group(3)[:400]})
    except Exception:
        pass
    return {"active": ver(RULES), "candidate": ver(CAND) if os.path.exists(CAND) else None, "history": hist}


def sync_store():
    """advice.json → takes/*.jsonl: append the takes that are new or rewritten (append-only store, lib/takestore.py).
    The view a take was written with is frozen at its first write. One-off: migrate the old take_log.json."""
    have = takestore.load_takes()
    if not have and os.path.exists(LOG):
        old = load(LOG, {}).get("takes") or {}
        takestore.append_takes(sorted(old.values(), key=lambda x: x.get("first_at") or x.get("at") or ""))
        have = takestore.load_takes()
        print("take_log.json → takes/*.jsonl:", len(have), "yorum taşındı")
    if not have and "--backfill" in sys.argv:
        log = {}
        backfill(log)
        takestore.append_takes(sorted(log.values(), key=lambda x: x.get("at") or ""))
        have = takestore.load_takes()
    cur = {}
    merge(cur, load(ADV, {}))
    st = load(STATE, {}).get("players") or {}
    notes = load(os.path.join(NBA_SEASON, "player_notes.json"), {}).get("players") or {}
    new = []
    for k, e in cur.items():
        o = have.get(k)
        if o and o.get("text") == e.get("text") and o.get("at") == e.get("at"):
            continue
        e["view"] = (o or {}).get("view") if o and not e.get("at", "") > o.get("at", "") else \
            view_at(st.get(e["player"]), e.get("at", ""), games_before(e["player"], (e.get("date") or e.get("at", ""))[:10]), e["player"])
        nt = notes.get(e["player"]) or {}
        if nt.get("question") and not (o or {}).get("question"):    # the player's question when the take was written (notes get overwritten)
            e["question"] = nt["question"]
        new.append({k2: v for k2, v in e.items() if v not in (None, "")})
    takestore.append_takes(new)
    # what each new take was based on: the event's ctx (events.json is overwritten every run, so freeze it now) + team injuries
    ev = load(os.path.join(NBA_SEASON, "events.json"), {})
    E = {e["id"]: e for e in ev.get("events") or []}
    have_in = takestore.load_inputs()
    ins = []
    for t in new:
        e = E.get(t["id"])
        if e and t["id"] not in have_in:
            ins.append({"id": t["id"], "at": t.get("at"), "player": t["player"], "why": e.get("why"), "line": e.get("line"), "game": e.get("game"),
                        "ctx": e.get("ctx"), "team_injuries": ((ev.get("teams") or {}).get(e.get("team")) or {}).get("injuries")})
    # events.json may already have been regenerated (hat ran in between, rebase): look back through its recent git versions
    left = [t for t in new if t["id"] not in have_in and t["id"] not in {x["id"] for x in ins}]
    if left:
        rel = os.path.relpath(os.path.join(NBA_SEASON, "events.json"), ROOT)
        shas = subprocess.run(["git", "-C", ROOT, "log", "--format=%H", "-15", "--", rel], capture_output=True, text=True).stdout.split()
        for h in shas:
            if not left:
                break
            try:
                ev2 = json.loads(subprocess.run(["git", "-C", ROOT, "show", f"{h}:{rel}"], capture_output=True, text=True).stdout)
            except ValueError:
                continue
            E2 = {e["id"]: e for e in ev2.get("events") or []}
            for t in [t for t in left if t["id"] in E2]:
                e = E2[t["id"]]
                ins.append({"id": t["id"], "at": t.get("at"), "player": t["player"], "why": e.get("why"), "line": e.get("line"), "game": e.get("game"), "ctx": e.get("ctx"),
                            "team_injuries": ((ev2.get("teams") or {}).get(e.get("team")) or {}).get("injuries")})
            left = [t for t in left if t["id"] not in E2]
    takestore.append_inputs(ins)
    # the player's file: a new version whenever it changed
    last = {p: v[-1]["notes"] for p, v in takestore.load_notes().items()}
    nv = [{"player": p, "at": n.get("at") or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "notes": n}
          for p, n in notes.items() if last.get(p) != n]
    takestore.append_notes(nv)
    return len(new)


def main():
    n_new = sync_store()
    calls = {}
    try:
        import take_eval
        calls = take_eval.main() or {}       # re-measures every call (Claude's and the outside sources'), appends to evals/
    except Exception as ex:
        print("değerlendirme atlandı:", ex)
    log = takestore.load_takes()
    for t in log.values():
        v = t.get("view") or {}
        rv = v.get("rv") or t.get("rv") or 0
        t["call"] = f"{t['player']}|{v['at']}" if v.get("at") else f"{t['player']}|{v.get('tag')}|{v.get('tier')}|{v.get('window')}|{rv}"
    ev = load(EVALS, {})
    st = load(STATE, {}).get("players") or {}

    rows = [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if r.get("played")]
    last = max((r["date"] for r in rows), default="")
    lo = (dt.date.fromisoformat(last) - dt.timedelta(days=DAYS)).isoformat() if last else ""
    by = {}
    for r in rows:
        by.setdefault(r["name"], []).append(r)
    lg = load(os.path.join(LEAGUE, "rosters.json"), {})
    owner = {n: t for t, pl in (lg.get("teams") or {}).items() for n in pl}
    for t, pl in (lg.get("il") or {}).items():
        for n in pl:
            owner[n] = t
    ros = load(os.path.join(RAW, "espn_rosters.json"), {})
    lint = {(x.get("id"), x.get("player")): x.get("issues") or [] for x in (load(LINT, {}).get("takes") or [])}   # [level, code, msg, axis]
    INP, NV = takestore.load_inputs(), takestore.load_notes()
    VS = {n: [v] + list(v.get("history") or []) for n, v in st.items()}
    gp_to = lambda p, d: sum(1 for r in by.get(p, []) if r["date"] < d)
    lim2 = lambda at: (dt.datetime.fromisoformat(at.replace("Z", "+00:00")) + dt.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ") if at else "9"
    takes = []
    for e in sorted(log.values(), key=lambda x: x.get("at", ""), reverse=True):
        if (e.get("date") or e.get("at", "")[:10]) < lo:
            continue
        d0 = e.get("date") or e.get("at", "")[:10]
        g = [r for r in by.get(e["player"], []) if r["date"] > d0]
        since = {"gp": len(g), "min": round(sum(r["min"] for r in g) / len(g), 1) if g else None,
                 **({k: round(sum(r[k] for r in g) / len(g), 1) for k in ("pts", "reb", "ast", "stl", "blk", "tpm", "tov")} if g else {}),
                 "games": [[r["date"][5:], r["opp"], int(r["min"]), int(r["pts"]), int(r["reb"]), int(r["ast"])] for r in g[-8:]]}
        c = calls.get(e.get("call") or "") or {}
        inp = INP.get(e["id"]) or {}
        nvs = [v for v in NV.get(e["player"], []) if v["at"] <= lim2(e.get("at"))]
        vw = tiers.fill_v11(e.get("view") or None, VS.get(e["player"]))       # K195: v11 views frozen before the ranges were archived
        if vw and (vw.get("rv") or 0) >= tiers.V11 and not vw.get("label"):
            lb = label_of(vw, gp_to(e["player"], d0), e["player"])
            vw = {**vw, "label": lb} if lb else vw
        takes.append({**{k: e.get(k) for k in ("id", "player", "kind", "date", "at", "first_at", "text", "team_text", "rv", "call")},
                      "nba": (ros.get(e["player"]) or {}).get("team", ""), "owner": owner.get(e["player"], "FA"),
                      "view": vw or None, "since": since, "lint": lint.get((e.get("id"), e["player"]), []),
                      "eval": c.get("latest"), "evals": c.get("evals") or [], "rank_then": c.get("rank_then"), "adjusted_then": c.get("adjusted_then"),
                      "inputs": slim(inp) if inp else None, "notes": (nvs[-1]["notes"] if nvs else None),
                      "notes_at": (nvs[-1]["at"] if nvs else None), "notes_versions": len(NV.get(e["player"], []))})
    # coverage: how many saved views are on the active rules
    ri = rules_info()
    cov = {"views": len(st), "archived": len((load(ARCH, {}).get("players") or {})), "by_rv": {}}
    for v in st.values():
        k = str(v.get("rv") or 1)
        cov["by_rv"][k] = cov["by_rv"].get(k, 0) + 1
    cov["on_active"] = sum(1 for v in st.values() if (v.get("rv") or 1) >= (ri["active"] or 0))
    lint_rv = {}
    for x in (load(LINT, {}).get("takes") or []):
        o = lint_rv.setdefault(str(x.get("rv") or 1), {"takes": 0, "errors": 0, "warnings": 0, "codes": {},
                                                       "style": {"errors": 0, "warnings": 0}, "logic": {"errors": 0, "warnings": 0}})
        o["takes"] += 1
        for it in x.get("issues") or []:
            lv, code, ax = it[0], it[1], (it[3] if len(it) > 3 else "style")
            k = "errors" if lv == "HATA" else "warnings"
            o[k] += 1
            o[ax][k] += 1
            o["codes"][code] = o["codes"].get(code, 0) + 1
    llm = load(SUGG, {}).get("items") or []
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "through": last, "takes": takes,
               "rules": ri, "coverage": cov, "summary": ev.get("summary") or {}, "lint_by_rv": lint_rv,
               "suggestions": (ev.get("suggestions") or []) + [dict(x, source=x.get("source") or "claude") for x in llm],
               "lab": load(LAB_RES, {}).get("runs") or [],
               "sources": sources_view(calls, st, by),
               "team_advice": load(os.path.join(ROOT, "reports", "team_advice.json"), {}),
               "players": players_view(st, owner, ros, takes, by),
               "runs": (load(RUNS, {}).get("runs") or [])[-120:]}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("yorum dışa aktarım:", len(log), "yorum arşivde ·", n_new, "yeni ·", len(takes), "son", DAYS, "gün")


def players_view(st, owner, ros, takes, by=None):
    """Every covered player's current state: view + the full player file (Serhat 4 Kas: "oyuncuların status notları da görünsün").
    v11 (K195): + the action label (lib/tiers.label with the games played so far)."""
    notes = load(os.path.join(NBA_SEASON, "player_notes.json"), {}).get("players") or {}
    tk = {}
    for t in takes:
        tk.setdefault(t["player"], []).append(t["id"])
    nl = {}
    d = os.path.join(NBA_SEASON, "news_log")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        for l in open(os.path.join(d, f), encoding="utf-8"):
            try:
                x = json.loads(l); nl.setdefault(x["player"], []).append([x["at"][:10], x["t"], x.get("url", "")])
            except ValueError:
                pass
    pj = load(os.path.join(NBA_SEASON, "proj_week.json"), {}).get("players") or {}   # F32: the week projection, its weights and why
    by = by or {}

    def cur(v, n):
        lb = label_of(v, len(by.get(n) or []), n)
        return {**v, "label": lb} if lb else v
    return {n: {"view": cur(v, n), "notes": notes.get(n), "owner": owner.get(n, "FA"), "nba": (ros.get(n) or {}).get("team", ""), "takes": tk.get(n, []),
                "news": (nl.get(n) or [])[-15:][::-1], "proj": pj.get(n)}
            for n, v in st.items()}


def slim(inp):
    """The parts of a take's input worth showing on the dashboard (what Claude saw when it wrote)."""
    c = inp.get("ctx") or {}
    keep = ("team", "gp", "starts", "season", "last3", "rank", "shooting", "usage36", "last_season", "career", "seasons", "minutes",
            "with_without", "news", "injury", "view", "facts")
    return {"why": inp.get("why"), "line": inp.get("line"), "ctx": {k: c.get(k) for k in keep if c.get(k) not in (None, [], {})},
            "team_injuries": [i for i in inp.get("team_injuries") or [] if i.get("status") in ("Out", "Suspension", "Day-To-Day")]}


def sources_view(calls, st, by):
    """Players where an outside source has a stance: our current view next to each source's latest one (agree / differ)."""
    latest = {}
    for c in calls.values():
        if c.get("source", "claude") == "claude":
            continue
        k = (c["player"], c["source"])
        if k not in latest or c["at"] > latest[k]["at"]:
            latest[k] = c
    rows = {}
    for (p, src), c in latest.items():
        sv = st.get(p) or {}
        ours = {k: sv.get(k) for k in ("tag", "tier", "window", "rv", "role", "ros", "ros_range", "now_range", "window_end", "scenarios", "return")
                if sv.get(k) not in (None, [], "")}
        lb = label_of(ours, len(by.get(p) or []), p)
        r = rows.setdefault(p, {"player": p, "ours": {**ours, **({"label": lb} if lb else {})}, "them": {}})
        r["them"][src] = {"tag": c.get("tag"), "tier": c.get("tier"), "window": c.get("window"), "date": c["at"][:10], "note": c.get("note"),
                          "eval": c.get("latest")}
    return sorted(rows.values(), key=lambda r: r["player"])


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print("yorum dışa aktarım atlandı:", ex)
