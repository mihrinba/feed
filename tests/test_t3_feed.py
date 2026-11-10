"""Paket 6 / t3 (Serhat 10 Kas): the site's own helpers, run in node.
- S83 / K262: player-card flow — a note older than 7 days is gone; a review's kind comes from its id (":v<N>" rule update, ":due" period ended,
  else weekly review); a rule update within 24 h of a game note on the same player is not shown (John Collins: game 06:24Z, review v12 07:06Z).
- F95 / G8: a long medium name is not swapped for the nickname ("NAW", "Mamu"): up to 18 characters it stays, a longer double-barrelled
  surname keeps its first half ("N. Alexander-W."); max 0 still gives the nickname (Matchups' last fallback)."""
import json, os, re, shutil, subprocess
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, "site", "template.html")


def _run(parts, expr):
    s = open(T, encoding="utf-8").read()
    js = "\n".join(re.search(p, s, re.S).group(0) for p in parts) + f"\nconsole.log(JSON.stringify({expr}));"
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


FEED = [r"const P8KL = \{.*?\};", r"const V1FRESH = .*?;\n", r"const V1KL = .*?;\n", r"const V1RULE = .*?;\n"]


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_feed_kinds_and_rule_update():
    xs = [{"id": "review:John Collins:2026-11-10:v12", "kind": "review", "at": "2026-11-10T07:06:13Z"},
          {"id": "game:John Collins:2026-11-09", "kind": "game", "at": "2026-11-10T06:24:38Z"},
          {"id": "review:John Collins:2026-11-08:v11od", "kind": "review", "at": "2026-11-08T23:11:14Z"},
          {"id": "review:X:2026-11-05:due", "kind": "review", "at": "2026-11-05T10:00:00Z"},
          {"id": "review:X:2026-11-03", "kind": "review", "at": "2026-11-03T10:00:00Z"}]
    got = _run(FEED, f"[{json.dumps(xs)}.map(V1KL), V1RULE({json.dumps(xs)}).map(x => x.id)]")
    assert got[0] == ["rule update", "after the game", "rule update", "period ended", "weekly review"]
    # v12 is 42 min after the game note → dropped; v11od is 7 h before the next game note (Nov 9 06:24Z is not in this list) → kept
    assert got[1] == [x["id"] for x in xs if x["id"] != "review:John Collins:2026-11-10:v12"]


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_feed_week_old_notes_drop():
    now = "Date.parse('2026-11-10T20:00:00Z')"
    got = _run(FEED, f"['2026-11-04T08:00:00Z', '2026-11-03T21:00:00Z', '2026-11-03T19:00:00Z', ''].map(a => V1FRESH(a, {now}))")
    assert got == [True, True, False, False]


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_long_names_not_nicknames():
    D = {"pnames": {"Nickeil Alexander-Walker": ["N. Alexander-Walker", "NAW"], "Sandro Mamukelashvili": ["S. Mamukelashvili", "Mamu"],
                    "Chet Holmgren": ["C. Holmgren", "Chet"], "Shai Gilgeous-Alexander": ["S. Gilgeous-Alexander", "SGA"]}}
    parts = [r"const PSHL = .*?;\n", r"const pshort = .*?\n.*?;\n"]
    got = _run(parts, f"(() => {{ globalThis.D = {json.dumps(D)}; return [...Object.keys(D.pnames).map(n => pshort(n)), pshort('Nickeil Alexander-Walker', 0)]; }})()")
    assert got == ["N. Alexander-W.", "S. Mamukelashvili", "C. Holmgren", "S. Gilgeous-A.", "NAW"]
