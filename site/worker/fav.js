// F101 (Serhat 13 Kas 2026): favori oyuncular, girişe (Cloudflare Access e-postası) bağlı. Tek uç: /api/fav
//   GET  → {email, favs: [...]}          PUT {add: "Ad"} | {del: "Ad"} → {email, favs}
// Depo: KV "mihrinba-fav" (bağ FAV), anahtar "fav:<e-posta>"; dev ve canlı aynı depoyu kullanır (aynı kişi, aynı liste).
// Diğer her istek statik siteye gider (ASSETS). Site Access arkasında: kimlik başlığını Cloudflare koyar.
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const who = req => {
  let e = req.headers.get('cf-access-authenticated-user-email') || '';
  if (!e) { try { const p = (req.headers.get('cf-access-jwt-assertion') || '').split('.')[1]; e = JSON.parse(atob(p.replace(/-/g, '+').replace(/_/g, '/'))).email || ''; } catch (x) {} }
  return e.trim().toLowerCase();
};
// F79 (Serhat 15 Kas: "bunu yap, hazırla"): the person behind the login — their own fantasy team and their settings, the same on every device.
//   GET → {email, team, prefs}     PUT {team: "Underwood"} | {prefs: {theme: "dark", ...}} → {email, team, prefs}
// KV key "me:<e-posta>" (same store as favourites). Only known setting keys and short string values are kept.
const PREFS = ['theme', 'heat', 'tkf', 'tkp', 'xp', 'pjon', 'build', 'prank'];   // build (F136): punted categories, e.g. "ast,tov"
async function me(req, env, u) {
  const email = who(req);
  if (!email || !env.FAV) return J({ error: 'no login' }, 401);
  const key = 'me:' + email;
  let m = {}; try { m = JSON.parse((await env.FAV.get(key)) || '{}') || {}; } catch (x) {}
  const out = () => J({ email, team: m.team || null, prefs: m.prefs || {} });
  if (req.method === 'GET') return out();
  if (req.method !== 'PUT') return J({ error: 'method' }, 405);
  const o = req.headers.get('origin'); if (o && new URL(o).host !== u.host) return J({ error: 'origin' }, 403);
  let b = {}; try { b = await req.json(); } catch (x) {}
  if (typeof b.team === 'string' && b.team.length <= 60) m.team = b.team || null;
  if (b.prefs && typeof b.prefs === 'object') { m.prefs = m.prefs || {};
    for (const [k, v] of Object.entries(b.prefs)) if (PREFS.includes(k) && typeof v === 'string' && v.length <= 40) m.prefs[k] = v; }
  await env.FAV.put(key, JSON.stringify(m));
  return out();
}
export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    if (u.pathname === '/api/me') return me(req, env, u);
    if (u.pathname !== '/api/fav') return env.ASSETS.fetch(req);
    const email = who(req);
    if (!email || !env.FAV) return J({ error: 'no login' }, 401);
    const key = 'fav:' + email;
    let favs = []; try { favs = JSON.parse((await env.FAV.get(key)) || '[]'); } catch (x) {}
    if (req.method === 'GET') return J({ email, favs });
    if (req.method !== 'PUT') return J({ error: 'method' }, 405);
    const o = req.headers.get('origin'); if (o && new URL(o).host !== u.host) return J({ error: 'origin' }, 403);
    let b = {}; try { b = await req.json(); } catch (x) {}
    const ok = n => typeof n === 'string' && n.length > 0 && n.length <= 60;
    if (ok(b.add) && !favs.includes(b.add)) { if (favs.length >= 300) return J({ error: 'full' }, 400); favs.push(b.add); }
    else if (ok(b.del)) favs = favs.filter(n => n !== b.del);
    else if (!ok(b.add)) return J({ error: 'body' }, 400);
    await env.FAV.put(key, JSON.stringify(favs));
    return J({ email, favs });
  },
};
