"""F219: kural değişikliği etiket isabetini onaysız düşürmesin (reports/eval/baseline.json, tools/eval_rules.py --baseline ile yenilenir)."""
import json, os, subprocess, sys, tempfile
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "reports", "eval", "baseline.json")


def test_etiket_isabeti_cizginin_altina_dusmez():
    pytest.importorskip("freezegun")
    if not os.path.exists(B):
        pytest.skip("baseline yok")
    b = json.load(open(B))
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "eval_rules.py"), "--cutoffs", ",".join(b["cutoffs"]),
                            "--horizon", str(b["horizon"]), "--out", d], capture_output=True, text=True, timeout=600)
        assert r.returncode == 0, r.stderr[-1500:]
        t = json.load(open(os.path.join(d, "latest.json")))["total"]
    acc, acc0 = t["ok"] / max(1, t["n"]), b["total"]["ok"] / max(1, b["total"]["n"])
    assert acc >= acc0 - 0.01, (f"etiket isabeti düştü: {acc:.1%} < çizgi {acc0:.1%} — reports/eval/latest.md'ye bak; "
                                "bilerek ise `python3 tools/eval_rules.py --baseline` ile çizgiyi yenile (Serhat onayıyla)")
    assert t["missed"] <= b["total"]["missed"] + 2, "etiketsiz kalıp Top 100'e çıkan boştaki oyuncu sayısı arttı"
