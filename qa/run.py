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
    "android": (360, 780, True),   # K282 (Serhat 12 Kas): Serhat'ın telefonu 360 px; 412'de sığan Compare teams onda taşmıştı
    "iphone": (390, 844, True),
    "ipadP": (820, 1180, False),
    "ipadL": (1180, 820, False),
    "tabL": (1024, 768, False),   # K398 (Serhat 17 Kas 19:48): a landscape tablet without the side menu (#out zoomed 1.14) — the Players head sat on row 2 here
    "desk": (1440, 900, False),
}
VIEWS = ["team", "mu", "mu_team", "mu_today", "games", "lg", "lg_stats", "lg_wk", "lg_moves", "haram", "pl", "pl_day", "pl_flt", "pl_card", "tpage", "mu_next", "lg_bud", "cmp_pick", "cmp2", "mu_cl", "games_day", "pl_cv", "pl_co", "nba_st", "nba_dp", "set", "pl_xp", "tcmp", "pl_fav", "pl_ol", "pl_ols", "mu_pj", "mu_next_pj", "mu_pt_pj", "pl_card_pj", "tcmp_pj", "pl_card_q", "mu_ed_pj", "mu_ed2_pj", "tnews_inj", "nba_sch", "nba_sch_cell", "team_form", "pl_form", "pl_build", "pl_lab", "tnews_wv"]
TAB = {"team": "team", "mu": "mu", "mu_team": "mu", "mu_today": "mu", "games": "games", "lg": "lg", "lg_stats": "lg", "lg_wk": "lg",
       "lg_moves": "lg", "haram": "haram", "pl": "pl", "pl_day": "pl", "pl_flt": "pl", "pl_card": "pl", "tpage": "lg", "mu_next": "mu", "lg_bud": "lg", "cmp_pick": "pl", "cmp2": "pl", "mu_cl": "mu", "games_day": "games", "pl_cv": "pl", "pl_co": "pl", "nba_st": "games", "nba_dp": "games", "set": "mu", "pl_xp": "pl", "tcmp": "team", "pl_fav": "pl", "pl_ol": "pl", "pl_ols": "pl", "mu_pj": "mu", "mu_next_pj": "mu", "mu_pt_pj": "mu", "pl_card_pj": "pl", "tcmp_pj": "team", "pl_card_q": "pl", "mu_ed_pj": "mu", "mu_ed2_pj": "mu", "tnews_inj": "team", "nba_sch": "games", "nba_sch_cell": "games", "team_form": "team", "pl_form": "pl", "pl_build": "pl", "pl_lab": "pl", "tnews_wv": "team"}

# ---- sayfa içinde çalışan ölçümler (kurallar docs/tasarim.md'de, kimlikleriyle) ----
R126JS = r"""
() => { const bad = [], add = (id, m) => bad.push([id, m]), vis = e => e && e.getBoundingClientRect().height > 0 && getComputedStyle(e).display !== 'none';
  const cs = [...document.querySelectorAll('#out > .hw > .card')].filter(vis); if (!cs.length) return bad;
  document.querySelectorAll('#out .hrank2 .hgh, #out .hrank2 .hgr, #out .hw .hero .bar').forEach(e => { if (!vis(e)) return; const h = e.getBoundingClientRect().height;
    let need = 0; [...e.children].forEach(c => { const r = c.getBoundingClientRect(); if (r.height) need = Math.max(need, r.height); });
    if (h + 1 < Math.max(need, e.scrollHeight - 1)) add('R126', `"${e.textContent.trim().slice(0, 24)}" ${Math.round(h)} px < içerik ${Math.round(Math.max(need, e.scrollHeight))} px (sıkışmış)`); });
  document.querySelectorAll('#out .hrank2 .hg').forEach(g => { const k = [...g.children].filter(vis); for (let i = 1; i < k.length; i++) { const a = k[i - 1].getBoundingClientRect(), b = k[i].getBoundingClientRect();
    if (a.bottom > b.top + 1) { add('R126', `"${k[i - 1].textContent.trim().slice(0, 24)}" ↔ "${k[i].textContent.trim().slice(0, 18)}" üst üste`); break; } } });
  cs.forEach(c => { const r = c.getBoundingClientRect(); if (c.scrollHeight > c.clientHeight + 2) add('R126', `${c.className} içeriği kesik (${c.scrollHeight} > ${c.clientHeight})`);
    c.querySelectorAll('.bar, .hgr').forEach(x => { const q = x.getBoundingClientRect(); if (q.height && q.bottom > r.bottom + 1) add('R126', `${c.className}: "${x.textContent.trim().slice(0, 12)}" kartın dışında`); }); });
  const bs = cs.map(c => c.getBoundingClientRect().bottom); if (Math.max(...bs) - Math.min(...bs) > 2) add('R126', `kartlar farklı yerde bitiyor (${bs.map(Math.round).join('/')}) (G4)`);
  const gap = innerHeight - Math.max(...bs); if (document.documentElement.scrollHeight <= innerHeight + 2 && gap > 24) add('R126', `kartların altında ${Math.round(gap)} px boşluk`);
  return bad; }
"""

PROBE = r"""
(args) => {
  const R126 = """ + R126JS.strip() + r""";
  const {phone, device} = args, view = args.view === 'lg_wk' ? 'lg_stats' : args.view,   // lg_wk = Team stats Week (GM, F47): same checks
        W = document.documentElement.clientWidth, H = innerHeight, bad = [];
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
  document.querySelectorAll('.mvbd, .mv5 .mlo').forEach(e => { if (!vis(e)) return; const r = e.getBoundingClientRect();
    if (e.scrollWidth > e.clientWidth + 2 || [...e.children].some(c => c.getBoundingClientRect().right > r.right + 1)) add('R15', 'Outbid listesi kesik'); });
  // R16 Haram "vs each team": bütün satırlar aynı boyda (rakibin satırı dahil)
  { const hs = [...document.querySelectorAll('.hero .opp:not(.oh)')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height));
    if (hs.length && Math.max(...hs) - Math.min(...hs) > 1) add('R16', `satır boyları ${[...new Set(hs)].join('/')}`); }
  // R3 sekme menüsü her ekranda görünür
  const tabs = [...document.querySelectorAll('.ntabs button, .ntabs a, #rail .rti')].filter(vis);   // wide: the left menu (F31)
  if (view !== 'tpage' && !view.startsWith('pl_c') && tabs.length < 6) add('R3', `görünen sekme ${tabs.length}/6`);
  // R70 (K206) geniş ekranda oyuncu kartı penceresi görünen alanın ortasında ve tamamı görünür
  if (['pl_card', 'pl_cv', 'pl_co'].includes(view) && W >= 900) { const b = document.querySelector('#sheet.on .box'); if (b) { const r = b.getBoundingClientRect(), vh = window.visualViewport ? visualViewport.height : H;
    if (r.top < -1 || r.bottom > vh + 1 || Math.abs(r.top - (vh - r.bottom)) > 3) add('R70', `kart penceresi ${Math.round(r.top)}–${Math.round(r.bottom)} / ${Math.round(vh)}`); } }
  // R4 satırlarda isim ile sayılar aynı hizada (telefon)
  if (phone) {
    const T = [['.ptb tbody tr:not(.sec)', 'td.n b span, td.n b', 'td.kc, td.sh'], ['.gbx tbody tr:not(.gsec)', 'td.gn b span, td.gn b', 'td:not(.gn):not(.gp):not(.go)'],
               ['.stand tbody tr', 'td.t span', 'td.wlt']];
    // Players (S11): sayılar alt satırda; her sütun kategori başlığıyla hizalı
    document.querySelectorAll('.lgt.pl2').forEach(t => { if (!vis(t)) return; const hs = [...t.querySelectorAll('thead th:not(.rk):not(.t)')].filter(vis), tr = [...t.querySelectorAll('tbody tr')].find(vis);
      if (!tr) return; const cs = [...tr.querySelectorAll('td:not(.pn):not(.rk)')].filter(vis), mid = e => { const r = e.getBoundingClientRect(); return (r.left + r.right) / 2; };
      cs.forEach((c, i) => { if (hs[i] && Math.abs(mid(c) - mid(hs[i])) > 3) add('R4', `Players sütun ${i + 1} başlıkla hizalı değil`); }); });
    T.forEach(([rs, ns, cs]) => document.querySelectorAll(rs).forEach(tr => { if (!vis(tr) || tr.closest('#mus')) return;   /* F123 / S162: the phone team sheet has two-line rows like Players */ const n = tr.querySelector(ns), c = [...tr.querySelectorAll(cs)].find(vis);
      if (!n || !c || !vis(n)) return; const d = Math.abs(lineMid(n) - lineMid(c)); if (d > 4) add('R4', `${rs.split(' ')[0]} "${n.textContent.trim().slice(0, 14)}" ${d.toFixed(0)}px`); }));
  }
  // R37 kart kutuları (This week, Next week, Draft…): yazı kutudan taşmaz, kesilmez
  // R60 (Serhat 6 Kas, F61): kartta Averages'ın sezon satırları ("25-26 MIA · 58 GP · 30 min · THN $6 … rank #83 −0.04v") tek satır, taşmaz; More seasons da açılıp ölçülür
  { const ds = [...document.querySelectorAll('.pc1 details.n1old')].filter(d => !d.open); ds.forEach(d => d.open = true);
    document.querySelectorAll('.pc1 .n1ch').forEach(r => { if (!vis(r)) return; const b = r.querySelector(':scope>b'), s = r.querySelector(':scope>span'), fs = b ? parseFloat(getComputedStyle(b).fontSize) : 13;
      const two = [b, s].some(x => x && x.textContent.trim() && x.getBoundingClientRect().height > fs * 1.75), ov = r.scrollWidth > r.clientWidth + 1 || (b && s && s.textContent.trim() && b.getBoundingClientRect().right > s.getBoundingClientRect().left + 1);
      if (two || ov) add('R60', `sezon satırı "${r.textContent.trim().slice(0, 30)}" ${two ? 'iki satıra bölündü' : 'taşıyor'}`); });
    ds.forEach(d => d.open = false); }
  // R61 (Serhat 6 + 7 Kas, K179): kartın görüş kutusundaki dönem etiketi ("THROUGH ~NOV 20", "REST OF SEASON") kesilmez
  document.querySelectorAll('.fvt small, .fvh>span, .p8ts').forEach(e => { if (vis(e) && e.scrollWidth > e.clientWidth + 1) add('R61', `görüş etiketi "${e.textContent.trim().slice(0, 24)}" kesik`); });
  document.querySelectorAll('.pc1 .n1k>div').forEach(b => { if (!vis(b)) return; [...b.querySelectorAll('small, b')].forEach(e => { const g = document.createRange(); g.selectNodeContents(e); if (e.scrollWidth > e.clientWidth + 1 || g.getBoundingClientRect().right > b.getBoundingClientRect().right - 6) add('R37', `kart kutusu "${e.textContent.trim().slice(0, 24)}" taşıyor`); }); });
  // R5 ekrana sığması gereken listeler
  const navTop = (() => { const n = document.querySelector('.ntabs'); return n && getComputedStyle(n).position === 'fixed' ? n.getBoundingClientRect().top : H; })();
  const FIT = {lg: '#out .card.stand table', lg_stats: '#out .card.lg table.lgt', mu_team: '#out .mi.open .ptb, #out #mus .ptb', lg_bud: '#out .card.bud table'};
  if (FIT[view]) { const t = document.querySelector(FIT[view]); if (t && vis(t)) { scrollTo(0, 0); const r = t.getBoundingClientRect();   // the whole table on screen without scrolling (above the bottom tab bar)
    const ms = document.querySelector('#out #mus .box');   // F93 (phones): the players are in the bottom sheet — its table up to Total fits the sheet without scrolling
    if (false && view === 'mu_team' && ms) {   /* F123 / S162 (Serhat 16 Kas): the sheet's rows are two-line, it scrolls with its column names fixed (K372) */ const b = ms.getBoundingClientRect(); if (r.bottom > b.bottom + 1) add('R5', `pencerede Total görünmüyor (${Math.round(r.bottom)} > ${Math.round(b.bottom)})`); }
    else if (view === 'mu_team' && !ms) { const hd = document.querySelector('#out .mi.open .mps'), top = hd ? hd.getBoundingClientRect().top : r.top;   // F29: categories sit above the players; from "Players" to Total fits one screen
      if (r.bottom - top > navTop - 70) add('R5', `Players → Total ${Math.round(r.bottom - top)}px > ekran ${Math.round(navTop - 70)}px`); }
    else if (!(view === 'mu_team' && ms) && r.bottom > navTop + 2) add('R5', `${FIT[view]} alt kenar ${Math.round(r.bottom)}px > ${Math.round(navTop)}px`); } }
  // R17 iPad dikey: Standings / Team stats ekranı doldurur (tablonun altı ile alt menü arasında en çok 90 px boşluk)
  if (W >= 700 && W < 1080 && (view === 'lg' || view === 'lg_stats')) { const t = document.querySelector(FIT[view]); if (t && vis(t)) { const g = navTop - t.getBoundingClientRect().bottom; if (g > 90) add('R17', `altta ${Math.round(g)}px boşluk`); } }
  // R6 dokunma hedefleri (telefon): sekmeler ve anahtarlar en az 30 px
  if (phone) document.querySelectorAll('.ntabs button, .ntabs a, .pseg button, .lsub .psm button, .lgs button').forEach(e => { if (vis(e) && e.getBoundingClientRect().height < 30) add('R6', name(e) + ' ' + Math.round(e.getBoundingClientRect().height) + 'px'); });
  // R11 geniş eşleşme ekranı: soldaki liste ile sağdaki panel aynı hizada biter
  if (view === 'mu' && W >= 1080) { const l = document.querySelector('#out .mw > .mwl'), r = document.querySelector('#out .mw > .mwp');
    if (l && r && innerWidth < 1080 && r.getBoundingClientRect().bottom <= H && Math.abs(l.getBoundingClientRect().bottom - r.getBoundingClientRect().bottom) > 2) add('R11', `liste alt ${Math.round(l.getBoundingClientRect().bottom)} ≠ panel alt ${Math.round(r.getBoundingClientRect().bottom)}`); }
  // R164 (F124 / S164): Edit lineup — the bar is open, a slot is picked (mu_ed_pj) / the swap left a Reset (mu_ed2_pj); the slot buttons fit their cell
  if (view === 'mu_ed_pj' || view === 'mu_ed2_pj') { const tb = [...document.querySelectorAll('.lutb.on')].find(vis);
    if (!tb) add('R164', 'Edit lineup açılmadı'); else {
      if (view === 'mu_ed_pj' && ![...document.querySelectorAll('button.lus.on')].some(vis)) add('R164', 'seçili slot yok');
      if (view === 'mu_ed2_pj' && ![...tb.querySelectorAll('[data-lud=reset]')].some(vis)) add('R164', 'takas sonrası Reset yok');
      document.querySelectorAll('button.lus').forEach(b => { if (!vis(b)) return; const c = b.parentElement.getBoundingClientRect(), r = b.getBoundingClientRect(); if (r.right > c.right + 1 || r.left < c.left - 1) add('R164', 'slot düğmesi hücresinden taşıyor'); }); } }
  // R160 (K370 / S160, Serhat 16 Kas): geniş Matchups listesi sabit ve ekran boyu; "Hide list" listenin en altında
  if (view === 'mu' && W >= 1080) { const l = document.querySelector('#out .mw > .mwl'), tg = l && l.querySelector('.mu-tgw');
    if (l && getComputedStyle(l).position !== 'sticky') add('R160', 'maç listesi sabit (sticky) değil');
    if (l && Math.abs(l.getBoundingClientRect().bottom - (innerHeight - 12)) > 3) add('R160', `liste ekranın altına inmiyor (alt ${Math.round(l.getBoundingClientRect().bottom)}, ekran ${innerHeight})`);
    if (l && tg && Math.abs(tg.getBoundingClientRect().bottom - l.getBoundingClientRect().bottom) > 12) add('R160', '"Hide list" listenin en altında değil'); }
  // R18 geniş Matchups: bütün eşleşmeler (7) kaydırmadan ekranda
  if (view === 'mu' && W >= 1080) { const it = [...document.querySelectorAll('#out .mw > .mwl > .mwi')]; const last = it[it.length - 1];
    if (last && last.getBoundingClientRect().bottom > H + 1) add('R18', `son eşleşme ${Math.round(last.getBoundingClientRect().bottom)}px > ${H}px`); }
  // R19 geniş Haram: üç kart kaydırmadan ekranda; ızgara kareleri sütun başlıklarıyla hizalı (sütundan taşmaz)
  if (view === 'haram' && W >= 1080) { document.querySelectorAll('#out > .hw > .card').forEach(c => { if (vis(c) && c.getBoundingClientRect().bottom > H + 1) add('R19', `kart alt ${Math.round(c.getBoundingClientRect().bottom)}px > ${H}px`); });
    const t = document.querySelector('#out table.mx'); if (t && vis(t)) { const hs = [...t.querySelectorAll('thead th')], r = t.querySelector('tbody tr'); if (r) [...r.children].forEach((td, i) => { const sp = td.querySelector('span'); if (!td.classList.contains('v') || !sp || !hs[i]) return;
      const a = sp.getBoundingClientRect(), b = hs[i].getBoundingClientRect(); if (a.left < b.left - 1 || a.right > b.right + 1) add('R19', `kare ${i} sütun dışına taşıyor`); }); } }
  // R20 Haram ızgarası: her hücre kare
  document.querySelectorAll('.mx td.v span, .hero .opp .c').forEach((e, i) => { if (i > 30 || !vis(e)) return; const r = e.getBoundingClientRect(); if (Math.abs(r.width - r.height) > 2) { add('R20', `hücre ${Math.round(r.width)}×${Math.round(r.height)}`); } });
  // R21 League → Team stats sekmesi her zaman açılır (son açılan Points olsa da)
  if (view === 'lg_stats' && !document.querySelector('#out .card.lg table.lgt')) add('R21', 'Team stats açılmadı');
  // R22 Haram ızgarası gerçek ızgara: yan yana iki kare arası boşluk = alt alta iki kare arası boşluk (±1.5 px)
  { const rows = [...document.querySelectorAll('.mx tbody tr, .hero .m-only .opp:not(.oh)')].filter(vis).slice(0, 2);
    if (rows.length === 2) { const cs = r => [...r.querySelectorAll('td.v span, .c')].filter(vis).map(e => e.getBoundingClientRect());
      const a = cs(rows[0]), b = cs(rows[1]); if (a.length > 2 && b.length) { const gx = a[1].left - a[0].right, gy = b[0].top - a[0].bottom;
        if (Math.abs(gx - gy) > 1.5) add('R22', `yatay boşluk ${gx.toFixed(1)} ≠ dikey ${gy.toFixed(1)}`); } } }
  // R23 geniş takım sayfası: sol sütun sağdaki kadrodan aşağı inmez (K129: kısa kalabilir)
  if ((view === 'tpage' || view === 'team') && W >= 1080) { const g = document.querySelector(view === 'tpage' ? '#tpage .tpg' : '#out .tpg'); if (g && vis(g)) { const l = g.querySelector(':scope > .tps'), r = g.querySelector(':scope > .tprs');
    if (l && r && l.getBoundingClientRect().bottom > r.getBoundingClientRect().bottom + 2) add('R23', `sol alt ${Math.round(l.getBoundingClientRect().bottom)} kadronun altına iniyor (${Math.round(r.getBoundingClientRect().bottom)})`); } }   // K129 (Serhat 5 Kas): the left column may end higher, never lower
  // scrolling rows (week chips, NBA days; Serhat 2 Nov: they scroll freely): an item scrolled out of the row's view is hidden, not overflowing; the sticky arrows sit over the chips by design
  const SCR = e => { for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) { const o = getComputedStyle(a).overflowX; if ((o === 'auto' || o === 'scroll') && a.scrollWidth > a.clientWidth + 1) return a; } return null; };
  const scrHid = e => { const a = SCR(e); if (!a) return false; const r = e.getBoundingClientRect(), b = a.getBoundingClientRect(); return r.left < b.left - 1 || r.right > b.right + 1; };
  const stk = e => getComputedStyle(e).position === 'sticky';
  // R24 kontroller çakışmaz: görünen iki düğme / anahtar / arama kutusu üst üste binmez
  { const nb = (() => { const n = document.querySelector('.ntabs'); return n && getComputedStyle(n).position === 'fixed' ? n.getBoundingClientRect().top : innerHeight; })();
    const ov = document.querySelector('#cmp.on, #cpk.on, #mus.on'), lim = nb;   // 14 Kas: the team's players sheet (#mus) is a window too — it may cover the week strip behind it   // an open window: only its controls; the compare bar floats over the list by design
    const cs = [...document.querySelectorAll(ov ? '#cmp.on button, #cmp.on .mini, #cpk.on button, #cpk.on input, #cpk.on .mini, #mus.on button' : '#out button, #out input, #nav button, #nav input, #out .mini, #nav .mini')].filter(e => vis(e) && !e.closest('.ntabs') && !scrHid(e) && getComputedStyle(e).opacity !== '0').map(e => [e, e.getBoundingClientRect()]).filter(([e, r]) => r.top >= 0 && (r.bottom <= lim || e.closest('#cpbar')));   // the fixed bottom tab bar covers scrolled content by design
    for (let i = 0; i < cs.length; i++) for (let j = i + 1; j < cs.length; j++) { const [a, ra] = cs[i], [b, rb] = cs[j]; if (a.contains(b) || b.contains(a)) continue; if (!!a.closest('.pfpop') !== !!b.closest('.pfpop')) continue;   /* S239: the chip picker drops down over the chips by design */ if ((stk(a) || stk(b)) && SCR(a) && SCR(a) === SCR(b)) continue;
      const ox = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left), oy = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
      if (ox > 3 && oy > 3) { add('R24', `${name(a)} ↔ ${name(b)} üst üste`); i = cs.length; break; } } }
  // R27 kapatma / geri düğmesi hiçbir yazının, başlığın ya da tablo başlığının üstüne binmez (pencerelerde de)
  { const xs = [...document.querySelectorAll('#tpage .tpcl, #tpage .tpback, #sheet .x, #sheet [aria-label="Close"], #cmp.on .cpx, #cmp.on .cpbk, #cmp.on .cprm, #cpk.on .cpx')].filter(vis).map(e => [e, e.getBoundingClientRect()]);
    const ts = [...document.querySelectorAll('#tpage th, #tpage .tpkh *, #tpage .tpbr, #tpage h2, #tpage .tpag span, #sheet th, #sheet h2, #sheet b, #cmp.on .cphd b, #cmp.on .cphd small, #cmp.on .cptop b, #cmp.on .cpkh b, #cpk.on .cpkt b')].filter(e => vis(e) && e.textContent.trim());
    for (const [x, rx] of xs) { const hit = ts.find(t => { if (x.contains(t)) return false; const r = t.getBoundingClientRect(); if (!(Math.min(rx.right, r.right) - Math.max(rx.left, r.left) > 1 && Math.min(rx.bottom, r.bottom) - Math.max(rx.top, r.top) > 1)) return false;
        let bar = x.parentElement; while (bar && !['sticky', 'fixed'].includes(getComputedStyle(bar).position)) bar = bar.parentElement;   // F84: a word scrolled under the card's sticky bar is hidden by the bar, not overlapped by ×
        if (bar && !bar.contains(t)) return false;   // K493: a word half-scrolled under the opaque sticky bar is cut by the bar, not overlapped by ×
        return true; });
      if (hit) add('R27', `${name(x)} ↔ ${name(hit)} üst üste`); } }
  // R28 hafta / gün kutusu ve League menüsü taşmaz: başlık kesilmez, oklarla çakışmaz (her yerde: üst bar, liste üstü, menü)
  document.querySelectorAll('.wbx, .lgvm .lgvi').forEach(bx => { if (!vis(bx)) return; const b = bx.getBoundingClientRect();
    const ws = bx.querySelector('.wsel') || bx; if (ws.scrollWidth > ws.clientWidth + 1 && !/auto|scroll/.test(getComputedStyle(ws).overflowX)) { add('R28', `${name(bx)} sığmıyor (${ws.scrollWidth} > ${ws.clientWidth})`); return; }
    const arrows = [...bx.querySelectorAll('.st, .tst')].filter(vis).map(e => e.getBoundingClientRect());
    const txt = [...bx.querySelectorAll('.wsel b, .wsel span, :scope > span')].filter(e => vis(e) && e.textContent.trim()).map(e => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); });   // the text itself, not its (maybe full-width) box
    for (const r of txt) { if (r.right > b.right + 1 || r.left < b.left - 1) { add('R28', `${name(bx)} yazısı kutudan taşıyor`); return; }
      if (arrows.some(a => Math.min(a.right, r.right) - Math.max(a.left, r.left) > 1 && Math.min(a.bottom, r.bottom) - Math.max(a.top, r.top) > 1)) { add('R28', `${name(bx)} yazısı okla çakışıyor`); return; } } });
  // R29 geniş ekranda League tabloları ekranın altına kadar iner (satırlar boşluk bırakmadan büyür; K241: 70 → 40 px, menü katlıyken de)
  if (W >= 1080 && document.body.dataset.tab === 'lg') { const t = document.querySelector('#out > .card.stand, #out .lgt.heat:not(.pl2)'); if (t && vis(t)) { const b = (t.closest('.card') || t).getBoundingClientRect().bottom;
    if (innerHeight - b > 40) add('R29', `League tablosu ${Math.round(innerHeight - b)} px boşluk bırakıyor`); } }
  // R126 (K254 / K258) geniş Haram: hiçbir satır / başlık içeriğinden kısa çizilmez (sıkışıp alttakine binmez), kartlar içeriğini kesmez
  //   (9 "teams beaten" çubuğu da), üç kart birlikte biter (G4) ve ekranın altına kadar iner (≤ 24 px). Kısa iPad yatayda (740) da ölçülür.
  if (view === 'haram' && W >= 1080) bad.push(...R126());
  // R35 oyuncu kartının bandındaki etiketler (takım, sakatlık) tek satır: bir etiket iki satıra bölünmez (Castle: "ROOSTERS this week's opponent" + "DAY-TO-DAY" bozuldu)
  { document.querySelectorAll('.pcd .ptg > *, .pc1 .ptg > *').forEach(e => { if (!vis(e)) return; const h = e.getBoundingClientRect().height; const lh = parseFloat(getComputedStyle(e).fontSize) * 1.6 + 12;
      if (h > lh) add('R35', `kart etiketi iki satıra bölündü: "${e.textContent.trim().slice(0, 30)}" (${Math.round(h)}px)`); }); }
  // R30 aynı tür etiket (EMPTY / OUT / DTD …) her yerde aynı boyda
  { const hs = [...document.querySelectorAll('#out .al, #out .al-eo b, #out .al-eo i')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height));
    if (hs.length && Math.max(...hs) - Math.min(...hs) > 2) add('R30', `etiket yükseklikleri farklı: ${[...new Set(hs)].join(', ')}`); }
  // R31 Compare hizası: head to head satırları eşit, değerler sütun hizasında; tabloda başlık = hücre sütunu, hücreler aynı boyda, değer kesilmez
  { const two = document.querySelector('#cmp.on .cp2');
    if (two) { const rs = [...two.querySelectorAll('.cpr')].filter(vis), hs = rs.map(r => Math.round(r.getBoundingClientRect().height));
      if (Math.max(...hs) - Math.min(...hs) > 1) add('R31', `head to head satırları eşit değil: ${[...new Set(hs)].join(', ')}`);
      const col = (q, side) => rs.map(r => { const e = r.querySelector(q); const g = document.createRange(); g.selectNodeContents(e); const b = g.getBoundingClientRect(); return side === 'l' ? b.left : side === 'r' ? b.right : (b.left + b.right) / 2; });
      [['.cpv:not(.r)', 'l'], ['.cpv.r', 'r'], ['.cpk', 'c']].forEach(([q, sd]) => { const xs = col(q, sd); if (Math.max(...xs) - Math.min(...xs) > 1.5) add('R31', `${q} sütunu hizasız (${Math.round(Math.min(...xs))}–${Math.round(Math.max(...xs))})`); });
      const sides = [...two.querySelectorAll('.cps')].map(e => e.getBoundingClientRect()); if (sides.length === 2 && sides[0].right > sides[1].left + 1) add('R31', 'iki oyuncu başlığı çakışıyor'); }
    const t = document.querySelector('#cmp.on .cpt');
    if (t) { const ths = [...t.querySelectorAll('thead th.cpc:not(.cpa)')], rows = [...t.querySelectorAll('tbody tr.cpcat')];
      ths.forEach((th, i) => { const hb = th.querySelector('.cphd').getBoundingClientRect(), hx = (hb.left + hb.right) / 2;
        const cs = rows.map(r => r.querySelectorAll('td')[i + 1].querySelector('.cpcl').getBoundingClientRect());
        if (cs.some(c => Math.abs((c.left + c.right) / 2 - hx) > 1.5)) add('R31', `${i + 1}. oyuncu sütunu başlığıyla hizasız`);
        const ws = cs.map(c => Math.round(c.width)), hh = cs.map(c => Math.round(c.height)); if (Math.max(...ws) - Math.min(...ws) > 1 || Math.max(...hh) - Math.min(...hh) > 1) add('R31', `${i + 1}. sütunda hücreler farklı boyda`); });
      const cw = ths.map(th => Math.round(th.getBoundingClientRect().width)); if (cw.length && Math.max(...cw) - Math.min(...cw) > 2) add('R31', `oyuncu sütunları eşit değil: ${cw.join(', ')}`);
      const rh = rows.map(r => Math.round(r.getBoundingClientRect().height)); if (rh.length && Math.max(...rh) - Math.min(...rh) > 1) add('R31', `kategori satırları eşit değil: ${[...new Set(rh)].join(', ')}`); }
    document.querySelectorAll('#cmp.on .cpcl, #cmp.on .cpv, #cmp.on .cpk, #cmp.on .cprk b, #cmp.on .cpo, #cmp.on .cptop b, #cpk.on .cpkk, #cpk.on .cpkc button').forEach(e => { if (vis(e) && e.scrollWidth > e.clientWidth + 1) add('R31', `${name(e)} kesiliyor`); });
    if (document.querySelector('#cmp.on') && document.documentElement.scrollWidth > W + 1) add('R31', 'Compare yatay taşıyor'); }
  // R32 seçici: satırlar eşit, arama kutusu tam boy, filtreler pencerenin içinde
  { const k = document.querySelector('#cpk.on .cpkb');
    if (k) { const b = k.getBoundingClientRect(), hs = [...k.querySelectorAll('.cpkr')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height));
      if (hs.length && Math.max(...hs) - Math.min(...hs) > 1) add('R32', `seçici satırları eşit değil: ${[...new Set(hs)].join(', ')}`);
      const q = k.querySelector('.cpkq').getBoundingClientRect(); if (q.height < 36) add('R32', `arama kutusu basık (${Math.round(q.height)} px)`);
      const c = k.querySelector('.cpkc').getBoundingClientRect(); if (c.right > b.right + 1 || c.height < 24) add('R32', 'filtreler sığmıyor'); } }
  // R33 tablolar kartlarını doldurur: görünen son sütun tablonun sağ kenarına kadar gelir (sağda boş üçte bir kalmaz)
  document.querySelectorAll('#out table, #help table, #tpage.on table, #cmp.on table').forEach(t => { if (!vis(t)) return; const tb = t.getBoundingClientRect(); if (tb.width < 200) return;
    const row = [...t.querySelectorAll('tbody tr')].find(r => vis(r) && r.cells.length > 2); if (!row) return;
    const right = Math.max(...[...row.cells].filter(vis).map(c => c.getBoundingClientRect().right));
    if (tb.right - right > 24) add('R33', `${name(t)}: sağda ${Math.round(tb.right - right)} px boş`); });
  // R34 bir oyuncu satırında küçük alt satır tek: aynı bilgi iki kez yazılmaz
  document.querySelectorAll('#out td.pn small').forEach(sm => { if (!vis(sm)) return; const parts = [...sm.children].filter(e => vis(e) && !e.matches('.ijs, .itag, .pli')).map(e => e.textContent.trim()).filter(x => x.replace(/^· /, '').length >= 3);   // injury tags ("O") are not repeated info
    if (parts.length > 1 && parts.some((x, i) => parts.slice(i + 1).some(y => y.includes(x.replace(/^· /, '').split(' · ')[0])))) add('R34', `alt satır tekrar ediyor: "${sm.textContent.trim().slice(0, 40)}"`); });
  // R36 oyuncu fotoğrafı kendi çerçevesinden taşmaz (listeler, kart, Compare, seçici)
  document.querySelectorAll('.plph img, .pph img').forEach(im => { if (!vis(im)) return; const f = im.parentElement.getBoundingClientRect(), r = im.getBoundingClientRect();
    const cut = getComputedStyle(im.parentElement).overflow !== 'visible';
    if (!cut && (r.width > f.width + 2 || r.height > f.height + 2)) add('R36', `${name(im.parentElement)} fotoğrafı taşıyor (${Math.round(r.width)}×${Math.round(r.height)} > ${Math.round(f.width)}×${Math.round(f.height)})`); });
  // R25 geniş ekranda oyuncu adı yer varken kısaltılmaz (tam ad sığıyorsa tam ad yazar)
  if (W >= 1080) { const cv = document.createElement('canvas').getContext('2d'); let n = 0;
    document.querySelectorAll('[data-full]').forEach(e => { if (n > 2 || !vis(e) || e.textContent === e.dataset.full) return; const box = e.tagName === 'B' ? e : e.parentElement, cs = getComputedStyle(e);
      cv.font = cs.font; const need = cv.measureText(e.dataset.full).width, have = box.clientWidth - parseFloat(getComputedStyle(box).paddingLeft) - parseFloat(getComputedStyle(box).paddingRight) - (box === e ? 0 : [...box.children].filter(c => c !== e).reduce((a, c) => { const m = getComputedStyle(c); return a + c.getBoundingClientRect().width + parseFloat(m.marginLeft) + parseFloat(m.marginRight) + (parseFloat(getComputedStyle(box).columnGap) || 0); }, 0));   // margins count (the tag beside the name: K107 false alarm); so does a flex gap (F70: the label beside the name)
      if (need <= have - 2) { add('R25', `"${e.textContent}" yerine "${e.dataset.full}" sığıyor`); n++; } }); }
  // R26 üst menüdeki her şey ekranın / barın içinde (sağdan taşmaz)
  { const nv = document.querySelector('#nav'); if (nv && vis(nv)) { const nr = nv.getBoundingClientRect(); nv.querySelectorAll('button, input, .mini').forEach(e => { if (!vis(e) || scrHid(e)) return; const r = e.getBoundingClientRect(), fx = e.closest('.ntabs') && getComputedStyle(e.closest('.ntabs')).position === 'fixed'; if (r.right > (fx ? W : Math.min(W, nr.right)) + 1) add('R26', `${name(e)} menünün dışına taşıyor`); }); } }
  // R12 Standings (≥700): anahtar tablonun sol kenarında, Haram tablonun sağ kenarında
  if (view === 'lg' && W >= 700) { const t = document.querySelector('#out .card.stand table'), sg = document.querySelector('#out .card.stand .stc3 .pseg'), tg = document.querySelector('#out .card.stand .stc3 .tgl');
    const C = t && t.closest('.card').getBoundingClientRect();
    if (t && sg && tg && t.getBoundingClientRect().width < C.width - 8) { const T = t.getBoundingClientRect(), a = sg.getBoundingClientRect(), b = tg.getBoundingClientRect();   // only when the table is narrower than its card
      if (Math.abs(a.left - T.left) > 3 || Math.abs(b.right - T.right) > 3) add('R12', `kontroller ${Math.round(a.left)}–${Math.round(b.right)}, tablo ${Math.round(T.left)}–${Math.round(T.right)}`); } }
  // R75 Games → All (F70): listedeki her maç açık (geniş: sağda maç kartı, telefon: listede açık); F77: takes çubuğu Games'te yok (Settings'te)
  if (W >= 1080 && ['games', 'games_day'].includes(view)) { const c = document.querySelectorAll('#out .g3s .g3c').length, f = document.querySelectorAll('#out .g3f .g3g').length;   // F147 / S228 (G3): one chip per game, every game in the feed, no side list
    if (!document.querySelector('#out .g3w')) add('R105', 'geniş Games G3 düzeni yok'); else if (c !== f) add('R75', `çip ${c} ≠ akıştaki maç ${f}`); if (document.querySelector('#out .gwide .gms')) add('R75', 'yan maç listesi hâlâ var'); }
  if (view === 'games_day' && W < 1080) { const n = [...document.querySelectorAll('#out .gms .gm, #out .gms .gl-fi')].filter(vis).length, k = W >= 1080 ? document.querySelectorAll('#out .gl-pn .gl-gm').length : document.querySelectorAll('#out .gms .gm.gl-ao').length;
    const tk = [...document.querySelectorAll('#out .gl-tk')].filter(vis);
    if (!document.querySelector('#out .gl-all.on')) add('R75', 'All seçili değil');
    else { if (n && k !== n) add('R75', `açık maç ${k} ≠ listedeki ${n}`); if (tk.length) add('R75', `takes çubuğu Games'te ${tk.length} (F77: Settings'te olmalı)`); } }
  // R105 (F77): geniş ekranda (≥1080) Games açılışta All seçili (sağda bütün maçlar); telefon / iPad dikeyde açılışta All seçili değil
  if (view === 'games') { const on = !!document.querySelector('#out .gl-all.on'); if (W < 1080 && on) add('R105', 'dar ekranda Games All ile açıldı'); }
  // R106 (F76): telefonda (<700) takım sayfası açılır pencere: Back yok, × görünür, ince şerit (.tpmini) var; ≥700'de şerit görünmez
  if (view === 'tpage') { const bk = document.querySelector('#tpage .tpback'), x = document.querySelector('#tpage .tpcl'), mi = document.querySelector('#tpage .tpmini');
    if (W < 700) { if (bk && vis(bk)) add('R106', 'telefonda Back görünüyor'); if (!x || !vis(x)) add('R106', 'telefonda × yok'); if (!mi) add('R106', 'ince şerit yok'); }
    else if (mi && getComputedStyle(mi).display !== 'none') add('R106', '≥700 ince şerit görünüyor'); }
  // R13 seçilen öğe büyümez: geniş Games listesinde seçili maç diğerleriyle aynı boyda
  if (view === 'games' && W >= 1080) { const hs = [...document.querySelectorAll('#out .gwide .gms .gm')].filter(vis).map(e => e.getBoundingClientRect().height);
    if (hs.length > 1 && Math.max(...hs) - Math.min(...hs) > 3) add('R13', `maç satırları ${Math.round(Math.min(...hs))}–${Math.round(Math.max(...hs))}px`); }
  // R14 tablolarda hayalet sütun yok: satırın son hücresi tablonun sağ kenarına kadar gider
  document.querySelectorAll('#out table, #tpage table').forEach(t => { if (!vis(t)) return; const T = t.getBoundingClientRect();
    const tr = [...t.querySelectorAll('tbody tr')].find(r => vis(r) && r.children.length > 1); if (!tr) return;
    const right = Math.max(...[...tr.children].filter(vis).map(c => c.getBoundingClientRect().right));
    if (T.right - right > 6) add('R14', `${name(t)}: son hücre ${Math.round(right)} < tablo ${Math.round(T.right)}`); });
  // R38 sayfa çizildi: "This page failed to draw" yok (render() hatası)
  { const o = document.querySelector('#out'); if (o && /failed to draw/i.test(o.textContent)) add('R38', 'sayfa çizilemedi: ' + o.textContent.trim().slice(0, 80)); }
  // R122 (K257, Serhat 10 Kas: NBA › Standings "Can't find variable: nbOpen"): hiçbir yerde (sayfa, takım sayfası, oyuncu kartı) "failed to draw" yok; NBA › Standings de test edilir (nba_st)
  { const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {acceptNode: n => n.parentElement && n.parentElement.closest('script, style, template') ? 2 : 1}); let t = ''; while (tw.nextNode()) t += tw.currentNode.textContent; if (/failed to draw/i.test(t)) add('R122', 'çizilemedi: ' + t.slice(t.search(/failed to draw/i), t.search(/failed to draw/i) + 80)); }
  if (view === 'nba_st' && !document.querySelector('#out tr[data-nbt]')) add('R122', 'NBA › Standings tablosu yok');
  // R40 tablo başlıkları: bir başlık satırındaki görünen hücreler aynı üst / alt kenarda (Players başlığı iki kat oldu, Serhat 2 Kas)
  document.querySelectorAll('#out thead tr, #tpage thead tr').forEach(tr => { const cs = [...tr.children].filter(vis).map(c => c.getBoundingClientRect()); if (cs.length < 3) return;
    const G = {}; cs.forEach(r => { const k = Math.round(r.top / 3); (G[k] = G[k] || []).push(r); });   // phones may put the header on two lines (# Player / the stats): each line on its own
    if (!tr.closest('#mus') && (Object.values(G).some(g => Math.max(...g.map(r => r.bottom)) - Math.min(...g.map(r => r.bottom)) > 2) || Object.keys(G).length > 2)) add('R40', `${name(tr.closest('table'))} başlık hücreleri hizasız`); });
  // R42 geniş ekran hafta kartları: kart ya tamamen görünür ya hiç (kenarda yarım kart yok)
  if (W >= 1080) document.querySelectorAll('.tn1 .tn1w').forEach(r => { if (!vis(r)) return; const b = r.getBoundingClientRect();
    [...r.children].forEach(c => { const a = c.getBoundingClientRect(), inn = Math.min(a.right, b.right) - Math.max(a.left, b.left); if (inn > 2 && inn < a.width - 2) add('R42', `hafta kartı yarım görünüyor (${Math.round(inn)}/${Math.round(a.width)}px)`); }); });
  // R43 geniş ekran: Matchups / Haram hafta kutuları ve NBA gün kutuları aynı boy (64×51)
  if (W >= 1080 && ['mu', 'haram', 'games'].includes(view)) document.querySelectorAll('.wchips .wch, .gstrip .gsd').forEach((e, i) => { if (i > 40 || !vis(e)) return; const r = e.getBoundingClientRect(); if (Math.abs(r.width - 64) > 1 || Math.abs(r.height - 51) > 1) add('R43', `${e.className} ${Math.round(r.width)}×${Math.round(r.height)} ≠ 64×51`); });
  // R46 geniş ekran: sol menünün üstü sayfanın ilk kartının üstüyle aynı hizada (±2 px)
  if (W >= 1080 && !['tpage', 'pl_card', 'pl_cv', 'pl_co', 'cmp2', 'cmp_pick'].includes(view)) { const rl = document.querySelector('#rail .rtl') || document.querySelector('#rail'), o = document.querySelector('#out');
    if (rl && vis(rl) && o && window.scrollY < 5) { const nv = document.querySelector('#nav'), f0 = nv && nv.offsetHeight > 4 ? nv : o.firstElementChild, f = f0 && f0.classList.contains('tpg') ? [...f0.children].find(c => c.offsetHeight > 20) || f0 : f0;
      const hb = (document.querySelector('header') || {getBoundingClientRect: () => ({bottom: 0})}).getBoundingClientRect().bottom + 12, exp = f ? Math.max(hb, f.getBoundingClientRect().top) : hb;   // like railTop(): never above the header gap
      if (f && Math.abs(rl.getBoundingClientRect().top - exp) > 2) add('R46', `sol menü üstü ${Math.round(rl.getBoundingClientRect().top)} ≠ ilk kart ${Math.round(exp)}`); } }
  // R47 FAAB: takım adı kesilmez
  if (view === 'lg_bud') document.querySelectorAll('.bud td.t').forEach(t => { if (vis(t) && t.scrollWidth > t.clientWidth + 1) add('R47', `takım adı kesik: ${t.textContent.trim()}`); });
  // R45 hafta / gün şeridi: sabit ‹ › okun dışında (okla şeridin kenarı arasında) hiçbir kutu görünmez
  document.querySelectorAll('.wchips, .gstrip').forEach(st => { if (!vis(st)) return; const sc = st.querySelector('.gsc, .wcs') || st, r = sc.getBoundingClientRect();
    [['-1', 'left'], ['1', 'right']].forEach(([d, side]) => { const a = st.querySelector(`.wcar[data-step="${d}"], .wcar[data-gd="${d}"]`); if (!a || !vis(a)) return; const ar = a.getBoundingClientRect();
      sc.querySelectorAll('.wch, .gsd').forEach(c => { const cr = c.getBoundingClientRect(); const out = side === 'left' ? Math.min(cr.right, ar.left) - Math.max(cr.left, r.left) : Math.min(cr.right, r.right) - Math.max(cr.left, ar.right);
        if (out > 1) add('R45', `kutu okun ${side === 'left' ? 'solunda' : 'sağında'} görünüyor (${Math.round(out)} px)`); }); }); });
  // R44 League sekmeleri aynı yazı: Standings / Team stats / FAAB'da sıra ve takım adı aynı font ve boy; Standings ve FAAB sayıları Inter
  if (['lg', 'lg_bud', 'lg_stats'].includes(view)) { const t = [...document.querySelectorAll('#out .card.stand table, #out .card.lg .lgt, #out .bud table')].find(vis), r = t && [...t.querySelectorAll('tbody tr')].find(vis);
    if (r) { const f = e => { const c = getComputedStyle(e); return [c.fontFamily.split(',')[0].replace(/"/g, ''), parseFloat(c.fontSize)]; }, big = W >= 700;
      const rk = r.querySelector('td.rk'), tm = r.querySelector('td.t'), tb = tm && (tm.querySelector('b') || tm);
      if (rk && (f(rk)[0] !== 'Inter' || Math.abs(f(rk)[1] - (big ? 15 : 12.5)) > .6)) add('R44', `sıra yazısı ${f(rk).join(' ')}`);
      if (tb && (f(tb)[0] !== 'Inter' || Math.abs(f(tb)[1] - (big ? 17 : 15)) > .6)) add('R44', `takım adı ${f(tb).join(' ')}`);
      if (view !== 'lg_stats') r.querySelectorAll('td.wlt, td.gb, td.bl b, td.ba').forEach(e => { if (f(e)[0] !== 'Inter') add('R44', `sayı yazısı ${f(e).join(' ')}`); }); } }
  // R48 (Serhat 3 Kas, K61): kutucuğa sığmayan metin. (a) hap / düğme / rozet (kendi zemini olan küçük kutu) en yakın zeminli ebeveyninin dışına taşmaz
  // (Players STATS satırı: "Today" zeminin dışında; Hayes rozeti kartın dışında); kaydırılan şeritler hariç. (b) düğme / rozet yazısı kesilmez.
  { const bg = e => { const c = getComputedStyle(e).backgroundColor; return c && c !== 'transparent' && !/rgba\(\d+, \d+, \d+, 0\)/.test(c); };
    const scrl = e => /(auto|scroll)/.test(getComputedStyle(e).overflowX);
    let n48 = 0;
    document.querySelectorAll('button, a, i, span, b, small, label, .tgb').forEach(e => { if (n48 > 6 || !vis(e) || !bg(e) || scrHid(e)) return; const r = e.getBoundingClientRect(); if (r.width < 8 || r.width > 520 || r.height > 90) return;
      let p = e.parentElement; while (p && p !== document.body && !bg(p) && !scrl(p)) p = p.parentElement;
      if (!p || p === document.body || scrl(p) || p.closest('table')) return;
      const q = p.getBoundingClientRect(); if (q.width < r.width) return;
      const out = Math.max(r.right - q.right, q.left - r.left);
      if (out > 1.5) { add('R48', `${name(e)} "${e.textContent.trim().slice(0, 20)}" zemininin dışına taşıyor (${Math.round(out)} px, ${name(p)})`); n48++; } });
    document.querySelectorAll('button, .tgb, .pseg > *, .n1seg > *').forEach(e => { if (n48 > 8 || !vis(e) || scrHid(e)) return; const c = getComputedStyle(e);
      if (c.overflow !== 'visible' && c.textOverflow !== 'ellipsis' && e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0) { add('R48', `${name(e)} yazısı kesik: "${e.textContent.trim().slice(0, 24)}"`); n48++; } }); }
  // R49 (Serhat 3 Kas, K69): tablo hücresindeki öğe (rozet, etiket) kendi hücresinin dışına taşıp yandaki hücrenin üstüne binmez ("TEK OPP 22")
  { let n49 = 0; document.querySelectorAll('#out td, #tpage td, #sheet td').forEach(td => { if (n49 > 5 || !vis(td)) return; const T = td.getBoundingClientRect();
      const clip = e => { for (let x = e.parentElement; x && x !== td.parentElement; x = x.parentElement) if (getComputedStyle(x).overflowX !== 'visible') return true; return false; };   // clipped = cut, not overlapping (R48 / R25 cover cut text)
      td.querySelectorAll('i, b, span, em, small').forEach(e => { if (n49 > 5 || !vis(e) || e.children.length > 3 || !e.textContent.trim() || clip(e)) return; const r = e.getBoundingClientRect(); if (!r.width) return;
        if (r.right > T.right + 2 || r.left < T.left - 2) { add('R49', `${name(e)} "${e.textContent.trim().slice(0, 16)}" hücresinin dışına taşıyor (${name(td)})`); n49++; } }); }); }
  // R50 (Serhat 3 Kas, K71): geniş ekranda sekmeler arası geçişte sayfa zıplamaz: ilk kartın üstü her sekmede başlığın 12 px altında (±2)
  if (W >= 1080 && !['tpage', 'pl_card', 'pl_cv', 'pl_co', 'cmp2', 'cmp_pick'].includes(view) && window.scrollY < 5) { const o = document.querySelector('#out'), hb = (document.querySelector('header') || {getBoundingClientRect: () => ({bottom: 0})}).getBoundingClientRect().bottom + 12;
    const nv = document.querySelector('#nav'), f0 = nv && nv.offsetHeight > 4 ? nv : [...(o ? o.children : [])].find(c => c.offsetHeight > 4), f = f0 && f0.classList.contains('tpg') ? [...f0.children].find(c => c.offsetHeight > 20) || f0 : f0;
    if (f && Math.abs(f.getBoundingClientRect().top - hb) > 2) add('R50', `ilk kart üstü ${Math.round(f.getBoundingClientRect().top)} ≠ ${Math.round(hb)} (sekme geçişinde zıplar)`); }
  // R52 (Serhat 3 Kas: oyuncu kartında isim beyaz bir oval altında kaldı — Players'ın yeni .pch çipinin CSS'i kartın .pch'ına uydu): ana başlık metni görünür, üstünü başka bir şey örtmez
  { const ovl = !!document.querySelector('#sheet.on, #tpage.on, #cpk.on, #tnews.on'); ['#sheet .n1nm', '#tpage .tn1n h2', '#out .tn1n h2', '#out .mi.open .mtabs button b', '#out .pnl > b'].filter(q => !(ovl && q.startsWith('#out'))).flatMap(q => [...document.querySelectorAll(q)].filter(vis).slice(0, 12)).forEach(e => { const r = e.getBoundingClientRect(); if (r.bottom < 0 || r.top > H) return;
    const x = r.left + Math.min(r.width, 40) / 2, y = r.top + r.height / 2, top = document.elementFromPoint(x, y);
    const fixd = x => { for (let n = x; n && n !== document.body; n = n.parentElement) { const p = getComputedStyle(n).position; if (p === 'fixed' || p === 'sticky') return n; } return null; };   // under the tab bar / a sheet: not this rule
    if (top && top !== e && !e.contains(top) && !top.contains(e) && !top.closest('.pfpop')) {   /* S239: an open chip picker drops down over the list by design */ if (!(fixd(top) && fixd(top) !== fixd(e))) add('R52', `${name(e)} üstünde ${name(top)}`); }
    else { let n = e, bad = ''; while (n && n !== document.body) { const c = getComputedStyle(n); if (n !== e && c.backgroundColor === getComputedStyle(e).color && c.backgroundColor !== 'rgba(0, 0, 0, 0)') { bad = name(n); break; } if (c.backgroundColor !== 'rgba(0, 0, 0, 0)' || c.backgroundImage !== 'none') break; n = n.parentElement; }
      if (bad) add('R52', `${name(e)} yazı rengi zeminiyle aynı (${bad})`); } }); }
  // R51 (Serhat 3 Kas, F42): geniş ekranda Standings ve Team stats aynı görünüm: kart sayfa genişliğinde, tablo (satır çizgileri, başlık zemini) kartın iki kenarına kadar
  if (W >= 1080 && ['lg', 'lg_stats'].includes(view)) { const o = document.querySelector('#out'), c = document.querySelector('#out > .card.stand, #out > .card.lg'), t = c && c.querySelector('table');
    if (c && t && vis(t)) { const O = o.getBoundingClientRect(), C = c.getBoundingClientRect(), T = t.getBoundingClientRect();
      if (Math.abs(C.width - O.width) > 3) add('R51', `${name(c)} ${Math.round(C.width)} px, sayfa ${Math.round(O.width)} px`);
      if (T.left - C.left > 4 || C.right - T.right > 4) add('R51', `tablo kart kenarına gitmiyor (sol ${Math.round(T.left - C.left)}, sağ ${Math.round(C.right - T.right)} px)`); } }
  // R53 (Serhat 4 Kas, K99: telefonda Projection kartın en üstüne çıktı — order'ı yoktu): telefonda oyuncu kartı bölümleri okuma sırasında
  if (W < 900) { const sh = document.querySelector('#sheet.on .pc1 .n1'); if (sh) { const ord = ['.n1k', '.n1nx', '.n1cat', '.n1pj', '.n1tk', '.pnwrap', '.n1gw', '.n1own'];
    let prev = null; ord.forEach(q => { const e = sh.querySelector(q); if (!e || !vis(e)) return; const t = e.getBoundingClientRect().top;
      if (prev && t < prev[1] - 1) add('R53', `${q} ${prev[0]} bölümünün üstünde (sıra: ${ord.join(' → ')})`); prev = [q, t]; }); } }
  // R54 (Serhat 5 Kas): sayfada "false" / "undefined" / "NaN" / "null" yazısı görünmez (Ownership'te "false" çıktı)
  { const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n54 = 0; for (let t = tw.nextNode(); t && n54 < 3; t = tw.nextNode()) { const x = t.textContent.trim(); if (/^(false|undefined|NaN|null|\[object Object\])$/.test(x) && t.parentElement && vis(t.parentElement) && !t.parentElement.closest('script,style')) { add('R54', `"${x}" yazısı görünüyor (${name(t.parentElement)})`); n54++; } } }
  // R90 (K228, Wiggins #220) / R91 (F74): her oyuncunun P8 grafiği (window.__p8) gizli bir kutuda çizilir: bugünün "#sıra" etiketi
  // grafiğin çizgilerine (sezon çizgisi, geçen sezondan gelen noktalı çizgi) ve başka bir yazıya değmez; senaryo koşulu grafikte ≤ 25 karakter (… dahil)
  if (false && view === 'pl_card' && window.__p8) {   // K479: the P8 chart is no longer on the site (Outlook O2, F204) — R90 / R91 retired const D9 = JSON.parse(document.getElementById('data').textContent), box = document.createElement('div');
    box.style.cssText = 'position:fixed;left:0;top:0;width:340px;visibility:hidden;pointer-events:none'; document.body.appendChild(box); let n90 = 0, n91 = 0;
    const segX = (x1, y1, x2, y2, b) => { let u0 = 0, u1 = 1; const dx = x2 - x1, dy = y2 - y1;
      for (const [p, q] of [[-dx, x1 - b.x], [dx, b.x + b.width - x1], [-dy, y1 - b.y], [dy, b.y + b.height - y1]]) { if (p === 0) { if (q < 0) return false; } else { const u = q / p; if (p < 0) { if (u > u1) return false; if (u > u0) u0 = u; } else { if (u < u0) return false; if (u < u1) u1 = u; } } } return true; };
    Object.keys(D9.tags || {}).forEach(nm => { const h = window.__p8(nm); if (!h) return; box.innerHTML = h; const sv = box.querySelector('svg'); if (!sv) return;
      const lb = sv.querySelector('.p8nr'), segs = [];
      sv.querySelectorAll('polyline.p8l').forEach(pl => { const P = pl.getAttribute('points').trim().split(/\s+/).map(q => q.split(',').map(Number)); for (let i = 1; i < P.length; i++) segs.push([...P[i - 1], ...P[i]]); });
      sv.querySelectorAll('line.p8ly').forEach(l => segs.push(['x1', 'y1', 'x2', 'y2'].map(k => +l.getAttribute(k))));
      if (lb) { const b0 = lb.getBBox(), b = {x: b0.x + 1, y: b0.y + 2, width: b0.width - 2, height: b0.height - 4};   // the glyphs, not the line box
        const hit = segs.some(sg => segX(...sg, b)) || [...sv.querySelectorAll('text')].some(o => { if (o === lb) return false; const c = o.getBBox(); return c.x < b.x + b.width && b.x < c.x + c.width && c.y + 2 < b.y + b.height && b.y < c.y + c.height - 2; });
        if (hit && n90++ < 3) add('R90', `${nm}: bugünün etiketi "${lb.textContent}" çizgiye / yazıya değiyor`); }
      sv.querySelectorAll('.p8c').forEach(c => { const s = [...c.childNodes].filter(x => x.nodeType === 3).map(x => x.textContent).join(''); if (s.length > 25 && n91++ < 3) add('R91', `${nm}: senaryo koşulu ${s.length} karakter "${s.slice(0, 30)}"`); }); });
    box.remove(); }

  // F84 / K239 (Serhat 9 Kas, KR-10: D1 + V1 + H2 + H3) — every view's V1 chart is drawn in a hidden box and measured:
  // R110 ≤ 4 element types (played, view, scenario, out); R111 one colour one meaning (grey = played, purple = view, red only OUT,
  // orange only Today); R112 out: no Today dot, no view line over the OUT column; R113 no word on the shade; R116 every word inside the chart
  if (false && view === 'pl_card' && window.__p8) {   // K479: the P8 chart is no longer on the site (Outlook O2, F204) — R90 / R91 retired const D9 = JSON.parse(document.getElementById('data').textContent), box = document.createElement('div');
    box.style.cssText = 'position:fixed;left:0;top:0;width:340px;visibility:hidden;pointer-events:none'; box.className = 'pcd'; document.body.appendChild(box); const n = {}; const once = (id, m) => { n[id] = (n[id] || 0) + 1; if (n[id] <= 3) add(id, m); };
    const col = c => { const m = /rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?/.exec(c || ''); return m && (m[4] === undefined || +m[4] > 0) ? [+m[1], +m[2], +m[3]] : null; };
    const red = c => c[0] > 190 && c[1] < 120 && c[2] < 130, orange = c => c[0] > 220 && c[1] > 120 && c[1] < 200 && c[2] < 140;
    const pip = (x, y, P) => { let o = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [xi, yi] = P[i], [xj, yj] = P[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) o = !o; } return o; };
    Object.keys(D9.tags || {}).forEach(nm => { const h = window.__p8(nm); if (!h) return; box.innerHTML = h; const sv = box.querySelector('svg'); if (!sv) return;
      const types = new Set([...sv.querySelectorAll('[data-t]')].map(e => e.dataset.t)); if (types.size > 4) once('R110', `${nm}: ${types.size} öğe türü (${[...types].join(', ')})`);
      const byC = {}; sv.querySelectorAll('[data-k]').forEach(e => { const cs = getComputedStyle(e), halo = e.tagName === 'text' || e.matches('.p8n, .p8lg');   // a word's / dot's halo is the card colour, not a meaning
        [e.matches('.p8lyd') ? '' : cs.fill, halo ? '' : cs.stroke].forEach(v => { const c = col(v); if (!c) return; const k = c.map(Math.round).join(',');
        (byC[k] = byC[k] || new Set()).add(e.dataset.k); if (red(c) && e.dataset.k !== 'out') once('R111', `${nm}: kırmızı OUT dışında (${e.dataset.k})`); if (orange(c)) once('R111', `${nm}: turuncu Today dışında (${e.dataset.k})`); }); });
      Object.entries(byC).forEach(([c, ks]) => { if (ks.size > 1) once('R111', `${nm}: rgb(${c}) iki anlamda (${[...ks].join(' / ')})`); });
      const T = D9.tags[nm], oc = sv.querySelector('.p8out');
      if (T.role === 'out') { if (sv.querySelector('.p8n')) once('R112', `${nm}: sakatken Today noktası var`);
        if (oc) { const x1 = +oc.getAttribute('x') + +oc.getAttribute('width') - 1, vl = sv.querySelector('.p8vl'); if (vl && vl.getAttribute('points').trim().split(/\s+/).some(q => +q.split(',')[0] < x1)) once('R112', `${nm}: OUT sütununda görüş çizgisi`); } }
      const shades = [...sv.querySelectorAll('.p8band, .p8scn')].map(pg => pg.getAttribute('points').trim().split(/\s+/).map(q => q.split(',').map(Number)));
      const vb = sv.viewBox.baseVal;
      sv.querySelectorAll('text').forEach(tx => { const b = tx.getBBox(); if (!b.width) return; const ins = [[b.x + b.width / 2, b.y + b.height / 2], [b.x + 3, b.y + b.height / 2], [b.x + b.width - 3, b.y + b.height / 2]];
        if (shades.some(P => ins.some(([x, y]) => pip(x, y, P)))) once('R113', `${nm}: "${tx.textContent.slice(0, 24)}" gölgenin içinde`);
        if (b.x < vb.x - 1 || b.x + b.width > vb.x + vb.width + 1 || b.y < vb.y - 1 || b.y + b.height > vb.y + vb.height + 1) once('R116', `${nm}: "${tx.textContent.slice(0, 24)}" grafiğin dışında (kesik)`); }); });
    box.remove(); }
  // R114 (D1): one flow — one chart, no separate view box; what sits above the view entry is newer than it; no "= Top 35" chip (K239: "unchanged")
  // R115 (H2): one square per league week; a tapped square opens its summary. R116: nothing in the flow / season is cut
  { const pw = document.querySelector('#sheet.on .pnwrap'); if (pw && vis(pw)) {
    if (pw.querySelectorAll('svg.p8svg').length > 1) add('R114', `kartta ${pw.querySelectorAll('svg.p8svg').length} grafik`);
    if (pw.querySelector(':scope > .fvb')) add('R114', 'ayrı görüş kutusu var');
    const fl = pw.querySelector('.f84'), v = fl && fl.querySelector(':scope > .f84v');
    if (v) { let e = v.previousElementSibling; while (e) { if ((e.dataset.at || '') <= (v.dataset.at || '')) add('R114', `görüşün üstündeki girdi daha eski (${(e.dataset.at || '').slice(0, 16)})`); e = e.previousElementSibling; } }
    { const v1 = pw.querySelector('.v1f'); if (v1) {   // R117 (KR-13, Serhat 10 Kas): v1 card — no chart, the notes newest first, every note headline + "date | source" + text
      if (pw.querySelector('svg')) add('R117', 'v1 kartta grafik var');
      const ns = [...v1.querySelectorAll(':scope > .v1n')]; ns.forEach((n, i) => { if (i && (n.dataset.at || '') > (ns[i - 1].dataset.at || '')) add('R117', `sıra bozuk (${(n.dataset.at || '').slice(0, 16)})`);
        // F122 / S158 (Serhat 16 Kas, replaces S119): every note = a tag + headline, the text, and one "source · date" line at the bottom
        if (!n.querySelector('.v1hd .v1tg') || (n.classList.contains('v1c') && !n.querySelector('.v1hd b')) || !n.querySelector('.v1m') || !(n.querySelector('.v1hd b') || n.querySelector('p'))) add('R117', 'notta etiket / başlık / metin / kaynak · tarih eksik');
        if (n.querySelector(':scope > .v1m') && n.querySelector(':scope > .v1m') !== n.lastElementChild) add('R117', 'kaynak · tarih satırı notun en altında değil');
        { const p0 = n.querySelector(':scope > p:not(.v1one)'); if (p0 && /^[a-z]/.test(p0.textContent.trim())) add('R117', `başlık cümle ortasından bölünmüş: "${p0.textContent.trim().slice(0, 30)}"`); } });   // K375
      // t3 · R144 (Serhat 10 Kas, S83): akışta en çok 3 açık not (kalanı "Older (n)"); 7 günden eski not yok; başlıkta "Claude" yok (F96: "Analysis")
      if (ns.length > 3) add('R144', `${ns.length} açık not (en çok 3)`);
      { const nc = v1.querySelectorAll('.v1c').length; if (nc > 3) add('R144', `${nc} analiz notu (Older dahil en çok 3)`); }
      { const oc = ns.filter(n => n.classList.contains('v1c')).length; if (oc > 1) add('R144', `${oc} açık analiz notu (yalnız en yenisi açık, 12 Kas)`); }
      const old7 = [...v1.querySelectorAll('.v1n')].filter(n => n.dataset.at && Date.now() - Date.parse(n.dataset.at) > 7 * 864e5 + 6e4); if (old7.length) add('R144', `${old7.length} not 7 günden eski (${old7[0].dataset.at.slice(0, 10)})`);
      const pcl = v1.previousElementSibling; if (/Claude/.test((pcl ? pcl.textContent : '') + [...v1.querySelectorAll('.v1hd')].map(x => x.textContent).join(' '))) add('R144', 'akışta "Claude" adı var');
      // R127 (K253, S93): the newest Claude note's headline says the rest-of-season tier (ros) like its text; a dated period with its end; out → "Out until ~…, then …"
      const DD = JSON.parse(document.getElementById('data').textContent), cn = (document.querySelector('#sheet [data-cmp]') || {}).dataset, T = cn && (DD.tags || {})[cn.cmp], c1 = v1.querySelector('.v1c');
      const VN = t => ({'Top 25': 'Top 20', 'Top 50': 'Top 60', 'Top 75': 'Top 100', 'Top 80': 'Top 100', 'Top 120': 'Top 100', 'Top 125': 'Top 150', 'Top 160': 'Top 150', '160+': '150+', 'Below 150': '150+'})[t] || t;
      if (T && c1 && T.ros && (T.rv || 0) >= 11 && c1.dataset.at === T.at) { const h = c1.querySelector('.v1hd b').textContent;
        if (!h.includes(VN(T.ros))) add('R127', `başlık "${h}" ros ${T.ros} demiyor`);
        if (T.role === 'out' && !/· Out/.test(h)) add('R127', `sakat oyuncunun başlığı "${h}" Out ile başlamıyor`);
        if (T.role !== 'out' && T.tier && VN(T.tier) !== VN(T.ros) && !h.includes(VN(T.tier))) add('R127', `başlık "${h}" şimdiki kademeyi (${T.tier}) söylemiyor`); } } }
    pw.querySelectorAll('.fmk').forEach(e => { if (/^=\s*\S/.test(e.textContent.trim())) add('R114', `belirsiz işaret "${e.textContent.trim()}"`); });
    const D9 = JSON.parse(document.getElementById('data').textContent), qs = pw.querySelector('.f84qs');
    if (qs && qs.children.length !== (D9.lwk || []).length) add('R115', `${qs.children.length} kare, ${(D9.lwk || []).length} hafta`);
    if (qs && qs.querySelector('.f84q.on')) { const sm = pw.querySelector('.f84sum'); if (!sm || sm.hidden || !/^Week \d/.test(sm.textContent.trim())) add('R115', 'kareye basınca hafta özeti açılmadı'); }
    pw.querySelectorAll('.f84 *, .f84h2 *, .v1f *').forEach(e => { if (!vis(e) || e.closest('svg')) return; const cs = getComputedStyle(e); if ((cs.overflowX === 'hidden' || cs.whiteSpace === 'nowrap') && e.scrollWidth > e.clientWidth + 1 && e.children.length === 0) add('R116', `kesik yazı "${e.textContent.trim().slice(0, 30)}"`);
      const r = e.getBoundingClientRect(), pr = pw.getBoundingClientRect(); if (e.children.length === 0 && e.textContent.trim() && (r.right > pr.right + 1 || r.left < pr.left - 1)) add('R116', `"${e.textContent.trim().slice(0, 30)}" kartın dışına taşıyor`); }); } }
  // R85 (Serhat 8 Kas akşam, F65 / F66): Players üstü: "N players" listedeki satır sayısı; Filters rozetindeki sayı × çip sayısı (gizli / eski filtre yok — K205)
  { const pc = document.querySelector('#out #pcnt'), tb = document.querySelector('#out .plt'); if (pc && vis(pc) && tb) { const n = +(pc.querySelector('b') || {}).textContent, m = [...tb.querySelectorAll('tbody tr[data-q]')].filter(t => t.style.display !== 'none').length;
    if (n !== m && !(n === 0 && !tb.querySelector('tbody tr'))) add('R85', `sayaç ${n}, listede ${m} oyuncu`);
    const bd = document.querySelector('#out .pf2 [data-pfb] em'), k = document.querySelectorAll('#out .pf2 .pach').length, po = !!document.querySelector('#out .pfp2'); if (!po && (bd ? +bd.textContent : 0) !== k)   /* K423: with the panel open the chips are not shown */ add('R85', `Filters rozeti ${bd ? bd.textContent : 0}, çip ${k}`); } }
  // R100 (K231, Serhat 8 Kas gece): Players → Filters paneli tek ızgarada: her bölümün ilk çipi aynı sol kenarda, bir bölümün çipleri eşit en / boy, yazısı kesilmez; Reset sol kenarda, "Show N players" sağ kenarda; Target sıralaması yok
  { const pp = document.querySelector('#out .pf2 .pfp2:not(.pf3)'); if (pp && vis(pp)) {   /* F139: the What · Order panel has its own rule (R178) */ const gs = [...pp.querySelectorAll('.pchips')].filter(vis), L = gs.map(g => g.getBoundingClientRect().left), R = gs.map(g => g.getBoundingClientRect().right);
    if (Math.max(...L) - Math.min(...L) > 1 || Math.max(...R) - Math.min(...R) > 1) add('R100', `çip bölümleri hizasız (sol ${L.map(Math.round).join('/')}, sağ ${R.map(Math.round).join('/')})`);
    gs.forEach(g => { const cs = [...g.querySelectorAll('.pfc')].filter(vis), ws = cs.map(c => c.getBoundingClientRect().width), hs = cs.map(c => c.getBoundingClientRect().height);
      if (cs.length && (Math.max(...ws) - Math.min(...ws) > 1 || Math.max(...hs) - Math.min(...hs) > 1)) add('R100', `${g.className}: çip en / boy farklı`);
      cs.forEach(c => { if (c.scrollWidth > c.clientWidth + 1) add('R100', `çip yazısı kesik: ${c.textContent.trim()}`); }); });
    const rs = pp.querySelector('.pfrst'), go = pp.querySelector('.pfgo');
    if (rs && go && gs.length && (Math.abs(rs.getBoundingClientRect().left - Math.min(...L)) > 1 || Math.abs(go.getBoundingClientRect().right - Math.max(...R)) > 1)) add('R100', 'Reset / Show satırı ızgaraya hizasız');
    if (pp.querySelector('[data-psort="wt"]')) add('R100', 'Target sıralaması hâlâ var'); } }
  // R56 (Serhat 6 Kas): kart penceresi kaydırma çubuğuna yer ayırmaz / çubuk çizmez (masaüstünde başlık bandının yanında beyaz şerit kaldı; QA tarayıcısı çubukları gizlediği için görüntüden yakalanmaz)
  { const bx = document.querySelector('.sheet.pcs .box'); if (bx && vis(bx)) { const cs = getComputedStyle(bx); if (cs.scrollbarGutter.includes('stable') || cs.scrollbarWidth !== 'none') add('R56', `kart penceresi kaydırma çubuğu ayırıyor (gutter ${cs.scrollbarGutter}, width ${cs.scrollbarWidth})`); } }
  // R57 (Serhat 8 Kas, K192): geniş ekranda sol menüdeki her tıklanabilir öğe (sekme, alt öğe, daralt düğmesi) en az 44 px yüksek (tablette parmakla basılır)
  if (W >= 1080) document.querySelectorAll('#rail button').forEach(b => { if (vis(b) && b.getBoundingClientRect().height < 43.5) add('R57', `${name(b)} ${Math.round(b.getBoundingClientRect().height)} px < 44`); });
  // R58 (Serhat 8 Kas, F63): geniş ekranda Matchups listesi kapalıyken iki takımın oyuncu tablosu yan yana görünür (1080–1439 dahil)
  if (view === 'mu_cl' && W >= 1080) { const ts = [...document.querySelectorAll('#out .mwt .wt')].filter(vis).map(t => t.getBoundingClientRect());
    if (ts.length !== 2 || Math.abs(ts[0].top - ts[1].top) > 2 || ts[0].right > ts[1].left) add('R58', `liste kapalı: ${ts.length} takım tablosu, yan yana değil`); }
  // R80 (Serhat 8 Kas, F69): geniş ekranda Matchups listesi kapalıyken ~140 px şerit: her maç tek satır (kısa adlar) görünür, açık maç tek ve turuncu zeminli
  if (view === 'mu_cl' && W >= 1080) { const l = document.querySelector('#out .mw > .mwl'), it = [...document.querySelectorAll('#out .mw > .mwl > .mwi')].filter(vis);
    if (!l || !vis(l) || Math.abs(l.getBoundingClientRect().width - 140) > 2) add('R80', `kapalı liste şeridi ${l && vis(l) ? Math.round(l.getBoundingClientRect().width) : 0} px ≠ 140`);
    else { if (!it.length || it.some(e => e.getBoundingClientRect().bottom > H + 1 || e.getBoundingClientRect().height > 80)) add('R80', `şeritte ${it.length} maç, hepsi tek satır ve ekranda değil`);
      if (it.filter(e => e.classList.contains('on')).length !== 1) add('R80', 'şeritte seçili maç tek değil'); } }
  // R95 (Serhat 8 Kas gece, K229): maç sayısı ("29⁺² /37") ile skor kutuları kesişmez (Matchups listesi / başlığı, telefon satırları, Haram) — F71'in noktaları Haram'da skorun üstüne biniyordu
  if (['mu', 'mu_cl', 'mu_team', 'mu_today', 'haram'].includes(view)) document.querySelectorAll('#out .mu-gp').forEach(g => { if (!vis(g)) return; const row = g.closest('.mwi, .mwh, .mh2, .mr, .hvs'); if (!row) return;
    const rs = [g, ...g.querySelectorAll('*')].filter(vis).map(e => e.getBoundingClientRect()), a = {left: Math.min(...rs.map(r => r.left)), right: Math.max(...rs.map(r => r.right)), top: Math.min(...rs.map(r => r.top)), bottom: Math.max(...rs.map(r => r.bottom))};   // the box and everything spilling out of it
    row.querySelectorAll('.sc, .ms').forEach(x => { if (!vis(x) || x.contains(g)) return; const b = x.getBoundingClientRect();
      if (a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5) add('R95', `maç sayısı "${g.textContent.trim()}" skorla kesişiyor (${row.className.split(' ')[0]})`); }); });
  // R81 (Serhat 8 Kas, F73): My team / takım sayfası Roster gün çipleri en az 44 px yüksek, takvim düğmesi görünür, çipler birbirine binmez
  if (view === 'team' || view === 'tpage') { const inV = c => { const sc = c.closest('.rd-sc'); if (!sc) return true; const a = c.getBoundingClientRect(), b = sc.getBoundingClientRect(); return a.right > b.left + 1 && a.left < b.right - 1; };   // F108: a day scrolled out of the strip is clipped, not under Season
    const cs = [...document.querySelectorAll('.rd-strip .rd-c, .rd-strip .rd-cal')].filter(c => vis(c) && inV(c));
    if (cs.length && (cs.some(c => c.getBoundingClientRect().height < 44) || !document.querySelector('.rd-strip .rd-cal'))) add('R81', 'Roster gün çipi < 44 px ya da takvim yok');
    cs.forEach((c, i) => { const n = cs[i + 1]; if (n && n.classList.contains('rd-c') && c.getBoundingClientRect().right > n.getBoundingClientRect().left + 0.5) add('R81', 'Roster gün çipleri üst üste'); }); }
  // R120 (Serhat 9 Kas, F83): Roster gün şeridi bu haftanın kalan günleri + "Week N+1" ayracı + gelecek haftanın 7 günü; geniş ekranda (≥1080) şerit kaymıyorsa çipler satırı doldurur (son çip ile şeridin sağı arası ≤ 8 px)
  // R124 (K256, Serhat 10 Kas): Matchups geniş ekranda iki takımın oyuncu tablosu da görülebilir: 1080–1439 liste açıkken "benim | rakip" sekmeleri (2 düğme, biri seçili); başlıktaki her takım adının yanında ayrı takım sayfası bağlantısı (›), adın kendisi takım sayfası açmaz
  if (['mu', 'mu_cl'].includes(view) && W >= 1080) { const h = document.querySelector('#out .mwh'), mw = document.querySelector('#out .mw');
    if (h) { if (h.querySelectorAll('.mwtp').length) add('R124', 'başlıkta ayrı › düğmesi var (K361: ad bağlantı)'); if (h.querySelectorAll('b[data-wsd]').length !== 2) add('R124', 'başlıkta iki takım adı bağlantısı yok');
      const t = [...document.querySelectorAll('#out .mwt > div')].filter(vis).length, sw = document.querySelector('#out .mwsw');
      if (t < 2) { if (!vis(sw) || sw.querySelectorAll('[data-wsd]').length !== 2 || sw.querySelectorAll('[aria-pressed="true"]').length !== 1) add('R124', 'tek tablo var ama benim | rakip sekmeleri yok'); }
      else if (vis(sw)) add('R124', 'iki tablo yan yana iken sekmeler görünüyor'); } }
  // t3 · R140 (F94, Serhat 10 Kas): NBA › Standings'te L10 yok; "Owned" = o NBA takımının lig kadrolarındaki (IL dahil) oyuncu sayısı
  if (view === 'nba_st') { const DD = JSON.parse(document.getElementById('data').textContent), own = {};
    Object.values(DD.rosters || {}).forEach(pl => pl.forEach(p => { const t = (DD.nbaTeam || {})[p.name] || p.nba; if (t) own[t] = (own[t] || 0) + 1; }));
    const ths = [...document.querySelectorAll('#out .nbt th')].map(e => e.textContent.trim().toUpperCase());
    if (ths.includes('L10')) add('R140', 'L10 sütunu var'); if (!ths.includes('OWNED')) add('R140', 'Owned sütunu yok');
    let n = 0; document.querySelectorAll('#out tr[data-nbt]').forEach(r => { const c = r.querySelector('td.nbown'); if ((!c || +c.textContent !== (own[r.dataset.nbt] || 0)) && n++ < 2) add('R140', `${r.dataset.nbt}: Owned ${c ? c.textContent : 'yok'} ≠ ${own[r.dataset.nbt] || 0}`); }); }
  // t3 · R141 (F95): box score'da uzun adlar takma adla değil ("NAW" / "Mamu" yerine "N. Alexander-W." / "S. Mamukelashvili"; sığmazsa soyadı)
  if (['games', 'games_day'].includes(view)) { const PN = (JSON.parse(document.getElementById('data').textContent).pnames) || {}; let n = 0;
    document.querySelectorAll('#out .gbx tr[data-pc] td.gn [data-fit]').forEach(e => { const k = PN[e.closest('tr').dataset.pc]; const t = (e.dataset.orig || e.textContent).trim(); if (vis(e) && k && k[0].length > 14 && k[1] !== k[0] && t === k[1] && n++ < 3) add('R141', `"${t}" takma ad (${k[0]})`); }); }   // the first form (pshort); the fit chain may still end on the nickname when nothing else fits (G8)
  // t3 · R142 (F98): telefonda / iPad dikeyde "All games" satırında açık bir düğme: kapalıyken "Show all box scores ▾", açıkken "Hide box scores ▴"; YOU rozeti düğmenin dışında
  if (['games', 'games_day'].includes(view) && W < 1080) { const b = document.querySelector('#out .gl-allw [data-gall]'), on = view === 'games_day';
    if (!b || !vis(b) || b.tagName !== 'BUTTON') add('R142', '"Show all box scores" düğmesi yok');
    else { const t = b.textContent.trim(); if (on ? !/^Hide box scores/.test(t) : !/^Show all box scores/.test(t)) add('R142', `düğme yazısı "${t}"`); if (b.querySelector('.gtag')) add('R142', 'YOU rozeti düğmenin içinde'); } }
  // R125 (F89 / F90, Serhat 10 Kas): NBA › Games geniş ekranda liste açılışta katlı; box score'larda "Team" toplam satırı yok
  if (['games', 'games_day'].includes(view)) { if (W >= 1080 && !document.querySelector('#out .gl-fl, #out .g3w')) add('R125', 'geniş ekranda maç listesi açık geldi (katlı olmalı)');
    const tt = [...document.querySelectorAll('#out tr.gl-tot, #out tr.dvtot')].filter(vis).length; if (tt) add('R125', `${tt} "Team" toplam satırı var`); }
  // G30 (F91, Serhat 10 Kas: "sadece metin içi linkler çizgili"): basılabilir takım / oyuncu adlarında alt çizgi yok (metin içindeki <a> linkleri hariç)
  { let n = 0, ex = ''; document.querySelectorAll('#out [data-tm], #out [data-pc], #tpage [data-tm], #tpage [data-pc], #sheet [data-tm], #sheet [data-pc]').forEach(e => { if (n > 3 || !vis(e)) return;
      [e, ...e.querySelectorAll('*')].forEach(x => { if (x.closest('a[href]') || x.closest('.gpx, .tapf') || (x.closest('.pln') && x.closest('p'))) return; const t = [...x.childNodes].some(c => c.nodeType === 3 && c.textContent.trim()); if (t && /underline/.test(getComputedStyle(x).textDecorationLine) && !/dotted/.test(getComputedStyle(x).textDecorationStyle)) { n++; ex = ex || name(x); } }); });
    if (n) add('G30', `basılabilir adın altında çizgi: ${ex}`); }
  // R123 (K252, Serhat 10 Kas): gün çipi iki satır ("Wed 11" / "8 games"), boş satır yok, "play" yok; yeşil sayı yalnız bugünün çipinde
  if (view === 'team' || view === 'tpage') document.querySelectorAll('.rd-sc .rd-c[data-tpday]').forEach(c => { if (!vis(c)) return; const ls = [...c.children].filter(vis);
    if (ls.length !== 2 || ls.some(x => !x.textContent.replace(/\u00a0/g, '').trim())) add('R123', `gün çipi ${ls.length} satır / boş satır: "${c.textContent.trim()}"`);
    const em = c.querySelector('em'); if (em && !/^\d+ games?$/.test(em.textContent.trim())) add('R123', `sayı satırı "${em.textContent.trim()}" (N games olmalı)`);
    if (em && !c.classList.contains('td')) { const [r, g, b] = (getComputedStyle(em).color.match(/[\d.]+/g) || []).map(Number); if (g > r + 40 && g > b + 20) add('R123', `bugün olmayan çipte yeşil sayı: "${c.textContent.trim()}"`); } });
  if (view === 'team' || view === 'tpage') document.querySelectorAll('.rd-sc').forEach(sc => { if (!vis(sc)) return; const wk = sc.querySelector('.rd-wk');
    if (wk) { let n = 0; for (let e = wk.nextElementSibling; e; e = e.nextElementSibling) if (e.matches('.rd-c[data-tpday]')) n++; if (n < 7) add('R120', `ayraçtan sonra ${n} gün (gelecek hafta 7 gün olmalı)`); }
    if (W >= 1080 && sc.scrollWidth <= sc.clientWidth + 1) { const l = [...sc.children].at(-1), g = sc.getBoundingClientRect().right - l.getBoundingClientRect().right; if (g > 8) add('R120', `gün çiplerinin sağında ${Math.round(g)} px boşluk`); } });
  // R134 (F92, Serhat 10 Kas): Roster gün şeridi açılışta Today seçili ve şeritte tam görünür; şerit bu haftanın Pazartesi'sinden başlar; "Week N" ayracı çip değil (zemin yok, yazı "Week N")
  if (view === 'team' || view === 'tpage') document.querySelectorAll('.rd-sc').forEach(sc => { if (!vis(sc)) return; const td = sc.querySelector('.rd-c.td');
    if (!td || td.getAttribute('aria-pressed') !== 'true') add('R134', 'açılışta Today seçili değil');
    else { const a = td.getBoundingClientRect(), b = sc.getBoundingClientRect(); if (a.left < b.left - 1 || a.right > b.right + 1) add('R134', `Today şeritte görünmüyor (${Math.round(a.left)}–${Math.round(a.right)} / ${Math.round(b.left)}–${Math.round(b.right)})`); }
    const d0 = (sc.querySelector('.rd-c[data-tpday]') || {dataset: {}}).dataset.tpday; if (d0 && sc.querySelector('.rd-wk') && new Date(d0 + 'T12:00:00Z').getUTCDay() !== 1 && !(new Date(d0 + 'T12:00:00Z').getUTCDay() === 0 && sc.querySelectorAll('.rd-c[data-tpday]')[1] && new Date(sc.querySelectorAll('.rd-c[data-tpday]')[1].dataset.tpday + 'T12:00:00Z').getUTCDay() === 1)) add('R134', `şerit Pazartesi'den başlamıyor (${d0})`);   // K358 (16 Kas): on a Monday yesterday (Sunday) comes first
    sc.querySelectorAll('.rd-wk').forEach(k => { const bg = getComputedStyle(k).backgroundColor; if (!/rgba\(0, 0, 0, 0\)|transparent/.test(bg)) add('R134', 'Week ayracı çip gibi (zemin var)'); if (!/^week \d+(-[12])?$/i.test(k.textContent.trim())) add('R134', `Week ayracı yazısı "${k.textContent.trim()}"`); }); });
  // R135 (F93, Serhat 10 Kas): telefonda (<700) Matchups sayfasında oyuncu tablosu / takım sekmesi yok; üstteki iki takım alanı alttan açılan pencereyi açar; pencerede ✕, "Team page ›", tablo
  if (['mu', 'mu_team', 'mu_today'].includes(view)) { const ms = document.querySelector('#out #mus');
    if (W < 700) { const op = document.querySelector('#out .mi.open'); if (op) { if (op.querySelector('.ptb, .mtabs')) add('R135', 'telefonda sayfada oyuncu tablosu / sekme var'); if (op.querySelectorAll('[data-mus]').length !== 2) add('R135', 'iki takım alanı pencere açmıyor'); }
      if (view !== 'mu') { if (!vis(ms)) add('R135', 'takım penceresi açılmadı'); else { if (!ms.querySelector('[data-musx]') || !ms.querySelector('.musp[data-tm], .mush [data-tm]')) add('R135', 'pencerede ✕ / Team page yok'); if (!ms.querySelector('.ptb')) add('R135', 'pencerede tablo yok');
        const b = ms.querySelector('.box').getBoundingClientRect(); if (b.bottom > H + 1 || b.top < 0) add('R135', 'pencere ekrandan taşıyor'); } } }
    else if (ms || document.querySelector('#out [data-mus]')) add('R135', 'geniş ekranda alttan pencere var'); }
  // R136 (K265): maç sayısında alt çizgi yok (noktalı dahil); telefonda dışarıda sayılan oyuncu varsa sayının yanında "N out" görünür
  document.querySelectorAll('#out .mu-gp, #out .mu-gp .mu-n').forEach(e => { if (!vis(e)) return; if (/underline/.test(getComputedStyle(e).textDecorationLine)) add('R136', `maç sayısı "${e.textContent.trim().slice(0, 12)}" altı çizili`); });
  // S253 (Serhat 21 Kas): phones no longer show "+N out" by the Matchups count (it is in the team sheet's games bar)
  // R137 (K264): skor altındaki maç farkı rozeti "UC +1 game left" biçiminde (kalan maç farkı açıkça)
  document.querySelectorAll('#out .mu-edge').forEach(e => { if (vis(e) && !/^(\S+ \+\d+ games? left|even games left)$/.test(e.textContent.trim())) add('R137', `rozet "${e.textContent.trim()}"`); });
  // R138 (K266): Haram "Avg vs the league": sol "2 GP · 30 left", sağ "All 13 teams"; alt çizgi yok
  if (view === 'haram') { const l = document.querySelector('#out .hero .hme small'), r = document.querySelector('#out .hero .mt.r.hv1 b');
    if (vis(l) && !/^\d+ GP( · \d+ left)?$/.test(l.textContent.trim())) add('R138', `sol alt yazı "${l.textContent.trim()}"`);
    if (vis(l) && [l, ...l.querySelectorAll('*')].some(x => /underline/.test(getComputedStyle(x).textDecorationLine))) add('R138', 'sol alt yazı altı çizili');
    if (vis(r) && !/^All \d+ teams$/.test(r.textContent.trim())) add('R138', `sağ başlık "${r.textContent.trim()}"`); }
  // R139 (K263): kadro satırının alt satırında "missed Mon" / "miss Mon" varsa satır kesilmez (sığmazsa kısalır; Today'de sığmazsa düşer)
  if (view === 'team' || view === 'tpage') document.querySelectorAll('.tpml').forEach(x => { if (!vis(x)) return; const sm = x.closest('small'); if (sm.scrollWidth > sm.clientWidth + 1) add('R139', `"${sm.textContent.trim()}" kesik`); });
  // R121 (Serhat 6 Kas, K180): Players'ta Claude etiketi çipi seçiliyken (Out hariç) "Not played yet" listesindeki her oyuncu o etiketlerden birini taşır
  if (view.startsWith('pl')) { const tg = String(localStorage.getItem('ptags') || '').split(',').filter(Boolean), LB = ['CORE', 'ROSTER', 'BUBBLE', 'STREAM', 'WATCH', 'STASH', 'SELL HIGH', 'BUY LOW'], sl = tg.filter(x => LB.includes(x));
    if (sl.length && !tg.includes('Out')) { let DT = null; try { DT = JSON.parse(document.getElementById('data').textContent).tags || {}; } catch (x) {}
      if (DT) document.querySelectorAll('#out .pinj tr[data-pc]').forEach(r => { const l = String((DT[r.dataset.pc] || {}).label || '').split(' · ').map(x => x.trim()); if (!l.some(x => sl.includes(x))) add('R121', `"Not played yet" filtreye uymuyor: ${r.dataset.pc}`); }); } }
  // R55 (Serhat 5 Kas): geniş ekranda sol menünün üstü başlığın en çok 80 px altında (iPad yatayda menü sayfanın ortasına düştü)
  if (W >= 1080) { const rl = document.querySelector('#rail'), h = document.querySelector('header'); if (rl && h && vis(rl)) { const d = rl.getBoundingClientRect().top - h.getBoundingClientRect().bottom; if (d > 80) add('R55', `sol menü başlığın ${Math.round(d)} px altında`); } }
  // R128 (F96, Serhat 10 Kas): kullanıcıya görünen hiçbir metinde (görünen yazı, title, aria-label, alt) "Claude" yok — sayfa, takım sayfası, oyuncu kartı, ayarlar
  { const seen = new Set(), hit = (e, w) => { const k = (e.className && typeof e.className === 'string' ? e.className.trim().split(/\s+/)[0] : e.tagName) + ' ' + w; if (seen.has(k)) return; seen.add(k);
      add('R128', `"Claude" ${w}: ${name(e)}${e.closest('.pnwrap') ? ' (kart notları, feedBlock)' : ''}`); };
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {acceptNode: n => n.parentElement && n.parentElement.closest('script, style, template') ? 2 : 1});
    while (tw.nextNode()) { const n = tw.currentNode, e = n.parentElement; if (/claude/i.test(n.textContent) && vis(e)) hit(e, 'yazıda'); }
    document.querySelectorAll('[title], [aria-label], [alt], [placeholder]').forEach(e => { for (const a of ['title', 'aria-label', 'alt', 'placeholder']) if (/claude/i.test(e.getAttribute(a) || '')) hit(e, a); }); }
  // R151 (K289, F104, F105; S126–S128): oyuncu kartı. Banttaki durum etiketi (.pinj) fotoğrafın (.pph) altına girmez ve kartın dışına taşmaz; telefonda kısa
  // hâli (Q / DTD / Out) görünür. Sıradaki maç varsa Games'in başında Upcoming: 1–4 satır, her satırda gün ve rakip, kartın içinde, satırlar taşmaz. "Next week"
  // kutusu varsa dokununca açılan listenin (.n1nw) satırı vardır (açık değilken gizli).
  { const sh = document.querySelector('#sheet.on .box');
    if (sh) { const b = sh.getBoundingClientRect(), tg = [...sh.querySelectorAll('.n1band .pinj')].find(vis), ph = [...sh.querySelectorAll('.n1band .pph')].find(vis);
      if (tg) { const r = tg.getBoundingClientRect(); if (r.right > b.right + 0.5) add('R151', 'durum etiketi kartın dışına taşıyor');
        if (ph) { const q = ph.getBoundingClientRect(); if (r.right > q.left + 2 && r.left < q.right - 2 && r.bottom > q.top + 2 && r.top < q.bottom - 2) add('R151', `durum etiketi fotoğrafın altına giriyor ("${tg.textContent.trim().slice(0, 30)}")`); }
        if (tg.scrollWidth > tg.clientWidth + 1) add('R151', 'durum etiketi kesiliyor');
        if (innerWidth < 700 && [...tg.querySelectorAll('.ijL')].some(vis)) add('R151', 'telefonda durumun uzun hâli görünüyor'); }
      const up = [...sh.querySelectorAll('.n1up')].find(e => e.offsetParent), rows = up ? [...up.querySelectorAll('.n1ur')] : [];
      if (up) { if (rows.length < 1 || rows.length > 4) add('R151', `Upcoming: ${rows.length} satır (1–4 olmalı)`);
        const u = up.getBoundingClientRect(); if (u.left < b.left - 0.5 || u.right > b.right + 0.5) add('R151', 'Upcoming kartın dışında');
        rows.forEach(r => { if (!/(vs|@) [A-Z]{2,4}/.test(r.textContent)) add('R151', 'Upcoming kutusunda rakip yok'); if (r.scrollWidth > r.clientWidth + 1) add('R151', `Upcoming kutusu taşıyor: ${r.textContent.trim().slice(0, 24)}`); });
        const ys = rows.map(r => Math.round(r.getBoundingClientRect().top)), xs = rows.map(r => r.getBoundingClientRect().left); if (new Set(ys).size > 1) add('R151', 'Upcoming kutuları yan yana değil'); if (xs.some((x, i) => i && x <= xs[i - 1])) add('R151', 'Upcoming sırası soldan sağa (en yakın solda) değil'); }
      const nx = sh.querySelector('[data-nxw]'), pn = sh.querySelector('.n1nw');
      if (nx && (!pn || !pn.querySelector('.q3st > *, .n1nwr'))) add('R151', '"Next week" kutusunun haftalar listesi boş');   // K509: the list is the .q3 strip now (F180)
      if (pn && !pn.hidden && vis(pn)) { const r = pn.getBoundingClientRect(); if (r.left < b.left - 0.5 || r.right > b.right + 0.5) add('R151', 'haftalar listesi kartın dışında'); } } }
  // R152 (S129, Serhat 14 Kas): Matchups'ta canlı "+n" yanıp sönmez; oynanan maç sayısı toplamdan büyük yazılmaz; açık eşleşmede "● Live" etiketi yok.
  document.querySelectorAll('#out .mu-gp .mu-lv, #out .mu-gp .mu-ld').forEach(e => { if (vis(e) && getComputedStyle(e).animationName !== 'none') add('R152', 'canlı maç sayısı yanıp sönüyor'); });
  document.querySelectorAll('#out .mu-gp').forEach(g => { const n = g.querySelector('.mu-n'), o = g.querySelector('.mu-of'); if (n && o && vis(n) && vis(o) && parseFloat(getComputedStyle(n).fontSize) > parseFloat(getComputedStyle(o).fontSize) + 0.5) add('R152', `oynanan maç sayısı toplamdan büyük (${getComputedStyle(n).fontSize} / ${getComputedStyle(o).fontSize})`); });
  if ([...document.querySelectorAll('#out .mst.lv, #out .mu-st .lv')].some(vis)) add('R152', 'açık eşleşmede "● Live" etiketi var');
  // R153 (S133, Serhat 14 Kas): oynanan / toplam maç sayısı aynı yazı tipi ve kalınlıkta (K292); Compare ve arama penceresi takım penceresinin üstünde (K291);
  // telefonda arama penceresi az sonuçta da üstten başlar (K295); Team gün şeridinde Season solda sabit (F108); kartta ayrı Ownership satırı yok (F109).
  document.querySelectorAll('#out .mu-gp').forEach(g => { const n = g.querySelector('.mu-n'), o = g.querySelector('.mu-of'); if (!(n && o && vis(n) && vis(o))) return; const a = getComputedStyle(n), b = getComputedStyle(o);
    if (a.fontFamily !== b.fontFamily || a.fontWeight !== b.fontWeight) add('R153', `oynanan / toplam maç sayısı farklı yazı tipinde (${a.fontFamily.split(',')[0]} ${a.fontWeight} / ${b.fontFamily.split(',')[0]} ${b.fontWeight})`); });
  { const z = q => { const e = document.querySelector(q); return e ? +getComputedStyle(e).zIndex || 0 : null; }, m = z('#mus'), c = z('#cmp.on'), k = z('#cpk.on');
    if (m != null && ((c != null && c <= m) || (k != null && k <= m))) add('R153', 'Compare / arama penceresi takım penceresinin arkasında');
    const kb = document.querySelector('#cpk.on .cpkb'); if (kb && W < 700 && kb.getBoundingClientRect().top > 60) add('R153', `arama penceresi üstten başlamıyor (üst ${Math.round(kb.getBoundingClientRect().top)} px): az sonuçta klavyenin altında kalır`);
    if ([...document.querySelectorAll('.rd-sc .rd-sea')].some(vis)) add('R153', 'Team gün şeridinde Season kayan günlerin içinde (solda sabit olmalı)');
    if ([...document.querySelectorAll('#sheet.on .n1own')].some(vis)) add('R153', 'kartta ayrı Ownership satırı var (Draft / Waiver kutusunun içinde olmalı)'); }
  // R180 (K530 / K557, Serhat 22 Kas 16:19: "3 kere düzelt dedim"): in a box score a bench row (tr.gbn) is faded all through — its numbers have the
  // same colour and weight whether the player is mine, my opponent's or nobody's
  { const bn = [...document.querySelectorAll('.gbx tbody tr.gbn')].filter(vis), ref = bn.find(r => !r.classList.contains('me') && !r.classList.contains('opw'));
    if (ref) { const c0 = ref.querySelector('td:not(.gn)'), st = c0 && getComputedStyle(c0);
      bn.filter(r => r.classList.contains('me') || r.classList.contains('opw')).forEach(r => { const c = r.querySelector('td:not(.gn)'); if (c && st) { const q = getComputedStyle(c);
        if (q.color !== st.color || q.fontWeight !== st.fontWeight) add('R180', `yedek satırı soluk değil: ${(r.querySelector('td.gn b') || r).textContent.trim().slice(0, 20)}`); } }); } }
  // R198 (K781, Serhat 2 Ara 11:45: "bench'teki oyuncuları silik yapıyoruz, tagleri okunmuyor"): a label chip / injury tag in a bench row has
  // the same colour as the same chip in a starter row
  { const chipC = sel => { const m = {}; document.querySelectorAll(sel).forEach(e => { if (vis(e)) { const k = e.className.replace(/\s+/g, ' ').trim(); m[k] = m[k] || getComputedStyle(e).color; } }); return m; };
    const st = chipC('.gbx tbody tr:not(.gbn) td.gn .gl-lb, .gbx tbody tr:not(.gbn) td.gn .itag'), bn = chipC('.gbx tbody tr.gbn td.gn .gl-lb, .gbx tbody tr.gbn td.gn .itag');
    Object.keys(bn).forEach(k => { if (st[k] && st[k] !== bn[k]) add('R198', `yedek satırındaki etiket soluk: ${k}`); }); }
  // R181 (K607, Serhat 23 Kas 13:41, PC: Waiver / Draft as bare browser buttons): no visible button keeps the browser's default look (grey face, outset border)
  document.querySelectorAll('button').forEach(e => { if (!vis(e)) return; const c = getComputedStyle(e), r = e.getBoundingClientRect(); if (r.width < 4 || r.height < 4) return;
    if (/outset/.test(c.borderStyle) || ['rgb(239, 239, 239)', 'rgb(240, 240, 240)', 'rgb(233, 233, 237)'].includes(c.backgroundColor)) add('R181', `tarayıcı varsayılan düğmesi: ${name(e)} "${e.textContent.trim().slice(0, 24)}"`); });
  // R182 (K624): matchup list separators are straight inset lines, not the rounded rows' shadow
  document.querySelectorAll('#out .mw>.mwl>.mwi+.mwi').forEach(e => { if (!vis(e)) return; const c = getComputedStyle(e); if (c.boxShadow !== 'none' && !e.classList.contains('on') && !e.classList.contains('mine')) add('R182', `eşleşme satırı ayırıcısı gölge: ${e.textContent.trim().slice(0, 20)}`); });
  // R183 (K625): Players › Draft $ holds the draft price only — no waiver price
  document.querySelectorAll('#out .lgt td.dpc .wvt, #out .lgt td.dpv .wvt').forEach(e => { if (vis(e)) add('R183', `Draft $ sütununda waiver fiyatı: ${e.closest('tr').dataset.pc || ''}`); });
  // R184 (K626): wide Players (several teams' players) has the short Team column, one cell a row
  if (W >= 1080 && ['pl', 'pl_day'].includes(view)) { const t = document.querySelector('#out .lgt.pl2'); if (t && vis(t)) { const n = t.querySelectorAll('tbody tr[data-pc]').length, m = t.querySelectorAll('tbody td.tmc').length;
    if (!t.querySelector('thead th.tmc') || m !== n) add('R184', `Team sütunu yok ya da eksik (${m}/${n})`);
    t.querySelectorAll('tbody td.tmc').forEach(td => { if (td.scrollWidth > td.clientWidth + 1) add('R184', `Team hücresi taşıyor: ${td.textContent}`); }); } }
  // R185 (K628): card notes — GAME and OUR TAKE tags have different colours
  { const g = [...document.querySelectorAll('#sheet .v1tg-g')].find(vis), a = [...document.querySelectorAll('#sheet .v1tg-a')].find(vis);
    if (g && a && getComputedStyle(g).color === getComputedStyle(a).color) add('R185', 'GAME ve OUR TAKE etiketleri aynı renkte'); }
  // R186 (K629): Labels on — wide: an "Our call" column whose chips fit; narrow: chips by the names
  if (view === 'pl_lab') { const t = document.querySelector('#out .lgt.pl2'); if (t && vis(t)) {
    if (W >= 1080) { if (!t.querySelector('thead th.ocl')) add('R186', 'Labels açık ama Our call sütunu yok');
      t.querySelectorAll('tbody td.ocl').forEach(td => { if (td.scrollWidth > td.clientWidth + 1) add('R186', `Our call hücresi taşıyor: ${td.closest('tr').dataset.pc}`); }); }
    else if (!t.querySelector('tbody td.pn .tgb')) add('R186', 'Labels açık ama adların yanında çip yok'); } }
  // R187 (K633): News › Waivers — every block on one left / right edge, the number boxes do not overflow
  // R193 (K663): last night's note — chip instead of the date; card Games row green
  document.querySelectorAll('#sheet .v1hd .v1ln').forEach(c => { const b = c.parentElement.querySelector('b'); if (b && /^[A-Z][a-z]{2} \d{1,2}\b/.test(b.textContent.trim())) add('R193', 'LAST NIGHT çipi var ama tarih de duruyor'); if (getComputedStyle(c).backgroundColor === 'rgba(0, 0, 0, 0)') add('R193', 'LAST NIGHT çipinin zemini yok'); });
  document.querySelectorAll('#sheet .g2r.g2ln').forEach(r => { if (vis(r) && getComputedStyle(r).backgroundColor === 'rgba(0, 0, 0, 0)') add('R193', 'dün gecenin maç satırı yeşil değil'); });
  // R195 (K651): dark theme — an open drop-down menu stands apart from the page (background differs, border visible)
  if (document.documentElement.dataset.theme === 'dark') document.querySelectorAll('.pfpop').forEach(e => { if (!vis(e)) return; const c = getComputedStyle(e), bg = getComputedStyle(document.body).backgroundColor, cd = getComputedStyle(document.documentElement).getPropertyValue('--card').trim();
    if (c.backgroundColor === bg || c.backgroundColor.replace(/\s/g, '') === cd.replace(/\s/g, '')) add('R195', 'koyu tema: açılır menü zemini sayfa / kartla aynı'); });
  // R196 (F210): a two-week matchup is W7-1 / W7-2 in Schedule and on the card; its team screen has 1st wk / 2nd wk / Total
  if (view === 'nba_sch') { const hs = [...document.querySelectorAll('.scht th[data-schwk] b')].map(b => b.textContent.replace(/P$/, '').trim()); if (hs.includes('W7') || (hs.includes('W7-1') !== hs.includes('W7-2'))) add('R196', 'Schedule: W7 iki sütun değil (W7-1 / W7-2)'); }
  document.querySelectorAll('#sheet .q3w small, #sheet .q3h small').forEach(e => { if (/^(Next )?W7$/.test(e.textContent.trim())) add('R196', 'kart: W7 yerine W7-1 / W7-2 olmalı'); });
  { const m = document.querySelector('#mus'); if (m && vis(m) && /Week 7\b/.test((m.querySelector('.musn0 small') || {}).textContent || '') && m.querySelectorAll('[data-ph]').length !== 3) add('R196', 'Matchups W7: 1st wk / 2nd wk / Total yok'); }
  // R197 (K666, K650 regression): one games list on the player card at every width; on wide screens no old Averages / Game log tables, minutes as the first column
  { const pc = document.querySelector('#sheet .pcd'); if (pc && vis(pc)) { const gl = [...pc.querySelectorAll('.wtb')].filter(vis).length, g2 = [...pc.querySelectorAll('.g2g')].filter(vis).length;
      if (gl) add('R197', `kartta eski tablo görünüyor (${gl})`); if (g2 > 1) add('R197', `kartta ${g2} maç listesi`);
      if (W >= 1080) { const h = pc.querySelector('.g2kh .n1c small'); if (h && vis(h) && h.textContent.trim() !== 'MIN') add('R197', 'geniş kart: ilk sütun MIN değil'); const bx = document.querySelector('#sheet .box'); if (bx && bx.getBoundingClientRect().width > 1010) add('R197', `geniş kart ${Math.round(bx.getBoundingClientRect().width)} px (≤ 1000)`); } } }
  // R192 (K658): phone Games list — each team's score on its own row, none in the left box
  if ((view === 'games' || view === 'games_day') && W < 700) document.querySelectorAll('#out .gh2').forEach(h => { const sm = h.querySelector('.g3t small'); if (sm && vis(sm)) add('R192', 'Games: skor hâlâ sol kutuda');
    const fin = /FINAL/.test((h.querySelector('.g3t b') || {}).textContent || ''); if (fin) h.querySelectorAll('.g2t').forEach(t => { const e = t.querySelector('em'); if (!e || !vis(e) || !e.textContent.trim()) add('R192', `Games: ${(t.querySelector('b') || {}).textContent} satırında skor yok`); }); });
  if (view === 'tnews_wv') { const P = document.querySelector('#tnews .wvp'); if (!P || !vis(P)) add('R187', 'Waivers sekmesi açılmadı');
    else { const ref = P.querySelector('.wvtop').getBoundingClientRect();
      P.querySelectorAll('.wvtop, .wvc, .wvl, .wvny').forEach(e => { const r = e.getBoundingClientRect(); if (Math.abs(r.left - ref.left) > 1 || Math.abs(r.right - ref.right) > 1) add('R187', `${e.className} kenarı hizasız (${Math.round(r.left - ref.left)} / ${Math.round(r.right - ref.right)})`); });
      P.querySelectorAll('.wvk b, .wvkp b, .wvn b').forEach(b => { if (b.scrollWidth > b.parentElement.clientWidth + 1) add('R187', `kutu taşıyor: ${b.textContent.trim().slice(0, 20)}`); });
      const ks = [...P.querySelectorAll('.wvc')].map(c => [...c.querySelectorAll('.wvk>div')].map(d => Math.round(d.getBoundingClientRect().left)).join(','));
      if (new Set(ks).size > 1) add('R187', 'oyuncu kartlarındaki sayı kutuları aynı sütunlarda değil'); } }
  // R188 (K634): Outlook timeline — the node labels never overlap, the balloon stays inside the box, the label title is one line on wide screens
  document.querySelectorAll('.olk.o1 .o1tl').forEach(tl => { if (!vis(tl)) return; const q = tl.getBoundingClientRect(), ns = [...tl.querySelectorAll('.o1n')].map(n => [...n.children].filter(c => c.tagName !== 'I').map(c => c.getBoundingClientRect()));
    for (let i = 0; i + 1 < ns.length; i++) ns[i].forEach(a => ns[i + 1].forEach(b => { if (a.right > b.left + 1 && a.bottom > b.top && b.bottom > a.top) add('R188', 'Outlook çizgisinde düğüm yazıları üst üste'); }));
    tl.querySelectorAll('.o1n, .o1bl').forEach(e => { const r = e.getBoundingClientRect(); if (r.left < q.left - 1 || r.right > q.right + 1) add('R188', `Outlook çizgisi taşıyor: ${e.textContent.trim().slice(0, 20)}`); }); });
  // R189 (F210): a two-week matchup's banner fits its pane; each starter row says his games per half ("2+3")
  document.querySelectorAll('.f210b').forEach(b => { if (!vis(b)) return; const r = b.getBoundingClientRect(), q = b.parentElement.getBoundingClientRect(); if (r.left < q.left - 1 || r.right > q.right + 1) add('R189', 'iki haftalık eşleşme bandı taşıyor');
    const T = b.parentElement.querySelector('table.ptb, table.wt'); if (T && ![...T.querySelectorAll('tbody tr:not(.emp):not(.tt):not(.bn):not(.bnh)')].some(tr => tr.querySelector('.gph2'))) add('R189', 'iki haftalık eşleşmede yarı başına maç (2+3) yok'); });
  // R190 (K638): in a folded note no player name takes the tap; an upcoming game in the card is one line (K637)
  document.querySelectorAll('#sheet .v3it:not(.v3o) .pln').forEach(e => { if (vis(e) && getComputedStyle(e).pointerEvents !== 'none') add('R190', `kapalı notta tıklanır ad: ${e.textContent}`); });
  document.querySelectorAll('#sheet .gm1r.gup .gm1d').forEach(e => { if (vis(e) && e.getBoundingClientRect().height > 22) add('R190', `sıradaki maç iki satır: ${e.textContent.trim()}`); });
  // R191 (K649 / K650): the card's Games and Averages panel — the category names sit over their cells (±3 px), the upcoming and played lines start at one edge
  document.querySelectorAll('#sheet .g2g, #sheet .g2p').forEach(box => { if (!vis(box)) return; const hd = box.querySelector('.g2kh .n1c'), r1 = [...box.querySelectorAll('.g2s .n1c')].find(vis); if (!hd || !r1) return;
    const a = [...hd.children].map(e => { const r = e.getBoundingClientRect(); return (r.left + r.right) / 2; }), b = [...r1.children].map(e => { const r = e.getBoundingClientRect(); return (r.left + r.right) / 2; });
    if (a.some((x, i) => b[i] != null && Math.abs(x - b[i]) > 3)) add('R191', 'kart: kategori başlığı kutuların üstünde değil');
    { const tp = document.querySelector('#sheet .g2top .n1c'); if (tp && box.classList.contains('g2p') && vis(tp)) { const t = [...tp.children].map(e => { const r = e.getBoundingClientRect(); return (r.left + r.right) / 2; }); if (t.some((x, i) => a[i] != null && Math.abs(x - a[i]) > 2)) add('R191', 'kart: sezon kutusu panelle hizalı değil'); } }
    const u = box.querySelector('.g2u b'), p = box.querySelector('.g2r .g2h b'); if (u && p && Math.abs(u.getBoundingClientRect().left - p.getBoundingClientRect().left) > 2) add('R191', 'kart: sıradaki / oynanan maç tarihleri aynı hizada değil'); });
  // R154 (K310, Serhat 15 Kas 02:52: "iPad yatay projected kesik"): görünen her anahtar / düğme (.psw / .pseg2 / .mps düğmeleri, Projected anahtarı)
  // taşmayı kesen (overflow hidden / clip) atasının içinde tam görünür; K311: geniş Matchups kategori tablosunda FG / FT üç hane; K323: katla düğmesi ilk ekranda
  document.querySelectorAll('#out .psw button, #out .pjsw, #out .pjpill, #out .pseg2 button, #out .mps button, #mus .pseg2 button, #mus .pjpill').forEach(bt => { if (!vis(bt)) return; const r = bt.getBoundingClientRect();
    for (let a = bt.parentElement; a && a !== document.body; a = a.parentElement) { const cs = getComputedStyle(a); if (/(hidden|clip)/.test(cs.overflowX + cs.overflowY)) { const q = a.getBoundingClientRect();
      if (r.top < q.top - 0.5 || r.bottom > q.bottom + 0.5 || r.left < q.left - 0.5 || r.right > q.right + 0.5) { add('R154', `"${bt.textContent.trim().slice(0, 18)}" düğmesi ${a.className || a.tagName} içinde kesiliyor`); } break; } } });
  if (W >= 1080 && ['mu', 'mu_pj'].includes(view)) { document.querySelectorAll('#out .mwct td.cv>span').forEach((sp, i) => { const th = sp.closest('table').querySelectorAll('thead th')[sp.closest('td').cellIndex]; const k = th ? th.textContent.trim() : '';
      if ((k === 'FG' || k === 'FT') && /^\.\d{2}$/.test(sp.textContent.trim())) add('R154', `geniş kategori tablosunda ${k} iki hane (${sp.textContent.trim()})`); });
    const tg = document.querySelector('#out .mu-tgw'); if (tg && vis(tg) && tg.getBoundingClientRect().top > innerHeight) add('R154', 'Hide / Show list düğmesi ilk ekranda görünmüyor'); }
  // R155 (S136, Serhat 15 Kas): News'te Takes onay kutusu yok; sonuç satırı (.tnvd) varsa etiket tek satır ve metin etiketin yanında tek blok;
  // takım sayfasında Yahoo'dan okunan haftada "Estimated lineup" yazmaz.
  { if ([...document.querySelectorAll('#tnews .tntk')].some(vis)) add('R155', 'News penceresinde Takes onay kutusu var (S136: Takes hep görünür)');
    document.querySelectorAll('#tnews .tnvd').forEach(r => { const k = r.querySelector('.vk'), t = r.querySelector(':scope > span'); if (!k || !t) add('R155', 'sonuç satırı etiket + metin değil');
      else if (k.getBoundingClientRect().height > 26) add('R155', `sonuç etiketi "${k.textContent}" iki satıra kırılıyor`); });
    document.querySelectorAll('.rd-est').forEach(e => { if (vis(e) && /Estimated/.test(e.textContent) && e.classList.contains('rd-ya')) add('R155', 'Yahoo dizilişi okunan haftada Estimated yazıyor'); }); }
  // R156 (S143 / K342, Serhat 15 Kas 21:11): kadro satırında "dropped" ve "missed …" ikincil renkte (turuncu yalnız bugünün maçı); bırakılan
  // ilk-10 oyuncunun slot etiketi silik değil. S142: maç kartında maç satırı varken maç öncesi durum haberi yok.
  { const pr = document.createElement('i'); pr.style.color = 'var(--muted)'; document.body.appendChild(pr); const mu = getComputedStyle(pr).color; pr.remove();
    document.querySelectorAll('.tprs .tpgone, .tprs .tpml .tpdnp').forEach(e => { if (vis(e) && !e.closest('tr.nx') && getComputedStyle(e).color !== mu) add('R156', `kadro satırında "${e.textContent.trim()}" ikincil renkte değil`); });
    document.querySelectorAll('.tprs tr.gone:not(.bn):not(.il) td.sl').forEach(e => { if (vis(e) && parseFloat(getComputedStyle(e).opacity) < 1) add('R156', 'bırakılan oyuncunun slot etiketi silik'); });
    document.querySelectorAll('.pbs').forEach(b => { const ps = [...b.querySelectorAll(':scope > p')]; if (ps.some(p => /^The game/.test(p.textContent)) && ps.some(p => /^News.*\b(available|probable|questionable)\b/i.test(p.textContent))) add('R156', 'maç satırı varken maç öncesi durum haberi'); }); }
  // R150 (F102, KR-20, S122–S125): projeksiyon. Experimental kapalıyken hiçbir ekranda projeksiyon rengi / parçası (.pjv, .pjr, .n1pj, Projected düğmesi) görünmez.
  // Açıkken: mu_next_pj'de açık eşleşmede 9 kategori projeksiyon değeriyle (0 / tire değil), skor 0–0 değil; mu_pt_pj'de oyuncu tablosu Projected hâlinde, satır
  // toplamı = Projected satırı (sayı), her satırda beklenen / takvim maç ("3.4/4 GP"); pl_card_pj'de Projection bölümü ve beklenen maç; tcmp_pj'de Next week (projected)
  // seçili ve 9 değer dolu. Projeksiyon parçaları kartın / tablonun dışına taşmaz.
  { const xp = document.documentElement.classList.contains('xp'), pj = [...document.querySelectorAll('.pjv, tr.pjr, .n1pj, [data-pjon]')].filter(vis);
    if (!xp && pj.length) add('R150', `Experimental kapalıyken ${pj.length} projeksiyon parçası görünüyor (${(pj[0].className || pj[0].tagName).toString().slice(0, 30)})`);
    if (xp) { pj.forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.left < -0.5 || r.right > innerWidth + 0.5)) add('R150', `projeksiyon parçası ekranın dışında: ${e.textContent.trim().slice(0, 24)}`); });
      if (view === 'mu_next_pj') { const o = document.querySelector('#out .mi.open, #out .mwp'), vs = o ? [...o.querySelectorAll('.cr.pju:not(.hh) > span.pjv, .cr.pjb > span.pjv, .mwct td.cv.pjv span')].filter(vis).map(e => e.textContent.trim()) : [];
        if (vs.length < 18) add('R150', `gelecek hafta: ${vs.length} projeksiyon değeri (18 olmalı)`); if (vs.filter(v => v === '0' || v === '–').length > 2) add('R150', 'gelecek hafta: projeksiyon değerleri boş / 0');
        const sc = o && o.querySelector('.ms, .mid .sc'); if (sc && /^0\s*–\s*0$/.test(sc.textContent.trim())) add('R150', 'gelecek hafta: skor hâlâ 0–0 (projeksiyon skoru yok)'); }
      if (view === 'mu_pt_pj') { const t = [...document.querySelectorAll('#mus .ptb.pjt, #out .wt.pjt, #out .ptb.pjt')].find(vis);
        if (!t) add('R150', 'oyuncu tablosu Projected hâlinde değil');
        else { const num = td => parseFloat(td.textContent) || 0, rows = [...t.querySelectorAll('tbody tr.pjr:not(.tot):not(.tt):not(.bn)')], bn = [...t.querySelectorAll('tr.bn')], tot = t.querySelector('tr.tot.pjr, tr.tt.pjr'), ci = [...t.querySelectorAll('thead th')].findIndex(th => th.textContent.trim() === 'PTS');
          if (rows.length < 8) add('R150', `Projected: ${rows.length} oyuncu satırı`);
          // 14 Kas (Powell): tablodaki FT%, oyuncunun projeksiyonundaki (D.proj) FT% ile aynı olmalı (yuvarlanmış isabet / denemeden yeniden hesaplanmaz)
          { const D2 = JSON.parse(document.getElementById('data').textContent), fi = [...t.querySelectorAll('thead th')].findIndex(th => th.textContent.trim() === 'FT');
            rows.forEach(r => { const pj = ((D2.proj.players || {})[r.dataset.pc] || {}).next, c = fi >= 0 && r.children[fi] ? parseFloat('0' + (r.children[fi].childNodes[0] || {}).textContent) : NaN;
              if (pj && pj.pg && pj.pg.ft != null && pj.g > 0 && isFinite(c) && Math.abs(c - pj.pg.ft) > 0.0051) add('R150', `${r.dataset.pc}: tabloda FT ${c}, projeksiyonda ${pj.pg.ft}`); }); }
          if (!bn.length) add('R150', 'Projected: yedekler (Bench · not counted) yok'); if (![...document.querySelectorAll('[data-pjset="1"]')].some(vis)) add('R150', 'Projected: Now | Projected sekmesi yok (başlamamış hafta; S379, Per game 24 Kas kaldırıldı)');
          if (bn.some(r => r.getBoundingClientRect().top < (tot ? tot.getBoundingClientRect().top : 0) - 1 && !t.classList.contains('wt'))) add('R150', 'yedek satırı toplamın üstünde');
          if (tot && ci >= 0) { const sum = rows.reduce((n, r) => n + num(r.children[ci]), 0), tv = num(tot.children[ci]); if (Math.abs(sum - tv) > rows.length * 0.5 + 1) add('R150', `Projected toplamı (${tv}) satırların toplamına (${sum}) uymuyor`); }
          if (rows.some(r => !/\d\.\d\/\d+ (GP|left)/.test(r.textContent))) add('R150', 'Projected: beklenen / kalan maç ("3.4/4 left", K307) eksik satır var');
          const b = t.getBoundingClientRect(), box = (t.closest('#mus .box') || document.documentElement).getBoundingClientRect(); if (b.right > Math.min(innerWidth, box.right) + 1) add('R150', 'Projected tablosu taşıyor'); } }
      // K509 (21 Kas → 22 Kas): the card has no Projection section or Averages tabs any more (F182 / F186 / F205): the projection is the Averages panel's purple
      // "Projected" group and the expected games ("2.7/3") in the This / Next week box
      if (view === 'pl_card_pj') { const sh = document.querySelector('#sheet.on .box'); if (!sh || !sh.querySelector('.avpn .avg.pj, .avpn .g2r.pj')) add('R150', 'kartın Averages panelinde Projected grubu yok');   /* K649: the ROS row (purple) is the projected part */ if (sh && ![...sh.querySelectorAll('.pjv')].some(vis)) add('R150', 'kartta beklenen maç ("2.7/3") yok'); }
      if (view === 'tcmp_pj') { const c = document.querySelector('#cmp.on'), sel = c && c.querySelector('[data-tcpb=proj][aria-pressed=true]'); if (!c) add('R150', 'Compare teams açılmadı'); else { if (!sel) add('R150', 'Compare teams: Next week (projected) seçili değil');
          const vs = [...c.querySelectorAll('.tcr .cpv.pjv')].map(e => e.textContent.trim()); if (vs.length !== 18 || vs.some(v => v === '–')) add('R150', `Compare teams projeksiyonu: ${vs.length} değer / boş var`); } } } }
  // R172 (K428, Serhat 18 Kas 21:22, "26.8/29 GP +3 out" under rows summing to /32): the Projected total's /N = the starters' /N summed
  document.querySelectorAll('tr.tot.pjr, tr.tt.pjr').forEach(t => { if (!vis(t)) return; const tb = t.closest('table'); if (!tb) return;
    const m = (t.querySelector('small') || t).textContent.match(/\/(\d+) GP/); if (!m) return;
    let sum = 0, n = 0; const rs = tb.querySelectorAll('tr.pjr:not(.bn):not(.tot):not(.tt)'); rs.forEach(r => { const k = ((r.querySelector('.sgp, .pn small') || {}).textContent || '').match(/\/(\d+) (?:left|GP)/); if (k) { sum += +k[1]; n++; } });
    // Edit lineup rows show the swap instead of the count: checked only when every row has one
    { const box = t.closest('#mus, .mi, .card'), h = box && box.querySelector('.mu-of'), hn = h && +((h.textContent.match(/\/(\d+)/) || [])[1]);   // K441: the team line's /N is the same N
      if (hn && hn !== +m[1]) add('R172', `takım satırı /${hn}, Projected toplamı /${m[1]} GP`);
      const g = +(((t.querySelector('small') || t).textContent.match(/([\d.]+)\/\d+ GP/) || [])[1]); if (g > +m[1] + 0.05) add('R172', `Projected toplamı ${g}/${m[1]} GP: beklenen maç paydayı geçiyor`); }
    if (n && n === rs.length && sum !== +m[1]) add('R172', `Projected toplamı /${m[1]} GP, oyuncu satırları /${sum}`); });
  // R173 (F134): NBA › Schedule — every number = that team's games in that fantasy week (D.nsched); 30 teams; rows sorted by the orange week (most games first)
  { const tb = document.querySelector('.scht'); if (tb && vis(tb)) { const D = JSON.parse(document.getElementById('data').textContent), NS = D.nsched || {};
      const ws = [...tb.querySelectorAll('thead th[data-schs]:not([data-schs="t"])')]   /* F140: the Team header sorts A–Z */, rs = [...tb.querySelectorAll('tbody tr')]; if (rs.length !== 30) add('R173', `Schedule: ${rs.length} takım (30 olmalı)`);
      const W = [...(D.weeks || []).filter(w => !w.final), ...(D.upcoming || [])]; let bad = 0;
      rs.forEach(r => [...r.querySelectorAll('td[data-schw]')].forEach(td => { const [wk_, hf_] = String(td.dataset.schw).split('-'), w0 = W.find(x => x.week === +wk_), t = td.dataset.scht; if (!w0) return;   /* F210: W7-1 / W7-2 = the matchup's halves */
        const h7 = new Date(Date.parse(w0.start + 'T12:00:00Z') + 7 * 864e5).toISOString().slice(0, 10), h6 = new Date(Date.parse(w0.start + 'T12:00:00Z') + 6 * 864e5).toISOString().slice(0, 10), w = hf_ === '1' ? {...w0, end: h6} : hf_ === '2' ? {...w0, start: h7} : w0;
        const n = Object.entries(NS).filter(([d, gs]) => d >= w.start && d <= w.end && gs.some(g => g[0] === t || g[1] === t)).length; if (n !== +td.textContent && bad++ < 3) add('R173', `Schedule ${t} W${td.dataset.schw}: ${td.textContent}, programda ${n}`); }));
      const k = ws.findIndex(h => h.classList.contains('on')), col = rs.map(r => +(r.querySelectorAll('td')[k] || {}).textContent);
      if (k < 0) add('R173', 'Schedule: sıralanan hafta (turuncu) yok'); else if (col.some((v, i) => i && v > col[i - 1])) add('R173', 'Schedule: satırlar turuncu haftaya göre sıralı değil'); } }
  // R174 (F134): the Schedule sheet — as many game tiles as the number tapped; free agents only (nobody on a MihriNBA roster), best value first
  { const sh = document.querySelector('#schs.on'); if (sh) { const D = JSON.parse(document.getElementById('data').textContent), own = new Set(Object.values(D.rosters || {}).flat().map(p => p && p.name));
      const m = (sh.querySelector('.schsub') || {}).textContent || '', n = +((m.match(/(\d+) games?/) || [])[1]), tiles = sh.querySelectorAll('.schg > div').length;
      if (n !== tiles) add('R174', `Schedule penceresi: ${n} maç yazıyor, ${tiles} kutu`);
      const fs = [...sh.querySelectorAll('.schf')]; fs.forEach(f => { if (own.has(f.dataset.pc)) add('R174', `Schedule: ${f.dataset.pc} bir kadroda, free agent değil`); });
      const vs = fs.map(f => { const z = (f.querySelector('.schv.tot') || f.querySelector('.pjz') || {}).textContent || '';   /* F142: the week total */ return (z.startsWith('−') ? -1 : 1) * parseFloat(z.replace(/[^0-9.]/g, '')); });
      if (vs.some((v, i) => i && v > vs[i - 1] + 1e-9)) add('R174', 'Schedule: free agent\'lar değere göre sıralı değil'); } }
  // R175 (K438, Serhat 18 Kas 23:07): phones — every window starts 16 px under the top, whatever opened it (player card, team window, News, Schedule)
  if (innerWidth < 700) ['#sheet.on.pcs .box', '#mus .box', '#tnews.on .tnp', '#schs.on .tnp', '#uw.on .tnp'].forEach(q => { const e = document.querySelector(q); if (!e || !vis(e)) return;
    const t = e.getBoundingClientRect().top; if (t > 28) add('R175', `${q.split(' ')[0]} penceresi ${Math.round(t)} px'den başlıyor (16 px olmalı)`); });
  // R176 (F135, Serhat 19 Kas): Underwater açılır; her oyuncu satırının çubukları kendi alanında (çizginin 22 px altı / üstü); seri sayısı = sağdaki koyu çubuklar;
  // ≥ 1080 yan panel kadroyu örtmez (kadronun sağ kenarı panelin solunda); "Underwater n" düğmesindeki n = 3+ maçtır çizginin altındaki oyuncu sayısı
  if (view === 'uw' || view === 'uw_o') { const u = document.querySelector('#uw.on .tnp');
    if (!u || !vis(u)) add('R176', 'Underwater açılmadı'); else {
      u.querySelectorAll('.uwr').forEach(r => { const b = r.querySelector('.uwb'), br = b.getBoundingClientRect(); r.querySelectorAll('.uwg i').forEach(i => { const q = i.getBoundingClientRect(); if (q.height && (q.top < br.top - .5 || q.bottom > br.bottom + .5 || q.right > br.right + .5)) add('R176', `${r.querySelector('.uwn b').textContent}: çubuk alanın dışında`); });
        const k = r.querySelector('.uwk'), sk = r.querySelectorAll('.uwg i.sk').length; if (k && +k.textContent.match(/\d+/)[0] !== sk) add('R176', `${r.querySelector('.uwn b').textContent}: "${k.textContent}" ama ${sk} koyu çubuk`); });
      const n = u.querySelectorAll('.uwk').length, pb = [...document.querySelectorAll('.tpkh [data-uw] b')].find(vis); if ((pb ? +pb.textContent : 0) !== n) add('R176', `düğmede ${pb ? pb.textContent : 0}, panelde ${n} seri`);
      if (innerWidth >= 1080) { const ro = document.querySelector('#out .tprs'); if (ro && vis(ro) && ro.getBoundingClientRect().right > u.getBoundingClientRect().left + 1) add('R176', 'yan panel kadroyu örtüyor'); }
      if (view === 'uw_o' && u.querySelectorAll('.uwfa').length !== 5) add('R176', `On waiver now: ${u.querySelectorAll('.uwfa').length} free agent (5 olmalı)`); } }
  // R177 (F136 / KR-38): Players › Rank by › My build — # sırası build değerine göre 1, 2, 3…; League 9-cat seçiliyken ▲/▼ yok
  if (view === 'pl_build' || view === 'pl') { const rk = [...document.querySelectorAll('#out .lgt tbody tr[data-pc] td.rk')].filter(vis).slice(0, 30), mv = rk.filter(t => t.querySelector('.bkd')).length;
    if (view === 'pl' && mv) add('R177', 'League 9-cat seçiliyken # yanında ▲/▼ var');
    if (view === 'pl_build') { if (!mv) add('R177', 'My build: # yanında hiç ▲/▼ yok'); const ns = rk.map(t => parseInt(t.textContent)); if (ns.some((x, i) => i && x !== ns[i - 1] + 1)) add('R177', `My build: # sırası bozuk (${ns.slice(0, 8).join(',')})`); } }
  // R178 (F150 / S239, Serhat 20 Kas 00:43: chip row): Players üstünde Filters paneli yok; ayar çipleri bir sıra (telefonda en çok iki satır), çip yazısı kesilmez,
  // çip kartın dışına taşmaz; açık seçici (varsa) kartın içinde, çip yazıları kesilmez; punt sırası tek satır
  { const c = document.querySelector('#out .pf2'), row = c && c.querySelector('.pfa2');
    if (c && vis(c)) { if (!row || !vis(row)) add('R178', 'ayar çip sırası yok'); else { const cr = c.getBoundingClientRect(), ch = [...row.querySelectorAll('.pch2')].filter(vis);
      if (ch.length < 5) add('R178', `çip sayısı ${ch.length}`); const tops = [...new Set(ch.map(x => Math.round(x.getBoundingClientRect().top)))]; if (tops.length > 2) add('R178', `çip sırası ${tops.length} satır`);
      ch.forEach(x => { const r = x.getBoundingClientRect(); if (x.scrollWidth > x.clientWidth + 1) add('R178', `çip yazısı kesik: ${x.textContent.trim()}`); if (r.right > cr.right + 1 || r.left < cr.left - 1) add('R178', `çip kartın dışında: ${x.textContent.trim()}`); });
      if (document.querySelector('#out .pf2 .pfbtn')) add('R178', 'eski Filters düğmesi duruyor'); }
      const pop = c.querySelector('.pfpop'); if (pop && vis(pop)) { const pr = pop.getBoundingClientRect(), cr = c.getBoundingClientRect(); if (pr.right > cr.right + 1) add('R178', 'seçici kartın dışına taşıyor');
        pop.querySelectorAll('.pfc').forEach(x => { if (vis(x) && x.scrollWidth > x.clientWidth + 1) add('R178', `seçici çip yazısı kesik: ${x.textContent.trim()}`); });
        pop.querySelectorAll('.pg-punt').forEach(r => { const hs = new Set([...r.children].filter(vis).map(x => Math.round(x.getBoundingClientRect().top))); if (hs.size > 1) add('R178', 'punt sırası alta sarıyor'); }); } } }
  // R179 (F150 / S239): Form şeridi — her şeritte 10 maç karesi + ayraç + 4 gelecek hafta yeri; şerit ve altındaki "last 5 / next week" satırı kendi kutusunun içinde, yazı kesilmez
  document.querySelectorAll('#out .frm, #tpage .frm').forEach(f => { if (!vis(f)) return; const s = f.querySelector('.frs'), r = f.getBoundingClientRect(), bx = (f.closest('td') || f.parentElement).getBoundingClientRect();
    const n = s ? s.querySelectorAll(':scope > i, :scope > .fgp > i').length + s.querySelectorAll(':scope > .frno, :scope > .fgp > .frno').length * 4 : 0; if (n !== 14) add('R179', `şerit ${n} kare (14 olmalı)`);
    if (r.right > bx.right + 1 || r.left < bx.left - 1) add('R179', 'şerit hücresinden taşıyor'); f.querySelectorAll('.frl span').forEach(x => { if (x.getBoundingClientRect().right > r.right + 1) add('R179', `"${x.textContent.trim()}" taşıyor`); }); });
  if (view === 'team_form' && !document.querySelector('#out .tprs .frm')) add('R179', 'Roster › Form: şerit yok');
  if (view === 'pl_form' && !document.querySelector('#out .plt .frm')) add('R179', 'Players › Form: şerit yok');
  // R171 (K426, Serhat 18 Kas): News kartı başlığında durum rozeti (O / D / Q) kesilmez: rozet başlık satırının içinde tam görünür
  document.querySelectorAll('#tnews .tnch b .itag').forEach(e => { if (!vis(e)) return; const r = e.getBoundingClientRect(), b = e.closest('b').getBoundingClientRect();
    if (r.right > b.right + .5 || r.width < 6) add('R171', `News: ${e.closest('b').firstChild.textContent.trim().slice(0, 20)} durum rozeti kesik`); });
  // R149 (F100, KR-19, S121): durum metni (Outlook). pl_ol: oyuncu kartında "Analysis & news"ün üstünde görünür, kartın içinde ve taşmadan; metni var;
  // metinde takvim tarihi / maç sayısı yok (tarih çiplerde, alanlardan); çipler bloğun içinde. pl_ols (bir olgu bozuldu, KR-22): "rewriting" hâli, eski metin solgun ve "Before <tarih>" etiketli görünür.
  { const sh = document.querySelector('#sheet.on .box'), ol = sh ? [...sh.querySelectorAll('.olk')].filter(vis) : [];
    if (['pl_ol', 'pl_ols'].includes(view)) { if (ol.length !== 1) add('R149', `kartta ${ol.length} Outlook bloğu (1 olmalı)`);
      else { const o = ol[0], r = o.getBoundingClientRect(), b = sh.getBoundingClientRect(), tx = (o.querySelector('p') || {textContent: ''}).textContent.trim(), pcl = [...sh.querySelectorAll('.pcl')].find(e => /Analysis/.test(e.textContent) && vis(e));
        if (r.left < b.left - 0.5 || r.right > b.right + 0.5 || o.scrollWidth > o.clientWidth + 1) add('R149', 'Outlook kartın dışına taşıyor');
        if (pcl && pcl.getBoundingClientRect().top < r.bottom - 1) add('R149', 'Outlook "Analysis & news" başlığının altında / üstüne biniyor');
        [...o.querySelectorAll('.olh b, .olh span, .old i')].forEach(e => { const x = e.getBoundingClientRect(); if (x.left < r.left - 0.5 || x.right > r.right + 0.5) add('R149', `Outlook içinde taşan parça: ${e.textContent.trim().slice(0, 30)}`); });
        if (view === 'pl_ol') { if (tx.length < 40) add('R149', 'Outlook metni yok'); if (o.classList.contains('olx') || document.querySelector('#sheet.on .olsb')) add('R149', 'pl_ol: bayat hâli görünüyor'); o.querySelectorAll('.old i').forEach(i => { if (/^(starting|off the bench)$/.test(i.textContent.trim())) add('R149', `bilgi vermeyen çip: ${i.textContent.trim()}`); }); }   // K498 (Serhat 21 Kas 19:48): only chips that tell something new
        if (view === 'pl_ols') { if (!o.classList.contains('olx')) add('R149', 'olgu bozuldu ama Outlook soluk (bayat) hâlde değil'); { const sb = document.querySelector('#sheet.on .olsb'); if (!sb || !/Duren returned/.test(sb.textContent)) add('R149', 'olgu bozuldu ama Outlook üstünde ne olduğunu söyleyen şerit yok (KR-22)'); if (!/Starts at center/.test(o.textContent)) add('R149', 'bayat durum metni görünmüyor (KR-22: soluk görünür)'); else if (+getComputedStyle(o).opacity > .75) add('R149', 'bayat Outlook soluk değil'); if (!/written |(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) [0-9]/.test((o.querySelector('.olh2, .olh') || o).textContent)) add('R149', 'bayat Outlook yazıldığı tarihi göstermiyor');   /* S249: the head shows the date ("Nov 19") */ } if (!/Duren returned/.test((document.querySelector('#sheet.on .olsb') || {}).textContent || '')) add('R149', 'neyin değiştiği yazmıyor'); } } }
    [...document.querySelectorAll('.olk:not(.stale) p:not(.olvd2)')].filter(vis).forEach(e => { if (/\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}\b|\b\d+ (more )?games?\b/.test(e.textContent)) add('R149', 'Outlook metninde takvim tarihi / maç sayısı'); }); }
  // R148 (F101, Serhat 13 Kas): favoriler. Giriş listesi yokken (favmock yok) yıldız ve Favorites süzgeci hiçbir yerde görünmez. Varken: oyuncu kartında
  // yıldız görünür, ad ve kapat düğmesiyle çakışmaz, kartın içinde kalır; pl_fav'da Favorites seçili, satır sayısı favori sayısına eşit, hepsi favori.
  { const fm = localStorage.getItem('favmock'), stars = [...document.querySelectorAll('.pfav')].filter(vis);
    if (fm == null) { if (stars.length) add('R148', `giriş listesi yokken ${stars.length} yıldız görünüyor`); if ([...document.querySelectorAll('[data-pfav]')].filter(vis).length) add('R148', 'giriş listesi yokken Favorites süzgeci görünüyor'); }
    else { const F = fm.split('|').filter(Boolean);
      if (['pl_card', 'pl_cv', 'pl_co'].includes(view)) { const sh = document.querySelector('#sheet.on .box'), st2 = stars.find(e => sh && sh.contains(e));
        if (!st2) add('R148', 'kartta favori yıldızı yok');
        else { const r = st2.getBoundingClientRect(), b = sh.getBoundingClientRect(), hit = (q) => { const e = [...sh.querySelectorAll(q)].filter(vis).find(e => { const x = e.getBoundingClientRect(); return x.left < r.right - 1 && x.right > r.left + 1 && x.top < r.bottom - 1 && x.bottom > r.top + 1; }); return e; };
          if (r.left < b.left - 0.5 || r.right > b.right + 0.5) add('R148', `yıldız kartın dışında (${Math.round(r.left)}–${Math.round(r.right)})`);
          if (r.width < 28 || r.height < 28) add('R148', `yıldız küçük (${Math.round(r.width)}×${Math.round(r.height)})`);
          const nmE = st2.closest('.n1nl') ? st2.closest('.n1nl').querySelector('.n1nm') : null; if (nmE) { const x = nmE.getBoundingClientRect(); if (x.right > r.left + 1 && x.left < r.right - 1 && x.top < r.bottom - 1 && x.bottom > r.top + 1) add('R148', 'yıldız oyuncu adının üstünde'); if (nmE.scrollWidth > nmE.clientWidth + 1) add('R148', 'yıldız yüzünden ad kesiliyor'); }
          const c = hit('#close, .pmx'); if (c) add('R148', 'yıldız kapat düğmesiyle çakışıyor'); } }
      if (view === 'pl_fav') { const pill = [...document.querySelectorAll('[data-pfav]')].find(vis), sel = [...document.querySelectorAll('select[data-pselshow]')].find(vis); if (!(sel ? sel.value === 'fav' : pill && pill.getAttribute('aria-pressed') === 'true')) add('R148', 'Favorites süzgeci seçili değil');
        const rows = [...document.querySelectorAll('#out .plt tbody tr[data-pc]')], bad2 = rows.filter(r => !F.includes(r.dataset.pc)); if (bad2.length) add('R148', `favori olmayan satır: ${bad2[0].dataset.pc}`);
        if (!rows.length) add('R148', 'Favorites seçiliyken liste boş'); } } }
  // R166 (K400, Serhat 17 Kas 19:51): oyuncu kartında maçın istatistik satırı tek satır, bütün kategoriler, yazı en az 10 px
  document.querySelectorAll('#help p.v1one.k400').forEach(q => { if (!vis(q)) return; const f = parseFloat(getComputedStyle(q).fontSize), h = q.getBoundingClientRect().height;
    if (q.scrollWidth > q.clientWidth + 1) add('R166', `istatistik satırı sığmıyor (${q.scrollWidth} > ${q.clientWidth})`);
    if (h > f * 1.9) add('R166', `istatistik satırı iki satıra kaydı (${Math.round(h)} px)`);
    if (f < 10) add('R166', `istatistik satırı yazısı ${f} px (en az 10)`);
    if (q.querySelectorAll('.k4s').length < 9) add('R166', `istatistik satırında ${q.querySelectorAll('.k4s').length} kategori (9: 7 sayı + FG + FT)`); });
  // R169 (F131, Serhat 17 Kas 22:37, çizim C): Team › Roster'da Day / Season avg anahtarının altında özet kartı; 9 değer, taşma yok
  if (view === 'team' || view === 'tpage') { const tc = document.querySelector(view === 'tpage' ? '#tpage .tprs .tptc' : '#out .tprs .tptc');   /* 19 Kas 17:26: another team's window too */ if (!tc) add('R169', 'Roster özet kartı yok'); else {
    const v = [...tc.querySelectorAll('.tptg b')]; if (v.length !== 9) add('R169', `özet kartında ${v.length} değer`);
    v.forEach(e => { const g = document.createRange(); g.selectNodeContents(e); const t = g.getBoundingClientRect(), c = e.parentElement.getBoundingClientRect(); if (e.scrollWidth > e.parentElement.clientWidth + 1 || t.left < c.left - .5 || t.right > c.right + .5) add('R169', `özet değeri sığmıyor: ${e.textContent}`); });   // Serhat 19 Kas 17:26: figures ran into each other (the text itself, not its box)
    const tl = tc.querySelector('.tptl'); if (tl && [...tl.children].some(x => { const g = document.createRange(); g.selectNodeContents(x); return g.getClientRects().length > 1; })) add('R169', 'özet başlığı iki satıra bölünüyor'); } }
  // R170 (F132, Serhat 17 Kas 21:18, çizim A): telefonda oyuncu kartı bandında sahip ve sakatlık çipleri yan yana (aynı satır)
  if (innerWidth < 700) { const bd = document.querySelector('#help .n1band'); if (bd && vis(bd)) { const ch = [...bd.querySelectorAll('.n1br .ptg > .n1tg:not(.ro), .n1br .ptg > .pinj')].filter(vis);
    if (ch.length > 1 && Math.abs(ch[0].getBoundingClientRect().top - ch[1].getBoundingClientRect().top) > 3) add('R170', 'sahip ve sakatlık çipleri alt alta'); } }
  // R167 (K399, Serhat 17 Kas 19:49): kartta metindeki oyuncu adları tıklanır (o oyuncunun kartı)
  { const ln = [...document.querySelectorAll('#help .pln[data-pc]')].filter(vis); if (ln.some(e => !e.onclick)) add('R167', `${ln.filter(e => !e.onclick).length} oyuncu adı tıklanmıyor (${ln.find(e => !e.onclick).textContent})`); }
  // R129 (F97, Serhat 10 Kas): Experimental features kapalıyken (varsayılan) görüş etiketi çipi (CORE / WATCH …) hiçbir yerde görünmez, Players filtresinde
  // Tier / Our view grupları yok; açıkken (pl_xp) gruplar var. K622 (Serhat 23 Kas 14:48): Experimental hep açık, Ayarlarda anahtar yok.
  { const xp = document.documentElement.classList.contains('xp');
    if (!xp) { const ch = [...document.querySelectorAll('.tgb, .gl-lb, .p8lb, .p8tl, .f84lb, .xpo')].filter(vis); if (ch.length) add('R129', `${ch.length} etiket çipi görünüyor (${name(ch[0])})`);
      const g = [...document.querySelectorAll('#out .pfp2 .pft')].filter(vis).map(e => e.textContent.trim().toLowerCase()); if (g.some(t => /tier|view|tags/.test(t))) add('R129', `filtre grubu görünüyor: ${g.join(' / ')}`);
      if (localStorage.getItem('ptags')) add('R129', `gizli etiket filtresi uygulanıyor: ${localStorage.getItem('ptags')}`); }
    if (view === 'pl_xp' && !xp) add('R129', 'pl_xp: Experimental açılamadı');
    if (view === 'pl_xp' && xp && !document.querySelector('#out .pfp2 [data-ptag]')) add('R129', 'Experimental açıkken Tier / Our view grupları yok');
    if (!xp) add('R129', 'Experimental features kapalı (K622: hep açık olmalı)');
    if (view === 'set' && document.querySelector('#setXp')) add('R129', 'Ayarlarda Experimental features anahtarı hâlâ var (K622: kaldırıldı)'); }
  // R147 (Serhat 13 Kas: Games'te maçın altında yalnız "Back" / "Bench → starter" çipli, yazısız satırlar): Analysis listesindeki her girdinin yazısı var
  document.querySelectorAll('.gl-tb .gl-ti, tr.gl-nt').forEach(e => { if (!e.querySelector('.gl-tx') || !e.querySelector('.gl-tx').textContent.trim()) add('R147', `yazısız analiz girdisi: ${(e.querySelector('[data-pc]') || e).textContent.trim().slice(0, 20)}`); });
  // R146 (F99, Serhat 12 Kas; ikinci tur: telefonda dönem satırı karttan taşmış, "vs" skora binmişti ve bu kural yakalamamıştı — kutu sığıyordu,
  // içi kayıyordu): Compare teams — dönem seçici (Season, şu anki hafta; K877), Total / Per game / Per 30 GP, 9 satır; hiçbir kutunun içi kaymaz (scrollWidth),
  // hiçbir parça kartın dışına çıkmaz, başlık parçaları birbirine binmez
  if (view === 'tcmp') { const c = document.querySelector('#cmp.on .tcg');
    if (!c) add('R146', 'Compare teams açılmadı');
    else { const card = c.querySelector('.cp2').getBoundingClientRect(), no = c.querySelectorAll('[data-tcpb]:not([data-tcpb=proj])').length, nm_ = c.querySelectorAll('[data-tcm]').length, nr = c.querySelectorAll('.tcr').length, ns = c.querySelectorAll('select[data-tcs]').length;
      if (no !== 2) add('R146', `${no} dönem seçeneği (2 olmalı: Season, W<n> — K877)`); if (nm_ !== 3) add('R146', `${nm_} ölçek düğmesi (3 olmalı)`); if (nr !== 9) add('R146', `${nr} kategori satırı (9 olmalı)`); if (ns !== 2) add('R146', `${ns} takım seçici (2 olmalı)`);
      [...c.querySelectorAll('.cp2 *')].forEach(e => { const r = e.getBoundingClientRect(); if (!r.width || e.matches('select[data-tcs], option')) return;
        if (r.right > card.right + 1 || r.left < card.left - 1) add('R146', `kartın dışında: ${e.tagName.toLowerCase()}.${String(e.className).split(' ')[0]} "${(e.textContent || '').trim().slice(0, 14)}" (${Math.round(r.left)}–${Math.round(r.right)} / ${Math.round(card.left)}–${Math.round(card.right)})`);
        if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX !== 'visible' && !e.matches('.tcs b')) add('R146', `içi kayıyor / kesik: .${String(e.className).split(' ')[0]} (${e.scrollWidth} > ${e.clientWidth})`); });
      const P = [...c.querySelectorAll('.tcs, .tcscr b, .tcscr span, .tcper, .tcmode')], hit = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
      for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) if (hit(P[i].getBoundingClientRect(), P[j].getBoundingClientRect())) add('R146', `üst üste: .${P[i].className.split(' ')[0]} ↔ .${P[j].className.split(' ')[0]}`);
      [...c.querySelectorAll('.cpv')].forEach(e => { if (e.scrollWidth > e.clientWidth + 1) add('R146', `değer kesik: ${e.textContent}`); });
      if (![...c.querySelectorAll('.cpv')].some(e => /\d/.test(e.textContent))) add('R146', 'hiç değer yok'); } }
  // R130 (F88, Serhat 10 Kas): üst çubukta yalnız Yenile + Ayarlar; tema, renk, yardım, durum ayarların içinde; takım adı kesilmez; başlıktaki öğeler birbirine binmez
  { const hb = [...document.querySelectorAll('header button, header .ib')].filter(vis).filter(e => !e.closest('#hmode') && e.dataset.ic !== 'hdr'), ks = hb.map(e => e.dataset.ic || e.id);   /* F145: the hide-the-bar button (computers) is allowed */
    if (hb.length !== 2 || !ks.includes('reload') || !ks.includes('set')) add('R130', `üst çubukta ${hb.length} düğme: ${ks.join(', ')}`);
    const t2 = document.querySelector('header #mepick'); if (t2 && vis(t2) && t2.scrollWidth > t2.clientWidth + 1) add('R130', `takım adı kesik: "${t2.textContent}"`);
    const hs = [...document.querySelectorAll('header .ttl .t1 > span, header .ttl .t2, header .logo')].filter(vis).concat(hb);
    for (let i = 0; i < hs.length; i++) for (let j = i + 1; j < hs.length; j++) { const a = hs[i].getBoundingClientRect(), b = hs[j].getBoundingClientRect();
      if (!hs[i].contains(hs[j]) && !hs[j].contains(hs[i]) && a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) add('R130', `başlıkta üst üste: ${name(hs[i])} ↔ ${name(hs[j])}`); }
    if (view === 'set') { const h = document.querySelector('#help'); ['#setDark', '#setHeat'].forEach(q => { if (!h.querySelector(q)) add('R130', `Ayarlarda ${q} yok`); });
      if (![...h.querySelectorAll('summary')].some(e => /How to read/.test(e.textContent)) || ![...h.querySelectorAll('summary')].some(e => /Data status/.test(e.textContent))) add('R130', 'Ayarlarda yardım / veri durumu yok'); } }
  // R131 (K268, Serhat 10 Kas): dokunmatikte hiçbir şey renk değiştirmez — :hover kuralları yalnız @media (hover:hover) içinde; turuncu dokunma parlaması (.tapf) yok
  if (view === 'team') { const out = []; const walk = (rules, hov) => { for (const r of rules) { if (r.media) walk(r.cssRules, hov || /hover:\s*hover/.test(r.media.mediaText)); else if (r.selectorText && /:hover/.test(r.selectorText) && !hov) out.push(r.selectorText.slice(0, 50)); else if (r.cssRules && r.cssRules.length) walk(r.cssRules, hov); } };
    for (const sh of document.styleSheets) { try { walk(sh.cssRules, false); } catch (x) {} }
    if (out.length) add('R131', `${out.length} :hover kuralı (hover:hover) dışında: ${out.slice(0, 3).join(' | ')}`);
    if (document.querySelector('.tapf')) add('R131', '.tapf (turuncu parlama) var'); }
  // R132 (K270, Serhat 10 Kas): takım ekranı açıkken aşağı çekme sayfayı yenilemez: #tpage overscroll-behavior-y contain (kendi kaydırması dışarı taşmaz)
  if (view === 'tpage') { const tp = document.querySelector('#tpage.on'); if (tp && getComputedStyle(tp).overscrollBehaviorY !== 'contain') add('R132', `#tpage overscroll-behavior-y ${getComputedStyle(tp).overscrollBehaviorY}`); }
  // ölçüler (ekranlar arası karşılaştırma için)
  const segH = [...document.querySelectorAll('.pseg button, .lsub .psm button')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height));
  const navEl = phone ? null : document.querySelector('#nav');
  const lgT = ['lg', 'lg_stats', 'lg_bud'].includes(view) ? (() => { const c = document.querySelector('#out > .card'); const h = c && c.querySelector('thead tr'), r = c && c.querySelector('tbody tr'); return h && r ? [Math.round(h.getBoundingClientRect().height), Math.round(r.getBoundingClientRect().height)] : null; })() : null;   // R41
  return {bad, segH, lgT, nav: navEl && vis(navEl) ? Math.round(navEl.getBoundingClientRect().top + scrollY) : null,
          cards: [...document.querySelectorAll('#out > *')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height))};
}
"""


# R131 (K268): touch press on a row → .pressed on the whole row after ~100 ms (not before), gone after lifting; a move (scroll) cancels it
PRESS = r"""
async () => { const t = [...document.querySelectorAll('#out [data-pc], #out [data-tm]')].find(e => e.getBoundingClientRect().height > 0 && e.closest('tr, .mlr')); if (!t) return '';
  const row = t.closest('tr, .mlr'), r = t.getBoundingClientRect(), x = r.left + 4, y = r.top + r.height / 2, w = ms => new Promise(f => setTimeout(f, ms));
  const ev = (k, dx = 0, dy = 0) => t.dispatchEvent(new PointerEvent(k, {bubbles: true, pointerType: 'touch', clientX: x + dx, clientY: y + dy, isPrimary: true}));
  ev('pointerdown'); await w(40); if (row.classList.contains('pressed')) { ev('pointerup'); return '40 ms\'de satır gri (kaydırma başında renk değişir)'; }
  await w(110); const on = row.classList.contains('pressed'); ev('pointerup'); await w(200); if (!on) return 'basılı tutunca satır gri olmadı (.pressed yok)';
  if (row.classList.contains('pressed')) return 'bırakınca gri kalmadı mı: .pressed duruyor';
  ev('pointerdown'); await w(30); ev('pointermove', 0, 30); await w(150); const mv = row.classList.contains('pressed'); ev('pointerup'); await w(150);
  if (mv) return 'kaydırırken satır gri oldu'; if (document.querySelector('.tapf')) return 'turuncu parlama (.tapf) var'; return ''; }
"""

# t3 · R145 (F95): phones / iPad portrait, Games → All — scrolled into a game, its score header stays at the top of the screen (sticky);
# R143 (K269): a game in a player's card game log → NBA › Games, that game open at the top of the screen, his row in view and lit for a moment
STICKY = r"""() => { const t = document.querySelector('#out .lgt.pl2 thead'), r1 = document.querySelector('#out .lgt.pl2 tbody tr'); if (!t || !r1) return [];
  const out = [], b0 = t.getBoundingClientRect().bottom, top1 = r1.getBoundingClientRect().top;
  if (b0 > top1 + 1) out.push(`başlık ilk satırın üstüne biniyor (${Math.round(b0)} > ${Math.round(top1)})`);
  scrollBy(0, 600);
  return new Promise(res => setTimeout(() => { const r = t.getBoundingClientRect(), h = document.querySelector('header'), hr = h ? h.getBoundingClientRect() : null, hb = hr && hr.bottom > 0 ? hr.bottom : 0;
    if (Math.abs(r.top - hb) > 2) out.push(`kaydırınca başlık ${Math.round(r.top)} px'te, üst bar altı ${Math.round(hb)} px`);
    const th = [...t.querySelectorAll('th')].find(e => e.offsetWidth > 20 && !e.classList.contains('rk') && !e.classList.contains('t'));
    if (th) { const bg = getComputedStyle(th).backgroundColor, m = /rgba\(([^)]+)\)/.exec(bg), sl = /\/\s*([\d.]+)\s*\)$/.exec(bg);
      const a = m ? parseFloat(m[1].split(',')[3]) : sl ? parseFloat(sl[1]) : 1; if (a < 0.99 || bg === 'transparent') out.push(`başlık zemini şeffaf (${bg})`); }
    scrollTo(0, 0); res(out); }, 300)); }"""


TABJMP = r"""async ({sel, row}) => { const B = [...document.querySelectorAll(sel)].filter(b => b.offsetParent); if (B.length < 2) return []; const on = B.find(b => b.getAttribute('aria-pressed') === 'true' || b.classList.contains('on')) || B[0], key = b => b.dataset.cpp || b.dataset.tnt;
  const top = () => { const r = document.querySelector(row); return r ? Math.round(r.getBoundingClientRect().top + scrollY) : null; }, out = [], t0 = top();
  for (const k of B.map(key)) { const b = document.querySelector(`${sel}[data-${sel.includes('cpp') ? 'cpp' : 'tnt'}="${k}"]`); if (!b) continue; b.click(); await new Promise(r => setTimeout(r, 120)); const t = top(); if (t0 != null && t != null && Math.abs(t - t0) > 1) out.push(`${k}: sekme satırı ${t - t0 > 0 ? '+' : ''}${t - t0} px`); }
  const b = document.querySelector(`${sel}[data-${sel.includes('cpp') ? 'cpp' : 'tnt'}="${key(on)}"]`); if (b) b.click(); await new Promise(r => setTimeout(r, 120)); return out; }"""
PJSW = r"""async () => { const q = s => document.querySelector(s), b0 = q('[data-pjset="0"]'); if (!b0) return [];
  const wait = () => new Promise(r => setTimeout(r, 350)), m = () => { const s = q('.mi.open .ms'), c = q('.mi.open'), h = q('.mi.open .mh2'); if (!(s && c)) return null; const r = s.getBoundingClientRect(), t = h ? [...h.children].filter(x => !x.classList.contains('mc2')).map(x => { const k = x.getBoundingClientRect(); return Math.round(k.left) + ',' + Math.round(k.right) + ',' + Math.round(k.top); }).join('|') : ''; return [scrollY, Math.round((r.top + r.bottom) / 2), Math.round(r.height), Math.round(c.getBoundingClientRect().top), t]; };
  const out = [], was = q('[data-pjset="1"]').getAttribute('aria-pressed') === 'true';
  q('[data-pjset="0"]').click(); await wait(); const a = m(); q('[data-pjset="1"]').click(); await wait(); const b = m();
  if (a && b) { if (Math.abs(a[0] - b[0]) > 1) out.push(`Now → Projected sayfa kaydı (${a[0]} → ${b[0]})`);
    if (Math.abs(a[1] - b[1]) > 2 || Math.abs(a[3] - b[3]) > 1) out.push(`skor / kart yer değiştirdi (${a[1]} → ${b[1]})`);
    if (a[4] !== b[4]) out.push(`takım adları / logoları kaydı (${a[4]} → ${b[4]})`);   // S449 (K812, Serhat 4 Ara 22:27): the names stay put; the projected score may be smaller
    const pf = q('.mi.open .mst.pjf'), sc = q('.mi.open .ms'); if (pf && sc) { const r1 = pf.getBoundingClientRect(), r2 = sc.getBoundingClientRect(); if (Math.abs((r1.left + r1.right) / 2 - (r2.left + r2.right) / 2) > 2) out.push('"projected final" skora göre ortalı değil'); } }
  if (!was) { q('[data-pjset="0"]').click(); await wait(); } return out; }"""


T3POST = r"""
async ({view}) => { const bad = [], W = document.documentElement.clientWidth, wait = t => new Promise(r => setTimeout(r, t));
  if (view === 'games_day' && W < 1080) { const g = document.querySelectorAll('#out .gms .gm.gl-ao')[1];
    if (g) { scrollTo(0, g.getBoundingClientRect().top + scrollY + 300); await wait(80); const h = g.querySelector(':scope > .gh2'), t = h ? h.getBoundingClientRect().top : 999;
      if (Math.abs(t) > 2) bad.push(['R145', `maçın içindeyken skor başlığı yapışık değil (üst ${Math.round(t)} px)`]); } }
  if (view === 'games') { const D = JSON.parse(document.getElementById('data').textContent), td = (D.demoLive || {}).date || '';
    const teams = new Set(((D.demoLive || {}).games || []).flatMap(g => g.teams)), pl = Object.entries((D.demoLive || {}).players || {}).filter(([n, x]) => x.played && teams.has(x.team) && ((D.glog || {})[n] || []).some(r => r[0] < td)).map(([n]) => n)[0];
    if (!pl || !window.__card) return bad; window.__card(pl); await wait(500);
    const b = [...document.querySelectorAll('#sheet [data-gogame]')].find(x => x.dataset.gogame.split('|')[3] === pl && x.dataset.gogame < td);
    if (!b) { bad.push(['R143', `${pl}: kartta maç satırı yok`]); return bad; }
    b.click(); await wait(250);
    const g3 = [...document.querySelectorAll('#out .g3g')], g = g3.length ? g3.find(x => [...x.querySelectorAll('tr[data-pc]')].some(y => y.dataset.pc === pl)) : document.querySelector(W >= 1080 ? '#out .gwide .gpane' : '#out .gms .gm.on'), r = g && [...g.querySelectorAll('tr[data-pc]')].find(x => x.dataset.pc === pl);
    const nb = W < 1080 ? ((document.querySelector('.ntabs') || {}).offsetHeight || 0) : 0;
    if (!g) bad.push(['R143', 'karttan gelince maç açık değil']);
    else if (!r) bad.push(['R143', `${pl} satırı maçta yok`]);
    else { const q = r.getBoundingClientRect(); if (q.top < 0 || q.bottom > innerHeight - nb) bad.push(['R143', `${pl} satırı ekranda değil (${Math.round(q.top)} px)`]);
      if (!r.classList.contains('k269')) bad.push(['R143', 'oyuncunun satırı vurgulanmadı']);
      const gt = g.getBoundingClientRect().top, sk = g3.length ? ((document.querySelector('#out .g3s') || {}).offsetHeight || 0) + 8 : 0; if (gt > 40 + sk && document.documentElement.scrollHeight - innerHeight - scrollY > 40 && q.bottom < innerHeight * .7) bad.push(['R143', `maç kartı ekranın üstünde değil (${Math.round(gt)} px)`]); } }
  return bad; }
"""


# R59: simulate a live refresh with window.__live (every number different before) → which kinds of numbers did not flash
LIVEFLASH = r"""
() => { const L = window.__live; if (!L || !L.snap) return null;   // older builds: nothing to check
  const s = L.snap(), prev = new Map(); s.forEach((v, k) => prev.set(k, /^\d+\s*[–-]\s*\d+$/.test(v) ? '0–0' : '-1')); L.flash(prev);
  const on = [...document.querySelectorAll('#out .lvup, #out .lvdn, #out .lvnu')].filter(e => e.getBoundingClientRect().width > 0);
  const pc = on.some(e => e.closest('tr[data-pc]')), tot = on.some(e => e.closest('tr.tot, tfoot')), ls = on.some(e => e.matches('.mwi .sc, .ms[data-mm]'));
  const hasP = [...document.querySelectorAll('#out tr[data-pc]')].some(e => e.getBoundingClientRect().width > 0);   // F93: phone Matchups has no player table on the page (it is in the team's sheet)
  return [pc || !hasP ? '' : 'oyuncu hücresi', tot || !hasP ? '' : 'toplam satırı', ls ? '' : 'maç listesi skoru'].filter(Boolean); }
"""


OLMOCK = r"""
window.__dmock = D => { let m = null; try { m = localStorage.getItem('olmock'); } catch (e) {} if (!m) return;
  const n = ((D.rosters || {}).Underwood || []).map(x => x.name).find(x => (D.tags || {})[x] && (D.tags[x].rv || 0) >= 11 && D.tags[x].role !== 'out'); if (!n) return;
  const T = D.tags[n]; T.outlook = 'Starts at center only because Jalen Duren is out: 31 minutes as a starter against 19 off the bench with Duren, and the rebounds and blocks come from those minutes. When Duren returns he goes back to the bench and outside the Top 150.';
  T.deps = [{k: 'mate_out', p: 'Jalen Duren'}, {k: 'starter', v: true}, {k: 'min', lo: 28, hi: 34}]; D.olAt = '2026-11-13T06:24:00Z'; D.injRet = {...(D.injRet || {}), 'Jalen Duren': '2026-11-28'};
  if (m === 's') T.ol_stale = {why: 'Jalen Duren returned on Nov 14', since: '2026-11-14T06:35:00Z'}; window.__oln = n; };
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
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=path)); srv.daemon_threads = True   # threads: one stuck connection must not freeze every later page
    t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
    try: yield f"http://127.0.0.1:{srv.server_address[1]}/"
    finally: srv.shutdown(); srv.server_close()


def applies(dev, v):
    """Geniş ekranda (≥1080) eşleşme tek panelde iki kadroyu birlikte gösterir: takım / Today görünümü yok. mu_cl (F62 / F63: menü ikon şeridi,
    Matchups listesi kapalı) sadece geniş ekranda."""
    if v == "mu_cl": return DEVICES[dev][0] >= 1080
    return not (DEVICES[dev][0] >= 1080 and v in ("mu_team", "mu_today"))


def open_view(p, url, view, phone):
    p.goto(url)
    p.evaluate("t => { localStorage.clear(); localStorage.setItem('v2','1'); localStorage.setItem('me','Underwood'); localStorage.setItem('tab', t); }", TAB[view])
    if view == "mu_cl": p.evaluate("() => { localStorage.setItem('railc', '1'); localStorage.setItem('mucl', '1'); }")   # F62 / F63: the left menu as an icon strip, the Matchups list folded (both remembered)
    if view.endswith("_pj"): p.evaluate("() => { localStorage.setItem('xp', '1'); localStorage.setItem('tcp', 'proj'); }"); (p.evaluate("() => localStorage.setItem('pjon', '1')") if view in ('mu_next_pj', 'mu_pt_pj') else None)   # F102: projections live under Experimental features
    if view == "pl_xp": p.evaluate("() => localStorage.setItem('xp', '1')")   # F97: Experimental features on — the Tier / Our view filters and the label chips (R121 still tested)
    if view in ("pl_fav", "pl_card", "pl_cv", "pl_co"):   # F101: favorites — the login API stands in as localStorage 'favmock' (two of my players + one more)
        p.evaluate("() => { const D = JSON.parse(document.getElementById('data').textContent), R = D.rosters || {}, t = Object.keys(R); localStorage.setItem('favmock', [...(R['Underwood'] || []).slice(0, 2), ...(R[t[1]] || []).slice(0, 1)].map(x => x.name).join('|')); }")
    if view == "pl_fav": p.evaluate("() => localStorage.setItem('pfav', '1')")
    if view == "pl_lab": p.evaluate("() => localStorage.setItem('plab', '1')")   # K629: Players with the Labels switch on
    if view in ("pl_ol", "pl_ols"): p.evaluate("v => localStorage.setItem('olmock', v === 'pl_ols' ? 's' : '1')", view)   # F100: a sample outlook / the same one with a broken fact
    if view == "nba_st": p.evaluate("() => localStorage.setItem('nbv', 's')")
    if view == "nba_dp": p.evaluate("() => localStorage.setItem('nbv', 's')")   # F224 / S415: a tapped team's depth chart (opened after load, below)
    if view in ("nba_sch", "nba_sch_cell"): p.evaluate("() => localStorage.setItem('nbv', 'w')")   # F134: NBA › Schedule   # K257: NBA › Standings (it failed to draw and no screen opened it)
    if view == "team_form": p.evaluate("() => { localStorage.setItem('tpst', 'form'); localStorage.setItem('build', 'ast'); }")   # F150: Roster › Form (game strips), AST punted
    if view == "pl_form": p.evaluate("() => { localStorage.setItem('pview', 'form'); localStorage.setItem('pfa', '1'); }")   # F150: Players › View: Form, free agents
    if view == "uw_o": p.evaluate("() => { localStorage.setItem('uwo', '1'); localStorage.setItem('uwb', '1'); localStorage.setItem('build', 'ast'); }")   # F135: On waiver now + My build (AST punt)
    if view == "pl_build": p.evaluate("() => { localStorage.setItem('prank', 'my'); localStorage.setItem('build', 'ast,tov'); }")   # F136: Players ranked by my build
    if view == "lg_wk": p.evaluate("() => localStorage.setItem('lgs', 'week')")   # Week: GP / GM columns (F47)
    if view == "lg_stats": p.evaluate("() => localStorage.setItem('lgs', 'pts')")   # last time Points was open: Team stats must still open (R21)
    p.reload(); p.add_style_tag(content='*,*::before,*::after{transition:none !important;animation:none !important}'); p.wait_for_timeout(700)   # stable screenshots (R0)
    tap = (lambda s: p.tap(s)) if phone else (lambda s: p.click(s))
    narrow = p.viewport_size["width"] < 700   # F93: phones open a team's players in a bottom sheet (tap the team at the top)
    musZ = lambda: p.evaluate("() => { const b = [...document.querySelectorAll('#out .mi.open [data-mus]')][1]; if (b) b.click(); }")
    if view == "mu_team": musZ() if narrow else tap('#out .mi.open [data-v="Z"]')
    if view in ("mu_next_pj", "mu_pt_pj"): (tap('.wchips .wch.on + .wch, [data-step="1"]') if phone else p.evaluate("() => { const b = [...document.querySelectorAll(`.wchips .wch.on + .wch, [data-step=\"1\"], .mwwk [aria-label=\"Next week\"]`)].find(x => x.offsetParent && !x.disabled); if (b) b.click(); }")); p.wait_for_timeout(300)   # F102: next week, my matchup — projected totals
    if view == "mu_pt_pj": (p.evaluate("() => { const b = document.querySelector('#out .mi.open [data-mus]'); if (b) b.click(); }") if narrow else None); p.wait_for_timeout(300)   # my players' projected week (phones: the team's sheet)
    if view in ("mu_ed_pj", "mu_ed2_pj"):   # F124: next week, my players (phones: the sheet), Edit lineup, a starter picked (mu_ed) / swapped with a bench player (mu_ed2)
        (tap('.wchips .wch.on + .wch, [data-step="1"]') if phone else p.evaluate("() => { const b = [...document.querySelectorAll(`.wchips .wch.on + .wch, [data-step=\"1\"], .mwwk [aria-label=\"Next week\"]`)].find(x => x.offsetParent && !x.disabled); if (b) b.click(); }")); p.wait_for_timeout(300)
        if narrow: p.evaluate("() => { const b = document.querySelector('#out .mi.open [data-mus]'); if (b) b.click(); }"); p.wait_for_timeout(300)
        p.evaluate("() => { const b = [...document.querySelectorAll('[data-lud=edit]')].find(x => x.offsetParent); if (b) b.click(); }"); p.wait_for_timeout(200)
        p.evaluate("v => { const bs = [...document.querySelectorAll('tr:not(.bn) button.lus')].filter(x => x.offsetParent); const b = (v === 'mu_ed2_pj' ? bs.filter(x => x.textContent === 'Util').pop() : bs.find(x => x.textContent === 'G')) || bs[0]; if (b) b.click(); }", view); p.wait_for_timeout(200)
        if view == "mu_ed2_pj": p.evaluate("() => { const b = [...document.querySelectorAll('tr.bn button.lus:not([disabled])')].find(x => x.offsetParent); if (b) b.click(); }"); p.wait_for_timeout(300)
    if view == "mu_next": (tap('.wchips .wch.on + .wch, [data-step="1"]') if phone else p.evaluate("() => { const b = [...document.querySelectorAll(`.wchips .wch.on + .wch, [data-step=\"1\"], .mwwk [aria-label=\"Next week\"]`)].find(x => x.offsetParent && !x.disabled); if (b) b.click(); }"))   # next week's preview, my matchup open: EMPTY / OUT tags (R30) — Serhat found the big joined pill here
    if view == "lg_bud": p.evaluate("() => { const b = [...document.querySelectorAll('[data-lv=\"bud\"]')].find(x => x.offsetParent); if (b) b.click(); }")   # League → FAAB / Budgets (F13)
    if view == "mu_today": (musZ() if narrow else tap('#out .mi.open [data-v="Z"]')); p.wait_for_timeout(300); p.evaluate("() => { const b = document.querySelector('#out .pseg2 [data-p=today], #out .pseg [data-p=today]'); if (b) b.click(); }")   # no week in progress (a finished week, the next not in yet): no Today
    if view == "games" and phone: tap('#out .gm .gh2, #out .gm .gh')
    if view == "nba_dp": p.evaluate("() => { const r = document.querySelector('tr[data-nbt=DET]'); if (r) r.click(); }"); p.wait_for_timeout(300)   # F224
    if view == "games_day": p.evaluate("() => { const b = document.querySelector('#out [data-gall]'); if (b) b.click(); }"); p.wait_for_timeout(300)   # F70: Games → All (every game of the day; replaced F64's Box scores)
    wide = p.viewport_size["width"] >= 1080   # wide: League's sub tabs are the vertical menu on the left (S14)
    tapv = lambda n: p.evaluate("n => { const b = [...document.querySelectorAll(`#rail .rsl button:nth-child(${n}), #out .lgpills button:nth-child(${n}), #out .lgs button:nth-child(${n})`)].find(x => x.offsetParent); if (b) b.click(); }", n)   # 4A: wide = League's sections in the left menu; iPad / phones = the tabs on the page
    if view in ("lg_stats", "lg_wk"): tapv(2)
    if view == "lg_moves": tapv(3)
    if view == "lg_moves":   # open the row with the most losing bids (the chips must not be cut off, R15)
        p.wait_for_timeout(600); p.evaluate("() => { const b = [...document.querySelectorAll('#out .mlo2')].sort((x, y) => y.querySelectorAll('.mlc').length - x.querySelectorAll('.mlc').length)[0]; if (b) { b.click(); b.scrollIntoView({block: 'center'}); } }")
    pfb = lambda: p.evaluate("() => { const b = [...document.querySelectorAll('[data-pfb]')].find(x => x.offsetParent); if (b) b.click(); return !!b; }")
    pch = lambda k: p.evaluate("k => { const b = [...document.querySelectorAll('[data-pchip=\"' + k + '\"]')].find(x => x.offsetParent); if (b) b.click(); return !!b; }", k)   # F150: a filter chip's picker   # F54: phones keep period / scope / tags in the Filters panel
    if view == "pl_day":
        o = pfb() or (pch('per') and False); p.wait_for_timeout(300)   # a night open; K130: Stats is a dropdown now (old builds: buttons)
        p.evaluate("() => { const x = [...document.querySelectorAll('[data-pselper]')].find(e => e.offsetParent); if (x) { x.value = 'today'; x.dispatchEvent(new Event('change')); } else { const b = [...document.querySelectorAll('[data-pper=\"today\"]')].find(e => e.offsetParent); if (b) b.click(); } }")
        p.wait_for_timeout(400)
        if o: p.wait_for_timeout(300); pfb()
    if view == "set":   # F88: Settings (theme, colors, analysis, Experimental features, how to read, data status), opened from the gear
        p.evaluate("() => { const b = [...document.querySelectorAll('#hic [data-ic=\"set\"], #dbg')].find(x => x.offsetParent); if (b) b.click(); }")
    if view == "pl_fav": pfb() or pch('show'); p.wait_for_timeout(300)   # F101: Players with Show › Favorites, the Filters panel open
    if view in ("pl_flt", "pl_xp") and pch('show'):   # F150: chip row — free agents, Total, Our view picker open (Rental / WATCH)
        p.wait_for_timeout(300); p.evaluate("() => { const b = [...document.querySelectorAll('[data-pfa]')].find(x => x.offsetParent); if (b) b.click(); }"); p.wait_for_timeout(300)
        pch('num'); p.wait_for_timeout(300); p.evaluate("() => { const b = [...document.querySelectorAll('[data-pavg=\"tot\"]')].find(x => x.offsetParent); if (b) b.click(); }"); p.wait_for_timeout(300)
        if pch('ov'):
            p.wait_for_timeout(300)
            for sel in ('[data-ptag="Rental"]', '[data-ptag="WATCH"]'): p.evaluate("s => { const b = [...document.querySelectorAll(s)].find(x => x.offsetParent); if (b) b.click(); }", sel); p.wait_for_timeout(300)
    elif view in ("pl_flt", "pl_xp"):   # F53 / F54 / F65 / K231: free agents, Claude's tag (v11: WATCH, sorted by target by itself), Total; the Filters panel open
        o = pfb(); p.wait_for_timeout(300)
        p.evaluate("() => { const x = [...document.querySelectorAll('[data-pselshow]')].find(e => e.offsetParent); if (x) { x.value = 'fa'; x.dispatchEvent(new Event('change')); } }"); p.wait_for_timeout(300)   # K130: Show is a dropdown now
        p.evaluate("() => document.querySelectorAll('#out details.pfov').forEach(d => d.open = true)"); p.wait_for_timeout(100)   # F139: Our view is folded by default
        for sel in ('[data-pfa]', '[data-ptag="Rental"]', '[data-ptag="WATCH"]', '[data-pavg="tot"]'):   # F65 / OD29 / K231: v11 WATCH (sorted by target by itself), Total mode (panel open on every device)
            p.evaluate("s => { const b = [...document.querySelectorAll(s)].find(x => x.offsetParent); if (b) b.click(); }", sel); p.wait_for_timeout(300)
    if view in ("pl_ol", "pl_ols"): p.evaluate("() => window.__oln && window.__card(window.__oln)"); p.wait_for_timeout(500)
    if view == "pl_card":   # a free agent with ESPN rostered % (the longest box row: This week, Next week, Rostered, Compare) — Serhat 2 Nov: "Rostered · ESPN" overflowed, QA only opened a rostered player
        p.evaluate("() => { const D = JSON.parse(document.getElementById('data').textContent), own = new Set(Object.values(D.rosters || {}).flat().map(x => x.name)), ro = D.rost || {}; const rs = [...document.querySelectorAll('#out tr[data-pc]')]; (rs.find(r => !own.has(r.dataset.pc) && ro[r.dataset.pc]) || rs.find(r => !own.has(r.dataset.pc)) || rs[0]).click(); }")
    if view in ("pl_cv", "pl_co"):   # F84: a dated period + scenario (Reed-like) / out with a return date (Holmgren-like); the flow in view, a week opened, a square tapped
        p.evaluate("""v => { const D = JSON.parse(document.getElementById('data').textContent), T = D.tags || {}, td = (D.lwk || []).length ? null : null;
          const ok = n => { const t = T[n]; return t && (t.rv || 0) >= 11 && (v === 'pl_co' ? t.role === 'out' && (t.return || (D.injRet || {})[n]) : t.window_end && (t.scenarios || []).length && t.role !== 'out'); };
          const pref = v === 'pl_co' ? 'Chet Holmgren' : 'Paul Reed', n = ok(pref) ? pref : Object.keys(T).sort().find(ok); if (n) window.__card(n); }""", view)
        p.wait_for_timeout(500)
        p.evaluate("""() => { const w = document.querySelector('#sheet .pnwrap'); if (!w) return; const d = w.querySelector('details.f84wk'); if (d) d.open = true;
          const q = [...w.querySelectorAll('.f84q:not(.fu):not(.na)')].pop(); if (q) q.click(); const t = w.querySelector('.f84v') || w; t.scrollIntoView({block: 'start'}); }""")
    if view in ("cmp_pick", "cmp2"):   # Compare (S22): the way a person gets there — the card's ⇄ Compare → the picker → a player
        tap('#out .lgt tbody tr[data-pc]:nth-child(2)'); p.wait_for_timeout(400); tap(':is(#sheet, #help) :is(.n1cmp2, .n1cmp, .pcmp) >> visible=true'); p.wait_for_timeout(400)   # K758: on wide screens the card opens in #help (a hidden copy comes first)
        if view == "cmp2": tap('#cpk .cpkr >> visible=true'); p.wait_for_timeout(400)   # K758
    if view == "pl_card_q":   # K289: a rostered player who is questionable / day-to-day (the long status tag), the Next week list open
        p.evaluate("() => { const D = JSON.parse(document.getElementById('data').textContent), all = Object.values(D.rosters || {}).flat().map(x => x.name), n = all.find(x => ['Q', 'DTD', 'D'].includes((D.inj || {})[x])) || all[0]; window.__card(n); }"); p.wait_for_timeout(500)
        p.evaluate("() => { const b = document.querySelector('#sheet [data-nxw]'); if (b) b.click(); }"); p.wait_for_timeout(200)
    if view == "nba_sch_cell": p.evaluate("() => { const c = document.querySelector('.scht td.on'); if (c) c.click(); }"); p.wait_for_timeout(500)   # F134: the sorted week's top team: games + best free agents
    if view == "tnews_inj": p.evaluate("() => { const b = [...document.querySelectorAll('[data-tnews]')].find(x => x.offsetParent); if (b) b.click(); }"); p.wait_for_timeout(500); p.evaluate("() => { const b = document.querySelector('#tnews [data-tnt=inj]'); if (b) b.click(); }"); p.wait_for_timeout(400)   # K426: the team's News, Injuries (long position · team · owner lines + status badges)
    if view == "tnews_wv": p.evaluate("() => { const b = [...document.querySelectorAll('[data-tnews]')].find(x => x.offsetParent); if (b) b.click(); }"); p.wait_for_timeout(500); p.evaluate("() => { const b = document.querySelector('#tnews [data-tnt=wv]'); if (b) b.click(); }"); p.wait_for_timeout(400)   # K426: the team's News, Injuries (long position · team · owner lines + status badges)
    if view in ("uw", "uw_o"): p.evaluate("() => { const b = [...document.querySelectorAll('.tpkh [data-uw]')].find(x => x.offsetParent); if (b) b.click(); }"); p.wait_for_timeout(500)   # F135: Underwater from the Roster header
    if view == "pl_build": pfb() or pch('rank'); p.wait_for_timeout(300)
    if view in ("pl_flt", "pl_xp"): p.evaluate("() => document.querySelectorAll('#out details.pfov').forEach(d => d.open = true)")   # F139: Our view is folded by default   # F136: the Filters panel open (Rank by, the punt chips)
    if view == "tcmp_pj": p.evaluate("() => { const b = document.querySelector('#out [data-tcmp]'); if (b) b.click(); }"); p.wait_for_timeout(400)
    if view == "pl_card_pj": p.evaluate("() => { const D = JSON.parse(document.getElementById('data').textContent), n = ((D.rosters || {}).Underwood || []).map(x => x.name).find(x => ((D.proj.players || {})[x] || {}).next && D.proj.players[x].next.g_sched > D.proj.players[x].next.g + .05 && D.proj.players[x].next.g > 0); window.__card(n || D.rosters.Underwood[0].name); }"); p.wait_for_timeout(500); p.evaluate("() => { const a = document.querySelector('#help [data-avx][aria-expanded=\"false\"]'); if (a) a.click(); }"); p.wait_for_timeout(300); p.evaluate("() => { const b = document.querySelector('#help [data-pcp=\"next\"], #help [data-pcp=\"ros\"]'); if (b) b.click(); }")   # F164: Averages is folded by default — open it first; p.wait_for_timeout(300)   # F107: the projection is a tab of Averages
    if view == "tcmp":   # F99 Compare teams: the Category rank card's button (me vs this week's opponent)
        p.evaluate("() => { const b = document.querySelector('#out [data-tcmp]'); if (b) b.click(); }"); p.wait_for_timeout(400)
    if view == "tpage":   # the team with the longest waiver list, list opened (Show all): the window must not grow (R23, R27)
        p.wait_for_timeout(300); p.evaluate("() => { const r = [...document.querySelectorAll('#out tr[data-tm]')].find(x => /House|THNC/.test(x.dataset.tm)) || document.querySelector('#out tr[data-tm]'); r.click(); }")
        p.wait_for_timeout(400); p.evaluate("() => { const b = document.querySelector('#tpage .tpmore'); if (b) b.click(); }")
    p.wait_for_timeout(450)


def _headshot():
    """A 240×175 PNG like ESPN's headshots (grey figure on transparent), made once."""
    import io
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (240, 175), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((85, 20, 155, 95), fill=(150, 120, 100, 255)); d.rectangle((45, 100, 195, 175), fill=(200, 40, 60, 255))
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()
HEADSHOT = _headshot()


def shoot(url, tag, devices, views, themes):
    from playwright.sync_api import sync_playwright
    res = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for dev in devices:
            W, H, phone = DEVICES[dev]
            for theme in themes:
                ctx = br.new_context(viewport={"width": W, "height": H}, is_mobile=phone, has_touch=phone, color_scheme=theme, reduced_motion="reduce")   # no animation: screenshots stay stable (R0)
                ctx.route(lambda u: "espn" in u, lambda r: r.abort())   # any ESPN host (scores, headshots): offline and fast
                ctx.route("**/a.espncdn.com/**", lambda r: r.fulfill(status=200, content_type="image/png", body=HEADSHOT))   # ESPN photos can't load here: a stand-in of the same size, so layouts with photos are tested too (Serhat: the Compare picker's photos were huge)
                ctx.add_init_script(OLMOCK)   # F100: pl_ol / pl_ols put a sample outlook on one of my players (no real outlook texts in the data yet)
                p = ctx.new_page(); errs = []
                p.on("pageerror", lambda e: errs.append(str(e)))
                p.set_default_timeout(6000)
                for v in views:
                    key = f"{dev}_{theme}_{v}"
                    if not applies(dev, v): continue
                    try:
                        open_view(p, url, v, phone)
                        m = p.evaluate(PROBE, {"view": v, "phone": phone, "device": dev})
                        if v == "haram" and W >= 1080 and H > 740:   # R126: Serhat's iPad (Safari bars) is shorter than 820 — K254 only showed there
                            p.set_viewport_size({"width": W, "height": 740}); p.wait_for_timeout(700)
                            m["bad"] += [[r, "740 px yükseklikte: " + s] for r, s in p.evaluate(R126JS)]
                            p.set_viewport_size({"width": W, "height": H}); p.wait_for_timeout(700)
                    except Exception as e:
                        m = {"bad": [["R0", f"ekran açılamadı: {str(e).splitlines()[0]}"]], "segH": [], "nav": None, "cards": []}
                    if phone and v in ("games", "mu", "haram"):   # R39 şeridi parmakla kaydırmak seçimi değiştirmez, hata vermez (Serhat 2 Kas: kaydırınca gün değişti, sonra sayfa çöktü)
                        try:
                            sel = ".gstrip .gsc" if v == "games" else ".wchips .wcs"; on = ".gsd.on" if v == "games" else ".wch.on"
                            b0 = p.evaluate(f"() => {{ const e = document.querySelector('{on}'); return e ? e.textContent : null; }}")
                            bx = p.locator(sel).first.bounding_box()
                            if b0 is not None and bx:
                                cdp = ctx.new_cdp_session(p); y = bx["y"] + bx["height"] / 2; x0 = bx["x"] + bx["width"] * 0.7
                                for dx in (-1, 1):
                                    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0 if dx < 0 else bx["x"] + 40, "y": y}]})
                                    for k in range(1, 9): cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": (x0 if dx < 0 else bx["x"] + 40) + dx * k * 22, "y": y}]}); p.wait_for_timeout(12)
                                    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); p.wait_for_timeout(350)
                                b1 = p.evaluate(f"() => {{ const e = document.querySelector('{on}'); return e ? e.textContent : null; }}")
                                if b1 != b0: m["bad"].append(["R39", f"kaydırınca seçim değişti: {b0} → {b1}"])
                                if p.evaluate("() => /failed to draw/i.test((document.querySelector('#out') || {}).textContent || '')"): m["bad"].append(["R39", "kaydırınca sayfa çöktü"])
                                open_view(p, url, v, phone)
                        except Exception as e:
                            m["bad"].append(["R39", f"kaydırma denenemedi: {str(e).splitlines()[0][:80]}"])
                    if v in ("haram", "lg") and theme == "light":   # R7 yenileyince düzen değişmez
                        p.reload(); p.wait_for_timeout(1500)
                        again = p.evaluate("() => [...document.querySelectorAll('#out > *')].filter(e => e.getBoundingClientRect().height).map(e => Math.round(e.getBoundingClientRect().height))")
                        if again != m["cards"] and v == "haram": m["bad"].append(["R7", f"kart boyları {m['cards']} → {again}"])
                        open_view(p, url, v, phone)
                    p.screenshot(path=os.path.join(OUT, tag, key + ".png"), timeout=20000)
                    if phone and v in ("team", "lg", "pl", "lg_moves"):   # R131 (K268): a touch held still ~100 ms greys the whole row; a moving finger (scroll) never does (after the shot: no effect on R0)
                        try:
                            r = p.evaluate(PRESS)
                            if r: m["bad"].append(["R131", r])
                        except Exception as e:
                            m["bad"].append(["R131", f"denenemedi: {str(e).splitlines()[0][:80]}"])
                    if v == "mu_pj":   # R168 (K402–K404, S449): Now ↔ Projected leaves the page, the score's middle and the team names in place; "projected final" centred under the score (after the shot)
                        try:
                            for msg in p.evaluate(PJSW) or []: m["bad"].append(["R168", msg])
                        except Exception as e:
                            m["bad"].append(["R168", f"denenemedi: {str(e).splitlines()[0][:80]}"])
                    if v == "pl":   # R165 (K398): the Players head never covers row 1; scrolled, it sits right under the top bar, opaque (after the shot)
                        try:
                            for msg in p.evaluate(STICKY) or []: m["bad"].append(["R165", msg])
                        except Exception as e:
                            m["bad"].append(["R165", f"denenemedi: {str(e).splitlines()[0][:80]}"])
                    if v in ("cmp2", "tnews_inj", "tnews_wv"):   # R194 (K646 / K656): switching period / tab does not move the switch row (after the shot)
                        try:
                            arg = {"sel": "[data-cpp]", "row": ".cpsw"} if v == "cmp2" else {"sel": "#tnews [data-tnt]", "row": "#tnews .tnt2"}
                            for msg in p.evaluate(TABJMP, arg) or []: m["bad"].append(["R194", msg])
                        except Exception as e:
                            m["bad"].append(["R194", f"denenemedi: {str(e).splitlines()[0][:80]}"])
                    if v in ("games", "games_day"):   # t3 · R143 (K269) / R145 (F95): after the shot (scrolls; no effect on R0)
                        try:
                            for r_, msg in p.evaluate(T3POST, {"view": v}): m["bad"].append([r_, msg])
                        except Exception as e:
                            m["bad"].append(["R143", f"denenemedi: {str(e).splitlines()[0][:80]}"])
                    if v in ("mu", "mu_today"):   # R59 (K191): a live change lights a player cell, the total row and the list score on every device (after the shot: no effect on R0)
                        try:
                            miss = p.evaluate(LIVEFLASH)
                            if miss is not None and miss: m["bad"].append(["R59", "canlı değişim işareti yok: " + ", ".join(miss)])
                        except Exception as e:
                            m["bad"].append(["R59", f"denenemedi: {str(e).splitlines()[0][:80]}"])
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
            navs = {k: res[k]["nav"] for k in ks if res[k]["nav"] is not None and not k.endswith(("pl_card", "pl_cv", "pl_co", "tpage"))}
            if navs and max(navs.values()) - min(navs.values()) > 1: bad.append((f"{dev}_{th}", "R8", f"üst menü yüksekliği ekrana göre değişiyor: {sorted(set(navs.values()))}"))
            lgs = {k: res[k].get("lgT") for k in ks if res[k].get("lgT")}   # R41 League sekmeleri aynı görünür: başlık satırı ve satır boyu aynı (Serhat 2 Kas)
            if len(lgs) > 1 and (len({v[0] for v in lgs.values()}) > 1 or max(v[1] for v in lgs.values()) - min(v[1] for v in lgs.values()) > 2):
                bad.append((f"{dev}_{th}", "R41", "League sekmelerinde başlık / satır boyu farklı: " + ", ".join(f"{k.split('_', 2)[2]} {v[0]}/{v[1]}" for k, v in lgs.items())))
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
                m = ImageChops.difference(a, b).convert("L").point(lambda x: 255 if x > 24 else 0)
                box = m.getbbox() if sum(m.histogram()[255:]) > 120 else None   # a few anti-aliased pixels (zoom, rounding) are not a change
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
    ap.add_argument("--scope", help="bu değişikliğin dokunması beklenen ekranlar, virgülle (cihaz_tema_ekran parçası da olur: 'desk_' , 'haram'). --before ile: kapsam dışında değişen her ekran R0 ihlali sayılır (bir ekranı düzeltirken başkası bozulmasın)")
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
    if changed and a.scope:   # R0: the change touched screens it shouldn't have
        sc = [x.strip() for x in a.scope.split(",") if x.strip()]
        for c in changed:
            key = c.replace(" ", "_")
            if not any(x in key or x == c.split(" ")[-1] for x in sc): bad.append((key, "R0", "kapsam dışı ekran değişti (diff_<cihaz>.png'ye bak; istenmişse --scope'a ekle)"))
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
