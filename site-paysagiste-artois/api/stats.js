// ============================================================
// /api/stats — les compteurs du site, pour l'onglet « Stats du site »
// de /demandes. Même mot de passe que les demandes (ADMIN_PASSWORD,
// en-tête « Authorization: Bearer »).
//   GET                    → les 62 derniers jours
//   POST {envoyer: true}   → envoie le rapport du site à l'espace
//                            B2Boomers (35 derniers jours de compteurs),
//                            si la variable B2B_CODE_MEMBRE est posée.
// Le rapport ne contient que des compteurs : rien sur les visiteurs,
// rien sur les demandes (ni nom, ni téléphone, ni commune).
// ============================================================

import { lireStats, jourParis } from '../lib/store.js';

const ESPACE = process.env.B2B_URL || 'https://b2boomers-espace.vercel.app';

function authorized(req) {
  const expected = process.env.ADMIN_PASSWORD;
  if (!expected) return false;
  return String(req.headers.authorization || '') === 'Bearer ' + expected;
}

function domaine(req) {
  return String((req && req.headers && (req.headers['x-forwarded-host'] || req.headers.host)) || '')
    .split(',')[0].trim().replace(/:\d+$/, '').replace(/^www\./i, '').slice(0, 80);
}

export default async function handler(req, res) {
  if (!authorized(req)) return res.status(401).json({ ok: false, error: 'auth' });
  res.setHeader('Cache-Control', 'no-store');
  try {
    if (req.method === 'GET') {
      const jours = await lireStats(62);
      return res.status(200).json({ ok: true, aujourdhui: jourParis(), jours });
    }
    if (req.method === 'POST') {
      const code = String(process.env.B2B_CODE_MEMBRE || '').trim();
      if (!code) return res.status(200).json({ ok: false, error: 'code' });
      const jours = await lireStats(35);
      const ctrl = new AbortController();
      const minuteur = setTimeout(() => ctrl.abort(), 8000);
      try {
        const r = await fetch(ESPACE + '/api/site', {
          method: 'POST',
          headers: { Authorization: 'Bearer ' + code, 'Content-Type': 'application/json' },
          body: JSON.stringify({ site: domaine(req), envoye: new Date().toISOString(), jours }),
          signal: ctrl.signal,
        });
        const j = await r.json().catch(() => ({}));
        return res.status(200).json({ ok: !!(r.ok && j.ok), error: r.ok ? (j.error || '') : 'espace' });
      } finally {
        clearTimeout(minuteur);
      }
    }
    return res.status(405).json({ ok: false, error: 'method' });
  } catch (err) {
    console.error('api/stats failed', err);
    return res.status(500).json({ ok: false, error: 'server' });
  }
}
