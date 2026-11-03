"""F37 · Claude görüşlerinin karnesi (yapay zekâ yok). player_state.json'daki her kademe (ve history'deki eskileri), verildiği günden
bugüne oynanan maçların 9-cat maç başı sırasıyla karşılaştırılır. Sadece 14+ gün önce verilmiş ve o günden beri 4+ maç oynanmış görüşler.

Tuttu = gerçekleşen sıra kademenin içinde ya da bir alt / üst kademeye en çok 15 sıra taşmış.
Çıktı: data/nba/<sezon>/take_scorecard.json + reports/yorum_karnesi.md. Hata olursa hattı durdurmaz."""
import datetime as dt, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "collectors"))
from seasons import NBA_SEASON, BOX  # noqa: E402
from events import ranks, load  # noqa: E402

STATE = os.path.join(NBA_SEASON, "player_state.json")
OUT = os.path.join(NBA_SEASON, "take_scorecard.json")
MD = os.path.join(ROOT, "reports", "yorum_karnesi.md")
TIER = {"Top 25": (1, 25), "Top 50": (26, 50), "Top 75": (51, 75), "Top 100": (76, 100), "Top 125": (101, 125),
        "Top 150": (126, 150), "Below 150": (151, 999)}   # K55 (3 Kas): 7 kademe
TIER_V1 = {"Top 50": (1, 50), "Top 100": (51, 100), "Top 150": (101, 150), "Below 150": (151, 999)}
MIN_DAYS, MIN_GP, SLACK = 14, 4, 15


def rng(tier, rv):
    """Aralık: v2+ görüş 7 kademe (K55), v1 eski 4 kademe."""
    T = TIER if (rv or 0) >= 2 else TIER_V1
    return T.get(tier)


def main():
    st = load(STATE, {}).get("players") or {}
    rows = [json.loads(l) for l in open(BOX, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if r.get("played")]
    if not rows:
        return
    last = max(r["date"] for r in rows)
    today = dt.date.fromisoformat(last)
    views = []
    for n, v in st.items():
        for x in [v] + list(v.get("history") or []):
            if rng(x.get("tier"), x.get("rv")) and x.get("at"):
                views.append((n, x["at"][:10], x["tier"], x.get("rank_now"), x.get("rv")))
    cache, out = {}, []
    for n, at, tier, r0, rv in views:
        if (today - dt.date.fromisoformat(at)).days < MIN_DAYS:
            continue
        lo = (dt.date.fromisoformat(at) + dt.timedelta(days=1)).isoformat()
        R = cache.setdefault(lo, ranks(rows, lo, last))
        q = R.get(n)
        if not q or q["gp"] < MIN_GP:
            continue
        a, b = rng(tier, rv)
        hit = a - SLACK <= q["rank"] <= b + SLACK
        out.append({"player": n, "at": at, "tier": tier, "rank_then": r0, "rank_since": q["rank"], "gp": q["gp"], "hit": hit})
    out.sort(key=lambda x: (x["hit"], x["at"]))
    hits = sum(1 for x in out if x["hit"])
    json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "through": last, "n": len(out), "hits": hits,
               "views": out}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(os.path.dirname(MD), exist_ok=True)
    L = [f"# Claude görüş karnesi — {last}", "",
         f"{len(out)} görüş ölçüldü (14+ gün önce verilen, o günden beri 4+ maç) · tutan {hits}" + (f" (%{round(100 * hits / len(out))})" if out else ""), ""]
    if out:
        L += ["| Oyuncu | Tarih | Beklenen | O günkü sıra | O günden beri | Maç | |", "|---|---|---|---|---|---|---|"]
        L += [f"| {x['player']} | {x['at']} | {x['tier']} | {x['rank_then'] or '–'} | {x['rank_since']} | {x['gp']} | {'✅' if x['hit'] else '❌'} |" for x in out]
        L += ["", "Tutmayanlar (❌) için: neden yanıldık (rol, şans, sakatlık)? Ders varsa `docs/claude_yorum.md`'ye kural olarak ekle."]
    else:
        L += ["Henüz ölçülecek kadar eski görüş yok (görüşler 3 Kas 2026'dan beri yazılıyor; ilk karne ~17 Kas)."]
    open(MD, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("karne:", len(out), "görüş ·", hits, "tuttu")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:   # never stop the pipeline
        print("karne atlandı:", e)
