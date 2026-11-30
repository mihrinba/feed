"""Site üretimi (site/build.py): veri bloğu ve sayfa; şablondaki JavaScript sözdizimi."""
import json, os, re, shutil, subprocess, sys
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@pytest.fixture(scope="module")
def built():
    env = dict(os.environ, LEAGUE_SOURCE="mock")
    subprocess.run([sys.executable, "site/build.py"], cwd=ROOT, env=env, check=True, capture_output=True)
    out = os.path.join(ROOT, "site", "out")
    return json.load(open(os.path.join(out, "data.json"))), open(os.path.join(out, "index.html"), encoding="utf-8").read()

def test_data_has_everything_the_page_needs(built):
    d, _ = built
    for k in ("league", "short", "cats", "weeks", "rosters", "lines", "nbaTeam", "schedule", "inj", "out", "pending"):
        assert k in d, k
    assert [c["key"] for c in d["cats"]] == ["fg", "ft", "tpm", "pts", "reb", "ast", "stl", "blk", "tov"]
    assert d["sample"] is True and d["source"] == "mock"

def test_page_embeds_data_and_manifest(built):
    _, html = built
    assert "__DATA__" not in html and "__LEAGUE__" not in html
    assert os.path.exists(os.path.join(ROOT, "site", "out", "manifest.webmanifest"))

@pytest.mark.skipif(not shutil.which("node"), reason="node yok")
def test_page_script_is_valid_javascript(built, tmp_path):
    _, html = built
    js = html[html.rindex("<script>") + 8: html.rindex("</script>")]
    f = tmp_path / "page.js"; f.write_text(js)
    subprocess.run(["node", "--check", str(f)], check=True)

def test_short_names():
    sys.path.insert(0, os.path.join(ROOT, "site"))
    from build import short_name
    assert short_name("TheHouseNegroCollective", {}) == "THNC"
    assert short_name("Young Bloods", {"Young Bloods": "Y. Bloods"}) == "Y. Bloods"
    assert short_name("Underwood", {}) == "Underwood"


def test_draft_fallback_and_norms():
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "site"))
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "collectors"))
    import build, draft
    d = draft.load()
    assert d and not d["fallback"] and len(d["prices"]) == 130 and sum(d["prices"].values()) == 2797   # 2026 draft (Draft_Tablosu KAYIT)
    assert d["prices"][draft.norm("Nikola Jokić")] == 112
    fb = json.load(open(draft.FALLBACK))["players"]
    assert len(fb) == 134 and sum(p["price"] for p in fb) == 2796                                      # 2025 backup file stays valid
    dp = build.draft_prices()
    assert dp["prices"].get("Austin Reaves") is not None
    n = build.league_norms([{"week": 1, "start": "2026-10-20", "end": "2026-10-25"}])[1]["week"]["pg"]
    assert n["n"] == 168 and n["pts"][1] > 0

def test_preview_standin_takes_the_dropped_slot():
    """K212 (Serhat 8 Kas): next week's estimated lineup — a dropped starter's stand-in sits in his slot (F among the F's), not after the Util's."""
    sys.path.insert(0, os.path.join(ROOT, "site"))
    import build
    weeks, _ = build.load_weeks()
    up = build.upcoming_weeks(weeks)
    if not up:
        pytest.skip("no upcoming week")
    lu = weeks[-1].get("lineups") or {}
    for t, slots in up[0]["lineups"].items():
        want = [s["pos"] for s in lu.get(t, []) if s.get("starter") and s.get("pos") != "IL"]
        got = [s["pos"] for s in slots if s.get("starter") and s.get("pos") != "IL" and not s.get("part")]   # a one-half starter (two-week matchup) is extra
        it = iter(want)
        assert all(p in it for p in got), (t, got, want)   # same slot order as the last lineup (a subsequence: a slot nobody could fill drops out)


@pytest.mark.parametrize("env", ["dev", "prod"])   # prod last: site/out stays the normal build
def test_manifest_root_scope_and_fixed_id(env, tmp_path):
    """K260 (Serhat 10 Kas): the installed dev app opened /mihrinba-dev/ (GitHub Pages leftover) → 404 on Cloudflare.
    Both sites live at the root: start_url and scope "/", each with its own fixed id."""
    e = dict(os.environ, LEAGUE_SOURCE="mock")
    if env == "dev":
        e["SITE_ENV"] = "dev"
    else:
        e.pop("SITE_ENV", None)
    subprocess.run([sys.executable, "site/build.py"], cwd=ROOT, env=e, check=True, capture_output=True)
    m = json.load(open(os.path.join(ROOT, "site", "out", "manifest.webmanifest")))
    assert m["start_url"] == "/" and m["scope"] == "/"
    assert m["id"] == ("/?app=mihrinba-dev" if env == "dev" else "/?app=mihrinba")


def test_k367_estimated_week_keeps_yahoo_read_time(monkeypatch):
    """K367 (Serhat 16 Kas): before Monday's lock the week has no file yet, but its lineup was read from Yahoo — the week says when (From Yahoo · HH:MM)."""
    sys.path.insert(0, os.path.join(ROOT, "site"))
    import build
    monkeypatch.delenv("DEMO_LIVE", raising=False)
    up = [{"week": 5, "start": "2000-01-03", "end": "2000-01-09", "matchups": [], "games": {}, "lineups": {"A": []}, "lineups_at": "2000-01-03 15:12"}]
    monkeypatch.setattr(build, "upcoming_weeks", lambda w: up)
    e = build.estimated_week([{"week": 4, "start": "1999-12-27", "end": "2000-01-02"}])
    assert e["est"] and e["lineups_at"] == "2000-01-03 15:12"


def test_k365_roster_for_week(monkeypatch, tmp_path):
    """K365 (Serhat 16 Kas): rosters.json = Yahoo's latest roster (Monday's waivers in). Week 5 = without the W6 add, with the W6 drop;
    a pending week-6 trade is in from week 6 only."""
    sys.path.insert(0, os.path.join(ROOT, "site"))
    import build
    (tmp_path / "sources" / "manual").mkdir(parents=True)
    (tmp_path / "transactions.json").write_text(json.dumps({"moves": [
        {"date": "2026-11-16", "time": "10:26", "team": "U", "type": "add", "player": "Goodwin", "from_week": 6},
        {"date": "2026-11-16", "time": "10:26", "team": "U", "type": "drop", "player": "Aldama", "from_week": 6}]}))
    (tmp_path / "sources" / "manual" / "pending_trades.json").write_text(json.dumps({"trades": [
        {"week": 6, "teams": {"U": {"in": ["LaVine"], "out": ["Markkanen"]}, "S": {"in": ["Markkanen"], "out": ["LaVine"]}}}]}))
    monkeypatch.setattr(build, "LEAGUE", str(tmp_path))
    ros = {"U": ["Reaves", "Goodwin", "LaVine"], "S": ["Markkanen"]}
    r5, r6 = build._roster_for(5, ros, {}), build._roster_for(6, ros, {})
    assert set(r5["U"][0]) == {"Reaves", "Aldama", "Markkanen"} and set(r5["S"][0]) == {"LaVine"}
    assert set(r6["U"][0]) == {"Reaves", "Goodwin", "LaVine"} and set(r6["S"][0]) == {"Markkanen"}
    # K381: once Yahoo shows the trade (done), the weeks before it still get the old roster
    (tmp_path / "sources" / "manual" / "pending_trades.json").write_text(json.dumps({"trades": [
        {"week": 6, "done": True, "teams": {"U": {"in": ["LaVine"], "out": ["Markkanen"]}, "S": {"in": ["Markkanen"], "out": ["LaVine"]}}}]}))
    r5, r6 = build._roster_for(5, ros, {}), build._roster_for(6, ros, {})
    assert set(r5["U"][0]) == {"Reaves", "Aldama", "Markkanen"} and set(r5["S"][0]) == {"LaVine"}
    assert set(r6["U"][0]) == {"Reaves", "Goodwin", "LaVine"} and set(r6["S"][0]) == {"Markkanen"}

def test_later_mondays_from_yahoo(monkeypatch):
    """Serhat 24 Kas 21:01: yahoo_next.json → "more": a two-week matchup's second Monday is a segment (players of one half get "part"),
    and the following week's own Monday is that week's lineup. (30 Kas: the real file's "after" — K365, next week read before the lock —
    is cleared here, it would stand in for the test's own Monday.)"""
    sys.path.insert(0, os.path.join(ROOT, "site"))
    import build
    weeks, _ = build.load_weeks()
    nx0 = build.load_json(os.path.join(build.LEAGUE, "sources", "yahoo_next.json"), {}) or {}
    up0 = build.upcoming_weeks(weeks)
    if not nx0.get("lineups") or len(up0) < 2 or up0[0]["week"] != nx0.get("week"):
        pytest.skip("no Yahoo lineup for the next week")
    w1, w2 = up0[0], up0[1]
    import datetime as dt
    s1, e1 = dt.date.fromisoformat(w1["start"]), dt.date.fromisoformat(w1["end"])
    t = next(t for t, L in nx0["lineups"].items() if any(not x["starter"] and x["pos"] == "BN" for x in L) and t in w1["lineups"]
             and {x["player"] for x in L} == {x["player"] for x in w1["lineups"][t]})   # 27 Kas: bekleyen takası olan takım (Yahoo henüz işlemedi) bu testin konusu değil
    L = [dict(x) for x in nx0["lineups"][t]]
    i = next(i for i, x in enumerate(L) if x["starter"]); j = next(j for j, x in enumerate(L) if x["pos"] == "BN")
    a, b = L[i]["player"], L[j]["player"]
    L2 = [dict(x) for x in L]; L2[i], L2[j] = dict(L2[i], player=b, nba=L[j]["nba"]), dict(L2[j], player=a, nba=L[i]["nba"])
    more = []
    if (e1 - s1).days > 7:
        more.append({"week": w1["week"], "date": (s1 + dt.timedelta(days=7)).isoformat(), "lineups": {**nx0["lineups"], t: L2}})
    more.append({"week": w2["week"], "date": w2["start"], "lineups": {**nx0["lineups"], t: L2}})
    real = build.load_json
    monkeypatch.setattr(build, "load_json", lambda p, d=None: dict(nx0, more=more, after={}) if p.endswith("yahoo_next.json") else real(p, d))
    up = build.upcoming_weeks(weeks)
    if (e1 - s1).days > 7:
        P = {x["player"]: x for x in up[0]["lineups"][t]}
        assert P[a].get("part") and P[a]["part"][1] < w1["end"] and P[b].get("part") and P[b]["part"][0] > w1["start"]
    S2 = [x["player"] for x in up[1]["lineups"][t] if x.get("starter")]
    assert b in S2 and a not in S2 and not any(x.get("part") for x in up[1]["lineups"][t])
