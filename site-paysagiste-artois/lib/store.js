// ============================================================
// Persistance des demandes de devis. 2 backends automatiques :
//   1. REST : base Redis Upstash (gratuite) branchée via Vercel
//             → variables KV_REST_API_URL / KV_REST_API_TOKEN
//               (ou UPSTASH_REDIS_REST_URL / _TOKEN)
//   2. FILE : fichier .dev-kv.json en local, pour tester sans base
//
// Modèle : demande:<id> -> JSON · demandes:index -> sorted set par date
//          appel:<id>   -> JSON · appels:index   -> sorted set par date
//          (les clics sur ton numéro, les 500 derniers ; en local :
//           fichier .dev-appels.json)
// ============================================================

import fs from 'node:fs';
import path from 'node:path';

const REST_URL   = process.env.KV_REST_API_URL   || process.env.UPSTASH_REDIS_REST_URL;
const REST_TOKEN = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;
const useRest = !!(REST_URL && REST_TOKEN);

export const backend = useRest ? 'rest' : 'file';

async function rest(cmd) {
  const res = await fetch(REST_URL, {
    method: 'POST',
    headers: { Authorization: `Bearer ${REST_TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(cmd),
  });
  if (!res.ok) throw new Error('KV REST ' + res.status + ' ' + (await res.text()));
  return (await res.json()).result;
}

const FILE = path.join(process.cwd(), '.dev-kv.json');
function readFile() { try { return JSON.parse(fs.readFileSync(FILE, 'utf8')); } catch { return {}; } }
function writeFile(o) { fs.writeFileSync(FILE, JSON.stringify(o, null, 2)); }

export async function saveDemande(d) {
  if (useRest) {
    await rest(['SET', 'demande:' + d.id, JSON.stringify(d)]);
    await rest(['ZADD', 'demandes:index', Date.parse(d.createdAt) || Date.now(), d.id]);
  } else {
    const db = readFile();
    db[d.id] = d;
    writeFile(db);
  }
}

export async function listDemandes() {
  let items;
  if (useRest) {
    const ids = await rest(['ZRANGE', 'demandes:index', 0, -1, 'REV']);
    if (!ids || !ids.length) return [];
    const vals = await rest(['MGET', ...ids.map(id => 'demande:' + id)]);
    items = vals.filter(Boolean).map(v => (typeof v === 'string' ? JSON.parse(v) : v));
  } else {
    items = Object.values(readFile());
  }
  return items.sort((a, b) => new Date(b.createdAt || 0) - new Date(a.createdAt || 0));
}

export async function getDemande(id) {
  if (useRest) {
    const v = await rest(['GET', 'demande:' + id]);
    return v ? (typeof v === 'string' ? JSON.parse(v) : v) : null;
  }
  return readFile()[id] || null;
}

export async function updateDemande(id, patch) {
  const d = await getDemande(id);
  if (!d) return null;
  Object.assign(d, patch);
  if (useRest) {
    await rest(['SET', 'demande:' + id, JSON.stringify(d)]);
  } else {
    const db = readFile();
    db[id] = d;
    writeFile(db);
  }
  return d;
}

export async function deleteDemande(id) {
  if (useRest) {
    await rest(['DEL', 'demande:' + id]);
    await rest(['ZREM', 'demandes:index', id]);
  } else {
    const db = readFile();
    delete db[id];
    writeFile(db);
  }
  return true;
}

// ── Les clics sur ton numéro (api/appel.js) ──
const FILE_APPELS = path.join(process.cwd(), '.dev-appels.json');
const GARDER = 500;
function readAppels() { try { return JSON.parse(fs.readFileSync(FILE_APPELS, 'utf8')); } catch { return []; } }

export async function saveAppel(a) {
  if (useRest) {
    await rest(['SET', 'appel:' + a.id, JSON.stringify(a)]);
    await rest(['ZADD', 'appels:index', Date.parse(a.createdAt) || Date.now(), a.id]);
    const vieux = await rest(['ZRANGE', 'appels:index', 0, -(GARDER + 1)]);
    if (vieux && vieux.length) {
      await rest(['DEL', ...vieux.map(id => 'appel:' + id)]);
      await rest(['ZREMRANGEBYRANK', 'appels:index', 0, -(GARDER + 1)]);
    }
  } else {
    fs.writeFileSync(FILE_APPELS, JSON.stringify([a, ...readAppels()].slice(0, GARDER), null, 2));
  }
}

export async function listAppels(n = 200) {
  if (useRest) {
    const ids = await rest(['ZRANGE', 'appels:index', 0, n - 1, 'REV']);
    if (!ids || !ids.length) return [];
    const vals = await rest(['MGET', ...ids.map(id => 'appel:' + id)]);
    return vals.filter(Boolean).map(v => (typeof v === 'string' ? JSON.parse(v) : v));
  }
  return readAppels().slice(0, n);
}

export async function deleteAppel(id) {
  if (useRest) {
    await rest(['DEL', 'appel:' + id]);
    await rest(['ZREM', 'appels:index', id]);
  } else {
    fs.writeFileSync(FILE_APPELS, JSON.stringify(readAppels().filter(a => a.id !== id), null, 2));
  }
  return true;
}

// Vrai si la clé a déjà été vue dans les `secondes` précédentes (anti-doublon) ; en local : jamais.
export async function dejaVu(cle, secondes) {
  if (!useRest) return false;
  return (await rest(['SET', cle, '1', 'EX', String(secondes), 'NX'])) === null;
}

// ── Les mesures du site (api/mesure.js) — sans cookie ni donnée personnelle ──
// stats:<AAAA-MM-JJ> -> hash « page|test|version|source|appareil|mesure » -> nombre
// (un compteur par jour ; en local : fichier .dev-stats.json)
const FILE_STATS = path.join(process.cwd(), '.dev-stats.json');
function readStats() { try { return JSON.parse(fs.readFileSync(FILE_STATS, 'utf8')); } catch { return {}; } }

// Plusieurs commandes en un seul appel à la base (Upstash : /pipeline).
async function pipeline(cmds) {
  const res = await fetch(String(REST_URL).replace(/\/$/, '') + '/pipeline', {
    method: 'POST',
    headers: { Authorization: `Bearer ${REST_TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(cmds),
  });
  if (!res.ok) throw new Error('KV pipeline ' + res.status + ' ' + (await res.text()));
  return (await res.json()).map(r => (r && 'result' in r ? r.result : null));
}

// Le jour à Paris, au format AAAA-MM-JJ.
export function jourParis(d = new Date()) {
  return d.toLocaleDateString('sv-SE', { timeZone: 'Europe/Paris' });
}

// champs : [[nomDuChamp, nombre], …] ajoutés aux compteurs du jour.
export async function compter(jour, champs) {
  if (!champs.length) return;
  if (useRest) {
    await pipeline(champs.map(([c, n]) => ['HINCRBY', 'stats:' + jour, c, String(n)]));
  } else {
    const s = readStats();
    s[jour] = s[jour] || {};
    for (const [c, n] of champs) s[jour][c] = (s[jour][c] || 0) + n;
    fs.writeFileSync(FILE_STATS, JSON.stringify(s, null, 2));
  }
}

// Les compteurs des `jours` derniers jours : { 'AAAA-MM-JJ': { champ: nombre } }.
export async function lireStats(jours = 62) {
  const dates = [];
  for (let i = 0; i < jours; i++) dates.push(jourParis(new Date(Date.now() - i * 864e5)));
  const out = {};
  if (useRest) {
    // par paquets de 100 jours : le rapport envoyé à l'espace en lit jusqu'à 400 (api/stats.js)
    const r = [];
    for (let i = 0; i < dates.length; i += 100) r.push(...await pipeline(dates.slice(i, i + 100).map(d => ['HGETALL', 'stats:' + d])));
    dates.forEach((d, i) => {
      const v = r[i];
      if (!v) return;
      const o = {};
      if (Array.isArray(v)) { for (let k = 0; k < v.length; k += 2) o[v[k]] = Number(v[k + 1]) || 0; }
      else for (const k in v) o[k] = Number(v[k]) || 0;
      if (Object.keys(o).length) out[d] = o;
    });
  } else {
    const s = readStats();
    for (const d of dates) if (s[d]) out[d] = s[d];
  }
  return out;
}
