// ============================================================
// POST /api/mesure — les mesures du site, envoyées par /api/suivi.
// Sans cookie ni donnée personnelle : on ajoute 1 à un compteur du jour
// (page · test A/B · version · pub ou pas · mobile ou ordinateur · groupe
// d'annonces · mesure).
// Lu dans /demandes → onglet « Stats ».
//
// Les mesures :
//   entree  une visite (sa première page)     vue    une page vue
//   expo    une visite a vu un test A/B        bas    page lue jusqu'aux 3/4
//   tel     clic sur le numéro                 duree  secondes passées (onglet visible)
//   f1      formulaire commencé                f2     service choisi
//   f3      téléphone saisi                    f4     formulaire envoyé
//   ferr    « Envoyer » avec une info manquante
//   mise…   (avec expo) la mise en ligne vue : repère une remise en ligne pendant un test
//   cta     clic sur un bouton d'action (n = son nom)  → mesure « cta:<nom> »
//   service un service choisi (tuile, lien devis-…, bouton du formulaire, page service) → « svc:<nom> »
//   svcenv  le service d'une demande envoyée → « svcenv:<nom> »
//   chemin  (ou vue avec ch) le chemin de la visite : on retire 1 à l'ancien chemin (de)
//           et on ajoute 1 au nouveau (ch) → à la fin, un compteur par chemin complet,
//           rangé sous « ~|source|appareil|groupe|chemin »
// Coupé par la variable Vercel SANS_MESURES=1.
// ============================================================

import crypto from 'node:crypto';
import { compter, jourParis } from '../lib/store.js';

// La mise en ligne en cours (une par « npx vercel --prod ») : 6 caractères, comptés avec chaque visite
// d'un test A/B. Deux mises en ligne pendant un test = les pages ont pu changer : le back-office prévient.
const MISE = (() => {
  const id = process.env.VERCEL_DEPLOYMENT_ID || process.env.VERCEL_URL || '';
  return id ? crypto.createHash('sha1').update(id).digest('hex').slice(0, 6) : '';
})();

const SIMPLES = new Set(['entree', 'vue', 'expo', 'bas', 'tel', 'f1', 'f2', 'f3', 'f4', 'ferr']);
const ROBOT = /bot|crawl|spider|slurp|lighthouse|headless|preview|facebookexternalhit/i;

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ ok: false, error: 'method' });
  if (process.env.SANS_MESURES === '1') return res.status(204).end('');
  if (ROBOT.test(String(req.headers['user-agent'] || ''))) return res.status(204).end('');

  let b = req.body;
  if (Buffer.isBuffer(b)) b = b.toString('utf8');
  if (typeof b === 'string') {
    if (b.length > 600) return res.status(413).end('');
    try { b = JSON.parse(b); } catch { b = {}; }
  }
  b = b || {};

  const e = String(b.e || '');
  if (!SIMPLES.has(e) && !['duree', 'duree1', 'cta', 'chemin', 'service', 'svcenv'].includes(e)) return res.status(204).end('');

  const page = (String(b.p || '/').toLowerCase().replace(/[^a-z0-9\-\/]/g, '').slice(0, 60)) || '/';
  let test = /^[a-z0-9-]{1,30}$/.test(String(b.t || '')) ? String(b.t) : '-';
  let version = b.v === 'A' || b.v === 'B' ? b.v : '-';
  if (test === '-' || version === '-') { test = '-'; version = '-'; }
  const source = b.s === 'ads' ? 'ads' : 'autre';
  const appareil = b.a === 'mobile' ? 'mobile' : 'ordi';
  const groupe = /^[a-z0-9-]{1,30}$/.test(String(b.g || '')) ? String(b.g) : '-';
  const base = [page, test, version, source, appareil, groupe].join('|') + '|';

  const champs = [];
  if (SIMPLES.has(e)) champs.push([base + e, 1]);
  if (e === 'cta' && /^[a-z0-9-]{1,30}$/.test(String(b.n || ''))) champs.push([base + 'cta:' + b.n, 1]);
  if (e === 'service' && /^[a-z0-9-]{1,30}$/.test(String(b.n || ''))) champs.push([base + 'svc:' + b.n, 1]);
  if (e === 'svcenv' && /^[a-z0-9-]{1,30}$/.test(String(b.n || ''))) champs.push([base + 'svcenv:' + b.n, 1]);
  // le chemin : l'ancien recule de 1, le nouveau avance de 1
  const CHEMIN = /^[a-z0-9\-\/>!+]{1,240}$/, ch = String(b.ch || ''), de = String(b.de || '');
  if ((e === 'vue' || e === 'chemin') && CHEMIN.test(ch)) {
    const racine = ['~', source, appareil, groupe].join('|') + '|';
    champs.push([racine + ch, 1]);
    if (de && CHEMIN.test(de)) champs.push([racine + de, -1]);
  }
  if (e === 'expo' && MISE && test !== '-') champs.push([base + 'mise' + MISE, 1]);
  else if (e === 'duree' || e === 'duree1') {
    const d = Math.max(0, Math.min(1800, Math.round(Number(b.d) || 0)));
    if (d) champs.push([base + 'duree', d]);
    if (e === 'duree1') champs.push([base + 'fin', 1]);
  }

  try {
    await compter(jourParis(), champs);
  } catch (err) {
    console.error('mesure failed', err);
  }
  return res.status(204).end('');
}
