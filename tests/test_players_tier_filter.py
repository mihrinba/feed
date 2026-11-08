"""K205 (Serhat 8 Kas akşam): Players → "Top 10" showed Malik Monk / Max Strus (older-scale views). The site's tierIdx11 must map every
view onto the v11 tier exactly like lib/tiers.idx (middle of the range on the view's own scale); P8TI / P8E are the v11 bands."""
import json, os, re, shutil, subprocess, sys
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import tiers as TR  # noqa: E402

T = os.path.join(ROOT, "site", "template.html")


def _js():
    s = open(T, encoding="utf-8").read()
    grab = lambda pat: re.search(pat, s, re.S).group(0)
    return "\n".join([grab(r"const P8T = \[.*?\];"), grab(r"const P8E = \[.*?;\n"), grab(r"const P8TI = r => \{.*?\};"),
                      grab(r"const TIERB = \{.*?\}\};"), grab(r"function tierIdx11\(t\)\{.*?: -1; \}")])


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_tier_index_matches_lib():
    cases = []
    for rv, names in ((11, TR.ORDER), (10, TR.V9_ORDER), (9, TR.V9_ORDER), (0, TR.LEGACY_ORDER)):
        for n in names:
            cases.append({"rv": rv, "ros": n})
    js = _js() + f"\nconsole.log(JSON.stringify({json.dumps(cases)}.map(tierIdx11)));"
    got = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    want = [TR.idx(c["ros"], c["rv"]) for c in cases]
    assert got == want
    # Monk (v10 160+) and Strus (v10 Top 160) are never "Top 10"
    assert got[cases.index({"rv": 10, "ros": "160+"})] == 6 and got[cases.index({"rv": 10, "ros": "Top 160"})] == 5
