// ============================================================
// /api/stats — les compteurs du site, pour l'onglet « Stats du site »
// de /demandes. Même mot de passe que les demandes (ADMIN_PASSWORD,
// en-tête « Authorization: Bearer »).
//   GET                    → les 62 derniers jours
//   POST {envoyer: true}   → envoie le rapport du site à l'espace
//                            B2Boomers (tous les jours de compteurs en mémoire,
//                            400 au plus ; en plusieurs messages s'il est gros),
//                            si la variable B2B_CODE_MEMBRE est posée.
//   GET ?auto=1            → le même envoi, lancé tout seul chaque matin par
//                            Vercel Cron (vercel.json) : Léo suit le site même si
//                            le membre n'ouvre jamais l'onglet Stats. Sans mot de
//                            passe (il ne renvoie rien, il ne fait qu'envoyer).
// Le site se présente par son adresse de production (VERCEL_PROJECT_PRODUCTION_URL :
// son domaine s'il en a un), la même que l'envoi vienne du cron ou du navigateur.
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
  const prod = String(process.env.VERCEL_PROJECT_PRODUCTION_URL || '').trim();
  return String(prod || (req && req.headers && (req.headers['x-forwarded-host'] || req.headers.host)) || '')
    .split(',')[0].trim().replace(/^https?:\/\//i, '').replace(/\/.*$/, '').replace(/:\d+$/, '').replace(/^www\./i, '').slice(0, 80);
}

// Tout ce que le site a en mémoire part (400 jours au plus) : l'espace fusionne les jours reçus avec ceux
// qu'il garde déjà. Il refuse un message de plus de 900 000 caractères : au-delà de TAILLE_MAX, le rapport
// part en plusieurs messages, par tranches de jours.
const JOURS_ENVOI = 400;
const TAILLE_MAX = 800000;

// Les jours, du plus ancien au plus récent, coupés en tranches qui tiennent chacune dans un message.
// Toujours au moins une tranche (même vide : l'espace sait ainsi que le site est relié).
export function tranches(jours, max = TAILLE_MAX) {
  const out = [];
  let courant = {}, taille = 2;
  for (const d of Object.keys(jours).sort()) {
    const t = JSON.stringify(jours[d]).length + d.length + 4;
    if (taille + t > max && Object.keys(courant).length) { out.push(courant); courant = {}; taille = 2; }
    courant[d] = jours[d];
    taille += t;
  }
  if (Object.keys(courant).length || !out.length) out.push(courant);
  return out;
}

// Un message vers l'espace (8 s au plus). → { ok, error }
async function poster(code, corps) {
  const ctrl = new AbortController();
  const minuteur = setTimeout(() => ctrl.abort(), 8000);
  try {
    const r = await fetch(ESPACE + '/api/site', {
      method: 'POST',
      headers: { Authorization: 'Bearer ' + code, 'Content-Type': 'application/json' },
      body: JSON.stringify(corps),
      signal: ctrl.signal,
    });
    const j = await r.json().catch(() => ({}));
    return { ok: !!(r.ok && j.ok), error: r.ok ? (j.error || '') : 'espace' };
  } catch (err) {
    return { ok: false, error: 'espace' };
  } finally {
    clearTimeout(minuteur);
  }
}

// Envoie tous les jours de compteurs disponibles à l'espace B2Boomers, les plus anciens d'abord (le dernier
// message porte les jours les plus récents). → { ok, error, jours, envois }
async function envoyer(req) {
  const code = String(process.env.B2B_CODE_MEMBRE || '').trim();
  if (!code) return { ok: false, error: 'code' };
  const jours = await lireStats(JOURS_ENVOI);
  const site = domaine(req), envoye = new Date().toISOString(), lots = tranches(jours);
  let ok = true, error = '';
  for (const lot of lots) {
    const r = await poster(code, { site, envoye, jours: lot });
    if (!r.ok) { ok = false; error = error || r.error || 'espace'; }
  }
  return { ok, error, jours: Object.keys(jours).length, envois: lots.length };
}

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  // le passage du matin (Vercel Cron) : il envoie le rapport, il ne montre rien
  const q = req.query || Object.fromEntries(new URL(req.url || '/', 'http://x').searchParams);
  if (req.method === 'GET' && String(q.auto || '') === '1') {
    try { const r = await envoyer(req); return res.status(200).json({ ok: r.ok }); }
    catch (err) { console.error('api/stats auto failed', err); return res.status(200).json({ ok: false }); }
  }
  if (!authorized(req)) return res.status(401).json({ ok: false, error: 'auth' });
  try {
    if (req.method === 'GET') {
      const jours = await lireStats(62);
      return res.status(200).json({ ok: true, aujourdhui: jourParis(), jours });
    }
    if (req.method === 'POST') return res.status(200).json(await envoyer(req));
    return res.status(405).json({ ok: false, error: 'method' });
  } catch (err) {
    console.error('api/stats failed', err);
    return res.status(500).json({ ok: false, error: 'server' });
  }
}
