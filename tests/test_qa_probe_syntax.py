"""qa/run.py's page checks (PROBE and the other JS strings) must parse: a broken line (18 Kas: a comment swallowed R172's add()) made every
screen fail with "ekran açılamadı" for a whole 45-minute run."""
import importlib.util
import os
import shutil
import subprocess
import tempfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.mark.skipif(not shutil.which("node"), reason="node yok")
def test_qa_js_parses():
    spec = importlib.util.spec_from_file_location("qa_run", os.path.join(ROOT, "qa", "run.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for name in ("PROBE", "PRESS", "STICKY", "PJSW", "T3POST", "LIVEFLASH"):
        js = getattr(m, name, None)
        if not js:
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
            f.write("const f = " + js.strip() + ";\n")
        r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        os.unlink(f.name)
        assert r.returncode == 0, f"{name}: {r.stderr[:300]}"
