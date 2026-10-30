"""Haram kontrol hesapları (site/haram.py): kategori karşılaştırması, herkesle eşleşme, sezon puanı."""
import haram

def team(**k):
    base = dict(gp=10, fgm=40, fga=100, ftm=20, fta=25, tpm=10, pts=120, reb=50, ast=30, stl=8, blk=5, tov=15)
    base.update(k); return base

def test_val_percentages_from_makes_and_ready_values():
    assert haram.val(team(), "fg") == 0.4
    assert haram.val({"fg": 0.4891}, "fg") == 0.489          # ekran görüntüsü kaynağı: yüzde hazır gelir
    assert haram.val(team(fga=0, fgm=0), "fg") == 0.0

def test_compare_turnovers_lower_is_better_and_ties():
    a, b = team(tov=10), team(tov=20)
    w, l, d = haram.compare(a, b)
    assert (w, l, d) == (1, 0, 8)                              # sadece TO farklı, a kazanır
    assert haram.cat_outcomes(a, b) == "BBBBBBBBG"             # Yahoo sırası: FG FT 3PT PTS REB AST ST BLK TO

def test_week_table_all_play_and_actual_score():
    wk = {"teams": {"A": team(pts=200), "B": team(pts=100), "C": team(pts=150)}, "matchups": [["A", "B"]]}
    rows = {r["team"]: r for r in haram.week_table(wk)}
    a = rows["A"]
    assert a["vs"]["B"][:3] == [1, 0, 8] and a["vs"]["C"][:3] == [1, 0, 8]
    assert a["ap"]["catwins"]["pts"] == 2 and a["ap"]["w"] == 2
    assert a["actual"] == {"opp": "B", "res": "G", "score": "1-0-8"}
    assert rows["C"]["actual"] is None                         # eşleşmesi olmayan takım

def test_every_pairing_sums_to_nine_categories():
    wk = {"teams": {"A": team(pts=200, reb=10), "B": team(ast=50), "C": team(tov=5)}, "matchups": []}
    for r in haram.week_table(wk):
        for w, l, d, _ in r["vs"].values():
            assert w + l + d == 9

def test_season_points_ties_count_half():
    wk = {"week": 1, "final": True, "teams": {"A": team(pts=200), "B": team()}, "matchups": [["A", "B"]]}
    s = {r["team"]: r for r in haram.season([wk])["rows"]}
    assert s["A"]["pts"] == 1 + 0.5 * 8 and s["B"]["pts"] == 0.5 * 8
    assert haram.season([dict(wk, final=False)]) is None       # sadece tamamlanan haftalar
