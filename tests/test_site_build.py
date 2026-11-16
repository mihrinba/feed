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
        got = [s["pos"] for s in slots if s.get("starter") and s.get("pos") != "IL"]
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
