"""Serhat 4 Kas: a stray "}" in site/template.html's CSS silently dropped every rule after it (F58 A, K94, F19, F32 styles on dev).
The CSS block must have balanced braces and never close more than it opened."""
import os, re

T = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "template.html")


def test_css_braces_balanced():
    s = open(T, encoding="utf-8").read()
    for m in re.finditer(r"<style[^>]*>(.*?)</style>", s, re.S):
        css = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S)
        css = re.sub(r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'", "", css)
        d = 0
        for i, ch in enumerate(css):
            d += ch == "{"
            d -= ch == "}"
            assert d >= 0, "stray } near: " + css[max(0, i - 120):i + 1].replace("\n", " ")[-160:]
        assert d == 0, f"{d} unclosed {{"
