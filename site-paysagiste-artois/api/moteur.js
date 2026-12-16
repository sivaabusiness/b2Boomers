// ============================================================
// /api/moteur — la version du moteur de ce site (lib/echo.js MOTEUR).
//   GET → { ok, moteur }
// L'espace membre B2Boomers la lit pour savoir si une mise à jour du
// site reste à faire (et retire son bandeau quand c'est fait).
// Ne renvoie rien d'autre : ni demande, ni statistique.
// ============================================================

import { MOTEUR } from '../lib/echo.js';

export default function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  return res.status(200).json({ ok: true, moteur: MOTEUR });
}
