"""Ekran görüntüsü kaynağı (collectors/manual.py): metin ayrıştırma ve isim çözme."""
import manual

CANDS = {"Austin Reaves": "LAL", "Jalen Williams": "OKC", "Jaylin Williams": "OKC", "Shai Gilgeous-Alexander": "OKC"}

def test_resolve_short_names():
    assert manual.resolve("A. Reaves", "LAL", CANDS) == "Austin Reaves"
    assert manual.resolve("S. Gilgeous-Alexander", "OKC", CANDS) == "Shai Gilgeous-Alexander"
    assert manual.resolve("J. Williams", "OKC", CANDS) is None                      # belirsiz
    assert manual.resolve("J. Williams", "OKC", CANDS, mine=["Jalen Williams"]) == "Jalen Williams"   # kendi kadrosu çözer

def test_parse_team_line_lineup_and_matchups():
    txt = """# yorum
[A] .489 .798 35 330 114 55 15 18 44 2 | gp 20
G A. Reaves LAL ; BN J. Williams OKC
MATCHUPS: A-B"""
    teams, lineups, matchups, errs = manual.parse(txt, CANDS)
    assert teams["A"]["pts"] == 330 and teams["A"]["fg"] == 0.489 and teams["A"]["gp"] == 20 and teams["A"]["_score"] == 2
    assert lineups["A"][0] == {"pos": "G", "player": "Austin Reaves", "nba": "LAL", "starter": True}
    assert lineups["A"][1]["starter"] is False
    assert matchups == [["A", "B"]]
    assert any("J. Williams" in e for e in errs)                                   # çözülemeyen isim hata olarak döner

def test_real_week1_raw_parses_without_errors():
    import glob, os
    raw = sorted(glob.glob(os.path.join(manual.ROOT, "data/league/sources/manual/raw/*.txt")))[0]
    teams, lineups, matchups, errs = manual.parse(open(raw, encoding="utf-8").read(), manual.candidates())
    assert not errs and len(teams) == 14 and len(matchups) == 7
