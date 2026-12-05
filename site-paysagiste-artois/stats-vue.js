/* ============================================================
   stats-vue.js — l'affichage des stats du site, partagé :
   - le back-office du membre (/demandes → « Stats du site ») ;
   - la page de Léo dans l'espace B2Boomers (le rapport du site reçu).
   Mêmes chiffres, même écran, un seul fichier.

   StatsVue.monter(element, jours, options)
     jours   : { 'AAAA-MM-JJ': { champ: nombre } } (api/stats.js)
     options : { site: 'nom du site', exporter: true|false,
                 envoyer: function(){ … } | null, membre: false|true }

   Un champ = « page|test|version|source|appareil|groupe|mesure »
   (ancien format sans groupe : 6 morceaux, groupe « - ») ;
   les chemins des visiteurs : « ~|source|appareil|groupe|chemin ».
   ============================================================ */
(function(){
  'use strict';
  var REGLES = { visites: 50, jours: 7, confiance: 0.95, max: 42, clicsJour: 10 };
  var BASE = ['entree', 'vue', 'expo', 'bas', 'tel', 'f1', 'f2', 'f3', 'f4', 'ferr', 'duree', 'fin'];

  var CSS = [
    '.sv{--sv-surface:var(--surface,#131317);--sv-field:var(--field,#0E0E11);--sv-line:var(--line,#242430);--sv-text:var(--text,#F4F3EF);',
    '--sv-muted:var(--muted,#8B8B95);--sv-accent:var(--accent,#28D67B);--sv-err:var(--err,#F87171);--sv-disp:var(--disp,"Space Grotesk",sans-serif);font-family:var(--ui,Inter,system-ui,sans-serif);color:var(--sv-text)}',
    '.sv .filtres{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin-bottom:14px}',
    '.sv .grp{display:flex;gap:4px;align-items:center;flex-wrap:wrap}',
    '.sv .grp>span{color:var(--sv-muted);font-size:12px;font-weight:700;margin-right:4px}',
    '.sv .filtres button,.sv .filtres select{font-family:inherit;font-weight:600;font-size:12.5px;color:var(--sv-text);background:var(--sv-field);border:1px solid var(--sv-line);border-radius:8px;padding:6px 10px;cursor:pointer}',
    '.sv .filtres button.on{border-color:var(--sv-accent);color:var(--sv-accent)}',
    '.sv .kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:14px}',
    '@media(max-width:560px){.sv .kpis{grid-template-columns:repeat(2,1fr)}}',
    '.sv .kpi{background:var(--sv-surface);border:1px solid var(--sv-line);border-radius:12px;padding:11px 12px}',
    '.sv .kpi b{display:block;font-family:var(--sv-disp);font-size:22px;letter-spacing:-.01em}',
    '.sv .kpi span{color:var(--sv-muted);font-size:12px;font-weight:600;line-height:1.35;display:block;margin-top:2px}',
    '.sv .bloc{background:var(--sv-surface);border:1px solid var(--sv-line);border-radius:14px;padding:14px 16px;margin-bottom:14px}',
    '.sv .bloc h2{font-family:var(--sv-disp);font-size:16px;margin:0 0 4px}',
    '.sv .hint{color:var(--sv-muted);font-size:12.5px;line-height:1.5;margin:0 0 10px}',
    '.sv .tun{display:grid;grid-template-columns:160px 1fr 96px;gap:6px 10px;align-items:center;font-size:13px}',
    '.sv .tun .lab{font-weight:600}',
    '.sv .tun .barre{height:14px;background:var(--sv-field);border-radius:7px;overflow:hidden}',
    '.sv .tun .barre i{display:block;height:100%;background:var(--sv-accent);border-radius:7px}',
    '.sv .tun .val{text-align:right;color:var(--sv-muted);font-weight:600;font-size:12.5px}',
    '.sv .tun .val b{color:var(--sv-text)}',
    '.sv .tun .perte{grid-column:2/4;color:var(--sv-err);font-size:12px;font-weight:600;margin:-3px 0 2px}',
    '.sv .tab{width:100%;border-collapse:collapse;font-size:12.5px}',
    '.sv .tab th{color:var(--sv-muted);font-weight:700;font-size:11px;text-align:right;padding:6px;border-bottom:1px solid var(--sv-line);white-space:nowrap}',
    '.sv .tab th:first-child,.sv .tab td:first-child{text-align:left}',
    '.sv .tab td{padding:7px 6px;border-bottom:1px solid var(--sv-line);text-align:right;white-space:nowrap}',
    '.sv .tab td:first-child{white-space:normal;word-break:break-word;color:#C9C9D2}',
    '.sv .ok{color:var(--sv-accent);font-weight:700}',
    '.sv .scroll{overflow-x:auto}',
    '.sv .ab{border:1px solid var(--sv-line);border-radius:12px;padding:12px;margin-top:10px}',
    '.sv .ab h3{font-family:var(--sv-disp);font-size:14.5px;margin:0 0 6px}',
    '.sv .verdict{margin-top:10px;border-radius:10px;padding:10px 12px;font-size:13px;line-height:1.5;background:var(--sv-field);border:1px solid var(--sv-line)}',
    '.sv .verdict.gagne{border-color:rgba(40,214,123,.5);background:rgba(40,214,123,.08)}',
    '.sv .prog{height:6px;background:var(--sv-field);border-radius:3px;overflow:hidden;margin-top:6px}',
    '.sv .prog i{display:block;height:100%;background:var(--sv-accent)}',
    '.sv .vide{color:var(--sv-muted);font-size:13px;line-height:1.55;padding:6px 0;margin:0}',
    '.sv .alerte{margin-top:8px;border-radius:10px;padding:9px 12px;font-size:12.8px;line-height:1.5;background:rgba(248,113,113,.08);border:1px solid rgba(248,113,113,.45);color:#FCA5A5}',
    '.sv .repart{color:var(--sv-muted);font-size:12.5px;margin-top:8px}',
    '.sv .chem{font-size:12.5px;line-height:1.5}',
    '.sv .chem .fl{color:var(--sv-muted);margin:0 4px}',
    '.sv .actions{display:flex;flex-wrap:wrap;gap:8px}',
    '.sv .actions button{font-family:inherit;font-weight:700;font-size:13.5px;color:var(--sv-text);background:var(--sv-surface);border:1px solid var(--sv-line);border-radius:10px;padding:9px 14px;cursor:pointer}',
    '.sv .actions button:hover{border-color:var(--sv-accent)}',
    '.sv .envoi{color:var(--sv-muted);font-size:12.5px;margin-top:8px}',
    '.sv details.lire summary{cursor:pointer;color:var(--sv-accent);font-weight:700;font-size:13px}',
    '.sv details.lire ul{margin:8px 0 0 18px;color:#C9C9D2;font-size:12.5px;line-height:1.6}'
  ].join('\n');

  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function zero(){ var o = { ctas: 0 }; BASE.forEach(function(m){ o[m] = 0; }); return o; }
  function ajoute(o, m, n){ if (m in o) o[m] += n; }
  function pct(a, b){ return b ? Math.round(a / b * 1000) / 10 : 0; }
  function pctTxt(a, b){ return b ? pct(a, b).toLocaleString('fr-FR') + ' %' : '—'; }
  function temps(sec, n){
    if (!n) return '—';
    var s = Math.round(sec / n);
    return s < 60 ? s + ' s' : Math.floor(s / 60) + ' min ' + String(s % 60).padStart(2, '0');
  }
  function datesDepuis(n){
    var out = [];
    for (var i = 0; i < n; i++) out.push(new Date(Date.now() - i * 864e5).toLocaleDateString('sv-SE', { timeZone: 'Europe/Paris' }));
    return out;
  }
  function conv(o){ return o.f4; }                // une demande = un formulaire envoyé (le repère : 3 %)
  function contacts(o){ return o.f4 + o.tel; }    // formulaires + clics sur le numéro (le verdict des tests A/B)
  function nomPage(p){ return p === '/' ? 'Accueil' : p.replace(/^\//, ''); }
  function nomGroupe(g){ return g === '-' ? 'sans ?travaux= (lien direct, page dédiée…)' : g; }

  // Agrège les compteurs pour des dates et des filtres donnés.
  function agreger(J, dates, f){
    var r = { tot: zero(), pages: {}, tests: {}, jours: {}, groupes: {}, ctas: {}, chemins: {}, services: {} };
    dates.forEach(function(d){
      var h = (J && J[d]) || {};
      r.jours[d] = zero();
      for (var k in h) {
        var n = Number(h[k]) || 0, p = k.split('|');
        if (p[0] === '~') {                                        // un chemin de visiteur
          if (p.length !== 5) continue;
          if ((f.source !== 'tout' && p[1] !== f.source) || (f.app !== 'tout' && p[2] !== f.app) || (f.groupe !== 'tout' && p[3] !== f.groupe)) continue;
          r.chemins[p[4]] = (r.chemins[p[4]] || 0) + n;
          continue;
        }
        if (p.length === 6) p.splice(5, 0, '-');
        if (p.length !== 7) continue;
        var page = p[0], test = p[1], ver = p[2], src = p[3], app = p[4], grp = p[5], m = p[6];
        if ((f.source !== 'tout' && src !== f.source) || (f.app !== 'tout' && app !== f.app) || (f.groupe !== 'tout' && grp !== f.groupe)) continue;
        if (m.indexOf('svc:') === 0 || m.indexOf('svcenv:') === 0) {   // un service choisi / envoyé
          var nomS = m.slice(m.indexOf(':') + 1), sv = r.services[nomS] || (r.services[nomS] = { choisi: 0, envoye: 0 });
          if (m.indexOf('svc:') === 0) sv.choisi += n; else sv.envoye += n;
          continue;
        }
        if (m.indexOf('cta:') === 0) {                             // un clic sur un bouton
          var c = page + '|' + m.slice(4);
          r.ctas[c] = (r.ctas[c] || 0) + n; r.tot.ctas += n;
          continue;
        }
        ajoute(r.tot, m, n); ajoute(r.jours[d], m, n);
        if (!r.pages[page]) r.pages[page] = zero();
        ajoute(r.pages[page], m, n);
        if (!r.groupes[grp]) r.groupes[grp] = zero();
        ajoute(r.groupes[grp], m, n);
        if (test !== '-' && (ver === 'A' || ver === 'B')) {
          if (!r.tests[test]) r.tests[test] = { A: zero(), B: zero(), jours: {}, mises: {} };
          ajoute(r.tests[test][ver], m, n);
          if (m === 'expo') r.tests[test].jours[d] = 1;
          if (/^mise[0-9a-f]{6}$/.test(m)) {
            var mi = r.tests[test].mises[m] || (r.tests[test].mises[m] = { premier: d, dernier: d });
            if (d < mi.premier) mi.premier = d;
            if (d > mi.dernier) mi.dernier = d;
          }
        }
      }
    });
    return r;
  }

  // Probabilité que B fasse vraiment mieux que A (test sur deux proportions, loi normale).
  function confiance(cA, nA, cB, nB){
    if (!nA || !nB) return 0.5;
    var p = (cA + cB) / (nA + nB), se = Math.sqrt(p * (1 - p) * (1 / nA + 1 / nB));
    if (!se) return 0.5;
    var z = (cB / nB - cA / nA) / se;
    var t = 1 / (1 + 0.2316419 * Math.abs(z)), d = 0.3989423 * Math.exp(-z * z / 2);
    var q = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))));
    return z > 0 ? 1 - q : q;
  }
  function verdictAB(t){
    var A = t.A, B = t.B, nA = A.expo, nB = B.expo, cA = contacts(A), cB = contacts(B);
    var jours = Object.keys(t.jours).length, pB = confiance(cA, nA, cB, nB), pF = confiance(A.f2, nA, B.f2, nB);
    var assez = jours >= REGLES.jours && nA >= REGLES.visites && nB >= REGLES.visites;
    var v = { jours: jours, nA: nA, nB: nB, cA: cA, cB: cB, pB: pB, pF: pF, gagnant: '', texte: '' };
    var chance = Math.round(Math.max(pB, 1 - pB) * 100), devant = pB >= 0.5 ? 'B' : 'A';
    var net = pB >= REGLES.confiance || pB <= 1 - REGLES.confiance;
    if (jours >= REGLES.max && (!assez || !net)) {
      v.texte = '<b>' + jours + ' jours : on arrête et on garde A (l’original).</b> ' + (assez
        ? 'Pas de différence nette : le changement n’a pas bougé tes demandes.'
        : 'Pas assez de visites pour trancher en ' + REGLES.max + ' jours.') + ' Enlève la version B (prompt M4), puis lance le test suivant.';
    } else if (!assez) {
      var reste = [];
      if (jours < REGLES.jours) reste.push((REGLES.jours - jours) + ' jour' + (REGLES.jours - jours > 1 ? 's' : ''));
      var manque = Math.max(REGLES.visites - nA, REGLES.visites - nB, 0);
      if (manque) reste.push(manque + ' visites par version');
      v.texte = '<b>Test en cours — ne touche à rien.</b> Il manque encore ' + reste.join(' et ') + ' (le minimum : plus tu laisses tourner, plus la lecture est sûre). ' +
        'Pour l’instant ' + devant + ' est devant (' + chance + ' % de chances), mais à ce stade ça ne veut rien dire.';
    } else if (net) {
      v.gagnant = devant;
      v.texte = '<b>' + devant + ' gagne.</b> ' + chance + ' % de chances que ce soit vraiment mieux (contacts : A ' + pctTxt(cA, nA) +
        ', B ' + pctTxt(cB, nB) + '). Garde ' + devant + ' seule, enlève l’autre (prompt M4), puis lance le test suivant.';
    } else {
      v.texte = '<b>Le minimum est atteint, mais ce n’est pas encore tranché.</b> ' + devant + ' est devant à ' + chance + ' % — il faut 95 %. Laisse tourner (au plus ' +
        REGLES.max + ' jours en tout, encore ' + (REGLES.max - jours) + ').';
    }
    return v;
  }
  // Les garde-fous d'un test : la répartition A/B et une remise en ligne pendant le test.
  function gardeFous(t){
    var out = { lignes: [], alertes: [] }, nA = t.A.expo, nB = t.B.expo, n = nA + nB;
    if (n) {
      out.lignes.push('Répartition : A ' + Math.round(nA / n * 100) + ' % · B ' + Math.round(nB / n * 100) + ' % (tirage au sort à chaque nouveau visiteur : à peu près moitié-moitié).');
      if (n >= 60 && Math.abs(nA - n / 2) > 1.5 * Math.sqrt(n)) out.alertes.push('Répartition anormale : une des deux versions reçoit beaucoup moins de visites que l’autre. Elle est peut-être cassée : vérifie le site avec ?ab=A puis ?ab=B.');
    }
    var mises = Object.keys(t.mises || {}).map(function(k){ return t.mises[k]; }).sort(function(a, b){ return a.premier < b.premier ? -1 : 1; });
    if (mises.length > 1) {
      var j = mises[mises.length - 1].premier;
      out.alertes.push('Le site a été remis en ligne pendant le test (le ' + j.slice(8, 10) + '/' + j.slice(5, 7) + '). Si une page vue par les visiteurs a changé, le test est faussé : les chiffres d’avant et d’après ne se comparent plus. Dans le doute, tranche avec M4 et relance un test propre.');
    }
    return out;
  }
  // « />/devis-elagage>!envoi » → « Accueil → devis-elagage → ✅ demande envoyée »
  function cheminLisible(c){
    return c.split('>').map(function(x){
      if (x === '!envoi') return '<b class="ok">✅ demande envoyée</b>';
      if (x === '!appel') return '<b>📞 clic sur le numéro</b>';
      if (x === '+') return '…';
      return esc(nomPage(x));
    }).join('<span class="fl">→</span>');
  }

  function monter(el, J, opts){
    opts = opts || {};
    if (!document.getElementById('sv-css')) { var st = document.createElement('style'); st.id = 'sv-css'; st.textContent = CSS; document.head.appendChild(st); }
    var F = { jours: 30, source: 'ads', app: 'tout', groupe: 'tout' };
    var tousGroupes = {};
    Object.keys(J || {}).forEach(function(d){ for (var k in J[d]) { var p = k.split('|'); if (p[0] === '~') tousGroupes[p[3]] = 1; else if (p.length === 7) tousGroupes[p[5]] = 1; else if (p.length === 6) tousGroupes['-'] = 1; } });
    var listeG = Object.keys(tousGroupes).sort();

    el.classList.add('sv');
    el.innerHTML =
      '<div class="filtres">' +
        '<div class="grp" data-f="jours"><span>Période</span><button data-v="7">7 j</button><button data-v="14">14 j</button><button class="on" data-v="30">30 j</button><button data-v="60">60 j</button></div>' +
        '<div class="grp" data-f="source"><span>Visites</span><button class="on" data-v="ads">Pub Google</button><button data-v="tout">Toutes</button></div>' +
        '<div class="grp" data-f="app"><span>Appareil</span><button class="on" data-v="tout">Tous</button><button data-v="mobile">Mobile</button><button data-v="ordi">Ordinateur</button></div>' +
        (listeG.length > 1 ? '<div class="grp"><span>Groupe</span><select data-g><option value="tout">Tous les groupes</option>' +
          listeG.map(function(g){ return '<option value="' + esc(g) + '">' + esc(g === '-' ? 'sans ?travaux=' : g) + '</option>'; }).join('') + '</select></div>' : '') +
      '</div>' +
      '<div class="kpis" data-z="kpis"></div>' +
      '<section class="bloc"><h2>🧭 Le tunnel du formulaire</h2><p class="hint">Sur 100 visiteurs, combien choisissent un service, commencent à remplir leurs coordonnées, tapent leur numéro, et envoient. La plus grosse perte, c’est là qu’il faut travailler.</p><div data-z="tunnel"></div></section>' +
      '<section class="bloc"><h2>🎯 Par groupe d’annonces</h2><p class="hint">Le groupe = le mot après <b>?travaux=</b> dans l’adresse de tes annonces : c’est ce qui dit au site de quel groupe vient la visite. À partir de ' + REGLES.clicsJour + ' visites par jour sur un groupe, un test de page devient possible pour ce groupe.</p><div class="scroll" data-z="groupes"></div></section>' +
      '<section class="bloc"><h2>🔧 Les services choisis</h2><p class="hint">Quel service les visiteurs choisissent (tuile de l’accueil, bouton du formulaire, page d’un service), et combien de demandes partent pour chacun. Les tuiles donnent le service, les boutons du formulaire le détail (« élagage branches sur le toit »).</p><div class="scroll" data-z="services"></div></section>' +
      '<section class="bloc"><h2>👆 Les boutons cliqués</h2><p class="hint">Chaque appui sur un bouton d’action (barre du bas, boutons des sections, services de l’accueil, ton numéro), page par page. En dessous de 1 % des vues, un bouton ne sert presque à rien.</p><div class="scroll" data-z="ctas"></div></section>' +
      '<section class="bloc"><h2>🛤 Le chemin des visiteurs</h2><p class="hint">Les parcours les plus fréquents, de la page d’arrivée à la fin de la visite. Les chemins qui finissent sur ✅, ce sont tes demandes.</p><div data-z="chemins"></div></section>' +
      '<section class="bloc"><h2>📄 Page par page</h2><p class="hint">Temps sur la page = temps passé sur cette page, onglet ouvert. « Lu en bas » = la part des vues qui descendent aux 3/4 de la page. Conversion = formulaires envoyés ÷ vues de la page (les clics sur le numéro sont à part : un clic n’est pas un appel).</p><div class="scroll" data-z="pages"></div></section>' +
      '<section class="bloc"><h2>🆎 Tests A/B</h2><p class="hint">Un test compare deux versions, 50/50, sur la durée du test (pas seulement la période choisie). Le minimum avant de trancher : ' + REGLES.visites + ' visites par version et ' + REGLES.jours + ' jours. Plus tu laisses tourner, plus c’est sûr.</p><div data-z="ab"></div></section>' +
      '<section class="bloc"><h2>📅 Jour par jour</h2><div class="scroll" data-z="jours"></div></section>' +
      '<section class="bloc"><div class="actions">' +
        (opts.exporter ? '<button data-a="export">⬇ Télécharger mes stats pour Claude (.txt)</button>' : '') +
        (opts.envoyer ? '<button data-a="envoyer">📤 Envoyer mon rapport à Léo</button>' : '') +
      '</div>' +
      (opts.envoyer ? '<p class="envoi" data-z="envoi">Ton rapport part aussi tout seul une fois par jour, quand tu ouvres cet onglet. Il ne contient que ces compteurs : rien sur tes visiteurs ni sur tes demandes.</p>' : '') +
      (opts.exporter ? '<p class="hint" style="margin:10px 0 0">Le fichier va avec le prompt « M2 · Lis mes stats » (ou « M4 · Le verdict de mon test ») : tu glisses les deux dans Claude.</p>' : '') +
      '<details class="lire" style="margin-top:10px"><summary>Comment ces chiffres sont mesurés</summary><ul>' +
        '<li>Sans cookie ni bandeau : chaque action ajoute 1 à un compteur du jour. On ne sait rien du visiteur.</li>' +
        '<li>« Pub Google » = visites arrivées par une annonce. Les autres : Google sans pub, lien direct, autre site.</li>' +
        '<li>Tes propres visites : ouvre une fois ton site avec <b>?moi=1</b> au bout de l’adresse, sur chaque appareil (<b>?moi=0</b> pour annuler).</li>' +
        '<li>Ce n’est pas rétroactif : les chiffres démarrent à la mise à jour du moteur.</li>' +
        '<li>Les chiffres de Google Ads ne collent jamais à 100 % : bloqueurs de pub, visiteurs qui refusent les cookies, clics d’un même visiteur.</li>' +
      '</ul></details></section>';

    function z(n){ return el.querySelector('[data-z="' + n + '"]'); }
    function lireF(){
      el.querySelectorAll('.filtres .grp[data-f]').forEach(function(g){
        var b = g.querySelector('button.on'); if (!b) return;
        F[g.dataset.f] = g.dataset.f === 'jours' ? Number(b.dataset.v) : b.dataset.v;
      });
      var s = el.querySelector('select[data-g]'); F.groupe = s ? s.value : 'tout';
    }
    function rendre(){
      lireF();
      var r = agreger(J, datesDepuis(F.jours), F), T = r.tot, visites = T.entree;
      z('kpis').innerHTML = [
        [visites, 'visites' + (F.source === 'ads' ? ' venues de la pub' : '')],
        [T.f4, 'formulaires envoyés'],
        [T.tel, 'clics sur ton numéro'],
        [pctTxt(T.f4, visites), 'taux de conversion (formulaires ÷ visites) · minimum : 3 %, visé : 5 à 10 %'],
        [pctTxt(T.f2, visites), 'ont choisi un service'],
        [temps(T.duree, visites), 'temps moyen sur le site (par visite)']
      ].map(function(k){ return '<div class="kpi"><b>' + k[0] + '</b><span>' + k[1] + '</span></div>'; }).join('');

      var etapes = [['Visites', visites], ['Service choisi', T.f2], ['Formulaire commencé', T.f1], ['Téléphone saisi', T.f3], ['Envoyé', T.f4]];
      var max = Math.max(1, visites), pire = null;
      for (var i = 2; i < etapes.length; i++) {
        var perte = etapes[i - 1][1] - etapes[i][1];
        if (etapes[i - 1][1] && (!pire || perte / etapes[i - 1][1] > pire.taux)) pire = { i: i, taux: perte / etapes[i - 1][1] };
      }
      z('tunnel').innerHTML = !visites ? '<p class="vide">Pas encore de visite mesurée sur cette période. Les mesures démarrent à la mise à jour du moteur (pas rétroactif).</p>' :
        '<div class="tun">' + etapes.map(function(e, i){
          var h = '<span class="lab">' + e[0] + '</span><span class="barre"><i style="width:' + Math.min(100, pct(e[1], max)) + '%"></i></span>' +
            '<span class="val"><b>' + e[1] + '</b>' + (i ? ' · ' + pctTxt(e[1], etapes[i - 1][1]) : '') + '</span>';
          if (pire && pire.i === i && pire.taux > 0) h += '<span class="perte">↑ la plus grosse perte dans le formulaire : ' + Math.round(pire.taux * 100) + ' % s’arrêtent avant cette étape</span>';
          return h;
        }).join('') + '</div>' +
        '<p class="hint" style="margin:10px 0 0">' + pctTxt(Math.max(0, visites - T.f2), visites) + ' des visiteurs ne choisissent jamais de service : ça se travaille en haut de page (titre, photo, premier bouton).</p>' +
        (T.ferr ? '<p class="hint" style="margin:6px 0 0">⚠️ ' + T.ferr + ' fois, quelqu’un a appuyé sur « Envoyer » avec une information manquante.</p>' : '');

      var gs = Object.keys(r.groupes).sort(function(a, b){ return r.groupes[b].entree - r.groupes[a].entree; });
      z('groupes').innerHTML = !gs.length ? '<p class="vide">Rien sur cette période.</p>' :
        '<table class="tab"><tr><th>Groupe</th><th>Visites</th><th>Par jour</th><th>Service choisi</th><th>Envoyés</th><th>Clics tél.</th><th>Conversion</th><th>Temps sur le site</th></tr>' +
        gs.map(function(g){
          var o = r.groupes[g], parJour = Math.round(o.entree / F.jours * 10) / 10;
          return '<tr><td>' + esc(nomGroupe(g)) + '</td><td>' + o.entree + '</td><td' + (parJour >= REGLES.clicsJour ? ' class="ok" title="assez de volume pour un test de page"' : '') + '>' +
            parJour.toLocaleString('fr-FR') + '</td><td>' + o.f2 + '</td><td>' + o.f4 + '</td><td>' + o.tel + '</td><td><b>' + pctTxt(o.f4, o.entree) + '</b></td><td>' + temps(o.duree, o.entree) + '</td></tr>';
        }).join('') + '</table>';

      var ss = Object.keys(r.services).sort(function(a, b){ return (r.services[b].choisi + r.services[b].envoye) - (r.services[a].choisi + r.services[a].envoye); });
      z('services').innerHTML = !ss.length ? '<p class="vide">Aucun service choisi sur cette période.</p>' :
        '<table class="tab"><tr><th>Service</th><th>Choisi</th><th>% des visites</th><th>Demandes envoyées</th></tr>' +
        ss.slice(0, 20).map(function(n){
          var o = r.services[n];
          return '<tr><td>' + esc(n.replace(/-/g, ' ')) + '</td><td>' + o.choisi + '</td><td>' + pctTxt(o.choisi, visites) + '</td><td>' + (o.envoye ? '<b class="ok">' + o.envoye + '</b>' : '0') + '</td></tr>';
        }).join('') + '</table>';

      var cs = Object.keys(r.ctas).sort(function(a, b){ return r.ctas[b] - r.ctas[a]; });
      z('ctas').innerHTML = !cs.length ? '<p class="vide">Aucun clic sur un bouton sur cette période.</p>' :
        '<table class="tab"><tr><th>Bouton</th><th>Page</th><th>Clics</th><th>% des vues de la page</th></tr>' +
        cs.slice(0, 20).map(function(c){
          var p = c.split('|'), vues = r.pages[p[0]] ? r.pages[p[0]].vue : 0;
          return '<tr><td>' + esc(p[1].replace(/-/g, ' ')) + '</td><td>' + esc(nomPage(p[0])) + '</td><td>' + r.ctas[c] + '</td><td>' + pctTxt(r.ctas[c], vues) + '</td></tr>';
        }).join('') + '</table>';

      var ch = Object.keys(r.chemins).filter(function(c){ return r.chemins[c] > 0; }).sort(function(a, b){ return r.chemins[b] - r.chemins[a]; });
      var totCh = ch.reduce(function(s, c){ return s + r.chemins[c]; }, 0);
      z('chemins').innerHTML = !ch.length ? '<p class="vide">Pas encore de chemin sur cette période.</p>' :
        '<table class="tab"><tr><th>Chemin</th><th>Visites</th><th>Part</th></tr>' +
        ch.slice(0, 12).map(function(c){ return '<tr><td class="chem">' + cheminLisible(c) + '</td><td>' + r.chemins[c] + '</td><td>' + pctTxt(r.chemins[c], totCh) + '</td></tr>'; }).join('') + '</table>' +
        (ch.length > 12 ? '<p class="hint" style="margin:8px 0 0">… et ' + (ch.length - 12) + ' autres chemins, plus rares.</p>' : '');

      var pages = Object.keys(r.pages).sort(function(a, b){ return r.pages[b].vue - r.pages[a].vue; });
      z('pages').innerHTML = !pages.length ? '<p class="vide">Rien sur cette période.</p>' :
        '<table class="tab"><tr><th>Page</th><th>Vues</th><th>Entrées</th><th>Temps sur la page</th><th>Lu en bas</th><th>Service choisi</th><th>Commencé</th><th>Envoyés</th><th>Clics tél.</th><th>Conversion</th></tr>' +
        pages.map(function(p){
          var o = r.pages[p];
          return '<tr><td>' + esc(nomPage(p)) + '</td><td>' + o.vue + '</td><td>' + o.entree + '</td><td>' + temps(o.duree, o.fin) + '</td><td>' +
            pctTxt(o.bas, o.vue) + '</td><td>' + o.f2 + '</td><td>' + o.f1 + '</td><td>' + o.f4 + '</td><td>' + o.tel + '</td><td><b>' + pctTxt(conv(o), o.vue) + '</b></td></tr>';
        }).join('') + '</table>';

      var tous = agreger(J, datesDepuis(62), { source: F.source, app: F.app, groupe: 'tout' });
      var noms = Object.keys(tous.tests).filter(function(n){ return tous.tests[n].A.expo + tous.tests[n].B.expo > 0; });
      z('ab').innerHTML = !noms.length ? '<p class="vide">Aucun test en cours. Le prompt « M3 · Lance un test A/B » en installe un.</p>' :
        noms.map(function(nom){
          var t = tous.tests[nom], v = verdictAB(t), g = gardeFous(t);
          var ligne = function(lab, fa, fb){ return '<tr><td>' + lab + '</td><td>' + fa + '</td><td>' + fb + '</td></tr>'; };
          var av = Math.min(100, Math.round(Math.min(v.jours / REGLES.jours, v.nA / REGLES.visites, v.nB / REGLES.visites) * 100));
          return '<div class="ab"><h3>Test « ' + esc(nom) + ' » · ' + v.jours + ' jour' + (v.jours > 1 ? 's' : '') + '</h3>' +
            '<table class="tab"><tr><th>Mesure</th><th>A (original)</th><th>B (nouvelle)</th></tr>' +
            ligne('Visites qui ont vu le test', t.A.expo, t.B.expo) +
            ligne('Service choisi', t.A.f2 + ' · ' + pctTxt(t.A.f2, t.A.expo), t.B.f2 + ' · ' + pctTxt(t.B.f2, t.B.expo)) +
            ligne('Formulaires envoyés', t.A.f4, t.B.f4) +
            ligne('Clics sur le numéro', t.A.tel, t.B.tel) +
            ligne('Taux de conversion (formulaires)', pctTxt(t.A.f4, v.nA), pctTxt(t.B.f4, v.nB)) +
            ligne('<b>Contacts (formulaires + clics)</b>', '<b>' + pctTxt(v.cA, v.nA) + '</b>', '<b>' + pctTxt(v.cB, v.nB) + '</b>') +
            ligne('Temps moyen sur le site', temps(t.A.duree, t.A.expo), temps(t.B.duree, t.B.expo)) + '</table>' +
            '<div class="prog"><i style="width:' + av + '%"></i></div>' +
            g.lignes.map(function(l){ return '<div class="repart">' + l + '</div>'; }).join('') +
            g.alertes.map(function(a){ return '<div class="alerte">⚠️ ' + a + '</div>'; }).join('') +
            '<div class="verdict' + (v.gagnant ? ' gagne' : '') + '">' + v.texte +
            '<br><span style="color:var(--sv-muted)">Signal précoce (service choisi) : ' + (v.pF >= 0.5 ? 'B' : 'A') + ' devant à ' +
            Math.round(Math.max(v.pF, 1 - v.pF) * 100) + ' %. Ça aide à patienter, ça ne décide pas.</span></div></div>';
        }).join('');

      var dj = datesDepuis(F.jours);
      z('jours').innerHTML = '<table class="tab"><tr><th>Jour</th><th>Visites</th><th>Service choisi</th><th>Envoyés</th><th>Clics tél.</th><th>Conversion</th></tr>' +
        dj.map(function(d){
          var o = r.jours[d];
          return '<tr><td>' + d.slice(8, 10) + '/' + d.slice(5, 7) + '</td><td>' + o.entree + '</td><td>' + o.f2 + '</td><td>' + o.f4 + '</td><td>' + o.tel +
            '</td><td>' + pctTxt(conv(o), o.entree) + '</td></tr>';
        }).join('') + '</table>';
    }

    // Le fichier pour Claude (ou pour Léo) : 30 jours, pages, groupes, boutons, chemins, jour par jour, tests A/B.
    function texteExport(){
      var L = [], d30 = datesDepuis(30), tout = { source: 'tout', app: 'tout', groupe: 'tout' };
      function bloc(titre, f){
        var r = agreger(J, d30, f), T = r.tot;
        L.push('', '== ' + titre + ' ==');
        L.push('Visites : ' + T.entree + ' · pages vues : ' + T.vue + ' · temps moyen sur le site : ' + temps(T.duree, T.entree));
        L.push('Tunnel : service choisi ' + T.f2 + ' (' + pctTxt(T.f2, T.entree) + ' des visites) → formulaire commencé ' + T.f1 + ' → téléphone saisi ' + T.f3 +
          ' → envoyé ' + T.f4 + ' · « Envoyer » avec info manquante : ' + T.ferr);
        L.push('Clics sur le numéro : ' + T.tel + ' (un clic n’est pas un appel) · taux de conversion (formulaires ÷ visites) : ' + pctTxt(conv(T), T.entree) +
          ' · contacts (formulaires + clics) ÷ visites : ' + pctTxt(contacts(T), T.entree));
        return r;
      }
      L.push('STATS DU SITE ' + (opts.site || location.host) + ' — exportées le ' + new Date().toLocaleString('fr-FR'));
      L.push('Mesure sans cookie : compteurs par jour, depuis l’installation (pas rétroactif). « Pub » = visites venues d’une annonce.');
      var ads = bloc('30 derniers jours · visites venues de la pub', { source: 'ads', app: 'tout', groupe: 'tout' });
      bloc('30 derniers jours · pub · mobile', { source: 'ads', app: 'mobile', groupe: 'tout' });
      bloc('30 derniers jours · pub · ordinateur', { source: 'ads', app: 'ordi', groupe: 'tout' });
      bloc('30 derniers jours · toutes les visites', tout);
      L.push('', '== Par groupe d’annonces (30 jours, pub) ==', 'groupe ; visites ; visites par jour ; service choisi ; envoyés ; clics tél. ; conversion ; temps sur le site');
      Object.keys(ads.groupes).sort(function(a, b){ return ads.groupes[b].entree - ads.groupes[a].entree; }).forEach(function(g){
        var o = ads.groupes[g];
        L.push([nomGroupe(g), o.entree, Math.round(o.entree / 30 * 10) / 10, o.f2, o.f4, o.tel, pctTxt(o.f4, o.entree), temps(o.duree, o.entree)].join(' ; '));
      });
      L.push('', '== Page par page (30 jours, pub) ==', 'page ; vues ; entrées ; temps sur la page ; lu en bas ; service choisi ; commencé ; envoyés ; clics tél. ; conversion');
      Object.keys(ads.pages).sort(function(a, b){ return ads.pages[b].vue - ads.pages[a].vue; }).forEach(function(p){
        var o = ads.pages[p];
        L.push([nomPage(p), o.vue, o.entree, temps(o.duree, o.fin), pctTxt(o.bas, o.vue), o.f2, o.f1, o.f4, o.tel, pctTxt(conv(o), o.vue)].join(' ; '));
      });
      L.push('', '== Les services choisis (30 jours, pub) ==', 'service ; choisi ; % des visites ; demandes envoyées');
      Object.keys(ads.services).sort(function(a, b){ return ads.services[b].choisi - ads.services[a].choisi; }).forEach(function(n){
        var o = ads.services[n];
        L.push([n.replace(/-/g, ' '), o.choisi, pctTxt(o.choisi, ads.tot.entree), o.envoye].join(' ; '));
      });
      L.push('', '== Les boutons cliqués (30 jours, pub) ==', 'bouton ; page ; clics ; % des vues de la page');
      Object.keys(ads.ctas).sort(function(a, b){ return ads.ctas[b] - ads.ctas[a]; }).slice(0, 25).forEach(function(c){
        var p = c.split('|'), vues = ads.pages[p[0]] ? ads.pages[p[0]].vue : 0;
        L.push([p[1].replace(/-/g, ' '), nomPage(p[0]), ads.ctas[c], pctTxt(ads.ctas[c], vues)].join(' ; '));
      });
      L.push('', '== Les chemins des visiteurs (30 jours, pub) ==', 'chemin ; visites');
      Object.keys(ads.chemins).filter(function(c){ return ads.chemins[c] > 0; }).sort(function(a, b){ return ads.chemins[b] - ads.chemins[a]; }).slice(0, 20).forEach(function(c){
        L.push(cheminLisible(c).replace(/<[^>]+>/g, '').replace(/→/g, ' → ') + ' ; ' + ads.chemins[c]);
      });
      L.push('', '== Jour par jour (30 jours, pub) ==', 'jour ; visites ; service choisi ; envoyés ; clics tél.');
      d30.slice().reverse().forEach(function(d){ var o = ads.jours[d]; L.push([d, o.entree, o.f2, o.f4, o.tel].join(' ; ')); });
      var tous = agreger(J, datesDepuis(62), { source: 'ads', app: 'tout', groupe: 'tout' });
      L.push('', '== Tests A/B (visites venues de la pub, depuis le début du test) ==');
      var noms = Object.keys(tous.tests).filter(function(n){ return tous.tests[n].A.expo + tous.tests[n].B.expo > 0; });
      if (!noms.length) L.push('Aucun test.');
      noms.forEach(function(nom){
        var t = tous.tests[nom], v = verdictAB(t), g = gardeFous(t);
        L.push('Test « ' + nom + ' » · ' + v.jours + ' jours avec des visites');
        ['A', 'B'].forEach(function(x){
          var o = t[x];
          L.push('  ' + x + ' : visites ' + o.expo + ' ; service choisi ' + o.f2 + ' ; envoyés ' + o.f4 + ' ; clics tél. ' + o.tel + ' ; conversion (formulaires) ' + pctTxt(conv(o), o.expo) +
            ' ; contacts ' + pctTxt(contacts(o), o.expo) + ' ; temps moyen sur le site ' + temps(o.duree, o.expo));
        });
        L.push('  Verdict de la page : ' + v.texte.replace(/<[^>]+>/g, ''));
        g.lignes.concat(g.alertes.map(function(a){ return 'ALERTE : ' + a; })).forEach(function(l){ L.push('  ' + l); });
      });
      L.push('', 'Règles des tests : minimum ' + REGLES.visites + ' visites par version et ' + REGLES.jours + ' jours avant de trancher (plus, c’est mieux) ; verdict sur les contacts (formulaires + clics) à 95 % de chances ; ' + REGLES.max + ' jours maximum, puis on garde A.');
      L.push('Repères de Léo : taux de conversion (formulaires ÷ visites) 3 % = le minimum pour être rentable (en dessous, il y a une fuite à chercher), 5 à 10 % = l’objectif, 10 % et plus = excellent. Test de page : ' + REGLES.clicsJour + ' clics par jour minimum sur le groupe d’annonces.');
      return L.join('\n');
    }

    el.addEventListener('click', function(e){
      var b = e.target.closest('button'); if (!b) return;
      if (b.dataset.a === 'export') {
        var blob = new Blob([texteExport()], { type: 'text/plain;charset=utf-8' }), a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'stats-' + String(opts.site || location.host).replace(/[^\w.-]/g, '') + '-' + new Date().toLocaleDateString('sv-SE') + '.txt';
        document.body.appendChild(a); a.click(); a.remove();
        return;
      }
      if (b.dataset.a === 'envoyer') { if (opts.envoyer) opts.envoyer(true); return; }
      if (b.closest('.filtres')) {
        b.parentNode.querySelectorAll('button').forEach(function(x){ x.classList.toggle('on', x === b); });
        rendre();
      }
    });
    var sel = el.querySelector('select[data-g]');
    if (sel) sel.addEventListener('change', rendre);
    rendre();
    return { rendre: rendre, texte: texteExport, message: function(t){ var m = z('envoi'); if (m) m.textContent = t; } };
  }

  window.StatsVue = { monter: monter, REGLES: REGLES };
})();
