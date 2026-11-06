"""Bir oyuncu hakkında tuttuğumuz HER kaydı tek sayfada gösterir (Serhat 6 Kas: "sadece ekranda görünen review değil,
o oyuncu hakkında tuttuğumuz her bilgiye bakmak istiyorum"). Yapay zekâsız; sadece dosyaları okur.

  python3 tools/oyuncu_dosyasi.py out.html "Ad 1" "Ad 2" ... [--before lab/rewrite_od/before.json] [--ctx lab/rewrite_od/events.json]

Kaynaklar: player_state.json (görüş + geçmiş), advice.json (son yorumlar), player_notes.json (oyuncu dosyası), takes/ (yorum arşivi),
evals/ (karne), events ctx (Claude'a giden bağlam), player_facts.json, player_history.json, team_context.json, team_notes.json,
experts/ (Dan / BBM / Yahoo: sadece kontrol), projeksiyon (BBM sezon öncesi), check_takes sonucu."""
import csv, glob, html, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "collectors"))
D = os.path.join(ROOT, "data", "nba", "2026-27")
H = html.escape


def load(p, d=None):
    try:
        return json.load(open(p if os.path.isabs(p) else os.path.join(ROOT, p), encoding="utf-8"))
    except (OSError, ValueError):
        return d


def jl(pat):
    out = []
    for f in sorted(glob.glob(pat)):
        for l in open(f, encoding="utf-8"):
            try:
                out.append(json.loads(l))
            except ValueError:
                pass
    return out


def pct(x):
    return "–" if x is None else f"{x * 100:.1f}%" if isinstance(x, float) and x <= 1 else str(x)


def num(x):
    if x is None:
        return "–"
    if isinstance(x, float):
        return pct(x) if 0 < x < 1 and x not in (0.5,) and False else (f"{x:.3f}".rstrip("0").lstrip("0") if 0 < abs(x) < 1 else f"{x:g}")
    if isinstance(x, list):
        return " / ".join(num(v) for v in x)
    if isinstance(x, dict):
        return ", ".join(f"{k} {num(v)}" for k, v in x.items())
    return H(str(x))


def table(rows, head=None, cls=""):
    if not rows:
        return "<p class=e>yok</p>"
    h = "".join(f"<th>{H(str(c))}</th>" for c in head) if head else ""
    b = "".join("<tr>" + "".join(f"<td>{c if isinstance(c, str) and c.startswith('<') else num(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f"<div class=tw><table class='{cls}'>{'<thead><tr>' + h + '</tr></thead>' if h else ''}<tbody>{b}</tbody></table></div>"


def kv(d, keys=None):
    if not d:
        return "<p class=e>yok</p>"
    ks = keys or list(d)
    return table([[f"<b>{H(k)}</b>", d.get(k) if not isinstance(d.get(k), (dict, list)) or k in () else json.dumps(d.get(k), ensure_ascii=False)] for k in ks if d.get(k) not in (None, "", [], {})])


def sec(title, body, src, open_=False, n=None):
    return (f"<details{' open' if open_ else ''}><summary>{H(title)}{f' <span class=n>{n}</span>' if n is not None else ''}"
            f"<span class=src>{H(src)}</span></summary><div class=b>{body}</div></details>")


LINE_K = ["min", "pts", "reb", "ast", "stl", "blk", "tpm", "tpa", "tp", "tov", "fga", "fg", "fta", "ft", "pf", "usage36"]


def line_rows(d):
    return [[k] + [(x or {}).get(c) for c in LINE_K] for k, x in d]


def view_box(v, label):
    if not v:
        return f"<div class=vb><div class=vl>{label}</div><p class=e>görüş yok</p></div>"
    f = lambda k: H(str(v.get(k))) if v.get(k) not in (None, "") else "–"
    up = f"{f('upside')} ({f('upside_p')}): {f('upside_if')}" if v.get("upside") else "–"
    return (f"<div class=vb><div class=vl>{label} <span class=at>{H((v.get('at') or '')[:16].replace('T', ' '))} · rv {f('rv')}</span></div>"
            f"<div class=vg><span>Kısa vade</span><b>{f('tier')}</b><span>dönem</span><b>{f('window') if v.get('window') else 'next two weeks'}"
            f"{' → ' + f('window_end') if v.get('window_end') else ''}</b><span>Rol</span><b>{f('role')}</b><span>ROS</span><b>{f('ros')}</b>"
            f"<span>Upside</span><b>{up}</b><span>now_why</span><b>{f('now_why')}</b><span>Ne değiştirir</span><b>{f('changes')}</b>"
            f"<span>Sıra (yazılırken)</span><b>{f('rank_now')}</b>{'<span>Dönüş</span><b>' + f('return') + '</b>' if v.get('return') else ''}</div></div>")


def player(n, ctx, before, X):
    st = (X["state"].get(n) or {})
    nt = X["notes"].get(n) or {}
    fa = X["facts"].get(n) or {}
    hi = X["hist"].get(n) or {}
    c = ctx or {}
    team = c.get("team") or (X["ros"].get(n) or {}).get("team", "")
    tc = X["tc"].get(team) or {}
    b = before or {}
    out = [f"<section id='{H(n.replace(' ', '_'))}'><h2>{H(n)} <span class=meta>{H(team)} · {H(c.get('pos') or (X['ros'].get(n) or {}).get('pos', ''))}"
           f" · {H(c.get('fantasy_team') or '')}{' · yaş ' + str(hi['age']) if hi.get('age') else ''}{' · ' + str(hi['exp']) + '. sezon' if hi.get('exp') is not None else ''}</span></h2>"]
    # 1) görüş önce / sonra + yeni yorum
    newtake = next((t for t in (X["adv"].get(n) or []) if t.get("kind") == "review"), None)
    oldtake = next((t for t in (b.get("advice") or []) if t.get("kind") == "review"), None)
    out.append("<div class=vv>" + view_box(b.get("state"), "Önce (v10, kural 10–12'den önce)") + view_box(st, "Sonra (yeniden yazım)") + "</div>")
    out.append("<div class=takes>")
    if oldtake:
        out.append(f"<div class='tk old'><div class=vl>Önceki review yorumu · {H(oldtake.get('date', ''))}</div>{H(oldtake.get('text', ''))}</div>")
    if newtake:
        out.append(f"<div class='tk new'><div class=vl>Yeni review yorumu · {H(newtake.get('date', ''))}</div>{H(newtake.get('text', ''))}</div>")
    out.append("</div>")
    if X["lint"].get(n):
        out.append("<div class=lint><b>check_takes:</b> " + " · ".join(H(f"{a} {b_}: {m}") for a, b_, m in X["lint"][n]) + "</div>")
    # 2) yorumlar
    adv = X["adv"].get(n) or []
    out.append(sec("Sitedeki son yorumlar (advice.json)", "".join(
        f"<div class=tk><div class=vl>{H(t.get('kind', ''))} · {H(t.get('date', ''))} · rv {H(str(t.get('rv')))}</div>{H(t.get('text', ''))}</div>" for t in adv) or "<p class=e>yok</p>",
        "data/nba/2026-27/advice.json · Claude", n=len(adv)))
    arch = [t for t in X["takes"] if t.get("player") == n]
    out.append(sec("Yorum arşivi (bütün eski yorumlar + o günkü görüş)", table(
        [[(t.get("at") or t.get("date") or "")[:10], t.get("kind"), (t.get("view") or {}).get("tier"), (t.get("view") or {}).get("ros"),
          (t.get("view") or {}).get("rank_now"), t.get("rv"), H((t.get("text") or "")[:400])] for t in arch[-14:]],
        ["tarih", "tür", "kısa", "ROS", "sıra", "rv", "yorum"], "wide"), "data/nba/2026-27/takes/*.jsonl · take_export", n=len(arch)))
    ev = [e for e in X["evals"] if e.get("player") == n]
    if ev:
        out.append(sec("Karne (yorum sonradan tuttu mu)", table([[e.get("date"), e.get("kind"), e.get("tier"), e.get("verdict") or e.get("result"), json.dumps({k: v for k, v in e.items() if k not in ("player", "date", "kind", "tier", "text")}, ensure_ascii=False)[:200]] for e in ev], ["tarih", "tür", "kademe", "sonuç", "ayrıntı"]),
                       "data/nba/2026-27/evals/ · take_eval.py", n=len(ev)))
    # 3) görüş geçmişi
    vh = (st.get("history") or [])
    out.append(sec("Görüş geçmişi", table([[h.get("at", "")[:10], h.get("tier"), h.get("ros"), h.get("role"), h.get("upside"), h.get("rank_now"), h.get("rv")] for h in vh],
                                          ["tarih", "kısa", "ROS", "rol", "upside", "sıra", "rv"]) +
                   "<p class=s>Arşivden (history.views):</p>" + table(hi.get("views") or [], ["tarih", "kısa", "ROS", "rol", "upside_p", "sıra"]) +
                   f"<p class=s>Bugünkü sıra: {num(hi.get('views_now'))}</p>", "player_state.json → history · player_history.json → views", n=len(vh)))
    # 4) oyuncu dosyası
    nb = []
    if nt.get("story"):
        nb.append(f"<p><b>Hikâye.</b> {H(nt['story'])}</p>")
    if nt.get("question"):
        nb.append(f"<p><b>Soru.</b> {H(nt['question'])}</p>")
    if nt.get("profile"):
        nb.append("<p class=s>Profil</p>" + kv(nt["profile"]))
    if nt.get("watch_rules") or nt.get("watch"):
        nb.append("<p class=s>İzleme</p>" + table([[w.get("text"), w.get("metric"), w.get("op"), w.get("value"), w.get("games"), w.get("since"), w.get("expires")] for w in nt.get("watch_rules") or []],
                                                  ["madde", "ölçü", "", "değer", "maç", "başlangıç", "bitiş"]))
    if nt.get("injuries"):
        nb.append("<p class=s>Sakatlıklar</p>" + table([[i.get("what"), i.get("from"), i.get("to"), i.get("missed"), H(i.get("note") or "")] for i in nt["injuries"]], ["ne", "başlangıç", "bitiş", "maç", "not"]))
    if nt.get("opportunity"):
        nb.append("<p class=s>Fırsat</p>" + table([[o.get("when"), o.get("since"), o.get("games"), o.get("min"), H(o.get("note") or ""), H(o.get("again") or "")] for o in nt["opportunity"]], ["ne zaman", "beri", "maç", "dk (var / yok)", "not", "yine olursa"]))
    for k in ("arc", "draft"):
        if nt.get(k):
            nb.append(f"<p class=s>{k}</p>" + (kv(nt[k]) if isinstance(nt[k], dict) else f"<p>{H(json.dumps(nt[k], ensure_ascii=False))}</p>"))
    if nt.get("log"):
        nb.append("<p class=s>Kayıt (log)</p>" + table([[l_.get("date"), l_.get("kind"), H(l_.get("text") or "")] for l_ in nt["log"]], ["tarih", "tür", "not"]))
    rest = {k: v for k, v in nt.items() if k not in ("story", "question", "profile", "watch", "watch_rules", "injuries", "opportunity", "arc", "draft", "log", "at", "rv")}
    if rest:
        nb.append("<p class=s>Diğer</p>" + kv(rest))
    out.append(sec("Oyuncu dosyası (Claude'un yazdığı)", "".join(nb) or "<p class=e>yok</p>", "player_notes.json · Claude"))
    # 5) bu sezon: Claude'a giden bağlam
    r = c.get("rank") or {}
    cb = [kv({"sezon sırası": r.get("season"), "son 14 gün": r.get("last14"), "düzeltilmiş (şans)": r.get("adjusted"), "havuz": r.get("of"), "maç": c.get("gp"),
              "ilk 5": c.get("starts"), "usage36": c.get("usage36"), "sakatlık": c.get("injury"), "ESPN sahiplik": c.get("espn_rostered_pct")})]
    if r.get("luck"):
        cb.append("<p class=s>Şans (şimdi / beklenen)</p>" + table([[k] + list(v) for k, v in r["luck"].items()], ["kategori", "şimdi", "beklenen"]))
    cb.append("<p class=s>Ortalama</p>" + table(line_rows([("sezon", c.get("season")), ("son 3", c.get("last3"))]), [""] + LINE_K))
    cb.append("<p class=s>İsabet</p>" + table([["bu sezon", c.get("shooting")], ["kariyer", c.get("career")]]))
    cb.append("<p class=s>Son 6 maç</p>" + table(c.get("minutes") or [], ["tarih", "dk", "rakip", "ilk 5", "fark", "faul"]))
    if c.get("with_without"):
        cb.append("<p class=s>Eksik takım arkadaşı varken / yokken (bu sezon)</p>" + table([[w["teammate"], w["with"], w["without"], w["games_with"], w["games_without"]] for w in c["with_without"]], ["kim", "dk var", "dk yok", "maç var", "maç yok"]))
    if c.get("news") or c.get("news_log"):
        cb.append("<p class=s>Haberler</p>" + "".join(f"<p class=nw>{H(str(x))}</p>" for x in (c.get("news") or [])) +
                  table([[x.get("d") or x.get("date") or x.get("at", "")[:10], H((x.get("t") or x.get("text") or "")[:220])] for x in (c.get("news_log") or []) if isinstance(x, dict)], ["tarih", "başlık"]))
    out.append(sec("Bu sezon: Claude'a giden bağlam (ctx)", "".join(cb), "events.py ctx (box.jsonl, ESPN sakatlık / haber / sahiplik)"))
    # 6) olgular
    fb = []
    if fa.get("months"):
        fb.append("<p class=s>Ay ay</p>" + table([[m, v.get("gp"), v.get("gs"), v.get("min"), v.get("pts"), v.get("reb"), v.get("ast"), v.get("stl"), v.get("blk"), v.get("tpm"), v.get("tpa"), v.get("tp"), v.get("tov"), v.get("fg"), v.get("ft")] for m, v in fa["months"].items()],
                                                  ["ay", "maç", "ilk5", "dk", "pts", "reb", "ast", "stl", "blk", "3pm", "3pa", "3p%", "to", "fg", "ft"]))
    for k, lab in (("shots", "Üçlük (OD1)"), ("zones", "Şut bölgeleri (OD1, ESPN play-by-play)"), ("fouls", "Faul (OD6)"), ("blowouts", "Fark açık maçlar"), ("dnp", "Oynamadığı maçlar")):
        if fa.get(k):
            fb.append(f"<p class=s>{lab}</p>" + kv({kk: (json.dumps(vv, ensure_ascii=False) if isinstance(vv, (list, dict)) else vv) for kk, vv in fa[k].items()}))
    if fa.get("opportunity"):
        fb.append("<p class=s>Fırsat (veriden)</p>" + table([[o["without"], o["games"], o["min"], o["pts"], o["ast"], o.get("also_out")] for o in fa["opportunity"]], ["yokken", "maç", "dk", "pts", "ast", "onlar da yoktu"]))
    out.append(sec("Bu sezon: olgular", "".join(fb) or "<p class=e>yok</p>", "player_facts.json · player_facts.py (yapay zekâ yok)"))
    # 7) geçmiş
    hb = [table(hi.get("career") or [], ["sezon", "maç", "dk", "sıra (box; yoksa BBM)"])]
    for s_, S in sorted((hi.get("seasons") or {}).items(), reverse=True):
        x = [f"<p class=s>{s_}: {S.get('gp')} maç ({S.get('gs')} ilk 5) / {S.get('team_games')} takım maçı · {S.get('min')} dk · sıra {num(S.get('rank'))} / {S.get('of')} · takımlar {num([t[0] for t in S.get('teams') or []])}</p>"]
        x.append(table(line_rows([("sezon", S.get("line"))] + [(k, v) for k, v in (S.get("halves") or {}).items()] + ([("son 3 ay", S["late"]["line"])] if S.get("late") else [])), [""] + LINE_K))
        if S.get("late"):
            L = S["late"]
            x.append(f"<p>Son 3 ay ({L['from']}'den, {L['gp']} maç): değer {L['value']} (önce {L['value_before']}); FG {num(L.get('fg'))}, 3P {num(L.get('tp'))}, FT {num(L.get('ft'))}, dk {num(L.get('min'))}</p>")
        if S.get("months"):
            x.append(table([[m, v.get("gp"), v.get("min"), v.get("pts"), v.get("fg"), v.get("tpa"), v.get("tp"), v.get("ft"), v.get("ast"), v.get("reb"), v.get("stl"), v.get("blk"), v.get("tov"), v.get("value")] for m, v in S["months"].items()],
                           ["ay", "maç", "dk", "pts", "fg", "3pa", "3p%", "ft", "ast", "reb", "stl", "blk", "to", "değer"]))
        if S.get("roles"):
            x.append("<p class=s>Role göre değer</p>" + table([[k, v["gp"], v["min"], v["value"]] for k, v in S["roles"].items()], ["rol", "maç", "dk", "değer"]))
        if S.get("role_changes"):
            x.append("<p class=s>Rol değişimleri</p>" + table(S["role_changes"], ["tarih", "değişim", "5 maç dk"]))
        if S.get("absences"):
            x.append("<p class=s>Yokluklar ve dönüş</p>" + table([[a.get("from"), a.get("to"), a.get("games"), a.get("reason"), a.get("before"), a.get("return"), a.get("back_full")] for a in S["absences"]], ["başlangıç", "bitiş", "maç", "sebep", "önce dk", "dönüş ilk 3 dk", "kaçıncı maçta tam"]))
        if S.get("with_without"):
            x.append("<p class=s>Takım arkadaşı varken / yokken</p>" + table([[w["mate"], w["games_without"], w["min"], w["usage36"], w["pts"], w["ast"], w["reb"], w["value"]] for w in S["with_without"]], ["kim", "yokken maç", "dk", "usage36", "pts", "ast", "reb", "değer"]))
        misc = {"B2B ikinci gün (oynamadı)": S.get("rest"), "fark açık maç": S.get("blowouts"), "faul": S.get("fouls"), "şut bölgeleri": S.get("zones"),
                "sıfır maç oranı": S.get("zero"), "kategori oynaklığı [ort, sd, cv]": S.get("cats")}
        x.append(kv({k: json.dumps(v, ensure_ascii=False) for k, v in misc.items() if v}))
        hb.append(f"<details><summary>{s_}</summary><div class=b>{''.join(x)}</div></details>")
    out.append(sec("Geçmiş: 3 sezon maç maç", "".join(hb), "player_history.json · player_history.py (yapay zekâ yok)"))
    # 8) kurgu değeri + piyasa
    pu, mk = hi.get("punt") or {}, hi.get("market") or {}
    pb = (table([[k, v] for k, v in (pu.get("z") or {}).items()], ["kategori", "z"]) +
          f"<p>9 kategori sıra {num(pu.get('rank9'))}; punt edilince: {num(pu.get('punt'))}{'; en çok kazandıran: ' + pu['best'] if pu.get('best') else ''}</p>") if pu else "<p class=e>yok</p>"
    out.append(sec("Kurgu değeri (OD8) ve piyasa (OD9) — görüşe girmez", pb + kv(mk), "player_history.json → punt, market"))
    # 9) takım
    tb = [kv({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in (c.get("team_ctx") or {}).items()})]
    if tc:
        tb.append("<p class=s>Kullanım sırası</p>" + table(tc.get("usage") or [], ["oyuncu", "maç", "dk", "usage36", "kullanım payı", "asist payı"]))
        tb.append("<p class=s>Dönüşler</p>" + table(tc.get("returns") or [], ["oyuncu", "durum", "dönüş", "mevki"]))
        tb.append("<p class=s>Yıldız yokken dakikası artan</p>" + table(tc.get("rest_boost") or [], ["yıldız", "oyuncu", "dk var", "dk yok", "maç", "sezon"]))
    tn = X["tnotes"].get(team)
    tb.append("<p class=s>Claude'un takım notu</p>" + (kv({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in tn.items()}) if tn else "<p class=e>yok</p>"))
    out.append(sec(f"Takım dosyası: {team} (OD4 / OD5)", "".join(tb), "team_context.json (veriden) · team_notes.json (Claude)"))
    # 10) projeksiyon + dış kaynaklar
    pj = st.get("proj")
    pre = X["pre"].get(n)
    xb = [kv({"haftalık projeksiyon ağırlığı (Claude)": json.dumps(pj, ensure_ascii=False) if pj else None,
              "BBM sezon öncesi projeksiyon": json.dumps(pre, ensure_ascii=False) if pre else None})]
    ex = [x for x in X["experts"] if x.get("player") == n]
    xb.append("<p class=s>Dış kaynaklar (sadece kontrol, girdi değil)</p>" + table([[x.get("date"), x.get("source"), x.get("tier") or x.get("tag") or x.get("action"), x.get("rank"), H((x.get("note") or "")[:160])] for x in ex],
                                                                               ["tarih", "kaynak", "görüş", "sıra", "not"]))
    out.append(sec("Projeksiyon ve dış kaynaklar", "".join(xb), "player_state.proj · projections/bbm_preseason_2026.csv · experts/", n=len(ex)))
    out.append("</section>")
    return "".join(out)


CSS = """body{font:14px/1.45 -apple-system,system-ui,sans-serif;margin:0;background:#f6f5f2;color:#1d1d1b}
main{max-width:980px;margin:0 auto;padding:12px}h1{font-size:20px;margin:8px 0}h2{font-size:18px;margin:22px 0 8px;border-top:3px solid #1d1d1b;padding-top:10px}
.meta{font-weight:400;color:#666;font-size:13px}nav a{display:inline-block;margin:2px 6px 2px 0;padding:3px 8px;background:#fff;border:1px solid #ddd;border-radius:12px;color:#1d1d1b;text-decoration:none;font-size:12px}
.vv{display:grid;grid-template-columns:1fr 1fr;gap:8px}@media(max-width:640px){.vv{grid-template-columns:1fr}}
.vb{background:#fff;border:1px solid #ddd;border-radius:8px;padding:8px}.vl{font-size:11px;text-transform:uppercase;letter-spacing:.04em;color:#777;margin-bottom:4px}
.vg{display:grid;grid-template-columns:auto 1fr;gap:2px 8px;font-size:13px}.vg span{color:#777}.at{text-transform:none;letter-spacing:0}
.tk{background:#fff;border-left:4px solid #bbb;padding:6px 10px;margin:6px 0;border-radius:4px}.tk.new{border-color:#2e7d32}.tk.old{border-color:#b0864a;opacity:.85}
.lint{font-size:12px;background:#fff6e0;padding:6px;border-radius:4px}
details{background:#fff;border:1px solid #e3e1dc;border-radius:6px;margin:6px 0}summary{cursor:pointer;padding:7px 10px;font-weight:600}
.src{display:block;font-weight:400;font-size:11px;color:#999}.n{font-weight:400;color:#999;font-size:12px}.b{padding:0 10px 10px}
.tw{overflow-x:auto;max-width:100%}.tw table{width:max-content;max-width:none}td{max-width:420px}table{border-collapse:collapse;font-size:12px;margin:4px 0}td,th{padding:3px 6px;border-bottom:1px solid #eee;text-align:left;vertical-align:top}
th{color:#777;font-weight:500}table.wide td:last-child{min-width:320px}.s{font-weight:600;margin:10px 0 2px;font-size:12px;color:#555}.e{color:#aaa}.nw{font-size:12px;margin:2px 0}"""


def main():
    a = sys.argv[1:]
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    before = load(opt("--before"), {}) if opt("--before") else {}
    evs = load(opt("--ctx") or os.path.join(D, "events.json"), {}) or {}
    names = [x for i, x in enumerate(a[1:], 1) if not x.startswith("--") and a[i - 1] not in ("--before", "--ctx")]
    CTX = {e["player"]: e.get("ctx") for e in evs.get("events", [])}
    import takestore
    pre = {}
    p = os.path.join(D, "projections", "bbm_preseason_2026.csv")
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            pre[r["name"]] = {k: (round(float(v), 2) if k not in ("name", "team", "pos") else v) for k, v in r.items() if v}
    lint = {}
    try:
        import check_takes as CT
        for n in names:
            v = (load(os.path.join(D, "player_state.json"), {}).get("players") or {}).get(n)
            lt = next((t.get("text") for t in (load(os.path.join(D, "advice.json"), {}).get("players") or {}).get(n, []) if t.get("kind") == "review"), "")
            if v:
                lint[n] = CT.check_view(n, v, CTX.get(n) or {}, lt)
    except Exception as ex:
        print("check_takes atlandı:", ex)
    X = {"state": load(os.path.join(D, "player_state.json"), {}).get("players") or {},
         "notes": load(os.path.join(D, "player_notes.json"), {}).get("players") or {},
         "adv": load(os.path.join(D, "advice.json"), {}).get("players") or {},
         "facts": load(os.path.join(D, "player_facts.json"), {}).get("players") or {},
         "hist": load(os.path.join(ROOT, "data", "nba", "player_history.json"), {}).get("players") or {},
         "tc": load(os.path.join(D, "team_context.json"), {}).get("teams") or {},
         "tnotes": load(os.path.join(D, "team_notes.json"), {}).get("teams") or {},
         "ros": load(os.path.join(D, "raw", "espn_rosters.json"), {}) or {},
         "takes": jl(os.path.join(D, "takes", "*.jsonl")), "evals": jl(os.path.join(D, "evals", "*.jsonl")),
         "experts": takestore.load_experts(), "pre": pre, "lint": lint}
    body = "".join(player(n, CTX.get(n), (before.get(n) if before else None), X) for n in names)
    nav = "".join(f"<a href='#{H(n.replace(' ', '_'))}'>{H(n)}</a>" for n in names)
    doc = (f"<!DOCTYPE html><html lang=tr><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
           f"<title>Oyuncu dosyaları</title><style>{CSS}</style><main><h1>Oyuncu dosyaları: tuttuğumuz her kayıt</h1>"
           f"<p class=meta>Her bölümün sağında kaynağı. Önce = kural 10–12'den önceki v10 görüşü; Sonra = yeni veriyle yeniden yazım.</p><nav>{nav}</nav>{body}</main></html>")
    open(a[0], "w", encoding="utf-8").write(doc)
    print(a[0], len(doc) // 1024, "KB")


if __name__ == "__main__":
    main()
