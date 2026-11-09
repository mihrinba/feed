"""Toplanan ham veriden tek bir oyuncu tablosu (Context) kurar. Sinyaller sadece Context'i okur."""
import csv, datetime as dt, os
from collections import defaultdict
from dataclasses import dataclass, field

from core import ROOT, NameIndex, avg, norm, pos_set, value

BLOWOUT = 20             # team_context.py ile aynı tanım: 20+ farkla biten maç


def blowout(r):
    return abs(r.get("margin") or 0) >= BLOWOUT


@dataclass
class Context:
    cfg: dict
    cal: object
    today: dt.date                     # ABD doğu tarihi (bugün)
    cur_week: int
    rosters: dict                      # fantasy takım -> [isim]
    owner: NameIndex
    players: dict                      # key -> oyuncu dict
    games: list                        # takvim
    week_games: dict                   # hafta -> {takım: [tarih]}
    injuries: list
    ownership: dict
    dan: dict
    last_game_date: str = None
    il: dict = field(default_factory=dict)
    week_lineups: dict = field(default_factory=dict)   # takım -> bu haftanın kilitli ilk 10'u      # takım -> IL'deki oyuncular
    league: dict = field(default_factory=dict)  # data/league/<sezon>/settings.json
    lineup_week: int = None            # Pazartesi kilidinden önce kurulacak lineup'ın haftası
    notes: list = field(default_factory=list)   # veri kaynağı uyarıları
    diff: dict = field(default_factory=dict)    # dünden bu yana yeni sakatlık / Dan değişiklikleri


def load_projections(path):
    p = os.path.join(ROOT, path)
    out = {}
    if not os.path.exists(p):
        return out
    with open(p) as f:
        for r in csv.DictReader(f):
            g = {k: float(r[k]) for k in ("min", "pts", "tpm", "reb", "ast", "stl", "blk", "fga", "fta", "tov")}
            g["fgm"] = g["fga"] * float(r["fgp"]); g["ftm"] = g["fta"] * float(r["ftp"])
            g["g"] = float(r["g"]); g["team"] = r["team"]; g["pos"] = r["pos"]
            out[norm(r["name"])] = g
    return out


PROJ_COUNT = ("min", "pts", "tpm", "reb", "ast", "stl", "blk", "fga", "fta", "tov", "fgm", "ftm")


def scale_proj(pr, season, lo=0.7, hi=1.4):
    """Projeksiyonu sezon dakikasına ölçekle (oran lo–hi aralığında sınırlı)."""
    if not pr or not season or not pr.get("min"):
        return pr
    r = max(lo, min(hi, season["min"] / pr["min"]))
    return dict(pr, **{c: pr[c] * r for c in PROJ_COUNT})


def blend_line(season, proj, n, prior_n):
    from core import STATS
    if season and proj:
        return {c: (n * season[c] + prior_n * proj.get(c, 0)) / (n + prior_n) for c in STATS}
    return dict(season) if season else ({c: proj.get(c, 0) for c in STATS} if proj else None)


def build(cfg, cal, today, rosters, games, box, inj, rost_espn, own, dan, positions=None):
    w8 = cfg["category_weights"]
    owner = NameIndex({p: t for t, ps in rosters.items() for p in ps})
    proj = load_projections(cfg["sources"]["projections"])
    cur_w = max(1, cal.week_of(today))

    week_games = defaultdict(lambda: defaultdict(list))
    for g in games:
        d = dt.date.fromisoformat(g["date"])
        w = cal.week_of(d)
        week_games[w][g["home"]].append(d); week_games[w][g["away"]].append(d)

    # K225 (8 Kas, Stirtz): maçın son farkı (takım sayısı − rakip); fark açık (|fark| ≥ BLOWOUT) maç dakikası rol değişimi sayılmaz
    _pts = defaultdict(lambda: defaultdict(float))
    for r in box:
        _pts[r["gid"]][r["team"]] += r.get("pts") or 0
    for r in box:
        g = _pts.get(r["gid"]) or {}
        if len(g) == 2 and r["team"] in g:
            r["margin"] = g[r["team"]] - sum(v for t, v in g.items() if t != r["team"])
    by = defaultdict(list)
    for r in box:
        by[norm(r["name"])].append(r)
    played_dates = [r["date"] for r in box if r["played"]]
    last = max(played_dates) if played_dates else None

    inj_keys = {norm(i["name"]) for i in inj}
    team_dates_map = defaultdict(set)
    for r in box:
        team_dates_map[r["team"]].add(r["date"])
    keys = set(by) | {norm(n) for n in rost_espn}
    # fantasy sahipliğini evrendeki tek bir oyuncuya bağla: önce tam isim, yoksa tekil 'baş harf + soyad'
    short = defaultdict(list)
    for k in keys:
        parts = k.split()
        if len(parts) >= 2:
            short[parts[0][0] + " " + parts[-1]].append(k)
    owner_of = {}
    for t, ps in rosters.items():
        for pn in ps:
            k = norm(pn)
            if k not in keys:
                parts = k.split()
                c = short.get(parts[0][0] + " " + parts[-1], []) if len(parts) >= 2 else []
                if len(c) == 1:
                    k = c[0]
            owner_of[k] = t
            keys.add(k)
    espn_ix = {norm(n): v for n, v in rost_espn.items()}
    pos_over = {norm(n): v for n, v in (positions or {}).items()}   # Yahoo uygunluğu (elle) > BBM > ESPN
    players = {}
    for k in keys:
        rows = sorted(by.get(k, []), key=lambda r: r["date"])
        pl = [r for r in rows if r["played"]]
        # maç içinde sakatlanıp çıktığı son maç: ortalamalardan ve dakika trendinden çıkar (rolü değişmedi)
        inj_exit = None
        if len(pl) >= 2:
            # maç içinde sakatlanıp çıktığı maçlar (her yerde, sadece sonuncusu değil): dakika diğer maçlarının medyanının
            # %50'sinden az VE takımının bir sonraki maçını kaçırmış — ya da son maçıysa şu an sakatlık listesinde.
            # (27 Eki: Markkanen 6 dk çıktı; 2 Kas: döndükten sonra o maç yine ortalamaya girip onu bırakma sırasına soktu)
            played_d = {r["date"] for r in pl}
            tds = sorted(team_dates_map.get(pl[-1]["team"], ()))
            keep = []
            for i, r in enumerate(pl):
                others = sorted(x["min"] for j, x in enumerate(pl) if j != i)
                med = others[len(others) // 2]
                nxt = next((d for d in tds if d > r["date"]), None)
                hurt = (nxt is not None and nxt not in played_d) or (nxt is None and k in inj_keys)
                if r["min"] < 0.5 * med and hurt:
                    inj_exit = r
                else:
                    keep.append(r)
            pl = keep
        name = (rows[-1]["name"] if rows else None) or next((n for n in rost_espn if norm(n) == k), None) \
            or next((p for ps in rosters.values() for p in ps if norm(p) == k), k)
        er = espn_ix.get(k, {})
        team = er.get("team") or (rows[-1]["team"] if rows else None) or (proj.get(k) or {}).get("team")
        pr = proj.get(k)
        last_dt = dt.date.fromisoformat(last) if last else today
        l7 = [r for r in pl if r["date"] >= (last_dt - dt.timedelta(days=6)).isoformat()]
        l14 = [r for r in pl if r["date"] >= (last_dt - dt.timedelta(days=13)).isoformat()]
        team_dates = sorted(team_dates_map.get(team, ())) if team else []
        missed = [d for d in team_dates if d not in {r["date"] for r in rows if r["played"]}]
        season = avg(pl)
        n = len(pl)
        prior_n = cfg["decision"]["prior_games"]
        # sezon verisi az iken BBM projeksiyonunu ön bilgi olarak karıştır
        vs = value(season, w8) if season else None
        vp = value(pr, w8) if pr else None
        # ön bilgi: projeksiyonun dakika başı üretimi, oyuncunun BU SEZONKİ dakikasına ölçeklenmiş
        # (rolü büyüyen/küçülen oyuncu eski dakikasıyla değerlendirilmesin)
        pr_s = scale_proj(pr, season) if n >= 2 else pr
        vp_s = value(pr_s, w8) if pr_s else None
        if vs is not None and vp is not None:
            vb = (n * vs + prior_n * vp_s) / (n + prior_n)
        elif vs is not None:      # projeksiyon yok → 'waiver seviyesi' (-1.5) ön bilgisine doğru çek
            vb = (n * vs + prior_n * -1.5) / (n + prior_n)
        else:
            vb = vp if vp is not None else -3.0
        players[k] = {
            "key": k, "name": name, "team": team,
            "pos": pos_set(pos_over.get(k) or (pr or {}).get("pos") or er.get("pos")),
            # K226: Yahoo uygunluğu (rosters.json positions, elle) yoksa BBM / ESPN tahmini → taslakta "doğrulanmadı"
            "pos_src": "yahoo" if pos_over.get(k) else ("bbm" if (pr or {}).get("pos") else ("espn" if er.get("pos") else None)),
            "owner": owner_of.get(k, "FA"),
            "rows": pl, "all_rows": rows, "inj_exit": inj_exit, "missed_team_dates": missed,
            "season": season, "l7": avg(l7), "l14": avg(l14), "l3": avg(pl[-3:]),
            "prior": avg(pl[:-3]) if n > 3 else None, "proj": pr,
            "val_season": vs, "val_proj": vp, "val": round(vb, 2),
            "val_l7": value(avg(l7), w8) if l7 else None,
            # beklenti: önceki maçlar varsa onlar, yoksa projeksiyon
            "exp_min": (avg(pl[:-1]) or {}).get("min") if n >= 3 else ((pr or {}).get("min")),
            "exp_val": (value(avg(pl[:-1]), w8) if n >= 3 else vp),
            # maç başı harmanlanmış çizgi (kategori karşılaştırması için)
            "line": blend_line(season, pr_s, n, prior_n),
        }
    return Context(cfg=cfg, cal=cal, today=today, cur_week=cur_w, rosters=rosters, owner=owner, players=players,
                   games=games, week_games=week_games, injuries=inj, ownership=own, dan=dan, last_game_date=last)


def games_in(ctx, team, week, from_date=None):
    ds = ctx.week_games.get(week, {}).get(team, [])
    return len([d for d in ds if from_date is None or d >= from_date])


def b2b(ctx, team, week):
    ds = sorted(ctx.week_games.get(week, {}).get(team, []))
    return sum(1 for a, b in zip(ds, ds[1:]) if (b - a).days == 1)
