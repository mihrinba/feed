"""Yorum görevi için: çok olaylı gecelerde events.json'u parçalara böler, paralel alt ajanların çıktısını canlı dosyalara işler.
(4 Kas, Serhat: maç sonrası herkese not → bir gecede 150–300 olay; tek oturum bunu okuyamaz.)

  python3 tools/event_chunks.py split /tmp/ev 30     → /tmp/ev/in_<k>.json (olaylar + ilgili takım / grup bilgisi), sayıyı yazar
  python3 tools/event_chunks.py merge /tmp/ev        → /tmp/ev/out_<k>.json → advice.json, player_state.json, player_notes.json, team_notes.json

Alt ajanın çıktısı (out_<k>.json):
  {"rules": 8, "at": "ISO",
   "players": {"<ad>": {"take": {"id": "<olay id>", "kind": "...", "date": "...", "text": "...", "group"?: "..."},   # iki olay varsa "takes": [ … ]
                        "view"?: {player_state alanları}, "note"?: {player_notes dosyasının tamamı},
                        "defter"?: {oyuncu defterinin tamamı, docs/defter.md}}},
   "teams": {"<takım>": [{"id": "<grup id>", "date": "...", "text": "..."}]},
   "team_notes"?: {"<takım>": {takım dosyasının tamamı: identity, creators, rotation, outlook, rotation_questions (K274), log}}}   # OD4, docs/claude_yorum.md kural 12
view / note yoksa eskisi kalır. Aynı id'li yorum varsa yerine yazılır; oyuncu başına en yeni 5, takım başına 3.
K233 (9 Kas): aynı oyuncuya aynı gün yeni bir review gelirse o günün eski review'u silinir (tek review / gün).
v12.1 (9 Kas akşam): görüşteki `change_why` (görüş değiştiyse sebep, ≤ 40 karakter) ve `now_why`, eski görüş history'ye inerken taşınır.
Eksik kalan olayları listeler (çıkış 1)."""
import datetime as dt, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data", "nba", "2026-27")


def rd(name):
    return json.load(open(os.path.join(D, name), encoding="utf-8"))


def split(out, n):
    os.makedirs(out, exist_ok=True)
    ev = rd("events.json")
    E = ev.get("events") or []
    # a team's players (and its groups) stay in one chunk so the team note and the players agree
    by_team = {}
    for e in E:
        by_team.setdefault(e.get("team") or "", []).append(e)
    chunks, cur = [], []
    for t in sorted(by_team, key=lambda t: -len(by_team[t])):
        if cur and len(cur) + len(by_team[t]) > n:
            chunks.append(cur)
            cur = []
        cur += by_team[t]
    if cur:
        chunks.append(cur)
    for k, c in enumerate(chunks, 1):
        tms = {e.get("team") for e in c}
        json.dump({"rules": ev.get("rules"), "last_night": ev.get("last_night"), "value_tiers": ev.get("value_tiers"),
                   "teams": {t: v for t, v in (ev.get("teams") or {}).items() if t in tms} if isinstance(ev.get("teams"), dict) else ev.get("teams"),
                   "groups": [g for g in (ev.get("groups") or []) if g.get("team") in tms],
                   "events": c}, open(os.path.join(out, f"in_{k}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(len(chunks))
    return len(chunks)


def review_day(x):
    """K233: bir review'un günü: "date" alanı, yoksa id'deki tarih (review:<ad>:YYYY-MM-DD[:ek])."""
    if x.get("date"):
        return str(x["date"])[:10]
    p = (x.get("id") or "").split(":")
    return p[2][:10] if len(p) > 2 else ""


def same_day_review(x, t):
    """K233: x, t ile aynı günün başka bir review'u mu (aynı oyuncunun listesinde)."""
    return (x.get("kind") == "review" or (x.get("id") or "").startswith("review:")) and x.get("id") != t.get("id") \
        and review_day(x) and review_day(x) == review_day(t)


def merge(out):
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    want = {}
    for f in sorted(glob.glob(os.path.join(out, "in_*.json"))):
        for e in json.load(open(f, encoding="utf-8"))["events"]:
            want[e["id"]] = e
    adv, st, nt = rd("advice.json"), rd("player_state.json"), rd("player_notes.json")
    tn = rd("team_notes.json") if os.path.exists(os.path.join(D, "team_notes.json")) else {"teams": {}}
    got = set()
    for f in sorted(glob.glob(os.path.join(out, "out_*.json"))):
        o = json.load(open(f, encoding="utf-8"))
        rv, at = o.get("rules"), now   # 8 Kas: ajanın "at"ı yok sayılır (ajanlar 12:00 gibi uydurma saatler yazdı)
        for n, p in (o.get("players") or {}).items():
            for t in ([p["take"]] if p.get("take") else []) + list(p.get("takes") or []):   # 8 Kas: bir oyuncuya iki olay (gece maçı + review) → "takes"
                if t.get("text") and t.get("id"):
                    got.add(t["id"])
                    t = {**t, "at": t.get("at") or at, "rv": rv}
                    L = [x for x in adv["players"].get(n, []) if x.get("id") != t["id"]]
                    if t.get("kind") == "review":   # K233 (9 Kas, Burries): aynı gün yeni review gelince o günün eski review'u silinir
                        L = [x for x in L if not same_day_review(x, t)]
                    adv["players"][n] = ([t] + L)[:5]
            if p.get("view"):
                old = st["players"].get(n) or {}
                # 6 Kas: geçmişte ROS / rol / upside da tutulur (arşiv ve görüş geçmişi ROS'u da görsün)
                hist = ([{k: old.get(k) for k in ("at", "tier", "tag", "role", "window", "window_end", "ros", "ros_range", "now_range", "scenarios", "upside", "upside_p", "rank_now", "rv", "change_why", "now_why") if old.get(k) is not None}]
                        if old.get("at") else []) + (old.get("history") or [])
                st["players"][n] = {**p["view"], "at": at, "rv": rv, "history": hist[:6]}
            # K900 (Serhat 28 Ara, Holmgren): a review that leaves the view unchanged still dates it (and its outlook); otherwise the
            # next run sees "view from Dec 17" again and writes the same review note day after day
            rev_ = any(t.get("kind") == "review" or str(t.get("id") or "").startswith("review:") for t in ([p["take"]] if p.get("take") else []) + list(p.get("takes") or []))
            if rev_ and st["players"].get(n):
                st["players"][n]["at"] = at
                if st["players"][n].get("outlook"):
                    st["players"][n]["outlook_at"] = at
            if p.get("note"):
                nt["players"][n] = {**p["note"], "at": at, "rv": rv}
            if p.get("defter"):   # KR-30: the player's notebook (whole file); docs/defter.md
                sys.path.insert(0, os.path.join(ROOT, "lib"))
                import defter as DF
                nb = {**p["defter"], "player": n, "at": at}
                try:
                    nb.setdefault("view", {})["line"] = DF.line(nb)
                    r = DF.rank_est(nb)
                    if r:
                        nb["view"]["rank_est"] = r[0]
                except Exception as e:
                    print(f"defter {n}: satır / sıra hesaplanamadı: {e}")
                DF.save(nb)
        for tm, note in (o.get("team_notes") or {}).items():   # OD4 (6 Kas): takım dosyası, notun tamamı
            tn.setdefault("teams", {})[tm] = {**note, "at": at, "rv": rv}
        for tm, L in (o.get("teams") or {}).items():
            for x in L:
                got.add(x.get("id"))
                cur = [y for y in adv.setdefault("teams", {}).get(tm, []) if y.get("id") != x.get("id")]
                adv["teams"][tm] = ([{**x, "at": x.get("at") or at, "rv": rv}] + cur)[:3]
    for name, obj in (("advice.json", adv), ("player_state.json", st), ("player_notes.json", nt), ("team_notes.json", tn)):
        obj["updated"] = now
        json.dump(obj, open(os.path.join(D, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    miss = sorted(i for i, e in want.items() if e.get("must") and i not in got)
    print(f"{len(got & set(want))}/{len(want)} olay yazıldı" + (f" · eksik must: {miss}" if miss else ""))
    return miss


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "split":
        split(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 30)
    else:
        sys.exit(1 if merge(sys.argv[2]) else 0)
