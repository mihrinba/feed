"""Ekran testi: siteyi her ekranda, her cihaz boyunda (açık + koyu tema) açar, docs/tasarim.md'deki ölçülebilir kuralları
denetler, görüntüleri çeker. --before <ref> verilirse aynı veriyle o commit'in sitesini de çeker ve değişen ekranları
önce/sonra yan yana koyar.

  python3 qa/run.py                      # şu anki çalışma kopyası
  python3 qa/run.py --before HEAD        # commit'lenmemiş değişiklikler, önce/sonra
  python3 qa/run.py --before HEAD~1      # son commit (CI bunu yapar)
  python3 qa/run.py --only android,desk --views mu,lg

Çıktı: qa/out/report.md, qa/out/sheet_<cihaz>.png (tüm ekranlar), qa/out/diff_<cihaz>.png (değişenler, önce | sonra).
Çıkış kodu 1 = kural ihlali (qa/known.json'daki bilinen istisnalar hariç).
Yapay zekâ yok, ağ yok: ESPN istekleri engellenir, sahte canlı veri (DEMO_LIVE) kullanılır.
"""
import argparse, contextlib, functools, http.server, json, os, shutil, socketserver, subprocess, sys, tempfile, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "qa", "out")

DEVICES = {   # ad: (genişlik, yükseklik, dokunmatik telefon mu)
    "android": (412, 915, True),
    "iphone": (390, 844, True),
    "ipadP": (820, 1180, False),
    "ipadL": (1180, 820, False),
    "desk": (1440, 900, False),
}
VIEWS = ["team", "mu", "mu_team", "mu_today", "games", "lg", "lg_stats", "lg_moves", "haram", "pl", "pl_card", "tpage"]
TAB = {"team": "team", "mu": "mu", "mu_team": "mu", "mu_today": "mu", "games": "games", "lg": "lg", "lg_stats": "lg",
       "lg_moves": "lg", "haram": "haram", "pl": "pl", "pl_card": "pl", "tpage": "lg"}

# ---- sayfa içinde çalışan ölçümler (kurallar docs/tasarim.md'de, kimlikleriyle) ----
PROBE = r"""
(args) => {
  const {view, phone, device} = args, W = document.documentElement.clientWidth, H = innerHeight, bad = [];
  const vis = e => { if (!e) return false; const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const name = e => (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '')) + (e.textContent ? ' "' + e.textContent.trim().slice(0, 18) + '"' : '');
  const add = (id, msg) => bad.push([id, msg]);
  const lineMid = e => { const t = [...e.childNodes].find(n => n.nodeType === 3 && n.textContent.trim()) || e; const r = document.createRange(); r.selectNodeContents(t); const q = r.getClientRects()[0] || e.getBoundingClientRect(); return (q.top + q.bottom) / 2; };
  // R1 yatay taşma yok
  if (document.documentElement.scrollWidth > W + 1) add('R1', `sayfa ${document.documentElement.scrollWidth}px > ${W}px`);
  // R2 düğme / başlık yazısı kesilmez (… ile kısaltma hariç)
  document.querySelectorAll('button, th, .ntabs a, .ntabs button').forEach(e => { if (!vis(e)) return; const s = getComputedStyle(e);
    if (e.scrollWidth > e.clientWidth + 4 && s.textOverflow !== 'ellipsis' && s.overflowX !== 'visible') add('R2', name(e)); });
  // R15 kaybeden teklif listesi kesilmez (Moves; telefonda açılınca)
  document.querySelectorAll('.mvbd').forEach(e => { if (!vis(e)) return; const r = e.getBoundingClientRect();
    if (e.scrollWidth > e.clientWidth + 2 || [...e.children].some(c => c.getBoundingClientRect().right > r.right + 1)) add('R15', 'Outbid listesi kesik'); });
  // R16 Haram "vs each team": bütün satırlar aynı boyda (rakibin satırı dahil)
  { const hs = [...document.querySelectorAll('.hero .opp:not(.oh)')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height));
    if (hs.length && Math.max(...hs) - Math.min(...hs) > 1) add('R16', `satır boyları ${[...new Set(hs)].join('/')}`); }
  // R3 sekme menüsü her ekranda görünür
  const tabs = [...document.querySelectorAll('.ntabs button, .ntabs a')].filter(vis);
  if (view !== 'tpage' && view !== 'pl_card' && tabs.length < 6) add('R3', `görünen sekme ${tabs.length}/6`);
  // R4 satırlarda isim ile sayılar aynı hizada (telefon)
  if (phone) {
    const T = [['.ptb tbody tr:not(.sec)', 'td.n b span, td.n b', 'td.kc, td.sh'], ['.gbx tbody tr:not(.gsec)', 'td.gn b span, td.gn b', 'td:not(.gn):not(.gp):not(.go)'],
               ['.stand tbody tr', 'td.t span', 'td.wlt']];
    // Players (S11): sayılar alt satırda; her sütun kategori başlığıyla hizalı
    document.querySelectorAll('.lgt.pl2').forEach(t => { if (!vis(t)) return; const hs = [...t.querySelectorAll('thead th:not(.rk):not(.t)')].filter(vis), tr = [...t.querySelectorAll('tbody tr')].find(vis);
      if (!tr) return; const cs = [...tr.querySelectorAll('td:not(.pn):not(.rk)')].filter(vis), mid = e => { const r = e.getBoundingClientRect(); return (r.left + r.right) / 2; };
      cs.forEach((c, i) => { if (hs[i] && Math.abs(mid(c) - mid(hs[i])) > 3) add('R4', `Players sütun ${i + 1} başlıkla hizalı değil`); }); });
    T.forEach(([rs, ns, cs]) => document.querySelectorAll(rs).forEach(tr => { if (!vis(tr)) return; const n = tr.querySelector(ns), c = [...tr.querySelectorAll(cs)].find(vis);
      if (!n || !c || !vis(n)) return; const d = Math.abs(lineMid(n) - lineMid(c)); if (d > 4) add('R4', `${rs.split(' ')[0]} "${n.textContent.trim().slice(0, 14)}" ${d.toFixed(0)}px`); }));
  }
  // R5 ekrana sığması gereken listeler
  const navTop = (() => { const n = document.querySelector('.ntabs'); return n && getComputedStyle(n).position === 'fixed' ? n.getBoundingClientRect().top : H; })();
  const FIT = {lg: '#out .card.stand table', lg_stats: '#out .card.lg table.lgt', mu_team: '#out .mi.open .ptb'};
  if (FIT[view]) { const t = document.querySelector(FIT[view]); if (t && vis(t)) { const r = t.getBoundingClientRect(), room = navTop - 64;
    if (r.height > room + 2) add('R5', `${FIT[view]} ${Math.round(r.height)}px > ${Math.round(room)}px`); } }
  // R6 dokunma hedefleri (telefon): sekmeler ve anahtarlar en az 30 px
  if (phone) document.querySelectorAll('.ntabs button, .ntabs a, .pseg button, .lsub .psm button, .lgs button').forEach(e => { if (vis(e) && e.getBoundingClientRect().height < 30) add('R6', name(e) + ' ' + Math.round(e.getBoundingClientRect().height) + 'px'); });
  // R11 geniş eşleşme ekranı: soldaki liste ile sağdaki panel aynı hizada biter
  if (view === 'mu' && W >= 1080) { const l = document.querySelector('#out .mw > .mwl'), r = document.querySelector('#out .mw > .mwp');
    if (l && r && Math.abs(l.getBoundingClientRect().bottom - r.getBoundingClientRect().bottom) > 2) add('R11', `liste alt ${Math.round(l.getBoundingClientRect().bottom)} ≠ panel alt ${Math.round(r.getBoundingClientRect().bottom)}`); }
  // R12 Standings (≥700): anahtar tablonun sol kenarında, Haram tablonun sağ kenarında
  if (view === 'lg' && W >= 700) { const t = document.querySelector('#out .card.stand table'), sg = document.querySelector('#out .card.stand .stc3 .pseg'), tg = document.querySelector('#out .card.stand .stc3 .tgl');
    const C = t && t.closest('.card').getBoundingClientRect();
    if (t && sg && tg && t.getBoundingClientRect().width < C.width - 8) { const T = t.getBoundingClientRect(), a = sg.getBoundingClientRect(), b = tg.getBoundingClientRect();   // only when the table is narrower than its card
      if (Math.abs(a.left - T.left) > 3 || Math.abs(b.right - T.right) > 3) add('R12', `kontroller ${Math.round(a.left)}–${Math.round(b.right)}, tablo ${Math.round(T.left)}–${Math.round(T.right)}`); } }
  // R13 seçilen öğe büyümez: geniş Games listesinde seçili maç diğerleriyle aynı boyda
  if (view === 'games' && W >= 1080) { const hs = [...document.querySelectorAll('#out .gwide .gms .gm')].filter(vis).map(e => e.getBoundingClientRect().height);
    if (hs.length > 1 && Math.max(...hs) - Math.min(...hs) > 3) add('R13', `maç satırları ${Math.round(Math.min(...hs))}–${Math.round(Math.max(...hs))}px`); }
  // R14 tablolarda hayalet sütun yok: satırın son hücresi tablonun sağ kenarına kadar gider
  document.querySelectorAll('#out table, #tpage table').forEach(t => { if (!vis(t)) return; const T = t.getBoundingClientRect();
    const tr = [...t.querySelectorAll('tbody tr')].find(r => vis(r) && r.children.length > 1); if (!tr) return;
    const right = Math.max(...[...tr.children].filter(vis).map(c => c.getBoundingClientRect().right));
    if (T.right - right > 6) add('R14', `${name(t)}: son hücre ${Math.round(right)} < tablo ${Math.round(T.right)}`); });
  // ölçüler (ekranlar arası karşılaştırma için)
  const segH = [...document.querySelectorAll('.pseg button, .lsub .psm button')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height));
  const navEl = phone ? null : document.querySelector('#nav');
  return {bad, segH, nav: navEl && vis(navEl) ? Math.round(navEl.getBoundingClientRect().top) : null,
          cards: [...document.querySelectorAll('#out > *')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height))};
}
"""


def build(src_root, dest):
    """src_root'taki site/build.py'yi sahte canlı veriyle çalıştırır, çıktıyı dest'e kopyalar."""
    env = dict(os.environ, DEMO_LIVE="1")
    subprocess.run([sys.executable, os.path.join(src_root, "site", "build.py")], cwd=src_root, env=env, check=True, stdout=subprocess.DEVNULL)
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(os.path.join(src_root, "site", "out"), dest)
    if src_root == ROOT:   # çalışma kopyasının site/out'unu normal (canlı olmayan) haline geri getir
        subprocess.run([sys.executable, os.path.join(ROOT, "site", "build.py")], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)


@contextlib.contextmanager
def serve(path):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=path))
    t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
    try: yield f"http://127.0.0.1:{srv.server_address[1]}/"
    finally: srv.shutdown(); srv.server_close()


def applies(dev, v):
    """Geniş ekranda (≥1080) eşleşme tek panelde iki kadroyu birlikte gösterir: takım / Today görünümü yok."""
    return not (DEVICES[dev][0] >= 1080 and v in ("mu_team", "mu_today"))


def open_view(p, url, view, phone):
    p.goto(url)
    p.evaluate("t => { localStorage.clear(); localStorage.setItem('v2','1'); localStorage.setItem('me','Underwood'); localStorage.setItem('tab', t); }", TAB[view])
    p.reload(); p.wait_for_timeout(700)
    tap = (lambda s: p.tap(s)) if phone else (lambda s: p.click(s))
    if view == "mu_team": tap('#out .mi.open [data-v="Z"]')
    if view == "mu_today": tap('#out .mi.open [data-v="Z"]'); p.wait_for_timeout(300); tap('#out .pseg [data-p="today"]')
    if view == "games" and phone: tap('#out .gm .gh')
    lgs = "#nav .lgs" if p.viewport_size["width"] >= 1080 else "#out .lgs"   # wide: League's sub tabs are in the top bar
    if view == "lg_stats": tap(f'{lgs} button:nth-child(2)')
    if view == "lg_moves": tap(f'{lgs} button:nth-child(3)')
    if view == "lg_moves" and p.viewport_size["width"] < 1080:   # phone / iPad: open the row with the most outbids (must not cut off)
        p.wait_for_timeout(600); p.evaluate("() => { const b = [...document.querySelectorAll('#out .mvbc')].sort((x, y) => (+y.textContent) - (+x.textContent))[0]; if (b) { b.click(); b.scrollIntoView({block: 'center'}); } }")
    if view == "pl_card": tap('#out tr[data-pc]')
    if view == "tpage": tap('#out tr[data-tm]')
    p.wait_for_timeout(450)


def shoot(url, tag, devices, views, themes):
    from playwright.sync_api import sync_playwright
    res = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for dev in devices:
            W, H, phone = DEVICES[dev]
            for theme in themes:
                ctx = br.new_context(viewport={"width": W, "height": H}, is_mobile=phone, has_touch=phone, color_scheme=theme)
                ctx.route("**/*espn*", lambda r: r.abort())
                p = ctx.new_page(); errs = []
                p.on("pageerror", lambda e: errs.append(str(e)))
                p.set_default_timeout(6000)
                for v in views:
                    key = f"{dev}_{theme}_{v}"
                    if not applies(dev, v): continue
                    try:
                        open_view(p, url, v, phone)
                        m = p.evaluate(PROBE, {"view": v, "phone": phone, "device": dev})
                    except Exception as e:
                        m = {"bad": [["R0", f"ekran açılamadı: {str(e).splitlines()[0]}"]], "segH": [], "nav": None, "cards": []}
                    if v in ("haram", "lg") and theme == "light":   # R7 yenileyince düzen değişmez
                        p.reload(); p.wait_for_timeout(1500)
                        again = p.evaluate("() => [...document.querySelectorAll('#out > *')].filter(e => e.getBoundingClientRect().height).map(e => Math.round(e.getBoundingClientRect().height))")
                        if again != m["cards"] and v == "haram": m["bad"].append(["R7", f"kart boyları {m['cards']} → {again}"])
                        open_view(p, url, v, phone)
                    p.screenshot(path=os.path.join(OUT, tag, key + ".png"))
                    m["errs"] = errs[:]; errs.clear(); res[key] = m
                ctx.close()
        br.close()
    return res


def cross_checks(res, devices, themes):
    """Ekranlar arası kurallar: R8 üst menü zıplamaz, R9 anahtarlar aynı boyda, R10 JS hatası yok."""
    bad = []
    for dev in devices:
        for th in themes:
            ks = [k for k in res if k.startswith(f"{dev}_{th}_")]
            navs = {k: res[k]["nav"] for k in ks if res[k]["nav"] is not None and not k.endswith(("pl_card", "tpage"))}
            if navs and max(navs.values()) - min(navs.values()) > 1: bad.append((f"{dev}_{th}", "R8", f"üst menü yüksekliği ekrana göre değişiyor: {sorted(set(navs.values()))}"))
            segs = sorted({h for k in ks for h in res[k]["segH"]})
            if segs and segs[-1] - segs[0] > 3: bad.append((f"{dev}_{th}", "R9", f"anahtar yükseklikleri farklı: {segs}"))
    for k, m in res.items():
        for e in m.get("errs", []): bad.append((k, "R10", e[:120]))
        for rid, msg in m["bad"]: bad.append((k, rid, msg))
    return bad


def sheet(tag, devices, themes, views, name):
    from PIL import Image, ImageDraw
    for dev in devices:
        ims = [(f"{th} {v}", Image.open(os.path.join(OUT, tag, f"{dev}_{th}_{v}.png"))) for th in themes for v in views if applies(dev, v)]
        sc = 0.42 if DEVICES[dev][0] < 700 else 0.3
        w, h = int(ims[0][1].width * sc), int(ims[0][1].height * sc); cols = 6
        S = Image.new("RGB", (cols * (w + 6), ((len(ims) + cols - 1) // cols) * (h + 18)), "white"); d = ImageDraw.Draw(S)
        for i, (lab, im) in enumerate(ims):
            x, y = (i % cols) * (w + 6), (i // cols) * (h + 18); S.paste(im.resize((w, h)), (x, y + 16)); d.text((x + 3, y + 2), lab, fill="red")
        S.save(os.path.join(OUT, f"{name}_{dev}.png"))


def diffs(devices, themes, views):
    """Önce/sonra farklı olan ekranlar → diff_<cihaz>.png (önce | sonra, değişen bölge kırmızı çerçeveli)."""
    from PIL import Image, ImageChops, ImageDraw
    changed = []
    for dev in devices:
        pairs = []
        for th in themes:
            for v in views:
                if not applies(dev, v): continue
                k = f"{dev}_{th}_{v}.png"
                a, b = Image.open(os.path.join(OUT, "before", k)).convert("RGB"), Image.open(os.path.join(OUT, "after", k)).convert("RGB")
                box = ImageChops.difference(a, b).point(lambda x: 255 if x > 24 else 0).getbbox()
                if box: pairs.append((f"{th} {v}", a, b, box)); changed.append(f"{dev} {th} {v}")
        if not pairs: continue
        sc = 0.5 if DEVICES[dev][0] < 700 else 0.33
        w, h = int(pairs[0][1].width * sc), int(pairs[0][1].height * sc)
        S = Image.new("RGB", (2 * w + 30, len(pairs) * (h + 20)), "white"); d = ImageDraw.Draw(S)
        for i, (lab, a, b, box) in enumerate(pairs):
            y = i * (h + 20)
            for j, im in enumerate((a, b)):
                im = im.copy(); ImageDraw.Draw(im).rectangle(box, outline=(230, 40, 40), width=4); S.paste(im.resize((w, h)), (j * (w + 30), y + 18))
            d.text((3, y + 2), f"{lab}  (önce | sonra)", fill="red")
        S.save(os.path.join(OUT, f"diff_{dev}.png"))
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", help="karşılaştırılacak commit (ör. HEAD, HEAD~1)")
    ap.add_argument("--only", help="cihazlar, virgülle: " + ",".join(DEVICES))
    ap.add_argument("--views", help="ekranlar, virgülle: " + ",".join(VIEWS))
    ap.add_argument("--light", action="store_true", help="sadece açık tema")
    a = ap.parse_args()
    devices = a.only.split(",") if a.only else list(DEVICES)
    views = a.views.split(",") if a.views else VIEWS
    themes = ["light"] if a.light else ["light", "dark"]
    shutil.rmtree(OUT, ignore_errors=True)
    for t in ("after", "before"): os.makedirs(os.path.join(OUT, t))
    tmp = tempfile.mkdtemp()
    build(ROOT, os.path.join(tmp, "after"))
    with serve(os.path.join(tmp, "after")) as url:
        res = shoot(url, "after", devices, views, themes)
    changed = None
    if a.before:
        wt = os.path.join(tmp, "wt")
        subprocess.run(["git", "worktree", "add", "-q", "--detach", wt, a.before], cwd=ROOT, check=True)
        try:
            for d in ("data",):   # aynı veri: önceki kod, bugünkü veri
                shutil.rmtree(os.path.join(wt, d)); shutil.copytree(os.path.join(ROOT, d), os.path.join(wt, d))
            build(wt, os.path.join(tmp, "before"))
        finally:
            pass
        with serve(os.path.join(tmp, "before")) as url:
            shoot(url, "before", devices, views, themes)
        subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=ROOT, check=False)
        changed = diffs(devices, themes, views)
    sheet("after", devices, themes, views, "sheet")
    known = json.load(open(os.path.join(ROOT, "qa", "known.json"))) if os.path.exists(os.path.join(ROOT, "qa", "known.json")) else []
    bad = cross_checks(res, devices, themes)
    is_known = lambda k, rid, msg: any(x["rule"] == rid and x["where"] in k and x.get("match", "") in msg for x in known)
    new = [b for b in bad if not is_known(*b)]
    old = [b for b in bad if is_known(*b)]
    rep = ["# Ekran testi", "", f"{len(devices)} cihaz × {len(themes)} tema × {len(views)} ekran = {len(res)} görüntü. Kurallar: docs/tasarim.md", ""]
    rep += ["## Kural ihlalleri" if new else "## Kural ihlali yok", ""] + [f"- **{r}** `{k}` — {m}" for k, r, m in new]
    if old: rep += ["", f"## Bilinen istisnalar ({len(old)}, qa/known.json)"] + [f"- {r} `{k}` — {m}" for k, r, m in old]
    if changed is not None:
        rep += ["", f"## Değişen ekranlar ({len(changed)}) — diff_<cihaz>.png", ""] + [f"- {c}" for c in changed] if changed else ["", "## Görsel değişiklik yok"]
    open(os.path.join(OUT, "report.md"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep))
    json.dump(res, open(os.path.join(OUT, "measure.json"), "w"), indent=0)
    if os.environ.get("GITHUB_ACTIONS"):   # Actions: her ihlal bir uyarı satırı (check-run annotation)
        for k, r, m in new[:40]: print(f"::error title=Ekran testi {r}::{k} — {m}")
    sys.exit(1 if new else 0)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        if os.environ.get("GITHUB_ACTIONS"): print(f"::error title=Ekran testi çöktü::{type(e).__name__}: {e}")
        raise
