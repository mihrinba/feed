"""v11.1 eki (8 Kas gece): OD26 / OD28 / OD30 / OD31 / OD34 / F74 yazım kuralları (collectors/check_takes.py)."""
import check_takes as C

V = {"rv": 11, "at": "2026-11-08T07:00:00Z", "role": "own", "tier": "Top 100", "ros": "Top 100", "ros_range": ["Top 100", "Top 150"]}


def scen(if_, tier="150+", d="down", text="", v=None):
    v = {**(v or V), "scenarios": [{"dir": d, "tier": tier, "if": if_}]}
    return {c for _, c, _ in C.check_scenario_text("Norman Powell", v, text)}


def style(text, kind="review"):
    return {c for _, c, _ in C.check_style("Lauri Markkanen", {"kind": kind, "rv": 11, "text": text})}


def test_scen_if_len_f74():   # F74 (Serhat karar a): ≤ 24 karakter / 3–4 kelime
    assert C.scen_if_issue("if minutes fall below 26") is None
    assert C.scen_if_issue("if he starts") is None
    assert C.scen_if_issue("if blowouts keep him under 26 minutes")
    assert C.scen_if_issue("if Doncic sits and his usage jumps")
    v = {**V, "scenarios": [{"dir": "down", "tier": "150+", "if": "if blowouts keep him under 26 minutes"}]}
    assert "v11_scen_len" in {c for _, c, _ in C.check_v11("Norman Powell", v, {}, "")}
    v["scenarios"][0]["if"] = "if minutes fall below 26"
    assert "v11_scen_len" not in {c for _, c, _ in C.check_v11("Norman Powell", v, {}, "")}


def test_scen_expect_od30():   # Powell: "under 26 minutes → 150+", beklenen dakika yok
    bad = "A Top 100 player. Chicago gives him 29 minutes and a starting spot. Blowouts cut him from 33 minutes in close games to 23."
    assert "q_scen_expect" in scen("if minutes fall below 26", text=bad)
    good = "A Top 100 player. Expect 29 minutes as the starter; under 26 he falls outside the Top 150."
    assert "q_scen_expect" not in scen("if minutes fall below 26", text=good)
    assert "q_scen_expect" not in scen("if he loses the start", text=bad)   # eşik yok


def test_scen_mech_od26():   # Wiggins: "if Giannis or Adebayo is out" → mekanizma yok
    v = {**V, "ros": "150+", "ros_range": ["Top 150", "150+"]}
    t = "Outside the Top 150. Beside Giannis he takes 8.4 shots. He is still starting, so a Giannis or Adebayo absence is what lifts him."
    assert "v11_scen_mech" in scen("if Giannis is out", tier="Top 100", d="up", text=t, v=v)
    t2 = "Outside the Top 150. With Giannis out last season he played 34 minutes and took 15 shots."
    assert "v11_scen_mech" not in scen("if Giannis is out", tier="Top 100", d="up", text=t2, v=v)
    assert "v11_scen_mech" not in scen("if minutes rise to 32+", tier="Top 100", d="up", text=t, v=v)


def test_scen_unlikely_text_od28():   # McCain: "Top 100 if he starts at 30+ minutes, which looks unlikely"
    v = {**V, "ros": "150+", "ros_range": ["Top 150", "150+"]}
    t = "Outside the Top 150; Top 100 if he starts, which looks unlikely with Mitchell there."
    assert "v11_scen_unlikely" in scen("if he starts", tier="Top 100", d="up", text=t, v=v)
    assert "v11_scen_unlikely" not in scen("if he starts", tier="Top 60", d="up", text=t.replace("Top 100", "Top 60"), v=v)   # büyük tavan istisna


def test_compare_od31():   # Markkanen: "usage is 20 per 36 minutes against 25"
    assert "q_compare" in style("A Top 60 player. His usage is 20 per 36 minutes against 25.")
    assert "q_compare" not in style("A Top 60 player. His usage is 20 per 36 minutes against 25 last season.")
    assert "q_compare" not in style("A Top 60 player. His usage is 20 against last season's 25.")
    assert "q_compare" not in style("A Top 60 player. He takes 8.4 shots against 12.1 in 2025-26.")
    assert "q_compare" not in style("A Top 60 player. He averaged 36 minutes against Boston.")


def test_od34_verdict_games_reasons():   # LaVine
    lavine = ("A Top 100 player. He is healthy and carries more of the offense than in years. Last season's 120th came in only 39 games. "
              "Availability is part of the price: he missed 41 games last year.")
    assert "q_games_twice" in style(lavine)
    assert "q_games_twice" not in style("A Top 100 player. He ranked 63rd in 2024-25 in 74 games; health is the risk.")
    # KR-18 (13 Kas): kademe ilk cümlede şart değil; kalıp açılış uyarı
    assert "q_template_open" not in style("Overtime explained the 38 minutes. A Top 150 player.", kind="game")
    assert "q_template_open" in style("A Top 150 player: overtime explained the 38 minutes.", kind="game")
    assert "q_reasons" in style("A Top 60 player. One. Two. Three. Four. Five.")
    assert "q_reasons" not in style("A Top 60 player. One. Two. Three.")
