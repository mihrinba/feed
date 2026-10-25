"""Dan Besbris (Old Man Squad) Super G-Sheet: Injury Replacement Board + Streaming Calendar.
Tüm çalışma kitabını xlsx olarak indirir (gviz CSV birleşik hücreleri ve renkleri kaybediyor)."""
import datetime as dt, io, os, re

import openpyxl, requests

from core import RAW, load_json, save_json

LEGEND = {"FFFCE5CD": "durum belirsiz", "FFE6B8AF": "sakatlık uyarısı", "FFD9EAD3": "dönüşten sonra da değerli olabilir"}
TEAMN = {"Atlanta": "ATL", "Boston": "BOS", "Brooklyn": "BKN", "Charlotte": "CHA", "Chicago": "CHI", "Cleveland": "CLE",
         "Dallas": "DAL", "Denver": "DEN", "Detroit": "DET", "Golden State": "GSW", "Houston": "HOU", "Indiana": "IND",
         "LA Clippers": "LAC", "LA Lakers": "LAL", "Memphis": "MEM", "Miami": "MIA", "Milwaukee": "MIL", "Minnesota": "MIN",
         "New Orleans": "NOP", "New York": "NYK", "Oklahoma City": "OKC", "Orlando": "ORL", "Philadelphia": "PHI",
         "Phoenix": "PHX", "Portland": "POR", "Sacramento": "SAC", "San Antonio": "SAS", "Toronto": "TOR", "Utah": "UTA",
         "Washington": "WAS"}


def _cells(ws):
    out = []
    for row in ws.iter_rows():
        for c in row:
            if c.value is None or str(c.value).strip() == "":
                continue
            fill = c.fill.fgColor.rgb if c.fill and c.fill.fill_type == "solid" and isinstance(c.fill.fgColor.rgb, str) else None
            out.append({"r": c.row, "c": c.column, "v": str(c.value).strip(), "fill": fill,
                        "strike": bool(c.font and c.font.strike)})
    return out


def fetch(cfg):
    """{'board': [...], 'board_updated': str, 'calendar': {week: {'games': {team:n}, 'green': [teams]}}, 'tabs': [...]}"""
    src = cfg["sources"]
    r = requests.get(f"https://docs.google.com/spreadsheets/d/{src['dan_sheet_id']}/export?format=xlsx",
                     timeout=60, headers={"User-Agent": "Mozilla/5.0"})
    if r.status_code != 200 or r.content[:2] != b"PK":
        return load_json(os.path.join(RAW, "dan.json"), {})       # son başarılı sürüm
    wb = openpyxl.load_workbook(io.BytesIO(r.content), data_only=True)
    tabs = {n.strip().lower(): wb[n] for n in wb.sheetnames}
    out = {"fetched_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "tabs": wb.sheetnames, "board": [], "board_updated": "", "calendar": {}}

    ws = tabs.get(src["dan_board_tab"].lower())
    if ws is not None:
        cells = _cells(ws)
        out["board_updated"] = next((c["v"] for c in cells if c["v"].lower().startswith("(updated")), "")
        hdr = next((c["r"] for c in cells if re.match(r"^\d\s+burger", c["v"].lower())), None)
        heads = {c["c"]: c["v"] for c in cells if c["r"] == hdr}
        grad = next((c["r"] for c in cells if c["v"].lower() == "graduates"), 10 ** 6)
        for c in cells:
            if hdr is None or c["r"] <= hdr or c["v"].lower() == "graduates":
                continue
            head = heads.get(c["c"], "")
            burgers = 3 if c["r"] > grad else head.count("🍔")
            m = re.match(r"^(.*?)\s*\((.+)\)\s*$", c["v"])
            name, repl = (m.group(1).strip(), m.group(2).strip()) if m else (c["v"].strip(), "")
            note = "; ".join(x for x in (f"{repl} yerine" if repl else "", LEGEND.get(c["fill"], "")) if x)
            out["board"].append({"name": name, "category": "Graduates" if c["r"] > grad else head,
                                 "burgers": burgers, "fries": "fries" in head.lower(),
                                 "note": note, "struck": c["strike"]})

    ws = tabs.get(src["dan_calendar_tab"].lower())
    if ws is not None:
        cells = _cells(ws)
        wk_col = {}
        for c in cells:
            m = re.match(r"Week\s+(\d+)", c["v"]) if c["r"] == 1 else None
            if m:
                wk_col[c["c"]] = int(m.group(1))
        starts = sorted(wk_col)
        team_row = {c["r"]: TEAMN[c["v"]] for c in cells if c["c"] == 1 and c["v"] in TEAMN}
        cal = {}
        for c in cells:
            if c["r"] not in team_row or c["c"] < 2:
                continue
            prev = [s for s in starts if s <= c["c"]]
            if not prev:
                continue
            w = str(wk_col[prev[-1]])
            e = cal.setdefault(w, {"games": {}, "green_games": {}})
            t = team_row[c["r"]]
            e["games"][t] = e["games"].get(t, 0) + 1
            if c["fill"] == "FF00FF00":
                e["green_games"][t] = e["green_games"].get(t, 0) + 1
        for w, e in cal.items():
            e["green"] = sorted(t for t, n in e["green_games"].items() if n >= 2)
        out["calendar"] = cal
    save_json(os.path.join(RAW, "dan.json"), out)
    return out
