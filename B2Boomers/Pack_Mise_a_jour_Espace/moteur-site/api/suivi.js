// ============================================================
// /api/suivi — tout le suivi du site, en une ligne dans le <head> :
//   <script src="/api/suivi" defer></script>
//
//   1. Les clics sur ton numéro (liens tel:) → /api/appel : notif sur
//      TON Telegram avec l'heure exacte + liste dans /demandes, pour
//      vérifier les appels avec l'artisan. Sans cookie, rien ne part
//      vers l'espace B2Boomers.
//   2. Les conversions Google Ads : formulaire envoyé, clic sur le
//      numéro, appels depuis le site (numéro de transfert Google).
//   3. Les formulaires (data-moteur) : devis en 2 temps, rappel express,
//      message « pensez à décrocher » — les pages n'ont aucun script.
//   4. Les mesures du site → /api/mesure (onglet « Stats » de /demandes) :
//      visites, pages vues, temps passé, lecture jusqu'en bas, clics sur le
//      numéro et sur les boutons, le tunnel du formulaire (service choisi →
//      commencé → téléphone → envoyé), le groupe d'annonces (?travaux=), le
//      chemin des visiteurs et les tests A/B (<meta name="ab-test">). Sans cookie : des
//      compteurs par jour, rien sur le visiteur. Tes propres visites :
//      ouvre une fois ton site avec ?moi=1 (?moi=0 pour annuler).
// Aucun outil de mesure d'audience (Microsoft Clarity retiré le 07/11 :
// son bandeau de cookies coûtait des demandes). Sans GADS_ID, le site ne
// dépose aucun cookie et n'affiche AUCUN bandeau. Avec GADS_ID, Google Ads
// ne dépose rien avant « Accepter » sur une fine barre en bas (choix
// gardé 6 mois, « Refuser » aussi simple).
//
// Réglages (variables Vercel) — absentes = la partie concernée ne se
// charge pas, sans erreur :
//   GADS_ID           identifiant Google Ads des conversions (AW-123456789)
//   GADS_FORMULAIRE   libellé de la conversion « formulaire »
//   GADS_CLIC_TEL     libellé de la conversion « clic sur le numéro »
//   GADS_APPEL_SITE   libellé de la conversion « appels depuis le site »
//   GADS_NUMERO       ton numéro, écrit EXACTEMENT comme sur le site
//                     (Google le remplace par un numéro de transfert
//                     pour les visiteurs venus de la pub)
//   SANS_BANDEAU = 1  pour se passer de la barre d'accord — à tes risques :
//                     la CNIL demande l'accord du visiteur.
//   SANS_MESURES = 1  pour couper les mesures du site (onglet Stats vide).
// ============================================================

function propre(v, re, max) {
  return String(v || '').trim().replace(re, '').slice(0, max);
}

export function reglages(env) {
  return {
    gads: /^AW-\d{6,15}$/.test(String(env.GADS_ID || '').trim()) ? String(env.GADS_ID).trim() : '',
    formulaire: propre(env.GADS_FORMULAIRE, /[^\w-]/g, 40),
    clicTel: propre(env.GADS_CLIC_TEL, /[^\w-]/g, 40),
    appelSite: propre(env.GADS_APPEL_SITE, /[^\w-]/g, 40),
    numero: propre(env.GADS_NUMERO, /[^\d +.()-]/g, 25),
    bandeau: env.SANS_BANDEAU !== '1',
    mesures: env.SANS_MESURES !== '1',
  };
}

export function script(cfg) {
  return `(function(){
  if (window.__suiviSite) return; window.__suiviSite = true;
  var CFG = ${JSON.stringify(cfg)};
  var CLE = 'suivi-accord', SIX_MOIS = 182 * 864e5;

  // D'où vient la visite (gardé le temps de la visite) : la pub Google laisse un gclid dans l'adresse.
  var src = 'direct';
  try {
    if (/[?&](gclid|gbraid|wbraid)=/.test(location.search)) src = 'Google Ads';
    else if (/google\\./.test(document.referrer)) src = 'Google';
    else if (document.referrer && document.referrer.indexOf(location.host) === -1) src = 'autre site';
    var vu = sessionStorage.getItem('suivi-src');
    if (vu && src !== 'Google Ads') src = vu; else sessionStorage.setItem('suivi-src', src);
  } catch (e) {}

  // Le test A/B vu par ce visiteur (même s'il n'est pas compté, ?moi=1) : « nom:version » ou ''.
  var AB = '';
  try {
    var mt = document.querySelector('meta[name="ab-test"]'), vv = document.documentElement.getAttribute('data-variante');
    if (mt && (vv === 'A' || vv === 'B')) AB = mt.getAttribute('content') + ':' + vv;
    else if (!mt) { var ss = JSON.parse(sessionStorage.getItem('ab') || 'null'); if (ss && ss.t && (ss.v === 'A' || ss.v === 'B')) AB = ss.t + ':' + ss.v; }
    if (!/^[a-z0-9-]{1,30}:[AB]$/.test(AB)) AB = '';
  } catch (e) { AB = ''; }

  // 0. Les mesures du site (/api/mesure) : des compteurs par jour, sans cookie ni donnée personnelle.
  //    Chaque mesure dit : la page, le test A/B et la version vue, pub ou pas, mobile ou ordinateur.
  var MES = { ok: false, vu: {} };
  (function(){
    if (!CFG.mesures) return;
    try {
      var q = new URLSearchParams(location.search);
      if (q.get('moi') === '1') localStorage.setItem('suivi-moi', '1');
      if (q.get('moi') === '0') localStorage.removeItem('suivi-moi');
      if (localStorage.getItem('suivi-moi') === '1') return;          // tes propres visites ne comptent pas
    } catch (e) {}
    if (/bot|crawl|spider|slurp|lighthouse|headless|preview/i.test(navigator.userAgent)) return;
    var page = (location.pathname.replace(/\\.html$/, '').replace(/\\/index$/, '/') || '/').toLowerCase();
    // Le groupe d'annonces de la visite : le mot après ?travaux= dans l'adresse de l'annonce, gardé toute la visite.
    var groupe = '-';
    try {
      groupe = sessionStorage.getItem('suivi-groupe') || '';
      if (!groupe) {
        var trq = (location.search.match(/[?&]travaux=([\\w-]+)/) || [])[1];
        groupe = trq ? trq.toLowerCase().slice(0, 30) : '-';
        sessionStorage.setItem('suivi-groupe', groupe);
      }
    } catch (e) { groupe = '-'; }
    // Le test A/B : celui de la page (<meta name="ab-test"> + la version posée par le petit script du <head>),
    // sinon celui vu plus tôt dans la visite (la conversion se fait souvent sur une autre page).
    var test = '-', version = '-', meta = document.querySelector('meta[name="ab-test"]');
    try {
      if (meta) { test = meta.getAttribute('content') || '-'; version = document.documentElement.getAttribute('data-variante') || '-'; }
      else { var ab = JSON.parse(sessionStorage.getItem('ab') || 'null'); if (ab && ab.t && ab.v) { test = ab.t; version = ab.v; } }
    } catch (e) {}
    if (!/^[a-z0-9-]{1,30}$/.test(test) || (version !== 'A' && version !== 'B')) { test = '-'; version = '-'; }
    MES = { ok: true, vu: {}, page: page, test: test, version: version, meta: !!meta, g: groupe,
      s: src === 'Google Ads' ? 'ads' : 'autre', a: /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent) ? 'mobile' : 'ordi' };
  })();
  function nomService(t){
    return String(t || '').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '')
      .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 30);
  }
  // une = true : une seule fois par page vue ; une = 'visite' : une seule fois par visite (le tunnel du formulaire)
  function mesure(e, d, une, plus){
    if (!MES.ok) return;
    if (une === 'visite') { try { if (sessionStorage.getItem('suivi-' + e)) return; sessionStorage.setItem('suivi-' + e, '1'); } catch (x) {} }
    else if (une) { if (MES.vu[e]) return; MES.vu[e] = 1; }
    var o = { e: e, p: MES.page, t: MES.test, v: MES.version, s: MES.s, a: MES.a, g: MES.g, d: d || 0 };
    if (plus) for (var k in plus) o[k] = plus[k];
    var data = JSON.stringify(o);
    try { if (navigator.sendBeacon && navigator.sendBeacon('/api/mesure', new Blob([data], { type: 'text/plain' }))) return; } catch (x) {}
    try { fetch('/api/mesure', { method: 'POST', body: data, keepalive: true }); } catch (y) {}
  }
  if (MES.ok) {
    try { if (!sessionStorage.getItem('suivi-entree')) { sessionStorage.setItem('suivi-entree', '1'); mesure('entree'); } } catch (e) {}
    // le chemin de la visite (les pages, puis ✅ envoyé ou 📞 appel) : 8 étapes au plus
    try {
      var avant = sessionStorage.getItem('suivi-chemin') || '', etapesCh = avant ? avant.split('>') : [], chemin = avant;
      if (etapesCh[etapesCh.length - 1] !== MES.page && etapesCh[etapesCh.length - 1] !== '+') {
        chemin = etapesCh.length >= 8 ? avant + '>+' : (avant ? avant + '>' + MES.page : MES.page);
      }
      if (chemin !== avant) { sessionStorage.setItem('suivi-chemin', chemin); mesure('vue', 0, false, { de: avant, ch: chemin }); }
      else mesure('vue');
    } catch (e) { mesure('vue'); }
    if (MES.meta && MES.test !== '-') {
      try { var kx = 'ab-vu-' + MES.test; if (!sessionStorage.getItem(kx)) { sessionStorage.setItem(kx, '1'); mesure('expo'); } } catch (e) {}
    }
    // lu jusqu'aux 3/4 de la page
    var basVu = false;
    var bas = function(){
      if (basVu) return;
      if (scrollY + innerHeight >= document.documentElement.scrollHeight * 0.75) { basVu = true; mesure('bas'); removeEventListener('scroll', bas); }
    };
    addEventListener('scroll', bas, { passive: true });
    addEventListener('load', bas);
    // le temps passé, onglet visible seulement ; envoyé quand on quitte la page ou change d'onglet
    var t0 = document.visibilityState === 'visible' ? Date.now() : 0, cumul = 0, envoye = 0, premier = true;
    var envoyerTemps = function(){
      if (t0) { cumul += Date.now() - t0; t0 = 0; }
      var sec = Math.min(1800, Math.round(cumul / 1000)) - envoye;
      if (sec < 1 && !premier) return;
      envoye += Math.max(0, sec);
      mesure(premier ? 'duree1' : 'duree', Math.max(0, sec));
      premier = false;
    };
    document.addEventListener('visibilitychange', function(){
      if (document.visibilityState === 'hidden') envoyerTemps(); else if (!t0) t0 = Date.now();
    });
    addEventListener('pagehide', envoyerTemps);
    // les anciens formulaires (sans data-moteur) : service connu et commencé dès qu'on touche un champ
    var ancienForm = function(e){
      var t = e.target, f = t && t.closest && t.closest('form');
      if (f && !f.hasAttribute('data-moteur') && /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)) { mesure('f2', 0, 'visite'); mesure('f1', 0, 'visite'); }
    };
    document.addEventListener('focusin', ancienForm);
    document.addEventListener('input', ancienForm);
    // les clics sur les boutons d'action (hors formulaires) : barre du bas, boutons des sections, services de l'accueil, numéro
    document.addEventListener('click', function(e){
      var el = e.target && e.target.closest && e.target.closest('a,button');
      if (!el || el.closest('form')) return;
      var href = el.getAttribute('href') || '', barre = el.closest('[data-barre]'), cl = el.getAttribute('class') || '';
      var estCta = el.hasAttribute('data-cta') || barre || el.hasAttribute('data-travaux') || /devis/i.test(href) ||
        /^#(devis|formulaire|form)/i.test(href) || /^tel:/i.test(href) || /(^|\\s)(btn|bouton|cta|tuile)/i.test(cl);
      if (!estCta) return;
      var nom = el.getAttribute('data-cta') || (/^tel:/i.test(href) ? 'numero' : (el.textContent || '').trim());
      nom = ((barre ? 'barre ' : '') + nom).toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '')
        .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 30);
      if (nom) mesure('cta', 0, false, { n: nom });
      // un service choisi depuis l'accueil : une tuile, ou un lien vers une page devis-…
      if (el.hasAttribute('data-travaux') || /devis-[\\w-]+/.test(href)) {
        mesure('f2', 0, 'visite');
        var sv = el.getAttribute('data-travaux') || (href.match(/devis-([\\w-]+)/) || [])[1];
        if (sv) mesure('service', 0, false, { n: nomService(sv) });
      }
    }, true);
  }
  // la fin du chemin : ✅ demande envoyée, 📞 clic sur le numéro (une fois chacun par visite)
  function finChemin(marque){
    if (!MES.ok) return;
    try {
      var avant = sessionStorage.getItem('suivi-chemin') || MES.page;
      if (avant.split('>').indexOf(marque) !== -1) return;
      var ch = avant + '>' + marque;
      sessionStorage.setItem('suivi-chemin', ch);
      mesure('chemin', 0, false, { de: avant, ch: ch });
    } catch (e) {}
  }

  // Google Ads, en mode consentement : rien n'est stocké avant « Accepter ».
  window.dataLayer = window.dataLayer || [];
  function gtag(){ window.dataLayer.push(arguments); }
  if (CFG.gads) {
    gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied' });
    var g = document.createElement('script'); g.async = true; g.src = 'https://www.googletagmanager.com/gtag/js?id=' + CFG.gads;
    document.head.appendChild(g);
    gtag('js', new Date());
    gtag('config', CFG.gads);
    if (CFG.appelSite && CFG.numero) gtag('config', CFG.gads + '/' + CFG.appelSite, { phone_conversion_number: CFG.numero });
  }
  function conversion(libelle){ if (CFG.gads && libelle) gtag('event', 'conversion', { send_to: CFG.gads + '/' + libelle }); }

  // 1. Clic sur le numéro : notre suivi (sans cookie) + la conversion Google Ads.
  document.addEventListener('click', function(e){
    var a = e.target && e.target.closest && e.target.closest('a[href^="tel:"]');
    if (!a) return;
    var data = JSON.stringify({ page: location.pathname, numero: a.getAttribute('href').slice(4),
      appareil: /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent) ? 'mobile' : 'ordinateur', source: src, ab: AB });
    var parti = false;
    try { parti = !!(navigator.sendBeacon && navigator.sendBeacon('/api/appel', new Blob([data], { type: 'application/json' }))); } catch (x) {}
    if (!parti) try { fetch('/api/appel', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: data, keepalive: true }); } catch (y) {}
    conversion(CFG.clicTel);
    mesure('tel');
    finChemin('!appel');
  }, true);

  // 2. Formulaire envoyé : le script du formulaire passe par fetch('/api/demande') ; une réponse OK =
  //    une conversion Google Ads (si branchée) et la mesure « formulaire envoyé ».
  if (window.fetch && ((CFG.gads && CFG.formulaire) || MES.ok)) {
    var f0 = window.fetch;
    window.fetch = function(u, o){
      var p = f0.apply(this, arguments);
      try {
        if (String((u && u.url) || u).indexOf('/api/demande') !== -1 && o && String(o.method || '').toUpperCase() === 'POST')
          p.then(function(r){ if (r && r.ok) { conversion(CFG.formulaire); mesure('f4'); finChemin('!envoi'); } }, function(){});
      } catch (e) {}
      return p;
    };
  }

  // 3. Les formulaires du moteur — les pages n'ont aucun script de formulaire :
  //    <form data-moteur="devis"> en 2 temps, celui des pages tunnel (la question en gros boutons,
  //    puis les coordonnées ; data-service="…" sur la balise = directement les coordonnées) et
  //    <form data-moteur="rappel"> (prénom + téléphone). Envoi vers /api/demande, puis le message
  //    « pensez à décrocher » avec « Appelez maintenant ». Les anciens formulaires (sans
  //    data-moteur) gardent leur propre script.
  // Le numéro du « Appelez maintenant » : data-tel du formulaire (les pages tunnel n'affichent aucun
  // numéro, pour qu'on n'en sorte pas avant d'avoir envoyé), sinon le 1er lien tel: de la page.
  function merci(f){
    var d = f && f.getAttribute('data-tel'), t = document.querySelector('a[href^="tel:"]');
    var lien = d ? 'tel:' + d.replace(/[^+0-9]/g, '') : (t ? t.getAttribute('href') : '');
    return '<div class="form-ok" role="status"><b>✅ C’est bien envoyé, merci !</b><br><br>On vous rappelle aujourd’hui, ' +
      'au plus tard sous 24 h, au numéro indiqué. <b>Pensez à décrocher</b>, même si le numéro ne vous dit rien : c’est sûrement pour votre devis.' +
      (lien ? '<br><br>Vraiment pressé ? <a href="' + lien + '">📞 Appelez maintenant</a>' : '') + '</div>';
  }
  function moteur(f){
    if (f.__moteur) return; f.__moteur = true;
    var el = f.elements, rappel = f.getAttribute('data-moteur') === 'rappel', fixe = f.getAttribute('data-service');
    var e1 = f.querySelector('[data-etape="1"]'), e2 = f.querySelector('[data-etape="2"]');
    // au changement d'étape, si le haut du formulaire est sorti de l'écran, on le fait revenir
    function voir(){ var h = f.getBoundingClientRect().top; if (h < 10) scrollBy({ top: h - 16, behavior: 'smooth' }); }
    function coordonnees(service, libelle){
      if (el.service) el.service.value = service;
      var c = f.querySelector('[data-choisi]'); if (c) c.textContent = libelle || service;
      if (e1) e1.hidden = true;
      if (e2) e2.hidden = false;
      f.setAttribute('data-pas', '2');   // la barre d'avancement se règle en CSS : form[data-pas="2"]
    }
    // ── La page unique (12/2026) : tout le devis dans la carte du haut de l'accueil. Rien de tout ça ne
    //    change les anciens formulaires : chaque point ne s'active que si la page le demande.
    //    · prénom facultatif : le champ nom SANS « required » (la demande part alors avec « Non précisé ») ;
    //    · [data-erreur] : le message d'erreur s'écrit là, sous les champs, au lieu d'une fenêtre ;
    //    · [data-pour="service1 service2"] : un bloc de l'étape 2 montré seulement pour ces services
    //      (le data-travaux du bouton choisi) ; dedans, [data-question="Libellé"] = des réponses à toucher,
    //      et une case à cocher (data-mot="URGENT") : tout part dans la description de la demande ;
    //    · data-unique sur le formulaire : le retour arrière du téléphone ramène à l'étape 1.
    var nomFacultatif = !rappel && !!el.nom && !el.nom.required, zerr = f.querySelector('[data-erreur]');
    var unique = f.hasAttribute('data-unique') && !!e1 && !!e2 && !fixe && !rappel, reponses = {};
    function dire(m, champ){
      if (!zerr) { alert(m); return; }
      zerr.textContent = m; zerr.hidden = false;
      if (champ && champ.focus) champ.focus();
    }
    function questions(b){
      reponses = {};
      var t = (b && b.getAttribute('data-travaux')) || '';
      f.querySelectorAll('[data-pour]').forEach(function(z){
        z.hidden = !t || (' ' + z.getAttribute('data-pour') + ' ').indexOf(' ' + t + ' ') < 0;
        z.querySelectorAll('.on').forEach(function(o){ o.classList.remove('on'); });
        z.querySelectorAll('input[type=checkbox]').forEach(function(c){ c.checked = false; });
      });
      if (zerr) zerr.hidden = true;
    }
    f.querySelectorAll('[data-question] button').forEach(function(p){
      p.addEventListener('click', function(){
        var z = p.closest('[data-question]');
        z.querySelectorAll('button').forEach(function(o){ o.classList.toggle('on', o === p); });
        reponses[z.getAttribute('data-question')] = p.textContent.trim();
      });
    });
    function details(){
      var d = [];
      f.querySelectorAll('[data-pour] input[type=checkbox]').forEach(function(c){
        var z = c.closest('[data-pour]'); if (c.checked && z && !z.hidden) d.push(c.getAttribute('data-mot') || 'URGENT');
      });
      for (var k in reponses) d.push(k + ' : ' + reponses[k]);
      return d;
    }
    f.setAttribute('data-pas', '1');
    if (fixe && !rappel) coordonnees(fixe);
    // mesures : commencé (1er champ touché ou 1er bouton), service connu, téléphone saisi
    // le tunnel, une fois par visite : service choisi (1er bouton, ou service déjà connu), puis commencé (1er champ touché)
    var commence = function(ev){
      if (!ev.target || !/^(INPUT|TEXTAREA|SELECT)$/.test(ev.target.tagName)) return;
      if (rappel || fixe) mesure('f2', 0, 'visite');
      if (fixe) mesure('service', 0, true, { n: nomService(fixe) });
      mesure('f1', 0, 'visite');
    };
    f.addEventListener('focusin', commence);
    f.addEventListener('input', commence);   // la saisie (et le remplissage automatique) compte aussi
    if (el.tel) el.tel.addEventListener('change', function(){
      if (String(el.tel.value || '').replace(/\\D/g, '').length >= 9) mesure('f3', 0, 'visite');
    });
    f.querySelectorAll('button[data-service]').forEach(function(b){
      b.addEventListener('click', function(){
        mesure('f2', 0, 'visite'); mesure('service', 0, false, { n: nomService(b.getAttribute('data-service')) });
        questions(b); coordonnees(b.getAttribute('data-service'), b.textContent.trim()); voir();
        if (unique) { try { if (!(history.state && history.state.b2bEtape2)) history.pushState({ b2bEtape2: 1 }, ''); } catch (e) {} }
      });
    });
    var r = f.querySelector('[data-retour]');
    function revenir(){ if (e1 && e2) { e1.hidden = false; e2.hidden = true; f.setAttribute('data-pas', '1'); voir(); } }
    if (r) r.addEventListener('click', function(ev){
      revenir();
      if (unique && ev && ev.isTrusted && history.state && history.state.b2bEtape2) { try { history.back(); } catch (e) {} }
    });
    if (unique) addEventListener('popstate', function(ev){
      if (!(ev.state && ev.state.b2bEtape2) && f.isConnected && !e2.hidden) revenir();
    });
    f.addEventListener('submit', function(ev){
      ev.preventDefault();
      var val = function(n){ return el[n] ? String(el[n].value || '').trim() : ''; };
      if (val('site_web')) return;
      var service = rappel ? (fixe || 'Travaux') + ' — rappel demandé' : val('service');
      var nom = val('nom') || (nomFacultatif ? 'Non précisé' : '');
      if (!nom || !val('tel') || (!rappel && (!val('commune') || !service))) {
        mesure('ferr', 0, true);
        dire(rappel ? 'Il manque votre prénom ou votre téléphone.'
          : nomFacultatif ? (!val('tel') ? 'Indiquez votre numéro de téléphone : c’est lui qui sert à vous rappeler.' : 'Indiquez le code postal du chantier.')
          : 'Il manque une information : votre nom, votre téléphone et votre commune suffisent.',
          !val('tel') ? el.tel : el.commune);
        return;
      }
      if (zerr) zerr.hidden = true;
      var det = details(); if (val('description')) det.push(val('description'));
      var btn = f.querySelector('button[type=submit]'), texte = btn ? btn.textContent : '';
      if (btn) { btn.disabled = true; btn.textContent = 'Envoi en cours…'; }
      fetch('/api/demande', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ nom: nom, tel: val('tel'), email: '', commune: val('commune'), adresse: '',
          service: service, page: location.pathname, site_web: '', ab: AB,
          description: det.join(' · ') || (rappel ? '(rappel demandé — pas de détail)' : '(pas de détail — à voir par téléphone)') }) })
        .then(function(res){ return res.json(); })
        .then(function(j){
          if (!j || !j.ok) throw new Error((j && j.error) || 'envoi');
          if (!rappel) mesure('svcenv', 0, false, { n: nomService(service) });   // le service de la demande envoyée
          f.outerHTML = merci(f);
        })
        .catch(function(e){
          if (btn) { btn.disabled = false; btn.textContent = texte; }
          dire(e && e.message === 'tel' ? 'Le numéro de téléphone ne semble pas complet : vérifiez-le.'
            : 'L’envoi n’a pas fonctionné. Merci de réessayer dans un instant.', e && e.message === 'tel' ? el.tel : null);
        });
    });
  }
  document.querySelectorAll('form[data-moteur]').forEach(moteur);
  // Test A/B : dans la version B, les blocs copiés ont leurs id suffixés « -b ». Un lien #ancre dont la
  // cible est cachée (elle est dans la version A) mène à sa copie « -b », affichée.
  document.addEventListener('click', function(e){
    var a = e.target && e.target.closest && e.target.closest('a[href^="#"]');
    if (!a || a.getAttribute('href').length < 2) return;
    var id = a.getAttribute('href').slice(1), cible = document.getElementById(id);
    if (cible && cible.offsetParent === null) {
      var copie = document.getElementById(id + '-b');
      if (copie && copie.offsetParent !== null) { e.preventDefault(); copie.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    }
  });
  // L'annonce arrive sur l'accueil avec ?travaux=<service> : le titre prend le nom du service
  // ([data-titre-travaux]) et son gros bouton ([data-travaux="<service>"]) est mis en avant.
  try {
    var tr = new URLSearchParams(location.search).get('travaux');
    var tuile = null, tuiles = tr ? document.querySelectorAll('[data-travaux="' + tr.replace(/[^\\w-]/g, '') + '"]') : [];
    for (var ti = 0; ti < tuiles.length; ti++) if (!tuile || (affiche(tuiles[ti]) && !affiche(tuile))) tuile = tuiles[ti];
    if (tuile) {
      document.querySelectorAll('[data-titre-travaux]').forEach(function(e){ e.textContent = tuile.getAttribute('data-nom') || e.textContent; });
      tuile.classList.add('choisie');
      var ph = tuile.querySelector('img'), fonds = document.querySelectorAll('[data-photo-travaux]'), fond = fonds[0];
      for (var fi = 0; fi < fonds.length; fi++) if (affiche(fonds[fi])) { fond = fonds[fi]; break; }
      if (ph && fond) fond.style.backgroundImage = 'url("' + ph.getAttribute('src') + '")';
      if (tuile.parentNode) tuile.parentNode.insertBefore(tuile, tuile.parentNode.firstChild);
    }
  } catch (e) {}
  // La barre collante du bas (data-barre) : cachée tant que le formulaire du haut est à l'écran
  // (les gros boutons du devis y sont déjà), elle revient dès qu'on descend.
  //    Le bloc qui la cache : [data-cacher-barre] (les gros boutons du haut de l'accueil), sinon #devis.
  var barre = document.querySelector('[data-barre]'), prevu = false;
  // (pendant un test A/B, la version cachée a les mêmes blocs : on prend celui qui est affiché)
  function affiche(e){ return !!(e && e.offsetParent !== null); }
  function cache(){
    var l = document.querySelectorAll('[data-cacher-barre]');
    for (var i = 0; i < l.length; i++) if (affiche(l[i])) return l[i];
    var d = document.getElementById('devis');
    return affiche(d) ? d : (document.getElementById('devis-b') || d);
  }
  function majBarre(){
    prevu = false;
    var f = cache(), r = f && f.getBoundingClientRect();
    barre.style.transform = r && r.top < innerHeight - 80 && r.bottom > 120 ? 'translateY(130%)' : '';
  }
  function planifier(){ if (!prevu) { prevu = true; setTimeout(majBarre, 60); } }
  if (barre && cache()) {
    barre.style.transition = 'transform .25s ease';
    addEventListener('scroll', planifier, { passive: true });
    addEventListener('resize', planifier);
    addEventListener('load', planifier);
    planifier();
  }

  // 4. L'accord du visiteur — seulement si les conversions Google Ads sont branchées.
  function accord(){
    gtag('consent', 'update', { ad_storage: 'granted', ad_user_data: 'granted', analytics_storage: 'granted' });
  }
  if (!CFG.gads) return;                          // rien qui demande l'accord du visiteur : aucun bandeau
  if (!CFG.bandeau) { accord(); return; }
  var choix = null;
  try { choix = JSON.parse(localStorage.getItem(CLE) || 'null'); } catch (e) {}
  if (choix && Date.now() - choix.t < SIX_MOIS) { if (choix.v === 'oui') accord(); return; }
  function garder(v){ try { localStorage.setItem(CLE, JSON.stringify({ v: v, t: Date.now() })); } catch (e) {} }
  // Une fine barre en bas, sur une ligne (deux sur téléphone) : discrète, sans voile sur la page.
  function bandeau(){
    var b = document.createElement('div');
    b.setAttribute('role', 'region');
    b.setAttribute('aria-label', 'Cookies');
    var mobile = innerWidth < 760;
    b.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);bottom:' + (mobile ? 86 : 14) + 'px;z-index:2147483000;' +
      'width:calc(100% - 20px);max-width:560px;display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;' +
      'background:rgba(255,255,255,.97);color:#1d1d1b;border:1px solid #dcd8cc;border-radius:10px;padding:7px 8px 7px 12px;' +
      'box-shadow:0 4px 16px rgba(0,0,0,.12);font:12.5px/1.35 system-ui,-apple-system,Segoe UI,sans-serif';
    var bt = 'padding:6px 12px;border-radius:7px;border:1px solid #c9c5b9;background:#fff;color:inherit;font:inherit;font-weight:600;cursor:pointer';
    b.innerHTML = '<span style="flex:1;min-width:180px">Cookies de mesure de nos annonces Google. ' +
      '<a href="/confidentialite.html" style="color:inherit">En savoir plus</a></span>' +
      '<span style="display:flex;gap:6px"><button type="button" data-c="non" style="' + bt + '">Refuser</button>' +
      '<button type="button" data-c="oui" style="' + bt + '">Accepter</button></span>';
    b.addEventListener('click', function(e){
      var v = e.target && e.target.getAttribute && e.target.getAttribute('data-c');
      if (!v) return;
      garder(v);
      b.remove();
      if (v === 'oui') accord();
    });
    document.body.appendChild(b);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bandeau); else bandeau();
})();`;
}

export default function handler(req, res) {
  res.setHeader('Content-Type', 'application/javascript; charset=utf-8');
  res.setHeader('Cache-Control', 'public, max-age=600');
  return res.status(200).end(script(reglages(process.env)));
}
