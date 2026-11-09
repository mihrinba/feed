"""Backlog'da numara çakışması olmasın (9 Kas: aynı numara iki dalda farklı işlere verildi)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import backlog_check  # noqa: E402


def test_backlog_no_duplicate_ids():
    errs, _ = backlog_check.check(open(os.path.join(backlog_check.ROOT, "docs/backlog.md")).read())
    assert not errs, "\n".join(errs)
