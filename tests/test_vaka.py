"""KR-74 vaka seti: her vakanın girdisi kayıtta, ölçütleri okunur (tests/cases/README.md)."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import vaka  # noqa: E402


def test_vaka_inputs_exist():
    V = json.load(open(vaka.CASES, encoding="utf-8"))
    ids = [c["input"] for c in V["cases"]]
    assert len(ids) == len(set(ids)) and len({c["id"] for c in V["cases"]}) == len(ids)
    got = vaka.load_inputs(set(ids))
    assert [i for i in ids if i not in got] == []
    assert all(c.get("hakem") for c in V["cases"])
