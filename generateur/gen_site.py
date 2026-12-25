# Génère les pages du site Allô Paysagiste Artois (prompt A du guide B2Boomers).
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from services_seo import PAGES
import artisan
PAGES = [q for q in PAGES if not q.get("artisan") or artisan.ACTIF]
# Test A/B « look » PRÉPARÉ le 25/12 (pas lancé : lancement après le 31/12, avec l'accord de l'utilisateur) : A = site actuel,
# B = nouvelle présentation (voir artisan.LOOK). Pages B à part (accueil-b.html, <page>-b.html, noindex), le visiteur B y est
# envoyé dès le haut de la page A. Mesure principale : part des visiteurs qui choisissent un service. AB_TEST=0 : pas de test (A pour tous).
AB_TEST = None if os.environ.get("AB_TEST") == "0" else "look"
PAS_A = "<p class=\"pas\">Étape 2 sur 2 · c'est presque fini</p>"
PAS_B = "<p class=\"pas\">Étape 2 sur 2 · 30 secondes pour obtenir votre prix</p>"
AB_HEAD = ("<!-- TEST A/B : début — à retirer en fin de test (prompt M4) -->\n"
           '<meta name="ab-test" content="{t}">\n'
           "<script>(function(){{var t='{t}',cible='',pageB='{pageB}',pageA='{pageA}',d=document.documentElement,q=location.search,v=(q.match(/[?&]ab=([AB])(&|$)/)||[])[1];if(cible&&(q.match(/[?&]travaux=([\\w-]+)/)||[])[1]!==cible)return;try{{var s=JSON.parse(localStorage.getItem('ab-'+t)||'null');if(!v)v=s&&s.v&&Date.now()-s.d<42*864e5?s.v:(Math.random()<.5?'A':'B');localStorage.setItem('ab-'+t,JSON.stringify({{v:v,d:s&&s.v===v?s.d:Date.now()}}));sessionStorage.setItem('ab',JSON.stringify({{t:t,v:v}}))}}catch(e){{v=v||'A'}}if(v==='B'&&pageB){{location.replace(pageB+q);return}}if(v==='A'&&pageA){{location.replace(pageA+q);return}}d.setAttribute('data-variante',v)}})()</script>\n"
           '<style>html:not([data-variante="B"]) [data-ab="B"],[data-variante="B"] [data-ab="A"]{{display:none!important}}</style>\n'
           "<!-- TEST A/B : fin -->")
HERO = (artisan.HERO if artisan.ACTIF else None) or "action-amenagement-jardin"  # photo du haut de l'accueil
CARTE_ZONE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "carte_zone.svg"), encoding="utf-8").read().replace('class="carte-zone"', 'class="carte-zone pc"')
BASE = "https://allopaysagisteartois.fr"

OUT = sys.argv[1]

NOM = "Allô Paysagiste Artois"
TEL_AFF = "07 56 95 13 25"
TEL_LIEN = "+33756951325"
VILLES = "Lens, Béthune, Arras"

SERVICES = [
    dict(slug="amenagement-jardin", nom="Aménagement de jardin", bouton="Aménagement, plantations",
         court="Aménagement", benefice="le jardin qui vous ressemble",
         intro="Création complète ou nouveau coin de jardin : on dessine, on prépare le sol, on plante.",
         cas=["Création de jardin complète : plan, terrassement, apport de terre, plantations",
              "Massifs et haies : charmille, photinia, laurier, troène, hêtre",
              "Engazonnement : semis ou gazon en rouleau, sol préparé et nivelé",
              "Arrosage automatique enterré, programmé selon les saisons",
              "Bassin, point d'eau et éclairage du jardin"],
         question="Votre projet ?",
         reponses=[("jardin", "Créer ou refaire tout le jardin"), ("haie", "Planter une haie, des massifs"),
                   ("gazon", "Gazon, pelouse"), ("eau", "Arrosage ou bassin")],
         exemple="ex. jardin de 300 m² derrière la maison, pelouse et haie à créer, idéalement au printemps…",
         avant="terrain nu et boueux, aucune plantation", apres="jardin créé : pelouse, massifs, haie plantée"),
    dict(slug="terrasse-allee", nom="Terrasse et allées", bouton="Terrasse, allée, muret",
         court="Terrasse", benefice="du solide, fait pour durer",
         intro="Terrasse, allée, cour ou muret : des fondations sérieuses et des finitions nettes.",
         cas=["Terrasse en bois ou en composite, sur plots ou lambourdes",
              "Terrasse en dallage, carrelage extérieur ou pierre naturelle",
              "Allée, cour, entrée de garage : pavés, enrobé, gravier stabilisé",
              "Bordures, marches et raccords avec la maison",
              "Murets, enrochement, soutènement de talus"],
         question="Quel chantier ?",
         reponses=[("terrasse", "Terrasse bois ou composite"), ("dalles", "Terrasse dallage ou pierre"),
                   ("allee", "Allée, cour, entrée de garage"), ("muret", "Muret, enrochement, talus")],
         exemple="ex. terrasse d'environ 25 m² le long de la maison, accès par le côté, pour cet été…",
         avant="coin de jardin en terre et herbe abîmée", apres="terrasse en dalles posée, propre et de niveau"),
    dict(slug="entretien-jardin", focus="center 8%", nom="Élagage, abattage et haies", bouton="Élagage, abattage, haies",
         court="Élagage", benefice="en sécurité, chantier rendu propre",
         intro="Élagage, abattage, taille de haies, entretien : en sécurité, bois broyé ou évacué.",
         cas=["Élagage et abattage d'arbres, démontage près des maisons, bois broyé ou évacué",
              "Taille de haies et d'arbustes, déchets ramassés",
              "Tonte et entretien régulier, à la saison ou à l'année",
              "Remise en état d'un jardin laissé à l'abandon",
              "Débroussaillage, désherbage des allées et massifs",
              "Ramassage des feuilles et évacuation des déchets verts"],
         question="Quels travaux ?",
         reponses=[("haie", "Élagage, abattage d'arbre"), ("taille", "Taille de haies"), ("tonte", "Tonte, entretien régulier"),
                   ("remise", "Remise en état d'un jardin négligé"), ("debroussaillage", "Débroussaillage, évacuation")],
         urgent=("Urgent : arbre dangereux, tempête", "arbre dangereux ou tombé, jardin à sécuriser"),
         exemple="ex. grand sapin d'environ 15 m près de la maison, à abattre, bois à évacuer…",
         avant="haie débordante et pelouse trop haute", apres="haie taillée au cordeau, pelouse tondue"),
    dict(slug="cloture-portail", nom="Clôtures et portails", bouton="Clôtures, portails",
         court="Clôture", benefice="chez vous, à l'abri des regards",
         intro="Panneaux, bois, brise-vue ou portail : une clôture droite, solide, bien ancrée.",
         cas=["Clôture en panneaux rigides ou grillage, poteaux scellés",
              "Clôture bois ou composite, brise-vue occultant",
              "Portail et portillon, pose des piliers",
              "Remplacement d'une clôture abîmée par le vent",
              "Clôture doublée d'une haie, pour un jardin à l'abri des regards"],
         question="Votre besoin ?",
         reponses=[("cloture", "Clôture neuve"), ("portail", "Portail ou portillon"),
                   ("reparation", "Remplacer une clôture abîmée")],
         urgent=("Urgent : dégâts, tempête", "clôture ou portail abîmé (tempête, dégâts)"),
         autre="Plusieurs travaux / je ne sais pas",
         exemple="ex. environ 30 m de clôture côté voisin, ancien grillage à enlever, assez pressé…",
         avant="vieux grillage affaissé et rouillé", apres="clôture neuve en panneaux, droite et propre"),
]

COMMUNES = ["Lens", "Béthune", "Arras", "Liévin", "Hénin-Beaumont", "Bruay-la-Buissière", "Carvin", "Avion",
            "Bully-les-Mines", "Harnes", "Nœux-les-Mines", "Lillers", "Beuvry", "Méricourt", "Achicourt",
            "Beaurains", "Saint-Laurent-Blangy", "Vimy"]

def FOC(s):
    return f' style="object-position:{s["focus"]}"' if s.get('focus') else ''

TEL_IC = '<svg class="i-tel" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>'

def tel(cls="", txt=None):
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="tel:{TEL_LIEN}">{txt or TEL_AFF}</a>'

FONTS = ''
FONT_FACE = ("@font-face{font-family:'Inter';font-style:normal;font-weight:400 700;font-display:swap;src:url(/fonts/inter-latin.woff2) format('woff2')}"
             "@font-face{font-family:'Bricolage Grotesque';font-style:normal;font-weight:700 800;font-display:swap;src:url(/fonts/bricolage-grotesque-latin.woff2) format('woff2')}")

LOGO = '<img class="logo" src="photos/logo.webp" alt="" width="44" height="44">'

def ic(path):
    return ('<span class="ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" '
            f'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{path}</svg></span>')

ICONES = {
    "rappel": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "gratuit": '<path d="M4 7h16v13H4z"/><path d="M8 7V4h8v3"/><path d="M9 13l2 2 4-4"/>',
    "assure": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "propre": '<path d="M4 20h16"/><path d="M7 20l3-12h4l3 12"/><path d="M12 4v4"/>',
    "distance": '<path d="M3 12h18"/><path d="M6 9l-3 3 3 3"/><path d="M18 9l3 3-3 3"/><path d="M12 4v4M12 16v4"/>',
    "autorisation": '<path d="M7 3h8l4 4v14H7z"/><path d="M15 3v4h4"/><path d="M10 13l2 2 4-4"/>',
    "securite": '<path d="M12 2l9 18H3z"/><path d="M12 9v5M12 17v.5"/>',
}

# Icônes au trait des choix (masques SVG, couleur = var(--sauge))
ICONES_CHOIX = {
    'jardin': '<path d="M2 11l5-4.5 5 4.5"/><path d="M3.5 10v10h7V10"/><path d="M6 20v-4h2v4"/><path d="M2 20.5h20"/><circle cx="17.5" cy="9" r="3.5"/><path d="M17.5 12.5v8"/><path d="M13 20.5v-3M22 20.5v-3M13 18h9"/>',
    'haie': '<path d="M12 21v-9"/><circle cx="12" cy="7" r="2"/><path d="M12 5V3.5M14 7h1.5M12 9v.5M10 7H8.5M13.5 5.5l1-1M13.5 8.5l1 1M10.5 8.5l-1 1M10.5 5.5l-1-1"/><path d="M12 17c0-2.5 2-4 5-4 0 2.5-2 4-5 4z"/><path d="M12 15c0-2-1.6-3.5-4.5-3.5 0 2 1.6 3.5 4.5 3.5z"/><path d="M5 21h14"/>',
    'gazon': '<path d="M2 20h20"/><path d="M4 20l1.5-7L7 20"/><path d="M9 20l1.5-10L12 20"/><path d="M14 20l1.5-8L17 20"/><path d="M18.5 20l1-5 1 5"/>',
    'eau': '<path d="M3 10h11v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/><path d="M14 13l5-5"/><path d="M6 10V7.5A2.5 2.5 0 0 1 8.5 5h0A2.5 2.5 0 0 1 11 7.5V10"/><path d="M21 4v1.5"/><path d="M18 3v1.5"/><path d="M21.5 8.5h.01"/>',
    'terrasse': '<rect x="3" y="4" width="18" height="16" rx="1.5"/><path d="M3 8h18M3 12h18M3 16h18"/><path d="M9 4v4M15 8v4M7 12v4M14 16v4"/>',
    'dalles': '<rect x="3" y="3.5" width="18" height="17" rx="2"/><path d="M3 11h7l3-2.5"/><path d="M13 8.5V3.5"/><path d="M10 11l1.5 9.5"/><path d="M11.8 14.5H21"/>',
    'allee': '<path d="M3 9l9-5.5L21 9"/><path d="M5 8v8"/><path d="M19 8v8"/><path d="M8 16v-5.5h8V16"/><path d="M8 13.2h8"/><rect x="2.5" y="18" width="19" height="3.5" rx=".5"/><path d="M7 18v3.5M12 18v3.5M17 18v3.5"/>',
    'muret': '<path d="M2 8.5h8"/><path d="M2 8.5c0 4 4 6 8 6"/><rect x="10" y="6" width="7" height="15" rx=".5"/><path d="M10 11h7M10 16h7M13.5 6v5M13.5 16v5"/><path d="M17 21h5"/><path d="M5 8.5V5"/><path d="M5 6c0-1.7 1.3-2.5 3-2.5 0 1.7-1.3 2.5-3 2.5z"/>',
    'taille': '<circle cx="6" cy="7" r="3"/><circle cx="6" cy="17" r="3"/><path d="M8.5 8.5L20 19"/><path d="M8.5 15.5L20 5"/>',
    'tonte': '<path d="M3 16h13l1.5-4H4.5z"/><path d="M16.5 12L20 4"/><path d="M18.5 4H21.5"/><circle cx="6.5" cy="18.5" r="2"/><circle cx="14" cy="18.5" r="2"/>',
    'remise': '<path d="M2 20h20"/><path d="M3 20L2 13"/><path d="M5 20l1-9"/><path d="M7.5 20L5.5 14"/><path d="M10 14.5h4"/><path d="M12.5 12.5l2 2-2 2"/><path d="M16.5 20v-2.5M19 20v-2.5M21.5 20v-2.5"/>',
    'debroussaillage': '<path d="M2.5 9h14l-3 6.5H6z"/><path d="M16.5 9l4.5-2.5"/><circle cx="10" cy="18.5" r="2"/><path d="M6 15.5L5 20"/><path d="M7 9L5.5 5"/><path d="M11 9l.5-5"/><path d="M14 9l2-3"/>',
    'cloture': '<path d="M2 11h20"/><path d="M2 17h20"/><path d="M4 21V7l1.5-2L7 7v14"/><path d="M10.5 21V7L12 5l1.5 2v14"/><path d="M17 21V7l1.5-2L20 7v14"/>',
    'portail': '<path d="M3 21V5"/><path d="M21 21V5"/><path d="M1.5 5h3"/><path d="M19.5 5h3"/><path d="M3 10c6-3.5 12-3.5 18 0"/><path d="M3 19h18"/><path d="M7.5 8.6V19"/><path d="M12 7.5V19"/><path d="M16.5 8.6V19"/>',
    'reparation': '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L4 17l3 3 5.3-5.3a4 4 0 0 0 5.4-5.4l-2.3 2.3-2.4-.6-.6-2.4z"/>',
    'urgent': '<path d="M12 3l10 18H2z"/><path d="M12 10v5"/><path d="M12 18v.5"/>',
    'autre': '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5v.7"/><path d="M12 17.5v.5"/>',
}
def _ic_url(d):
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + d + '</svg>'
    return svg.replace('"', '%22').replace('<', '%3C').replace('>', '%3E').replace('#', '%23')
ICCSS = "".join(f'[data-ic="{k}"]{{--ic:url("data:image/svg+xml,{_ic_url(d)}")}}' for k, d in ICONES_CHOIX.items())
CSS_BASE = FONT_FACE + """

.prog{height:6px;border-radius:6px;background:#E7E2D6;overflow:hidden;margin:0 0 12px}
.prog i{display:block;height:100%;width:50%;border-radius:6px;background:linear-gradient(90deg,var(--sauge),var(--brique))}
[data-etape="2"] .prog i{width:100%}
.local{margin:-2px 0 12px;font-size:15px;color:var(--gris)}
.resume{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;background:#F2F6F1;border:1.5px solid #CFE0D2;border-radius:14px;padding:12px 14px;margin:0 0 6px;font-family:Inter,sans-serif!important;font-size:17px!important;letter-spacing:0!important}
.resume-lab{flex-basis:100%;font-size:13px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--sauge)}
.resume b{flex:1;min-width:0;color:var(--sauge-n)}
.resume [data-retour]{flex:none;padding:7px 14px;border-radius:10px;border:1.5px solid var(--sauge);background:#fff;color:var(--sauge-n);font:600 15px Inter,sans-serif;text-decoration:none;cursor:pointer;transition:background .3s ease,color .3s ease}
.resume [data-retour]:hover{background:var(--sauge);color:#fff}
.form-ok::after{content:"La suite\\A 1. On vous rappelle pour préciser votre projet.\\A 2. On fixe la visite, au jour qui vous arrange.\\A 3. Vous recevez un devis écrit et gratuit, et vous décidez.";display:block;white-space:pre-line;margin-top:18px;padding-top:14px;border-top:1px solid #CFE0D2;font-size:15.5px;line-height:1.7;color:var(--sauge-f)}

.btn{transition:background .3s ease,transform .3s cubic-bezier(.22,.61,.36,1),box-shadow .3s ease}
@media(hover:hover){.btn:hover{transform:translateY(-1px);box-shadow:0 10px 22px -12px rgba(135,59,37,.7)}}
.btn:active{transform:scale(.98)}
.i-tel{flex:none}
.choix a,.choix button{min-width:0;hyphens:manual;-webkit-hyphens:manual;overflow-wrap:break-word}
.choix a,.choix button{transition:border-color .35s cubic-bezier(.22,.61,.36,1),box-shadow .35s cubic-bezier(.22,.61,.36,1),transform .35s cubic-bezier(.22,.61,.36,1),background .35s ease}
@media(hover:hover){.choix a:hover,.choix button:hover{transform:translateY(-2px);border-color:var(--sauge);background:#FBFAF6}}
.choix a:active,.choix button:active{transform:scale(.98);border-color:var(--brique);box-shadow:0 0 0 2px var(--brique)}
.choix a:focus-visible,.choix button:focus-visible,.btn:focus-visible{outline:3px solid var(--brique);outline-offset:2px}
.choix button.urgent{border-color:#E3B9A8;background:#FBF1EC;color:#6E2E1B}
.choix button.urgent::before{background:var(--brique)}
input[name=tel]:not(:placeholder-shown):valid{border-color:#3F8F55;padding-right:46px;background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%233F8F55' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M5 13l4 4L19 7'/%3E%3C/svg%3E") right 14px center/20px no-repeat}
input[name=tel]:not(:placeholder-shown):not(:focus):invalid{border-color:#C0392B;padding-right:46px;background:#FDF2F0 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23C0392B' stroke-width='3' stroke-linecap='round'%3E%3Cpath d='M6 6l12 12M18 6L6 18'/%3E%3C/svg%3E") no-repeat right 14px center/20px;box-shadow:0 0 0 3px rgba(192,57,43,.12)}
.aide-tel{display:none;font-size:14px;font-weight:600;color:#B3261E;margin-top:6px;line-height:1.4}
input[name=tel]:not(:placeholder-shown):not(:focus):invalid + .aide-tel{display:block}
.form-ok{background:#EEF5EF;color:var(--sauge-n);border:1.5px solid #BFD8C5;border-radius:16px;padding:24px 22px;font-size:17px;line-height:1.6;box-shadow:0 14px 34px -22px rgba(34,42,36,.45);animation:okv .35s ease both}
.form-ok b:first-child{display:block;font-family:"Bricolage Grotesque",Inter,sans-serif;font-size:23px;letter-spacing:-.02em;line-height:1.2;margin-bottom:2px}
.form-ok b:first-child + br,.form-ok b:first-child + br + br{display:none}
.form-ok a{display:inline-flex;align-items:center;min-height:50px;margin-top:6px;padding:0 20px;border-radius:12px;background:var(--brique);color:#fff;text-decoration:none;font-weight:700}
@keyframes okv{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
:root{interpolate-size:allow-keywords}
details::details-content{block-size:0;overflow:hidden;transition:block-size .3s ease,content-visibility .3s allow-discrete}
details[open]::details-content{block-size:auto}
summary::after{transition:transform .25s}
details[open] summary::after{transform:rotate(180deg)}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{transition:none!important;animation:none!important}}
:root{--creme:#F4EFE6;--sable:#E9E1D1;--sauge:#4A5D4F;--sauge-f:#2F3B33;--sauge-n:#222A24;--brique:#A04A30;--brique-f:#873B25;--brique-c:#F3E2D8;--texte:#2B2B2B;--gris:#4B4B45;--filet:#DDD5C5;--blanc:#fff;--ombre:0 18px 50px -18px rgba(34,42,36,.28);--r:18px}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--creme);color:var(--texte);font:400 17px/1.6 Inter,system-ui,-apple-system,"Segoe UI",sans-serif}
img{max-width:100%;height:auto;display:block}
a{color:inherit}
h1,h2,h3{font-family:"Bricolage Grotesque",Inter,sans-serif;font-weight:800;letter-spacing:-.03em;line-height:1.05;margin:0}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:56px;padding:0 26px;border-radius:12px;background:var(--brique);color:#fff;font-weight:700;font-size:17px;text-decoration:none;border:0;cursor:pointer;font-family:inherit;transition:background .15s}
.btn:hover{background:var(--brique-f)}
.btn-2{background:var(--sauge)}.btn-2:hover{background:var(--sauge-f)}
.btn-blanc{background:#fff;color:var(--sauge-n)}.btn-blanc:hover{background:var(--creme)}
.confiance{display:grid;gap:6px;margin-top:16px;font-size:15px;color:var(--gris)}
.confiance div{padding-left:26px;position:relative}
.confiance div::before{content:"✓";position:absolute;left:0;top:0;color:var(--sauge);font-weight:800}
.choix{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.choix a,.choix button{display:flex;align-items:center;gap:10px;min-height:60px;padding:8px 12px;border:1.5px solid var(--filet);border-radius:12px;background:#fff;color:var(--texte);font:600 16px/1.25 Inter,sans-serif;text-decoration:none;text-align:left;cursor:pointer;transition:border-color .15s,box-shadow .15s}
.choix a:hover,.choix button:hover{border-color:var(--sauge);box-shadow:0 6px 18px -10px rgba(34,42,36,.4)}
.choix img{width:46px;height:46px;border-radius:9px;object-fit:cover;flex:none}
.choix .tuile.choisie{border-color:var(--brique);box-shadow:0 0 0 2px var(--brique)}
[data-ic]::before{content:"";flex:none;width:26px;height:26px;background:var(--sauge);-webkit-mask:var(--ic) center/contain no-repeat;mask:var(--ic) center/contain no-repeat}
"""+ICCSS+"""
.question{font-family:"Bricolage Grotesque",Inter,sans-serif;font-weight:800;font-size:24px;letter-spacing:-.02em;margin:0 0 14px}
@media(max-width:480px){
 .choix a:has(img){flex-direction:column;align-items:stretch;padding:0;overflow:hidden;gap:0}
 .choix a:has(img) img{width:100%;height:74px;border-radius:0}
 .choix a:has(img) span{padding:9px 10px;font-size:15px}
}
"""

CSS_ACCUEIL = """
.pc{}

.mo{display:none}
.carte-s,.sv-var article,.regle{transition:transform .5s cubic-bezier(.22,.61,.36,1),box-shadow .5s cubic-bezier(.22,.61,.36,1)}
.carte-s .img img,.sv-var img{transition:transform .8s cubic-bezier(.22,.61,.36,1)}
@media(hover:hover){.carte-s:hover .img img,.sv-var article:hover .ph img{transform:scale(1.04)}}
@media(hover:hover){.carte-s:hover,.sv-var article:hover,.regle:hover{transform:translateY(-4px);box-shadow:0 28px 60px -24px rgba(34,42,36,.4)}}
.final-act{display:flex;flex-wrap:wrap;gap:12px;justify-content:center}
.final .btn-blanc{font-size:18px;min-height:62px}
.pres .visu .carte{background:rgba(255,255,255,.7);-webkit-backdrop-filter:blur(12px) saturate(1.4);backdrop-filter:blur(12px) saturate(1.4);border:1px solid rgba(255,255,255,.6)}
@supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){.pres .visu .carte{background:#fff}}
.saison{display:none}
header.top{position:sticky;top:0;z-index:50;background:rgba(244,239,230,.92);backdrop-filter:blur(8px);border-bottom:1px solid rgba(0,0,0,.06)}
header.top .wrap{display:flex;align-items:center;gap:28px;min-height:76px}
.marque{display:flex;align-items:center;gap:10px;font-family:"Bricolage Grotesque",sans-serif;font-weight:800;font-size:21px;letter-spacing:-.02em;text-decoration:none;color:var(--sauge-n)}
.logo{width:44px;height:44px;border-radius:50%;flex:none;background:#F6F3E9}
nav.ancres{display:flex;gap:22px;margin-left:auto;font-size:15px;font-weight:500}
nav.ancres a{text-decoration:none;color:var(--gris)}nav.ancres a:hover{color:var(--texte)}
nav.ancres .sous{position:relative;display:flex;align-items:center}
nav.ancres .sous>a{display:inline-flex;align-items:center;gap:6px}
nav.ancres .fl{width:7px;height:7px;border-right:1.6px solid currentColor;border-bottom:1.6px solid currentColor;transform:translateY(-2px) rotate(45deg);transition:transform .2s}
nav.ancres .sous:hover .fl,nav.ancres .sous:focus-within .fl{transform:translateY(1px) rotate(225deg)}
nav.ancres .sous::after{content:"";position:absolute;left:-10px;right:-10px;top:100%;height:16px}
nav.ancres .sous-menu{position:absolute;top:calc(100% + 14px);left:-18px;min-width:260px;padding:8px;background:#fff;border-radius:14px;box-shadow:0 22px 44px -18px rgba(34,42,36,.4);border:1px solid rgba(0,0,0,.05);opacity:0;visibility:hidden;transform:translateY(6px);transition:opacity .2s ease,transform .2s ease,visibility .2s;z-index:80}
nav.ancres .sous:hover .sous-menu,nav.ancres .sous:focus-within .sous-menu{opacity:1;visibility:visible;transform:none}
nav.ancres .sous-menu a{display:flex;align-items:center;gap:12px;padding:11px 12px;border-radius:10px;color:var(--texte);font-weight:600;font-size:15px;white-space:nowrap;transition:background .2s}
nav.ancres .sous-menu a:hover{background:#F2F6F1;color:var(--sauge-n)}
nav.ancres .sous-menu i{flex:none;width:22px;height:22px;background:var(--sauge);-webkit-mask:var(--ic) center/contain no-repeat;mask:var(--ic) center/contain no-repeat}
.h-tel{display:flex;flex-direction:column;line-height:1.2;font-size:13px;color:var(--gris)}
.h-tel a{font-weight:700;font-size:17px;color:var(--sauge-n);text-decoration:none}
.h-wa{display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:0 16px;border-radius:12px;background:#fff;color:#128C4A;border:1.5px solid #BFE3CC;font-weight:700;font-size:15px;text-decoration:none;box-shadow:0 8px 18px -12px rgba(0,0,0,.25);transition:transform .15s ease,box-shadow .15s ease}
@media(hover:hover){.h-wa:hover{transform:translateY(-2px);box-shadow:0 14px 24px -12px rgba(18,140,74,.45)}}
header.top .wrap .btn+.h-wa{margin-left:-14px}
.wa-modale{position:fixed;inset:0;z-index:200;background:rgba(20,26,22,.55);display:flex;align-items:center;justify-content:center;padding:20px}
.wa-modale[hidden]{display:none}
.wa-boite{position:relative;background:#fff;border-radius:18px;padding:28px 30px 22px;max-width:360px;text-align:center;box-shadow:0 30px 60px -20px rgba(0,0,0,.45)}
.wa-boite h3{margin:0 0 12px;font-size:21px;color:var(--sauge-n)}
.wa-boite img{display:block;margin:0 auto 10px;width:210px;height:210px}
.wa-boite p{margin:0 0 14px;font-size:15px;color:var(--gris)}
.wa-boite .wa-web{width:100%;background:#128C4A}
.wa-boite .wa-num{margin:12px 0 0}
.wa-boite .wa-num b{white-space:nowrap}
.wa-fermer{position:absolute;top:8px;right:12px;border:0;background:none;font-size:28px;line-height:1;color:var(--gris);cursor:pointer}
header.top .btn{min-height:48px;padding:0 20px;font-size:16px}
/* HERO */
.hero{position:relative;background:var(--sauge-f) url("photos/HERO_IMG.webp") HERO_POS/cover no-repeat;color:#fff}
.hero::before{content:"";position:absolute;inset:0;background:linear-gradient(100deg,rgba(34,42,36,.92) 0%,rgba(34,42,36,.72) 45%,rgba(34,42,36,.25) 100%)}
.hero .wrap{position:relative;display:grid;grid-template-columns:1.12fr .88fr;gap:56px;align-items:center;min-height:640px;padding-top:60px;padding-bottom:60px}
.hero h1{font-size:clamp(40px,5.6vw,68px)}
.hero h1 [data-titre-travaux]{color:#F2B9A2}
.hero .phrase{font-size:21px;font-weight:600;margin:22px 0 8px;max-width:560px}
.hero .sous{color:rgba(255,255,255,.82);margin:0 0 26px;max-width:520px}
.hero .btn-blanc{font-size:18px;min-height:58px}
.puces{display:flex;flex-wrap:wrap;gap:10px 26px;margin:30px 0 0;padding:22px 0 0;border-top:1px solid rgba(255,255,255,.22);list-style:none;font-size:15px;color:rgba(255,255,255,.88)}
.puces li::before{content:"✓ ";color:#F2B9A2;font-weight:800}
.form-card{background:#fff;color:var(--texte);border-radius:20px;padding:28px;box-shadow:0 30px 70px -25px rgba(0,0,0,.55)}
.form-card h2{font-size:26px;margin-bottom:6px;color:var(--sauge-n)}
.form-card .question{font-size:19px;color:var(--gris);font-family:Inter,sans-serif;font-weight:600;letter-spacing:0;margin-bottom:12px}
.choix .tuile:last-child{grid-column:1/-1;justify-content:center;min-height:52px}
@media(min-width:821px){.hero[style*="action-entretien-jardin"]{background-position:center 10%}}
/* SECTIONS */
section.s{padding:100px 0}
.kicker{display:flex;align-items:center;gap:10px;text-transform:uppercase;letter-spacing:.14em;font-size:13px;font-weight:700;color:var(--sauge);margin:0 0 14px}
.kicker::before{content:"";width:26px;height:2px;background:var(--brique)}
.sombre .kicker{color:#C9D6CB}
h2.t{font-size:clamp(30px,3.9vw,48px);color:var(--sauge-n);max-width:760px}
.sombre h2.t{color:#fff}
.intro{color:var(--gris);font-size:18px;max-width:640px;margin:16px 0 0}
.sombre .intro{color:rgba(255,255,255,.75)}
.sable{background:var(--sable)}
.sombre{background:var(--sauge-n);color:#fff}
.remonte{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:14px 22px;margin-top:46px;text-align:center;font-weight:600}
/* AVANT APRES */
.aa{display:grid;grid-template-columns:1fr 1fr;gap:26px;margin-top:44px}
.paire{background:#fff;border-radius:var(--r);padding:12px;box-shadow:var(--ombre);margin:0}
.paire .photos{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.paire .ph{position:relative}
.paire img{aspect-ratio:1/1;object-fit:cover;border-radius:12px;width:100%;background:var(--sable)}
.badge{position:absolute;top:10px;left:10px;padding:6px 12px;border-radius:8px;font-weight:800;font-size:14px;letter-spacing:.08em;color:#fff}
.badge.av{background:#B5583A}.badge.ap{background:var(--sauge)}
.paire figcaption{padding:14px 6px 6px;font-size:16px;color:var(--gris)}
.paire figcaption b{color:var(--texte)}
/* ENGAGEMENTS */
.eng{display:grid;grid-template-columns:repeat(4,1fr);margin-top:50px;border-top:1px solid rgba(255,255,255,.14)}
.eng div{padding:30px 26px 6px;border-left:1px solid rgba(255,255,255,.14)}
.eng div:first-child{border-left:0;padding-left:0}
.ico{width:46px;height:46px;border-radius:12px;display:grid;place-items:center;background:rgba(255,255,255,.08);color:#F2B9A2;margin-bottom:18px}
.eng h3{font-size:21px;letter-spacing:-.02em}
.eng p{color:rgba(255,255,255,.72);margin:10px 0 0;font-size:16px}
/* PRESENTATION */
.pres{display:grid;grid-template-columns:1.05fr .95fr;gap:70px;align-items:center}
.pres .visu{position:relative;padding-bottom:70px}
.pres .visu .grande{border-radius:var(--r);box-shadow:var(--ombre);aspect-ratio:4/3;object-fit:cover;width:100%}
.pres .visu .petite{position:absolute;right:-18px;bottom:0;width:46%;border-radius:16px;border:6px solid var(--creme);box-shadow:var(--ombre);aspect-ratio:4/3;object-fit:cover}
.pres .visu .carte{position:absolute;left:22px;bottom:30px;background:#fff;border-radius:14px;padding:14px 18px;box-shadow:var(--ombre);font-weight:700;display:flex;gap:10px;align-items:center;font-size:15px}
.pres .visu .carte::before{content:"✓";width:28px;height:28px;border-radius:50%;background:var(--sauge);color:#fff;display:grid;place-items:center;font-size:14px}
.pres p{margin:0 0 16px}
.garanties{display:grid;grid-template-columns:1fr 1fr;gap:12px 24px;margin:26px 0 0;padding:24px 0 0;border-top:1px solid var(--filet);list-style:none;font-weight:600;font-size:16px}
.garanties li{padding-left:26px;position:relative}
.garanties li::before{content:"✓";position:absolute;left:0;color:var(--brique);font-weight:800}
/* PRESTATIONS */
.presta{display:grid;grid-template-columns:1fr 1fr;gap:30px;margin-top:50px}
.carte-s{background:#fff;border-radius:20px;overflow:hidden;box-shadow:var(--ombre);display:flex;flex-direction:column;position:relative;cursor:pointer}
.carte-s .lien-plus::after{content:"";position:absolute;inset:0;z-index:1}
.carte-s .btn{position:relative;z-index:2}
.carte-s:hover .lien-plus{text-decoration:underline}
.carte-s .img{position:relative;overflow:hidden;isolation:isolate}
.carte-s .img img,.sv-var .ph img{display:block;backface-visibility:hidden}
.sv-var .ph{overflow:hidden;isolation:isolate}
.carte-s .img img{aspect-ratio:16/10;object-fit:cover;object-position:center 40%;width:100%;background:var(--sauge)}
.carte-s .img .leg{position:absolute;inset:auto 0 0 0;padding:70px 26px 22px;background:linear-gradient(to top,rgba(34,42,36,.92),rgba(34,42,36,0));color:#fff}
.carte-s h3{font-size:27px}
.carte-s .leg p{margin:8px 0 0;color:rgba(255,255,255,.88);font-size:16px}
.carte-s ul{list-style:none;margin:0;padding:10px 26px 0}
.carte-s li{padding:12px 0 12px 22px;border-bottom:1px solid var(--filet);position:relative;font-size:16px}
.carte-s li::before{content:"";position:absolute;left:2px;top:20px;width:7px;height:7px;border-radius:50%;background:var(--brique)}
.carte-s .btn{margin:22px 26px 10px;align-self:flex-start}
.lien-plus{margin:0 26px 24px;font-weight:600;font-size:15px;color:var(--sauge)}
.detail{margin-top:44px;background:#fff;border-radius:var(--r);padding:26px 28px;box-shadow:var(--ombre)}
.detail h3{font-size:22px;color:var(--sauge-n);letter-spacing:-.02em;margin-bottom:14px}
.detail ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:8px 24px}
.detail a{display:block;padding:10px 0;border-bottom:1px solid var(--filet);font-weight:600;text-decoration:none;color:var(--texte)}
.detail a::after{content:' →';color:var(--brique)}
/* BANDE PHOTO */
.bande .fond{object-position:center 28%}
.bande{position:relative;min-height:clamp(440px,36vw,600px);display:flex;align-items:flex-end;background:var(--sauge-f);color:#fff;overflow:hidden}
.fond{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.bande::before,.final::before{z-index:1}
.bande .wrap,.final .wrap{z-index:2}
.bande::before{content:"";position:absolute;inset:0;background:linear-gradient(to bottom,rgba(34,42,36,.1) 20%,rgba(34,42,36,.88))}
.bande .wrap{position:relative;padding-bottom:64px;width:100%}
.bande p.gros{font-family:"Bricolage Grotesque",sans-serif;font-weight:800;letter-spacing:-.035em;line-height:1.02;font-size:clamp(36px,5.4vw,70px);margin:0;max-width:900px}
.bande p.gros em{font-style:normal;color:#F2B9A2}
.bande p.ctx{margin:16px 0 0;color:rgba(255,255,255,.8);font-size:18px}
/* RAPPEL EXPRESS */
.express{background:#fff;padding:42px 0;border-bottom:1px solid var(--filet)}
.express .wrap{display:flex;align-items:center;gap:40px}
.express h2{font-size:30px;color:var(--sauge-n)}
.express .txt p{margin:6px 0 0;color:var(--gris)}
.rappel-express{display:flex;gap:12px;align-items:flex-end;margin-left:auto;flex:1;max-width:640px}
.rappel-express .champ{flex:1}
label{display:block;font-weight:600;font-size:16px;margin:0 0 6px}
input,textarea{width:100%;min-height:54px;border:1.5px solid var(--filet);border-radius:12px;padding:12px 14px;font:400 17px Inter,sans-serif;color:var(--texte);background:#fff}
input:focus,textarea:focus{outline:none;border-color:var(--sauge);box-shadow:0 0 0 3px rgba(74,93,79,.18)}
.rappel-express button{min-height:56px;padding:0 24px;border-radius:12px;border:0;background:var(--brique);color:#fff;font:700 17px Inter,sans-serif;cursor:pointer;white-space:nowrap}
/* URGENCE */
.urgence{background:var(--brique-c);padding:70px 0}
.urgence .wrap{display:grid;grid-template-columns:1.3fr .7fr;gap:40px;align-items:center}
.urgence h2{font-size:clamp(28px,3.4vw,42px);color:#6E2E1B}
.urgence p{margin:14px 0 0;font-size:18px}
.urgence .act{display:flex;flex-direction:column;gap:12px;align-items:flex-start}
.urgence .act .btn{font-size:19px;min-height:62px}
.urgence .act a.lien{color:#6E2E1B;font-weight:600}
/* METHODE */
.methode{display:grid;grid-template-columns:.9fr 1.1fr;gap:70px;align-items:center}
.methode .photo img{border-radius:var(--r);box-shadow:var(--ombre);aspect-ratio:4/5;object-fit:cover;width:100%}
.etapes{list-style:none;margin:34px 0 0;padding:0}
.etapes li{display:grid;grid-template-columns:76px 1fr;gap:10px;padding:22px 0;border-top:1px solid var(--filet)}
.etapes .n{font-family:"Bricolage Grotesque",sans-serif;font-weight:800;font-size:40px;color:var(--brique);line-height:1}
.etapes h3{font-size:22px;letter-spacing:-.02em}
.etapes p{margin:6px 0 0;color:var(--gris);font-size:16px}
/* REGLEMENTATION */
.regles{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:46px}
.regle{background:#fff;border-radius:var(--r);padding:30px;box-shadow:var(--ombre)}
.regle .ico{background:var(--creme);color:var(--sauge)}
.regle h3{font-size:21px;letter-spacing:-.02em;color:var(--sauge-n)}
.regle p{margin:10px 0 0;color:var(--gris);font-size:16px}
/* ZONE */
.zone{background:var(--sauge);color:#fff}
.zone .grille{display:grid;grid-template-columns:1.5fr 1fr;gap:50px;margin-top:46px;align-items:start}
.communes{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);column-gap:28px}
.communes li{padding:13px 0;border-bottom:1px solid rgba(255,255,255,.2);font-weight:600}
.zone .encart{background:#fff;color:var(--texte);border-radius:var(--r);padding:30px;box-shadow:0 30px 60px -30px rgba(0,0,0,.5)}
.zone .encart h3{font-size:24px;color:var(--sauge-n)}
.zone .encart p{color:var(--gris);margin:10px 0 20px}
.zone-droite{display:grid;gap:18px}
.carte-zone{width:100%;height:auto;border-radius:18px;box-shadow:0 30px 60px -30px rgba(0,0,0,.5)}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.verif-form{display:flex;gap:10px}
.verif-form input{flex:1;min-width:0}
.verif-form .btn{flex:none;min-height:54px;padding:0 20px}
.verif-res{margin-top:14px;padding:14px 16px;border-radius:12px;font-size:16px;line-height:1.5}
.verif-res .btn{display:flex;width:100%;margin-top:12px}
.verif-res.ok{background:#EAF4EA;color:#24502D;border:1.5px solid #BFDCC2}
.verif-res.loin{background:#FDF3E8;color:#7A4A12;border:1.5px solid #F0D3AE}
.verif-res.wait{background:#F4F4F1;color:var(--gris)}
/* FAQ */
.faq{display:grid;grid-template-columns:.8fr 1.2fr;gap:70px}
.faq .gauche .btn{margin-top:28px}
details{border-bottom:1px solid var(--filet)}
details:first-child{border-top:1px solid var(--filet)}
summary{list-style:none;cursor:pointer;padding:20px 40px 20px 0;font-weight:700;font-size:18px;position:relative}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";position:absolute;right:4px;top:14px;font-size:28px;font-weight:400;color:var(--brique)}
details[open] summary::after{content:"–"}
details p{margin:0 0 20px;color:var(--gris)}
/* CTA FINAL */
.final{position:relative;background:var(--sauge-f);color:#fff;text-align:center;padding:130px 0;overflow:hidden}
.final::before{content:"";position:absolute;inset:0;background:rgba(34,42,36,.74)}
.final .wrap{position:relative}
.final h2{font-size:clamp(34px,4.6vw,58px);max-width:820px;margin:0 auto}
.final p{font-size:19px;color:rgba(255,255,255,.85);margin:18px 0 32px}
.final .btn{font-size:19px;min-height:62px;padding:0 34px}
.final .ou{display:block;margin-top:20px;font-size:18px}
.final .ou a{font-weight:700;color:#fff}
/* FOOTER */
footer.pied{background:var(--sauge-n);color:rgba(255,255,255,.75);padding:70px 0 30px;font-size:15px}
.cols{display:grid;grid-template-columns:1.6fr 1fr 1fr .8fr;gap:40px}
.cols h4{color:#fff;font-size:15px;margin:0 0 14px;text-transform:uppercase;letter-spacing:.1em}
.cols ul{list-style:none;margin:0;padding:0}.cols li{margin:0 0 8px}
.cols a{text-decoration:none}.cols a:hover{color:#fff}
footer.pied .marque{color:#fff;margin-bottom:12px}
footer.pied .pied-desc{max-width:none;line-height:1.6;margin:0 0 14px}
footer.pied .tel a{color:#fff;font-weight:700;font-size:19px;text-decoration:none}
.bas{margin-top:46px;padding-top:22px;border-top:1px solid rgba(255,255,255,.12);display:flex;flex-wrap:wrap;gap:10px 24px;justify-content:space-between;font-size:14px}
.bas a{text-decoration:none}
.barre{display:none}
/* TELEPHONE */
@media(max-width:1000px){nav.ancres{display:none}}
@media(max-width:820px){
 .pc{display:none!important}
 body{font-size:16.5px}
 section.s{padding:40px 0}
 .wrap{padding:0 16px}
 header.top{position:static;background:var(--creme)}
 header.top .wrap{min-height:58px}
 header.top .btn,.h-tel,.h-wa{display:none}
 .marque{font-size:19px}
 .logo{width:38px;height:38px}
 .hero{background-size:100% auto;background-position:top center}
 .hero::before{background:linear-gradient(to bottom,rgba(34,42,36,0) 0,rgba(34,42,36,.2) 80px,rgba(34,42,36,.88) 160px,var(--sauge-f) 215px)}
 .hero .wrap{grid-template-columns:1fr;min-height:0;gap:22px;padding-top:128px;padding-bottom:30px}
 .hero h1{font-size:31px}
 .hero .phrase{font-size:18px;margin:12px 0 16px}
 .hero .btn-blanc{width:100%;min-height:58px}
 .form-card{padding:16px;border-radius:16px}
 .form-card h2{display:none}
 .form-card .question{font-family:"Bricolage Grotesque",sans-serif;font-weight:800;font-size:22px;color:var(--texte);letter-spacing:-.02em}
 .form-card .confiance{font-size:14px}
 .intro{font-size:16.5px}
 .mo{display:inline}
 p.mo{display:block;margin:4px 0 0;font-size:15px;color:var(--gris)}
 .final-act .btn{width:100%}
 .pied-presta{margin:18px 0 6px}
 .pied-presta ul{columns:2;column-gap:16px}
 .pied-presta li{break-inside:avoid}
 h2.t{font-size:30px}
 .aa{grid-template-columns:1fr;gap:16px;margin-top:24px}
 .badge{font-size:12px;padding:4px 8px;top:7px;left:7px}
 .paire{padding:8px}.paire figcaption{padding:10px 4px 2px;font-size:15px}
 .remonte{margin-top:26px}.remonte .btn{width:100%}
 .eng{grid-template-columns:1fr 1fr;margin-top:26px;border-top:0;gap:12px}
 .eng div,.eng div:first-child{padding:18px;border:1px solid rgba(255,255,255,.14);border-radius:14px}
 .eng h3{font-size:17px}.ico{margin-bottom:10px;width:40px;height:40px}
 .pres,.methode,.faq,.zone .grille,.urgence .wrap{grid-template-columns:1fr;gap:26px}
 .pres .visu{padding-bottom:0}
 .pres .visu .grande{aspect-ratio:3/2}
 .pres .visu .carte{left:12px;bottom:12px;font-size:14px}
 .garanties{grid-template-columns:1fr}
 .presta{grid-template-columns:1fr;gap:18px;margin-top:24px}
 .carte-s .img img{aspect-ratio:2/1}
 .carte-s .img .leg{padding:50px 18px 14px}
 .carte-s h3{font-size:22px}.carte-s .leg p{font-size:15px}
 .carte-s .btn{margin:16px 18px 18px;align-self:stretch}
 .bande{min-height:260px}.bande .wrap{padding-bottom:34px}.bande p.gros{font-size:34px}.bande p.ctx{font-size:16px}
 .express{padding:34px 0}.express .wrap{flex-direction:column;align-items:stretch;gap:18px}.express h2{font-size:26px}
 .rappel-express{flex-direction:column;align-items:stretch;max-width:none;margin-left:0;width:100%}
 .urgence{padding:40px 0}.urgence .act .btn{width:100%}
 .methode .photo img{aspect-ratio:2/1}
 .etapes{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:22px}
 .etapes li{grid-template-columns:1fr;padding:16px;border:1px solid var(--filet);border-radius:14px;gap:6px;background:#fff}
 .etapes .n{font-size:28px}.etapes h3{font-size:17px}
 .regles{grid-template-columns:1fr;gap:12px;margin-top:24px}
 .regle{padding:14px 16px;display:flex;gap:14px;align-items:center}.regle .ico{margin:0;flex:none}.regle h3{font-size:18px}
 .communes{grid-template-columns:1fr 1fr}
 .final{padding:56px 0}.final .btn{width:100%}
 .cols{grid-template-columns:1fr;gap:0}
 footer.pied{padding:40px 0 100px}
 section.s{padding:32px 0}
 .kicker{margin-bottom:8px}
 .intro{margin-top:10px}
 .aa{gap:12px;margin-top:18px}
 .remonte{margin-top:18px;gap:10px}
 .eng{margin-top:18px}.eng div,.eng div:first-child{padding:14px}
 .presta{gap:14px;margin-top:18px}
 .carte-s .img .leg{padding:40px 16px 10px}
 .carte-s .btn{margin:12px 16px 6px;min-height:52px}
 .lien-plus{margin:0 16px 14px}
 .detail{margin-top:20px;padding:18px}
 .detail ul{grid-template-columns:1fr}
 .bande{min-height:220px}.bande .wrap{padding-bottom:26px}.bande p.gros{font-size:30px}
 .express{padding:26px 0}.express .wrap{gap:12px}.express .txt p{margin-top:2px}
 .rappel-express{gap:10px}
 .urgence{padding:30px 0}.urgence .wrap{gap:16px}
 .methode{gap:18px}.methode .photo img{aspect-ratio:5/2}
 .etapes{margin-top:16px}.etapes li{padding:12px}
 .regles{margin-top:16px;gap:10px}
 .zone .grille{margin-top:18px;gap:18px}.communes li{padding:10px 0}
 .zone .encart{padding:18px}.zone .encart p{margin:6px 0 12px}
 .faq{gap:16px}.faq .gauche .btn{margin-top:14px}
 summary{padding:14px 36px 14px 0;font-size:17px}summary::after{top:8px}
 .final{padding:44px 0}.final p{margin:10px 0 20px}
 footer.pied{padding:30px 0 96px}.bas{margin-top:24px}
 .pres{gap:18px}
 .hero .wrap{padding-top:176px}
 .hero::before{background:linear-gradient(to bottom,rgba(34,42,36,0) 0,rgba(34,42,36,0) 120px,rgba(34,42,36,.75) 205px,var(--sauge-f) 265px)}
 .choix img{object-position:center 45%}
 .carte-s .img img{object-position:center 40%}
 .carte-s .img .leg{position:static;background:none;color:var(--texte);padding:14px 16px 0}
 .carte-s h3{color:var(--sauge-n);font-size:21px}
 .carte-s .leg p{color:var(--gris);margin-top:6px}
 .pres .visu .grande{aspect-ratio:4/3;object-position:center 45%}
 .methode .photo img{aspect-ratio:4/3;object-position:center 22%}
 .paire img{object-position:center}
 .barre{display:block;position:fixed;left:0;right:0;bottom:0;z-index:60;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(244,239,230,.7);-webkit-backdrop-filter:blur(14px) saturate(1.3);backdrop-filter:blur(14px) saturate(1.3);border-top:1px solid rgba(255,255,255,.55);box-shadow:0 -6px 20px rgba(0,0,0,.08)}
 @supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){.barre{background:rgba(244,239,230,.96)}}
 .barre{display:flex!important;gap:10px;align-items:stretch}
 .barre .btn{flex:1;min-width:0;white-space:nowrap;display:inline-flex;align-items:center;justify-content:center}
 @media(max-width:380px){.barre .btn{font-size:16px;padding-left:12px;padding-right:12px}.barre .btn-appel{padding-left:14px;padding-right:14px}}
 .barre .btn-appel{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;gap:8px;padding-left:18px;padding-right:18px;background:#fff;color:var(--sauge-n);border:1.5px solid var(--sauge);box-shadow:none}
 .barre .btn-appel:hover{background:#F2F6F1}
}
"""

CSS_TUNNEL = """
.entete{background:var(--sauge-n);color:#fff}
.entete .wrap{display:flex;align-items:center;min-height:52px;position:relative;font-size:15px;white-space:nowrap}
.entete a{color:#fff;text-decoration:none;font-weight:600;position:relative;z-index:1}
.entete .nom{position:absolute;left:0;right:0;text-align:center;font-family:"Bricolage Grotesque",sans-serif;font-weight:800;letter-spacing:-.01em}
.bandeau{position:relative;height:255px;background:var(--sauge-f) center/cover no-repeat;color:#fff;display:flex;align-items:flex-end}
.bandeau::before{content:"";position:absolute;inset:0;background:linear-gradient(to bottom,rgba(34,42,36,.05) 20%,rgba(34,42,36,.9))}
.bandeau .wrap{position:relative;width:100%;padding-bottom:62px}
.bandeau h1{font-size:clamp(27px,4vw,44px);max-width:760px}
.bandeau p{margin:8px 0 0;font-weight:600;color:rgba(255,255,255,.9)}
main.t{max-width:720px;margin:-44px auto 0;padding:0 16px;position:relative}
@media(min-width:960px){main.t{max-width:1180px;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:28px;align-items:start}.t-preuve{display:grid;gap:18px;margin-top:64px}.t-preuve .paire{margin:0}}
.carte-form{background:#fff;border-radius:20px;padding:26px;box-shadow:0 26px 60px -24px rgba(34,42,36,.4)}
.pas{margin:0 0 6px;font-size:14px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--brique)}
.choix button:last-child:nth-child(odd),.choix > :last-child:nth-child(odd){grid-column:1/-1}
label{display:block;font-weight:600;font-size:17px;margin:16px 0 6px}
label small{font-weight:400;color:var(--gris)}
input,textarea{width:100%;min-height:54px;border:1.5px solid var(--filet);border-radius:12px;padding:12px 14px;font:400 17px Inter,sans-serif;color:var(--texte);background:#fff}
textarea{min-height:96px;resize:vertical}
input:focus,textarea:focus{outline:none;border-color:var(--sauge);box-shadow:0 0 0 3px rgba(74,93,79,.18)}
form button[type=submit]{width:100%;min-height:58px;margin-top:20px;border:0;border-radius:12px;background:var(--brique);color:#fff;font:700 18px Inter,sans-serif;cursor:pointer}
form button[type=submit]:hover{background:var(--brique-f)}
[data-retour]{background:none;border:0;padding:0;color:var(--sauge);text-decoration:underline;font:inherit;cursor:pointer}
[data-etape="2"] .question{font-size:18px;font-family:Inter,sans-serif;font-weight:500;letter-spacing:0}
.paire{background:#fff;border-radius:var(--r);padding:10px;box-shadow:var(--ombre);margin:26px 0 0}
.paire .photos{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.paire .ph{position:relative}
.paire img{aspect-ratio:1/1;object-fit:cover;border-radius:12px;width:100%;background:var(--sable)}
.badge{position:absolute;top:8px;left:8px;padding:5px 10px;border-radius:8px;font-weight:800;font-size:13px;letter-spacing:.08em;color:#fff}
.badge.av{background:#B5583A}.badge.ap{background:var(--sauge)}
.paire figcaption{padding:10px 4px 2px;font-size:15px;color:var(--gris)}.paire figcaption b{color:var(--texte)}
.mini{text-align:center;font-size:14px;color:var(--gris);padding:30px 16px 40px}
.mini a{color:var(--gris)}
@media(max-width:600px){.carte-form{padding:18px}.bandeau h1{font-size:26px}.entete .nom{font-size:14px}}
"""

CONFIANCE = """  <div class="confiance">
    <div>Gratuit et sans engagement</div>
    <div>Un seul appel pour fixer le rendez-vous</div>
    <div>Vos coordonnées ne sont jamais revendues</div>
  </div>"""

# Lisibilité sur téléphone (public 50 ans et plus) : textes courants à 17 px, petits textes à 16 px au moins
CSS_LISIBLE = """@media(max-width:820px){body{font-size:17px}.intro,.sv-zone .zone-txt,.sv-intro p,.sv-var p,.carte-s .leg p{font-size:17px}
.mo,.local,.confiance,.form-card .confiance,.pied li,.pied p,.pied .tel,.faq details p,.regle p,.carte-s li{font-size:16px}
.pied li,.pied p{color:rgba(255,255,255,.88)}
.sec-methode,.sec-regles{display:none}
#prestations .presta{gap:12px}
.carte-s{display:grid;grid-template-columns:104px 1fr;row-gap:0;grid-template-areas:"img txt" "img btn";align-items:center;column-gap:14px;padding:12px;border-radius:16px}
.carte-s .img{display:contents}
.carte-s .img img{grid-area:img;aspect-ratio:auto;width:104px;height:104px;border-radius:12px;object-fit:cover}
.carte-s .img .leg{grid-area:txt}
.carte-s .leg{display:contents}
.carte-s .leg h3{grid-area:txt;align-self:end;font-size:19px;line-height:1.2;margin:0;color:var(--sauge-n)}
.carte-s .leg p,.carte-s ul{display:none}
.carte-s .btn{grid-area:btn;margin:8px 0 0;min-height:46px;font-size:16px;padding:0 14px;align-self:start}
.carte-s{grid-template-areas:"img txt" "img btn" "img plus"}
.carte-s .lien-plus{grid-area:plus;position:static;margin:6px 0 0;font-size:14px}
#prestations .detail summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center}
#prestations .detail summary::-webkit-details-marker{display:none}
#prestations .detail summary::after{content:"+";font-size:26px;color:var(--brique);line-height:1}
#prestations .detail[open] summary::after{content:"–"}
#prestations .detail summary h3{margin:0;font-size:18px}}
html{scroll-behavior:smooth}
[id]{scroll-margin-top:96px}
@media(max-width:820px){[id]{scroll-margin-top:12px}}
@view-transition{navigation:auto}
::view-transition-old(root),::view-transition-new(root){animation-duration:.28s}
/* Boutons : couleur fixe, ombre colorée permanente, léger soulèvement au survol (plus de changement de teinte) */
.btn,form button[type=submit]{transition:transform .15s ease,box-shadow .15s ease;box-shadow:0 8px 18px -10px rgba(110,45,25,.85)}
.btn-2{box-shadow:0 8px 18px -10px rgba(34,52,40,.85)}
.btn-blanc,.btn-appel{box-shadow:0 8px 18px -12px rgba(0,0,0,.35)}
.btn:hover,form button[type=submit]:hover,.carte-devis button[type=submit]:hover{background:var(--brique)}
.btn-2:hover{background:var(--sauge)}
.btn-blanc:hover,.barre .btn-appel:hover{background:#fff}
@media(hover:hover){.btn:hover,form button[type=submit]:hover{transform:translateY(-2px);box-shadow:0 14px 24px -12px rgba(110,45,25,.9)}
.btn-blanc:hover,.btn-appel:hover{box-shadow:0 14px 24px -12px rgba(0,0,0,.4)}}
.btn:active,form button[type=submit]:active{transform:translateY(0);box-shadow:0 4px 10px -8px rgba(110,45,25,.9)}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.btn,form button[type=submit]{transition:none}::view-transition-old(root),::view-transition-new(root){animation:none}}
/* 19/12 : le formulaire (tous les choix, « je ne sais pas » compris) tient dans le 1er écran du téléphone */
.question{line-height:1.15}
.choix a,.choix button{font-weight:700}
.choix [data-ic]::after,.form-card .choix .tuile::after{content:"›" / "";margin-left:auto;padding-left:6px;font-size:24px;line-height:1;font-weight:700;color:var(--brique)}
.form-card .choix .tuile:has(img)::after{display:none}
@media(max-width:820px){
 .ariane,.sv-hero .kicker{display:none}
 .sv-hero .pastille{margin:0 0 8px;padding:5px 12px;font-size:14px}
 .sv-hero .wrap{padding-top:34px;padding-bottom:16px}
 .sv-hero::before{background:linear-gradient(to bottom,rgba(34,42,36,.35) 0,rgba(34,42,36,.88) 34px,var(--sauge-f) 90px)}
 .sv-hero h1{font-size:22px;line-height:1.15}.sv-hero .phrase{font-size:15.5px;margin:6px 0 0}
 .sv-hero .act{margin-top:10px}.sv-hero .act .btn{min-height:44px}
 .sv-hero-g{gap:10px}.sv-hero .carte-devis{padding:14px 14px 12px}.sv-hero .carte-devis h3{display:none}
 .prog{margin-bottom:8px}.pas{font-size:13px;margin-bottom:4px}
 .question,.carte-devis .question,.form-card .question{font-family:"Bricolage Grotesque",Inter,sans-serif;font-weight:800;font-size:19px;color:var(--texte);letter-spacing:-.01em;margin:0 0 10px}
 .sv-hero .carte-devis .choix{grid-template-columns:1fr 1fr;gap:8px}
 .choix a,.choix button{min-height:50px;padding:5px 8px;gap:7px;font-size:15.5px;line-height:1.18}
 [data-ic]::before{width:20px;height:20px}
 .choix [data-ic]::after{font-size:18px;padding-left:0}
 .hero .wrap{padding-top:96px;gap:14px}
 .hero .phrase{margin:8px 0 12px}
 .hero .btn-blanc{min-height:48px}
 .form-card .pas{color:var(--brique);font-weight:700;letter-spacing:.06em;text-transform:uppercase}
 .form-card .choix a:has(img){flex-direction:row;align-items:center;padding:0 8px 0 0;gap:8px;min-height:56px}
 .form-card .choix a:has(img) img{width:52px;height:56px;border-radius:0}
 .form-card .choix a:has(img) span{padding:4px 0;font-size:15px}
 .hero .wrap{padding-top:70px}
 .hero h1{font-size:25px}
 .choix .tuile:last-child{min-height:46px}
 .carte-form{padding:14px}.local{display:none}
 .bandeau{height:215px}.bandeau .wrap{padding-bottom:52px}.bandeau h1{font-size:22px}
}
/* 24/12 : étape 2 plus engageante (11 visiteurs sur 15 choisissaient un service sans toucher à l'étape 2) */
.ex-desc{position:relative;z-index:1;height:0;margin:0;top:11px;padding:0 14px;font-size:14px;line-height:1.35;color:#8A8F88;pointer-events:none}
[data-etape="2"]:has(textarea:not(:placeholder-shown)) .ex-desc{display:none}
[data-etape="2"]:has(.ex-desc:not([hidden])) textarea::placeholder{color:transparent}
.sv-hero [data-etape="2"] .ex-desc{grid-area:lx;top:24px}
.rassure{margin:6px 0 0;font-size:14.5px;line-height:1.35;color:var(--sauge-n);font-weight:600}
.resume [data-retour]{padding:6px 2px;border:0;background:none;color:var(--sauge);font:600 15px Inter,sans-serif;text-decoration:underline;text-underline-offset:3px}
.resume [data-retour]:hover{background:none;color:var(--sauge-n)}
@media(max-width:820px){
 .sv-hero:has([data-etape="2"]:not([hidden])) :is(h1,.phrase,.pastille){display:none}
 .sv-hero:has([data-etape="2"]:not([hidden])) .wrap{padding-top:12px}
 body:has(.carte-form [data-etape="2"]:not([hidden])) .bandeau{height:80px}
 body:has(.carte-form [data-etape="2"]:not([hidden])) .bandeau .wrap{display:none}
 [data-etape="2"] .resume{padding:8px 12px;margin-bottom:2px}[data-etape="2"] .resume-lab{display:none}
 [data-etape="2"] .pas{font-size:12px;letter-spacing:.03em}
 [data-etape="2"] label small{display:inline}
 [data-etape="2"] label,.carte-devis [data-etape="2"] label,.sv-hero .carte-devis form [data-etape="2"] label{margin:8px 0 3px;font-size:16px}
 [data-etape="2"] input,.carte-devis [data-etape="2"] input{min-height:48px}
 [data-etape="2"] textarea,.carte-devis [data-etape="2"] textarea{min-height:48px;height:48px}
 [data-etape="2"]:has(.ex-desc:not([hidden])) textarea{min-height:62px;height:62px}
 .ex-desc{font-size:13.5px;top:16px;padding:0 13px}
 [data-etape="2"] button[type=submit]{margin-top:14px}
}
@media(max-width:820px){.choix > :last-child:nth-child(odd){grid-column:1/-1}
 /* 19/12 (2) : le numéro passe dans l'en-tête (toujours visible), ce qui libère la place du gros bouton d'appel */
 :root{--ic-tel:url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23000' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2'/%3E%3C/svg%3E\")}
 header.top .wrap{gap:10px;min-height:54px}
 .marque{font-size:15.5px;line-height:1.08;gap:8px;max-width:172px}.logo{width:34px;height:34px}
 header.top .h-tel{display:flex;margin-left:auto;font-size:0}
 header.top .h-tel a{display:inline-flex;align-items:center;gap:6px;white-space:nowrap;font-size:15px;font-weight:800;padding:9px 13px;border-radius:999px;background:var(--sauge-n);color:#fff;box-shadow:0 6px 14px -8px rgba(0,0,0,.5)}
 header.top .h-tel a::before{content:"";width:15px;height:15px;background:#fff;-webkit-mask:var(--ic-tel) center/contain no-repeat;mask:var(--ic-tel) center/contain no-repeat}
 .sv-hero .act,.hero .btn-blanc{display:none}
 .sv-hero .wrap{padding-top:22px;padding-bottom:14px}
 .sv-hero h1{font-size:21px}.sv-hero .phrase,.hero .phrase{font-size:14.5px;line-height:1.35;margin:5px 0 0}
 .sv-hero-g{gap:12px}
 .hero .wrap{padding-top:60px;gap:12px}.hero h1{font-size:23px}
 .question,.carte-devis .question,.form-card .question{font-size:18px}
 .choix a,.choix button{border:1.5px solid #BFCBBF;background:#FBFCF9;box-shadow:0 3px 8px -6px rgba(34,42,36,.45)}
 .choix button.urgent{border-color:#E3B9A8;background:#FBF1EC}
}
@media(max-width:380px){.hero .btn-blanc,.sv-hero .act .btn{font-size:16px;padding-left:10px;padding-right:10px}
 .question,.carte-devis .question,.form-card .question{font-size:17.5px}
 .choix [data-ic]::after{display:none}.choix a,.choix button{font-size:15px;padding:6px 8px}
 .marque{font-size:14.5px;max-width:150px}header.top .h-tel a{font-size:14px;padding:8px 10px}
 .sv-hero h1{font-size:19px}.hero h1{font-size:21px}.sv-hero .wrap{padding-top:16px}
 .sv-hero .pastille{font-size:13px;padding:4px 10px;margin-bottom:6px}
 .choix a,.choix button{min-height:44px;font-size:14.5px;line-height:1.15}
 [data-ic]::before{display:none}
 .confiance div:nth-child(n+2){display:none}
 .form-card .choix a:has(img){gap:6px;padding-right:4px}.form-card .choix a:has(img) img{width:40px}.form-card .choix a:has(img) span{font-size:14px;hyphens:auto;-webkit-hyphens:auto}}"""

def head(title, desc, preload, noindex=False, css="", canon=None, ld=None):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>if(/iP(hone|ad|od)/.test(navigator.userAgent))document.querySelector('meta[name=viewport]').content+=',maximum-scale=1'</script>
<title>{title}</title>
<meta name="description" content="{desc}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<script src="/api/suivi" defer></script>
{f'<link rel="preload" as="image" href="{preload}" fetchpriority="high">' if preload else ''}
{f'<link rel="canonical" href="{canon}">' if canon else ''}
{'<meta name="google-site-verification" content="P5RxZg88_1tas69ONUdvt3Xgm-PLqyDkRmdZM7QwzhM">' if canon == BASE + "/" else ''}
{OG(title, desc, canon) if canon else ''}
{('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>') if ld else ''}
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
{FONTS}
<style>{CSS_BASE}{css}{CSS_LISIBLE}</style>
</head>
"""

def OG(title, desc, url):
    return (f'<meta property="og:type" content="website">\n<meta property="og:locale" content="fr_FR">\n'
            f'<meta property="og:site_name" content="{NOM}">\n<meta property="og:title" content="{title}">\n'
            f'<meta property="og:description" content="{desc}">\n<meta property="og:url" content="{url}">\n'
            f'<meta property="og:image" content="{BASE}/og-image.jpg">\n<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">')

VILLES_LD = ["Lens", "Béthune", "Arras", "Liévin", "Hénin-Beaumont", "Bruay-la-Buissière", "Carvin", "Avion"]
ENTREPRISE_LD = {"@type": "HomeAndConstructionBusiness", "@id": BASE + "/#entreprise", "name": "Allô Paysagiste Artois",
                 "url": BASE + "/", "telephone": "+33756951325", "logo": BASE + "/photos/logo.webp", "image": BASE + "/og-image.jpg",
                 "priceRange": "Devis gratuit",
                 "areaServed": [{"@type": "City", "name": v} for v in VILLES_LD]}
PAGE_DE = {"amenagement-jardin": "creation-jardin", "terrasse-allee": "terrasses",
           "entretien-jardin": "entretien-jardin", "cloture-portail": "clotures-portails"}

SOUS_MENU = "".join(f'<a href="{p}.html"><i data-ic="{ic}"></i>{n}</a>' for p, ic, n in [
    ("creation-jardin", "jardin", "Aménagement de jardin"), ("terrasses", "terrasse", "Terrasse et allées"),
    ("entretien-jardin", "taille", "Entretien de jardin"), ("clotures-portails", "cloture", "Clôtures et portails")]
    + ([("elagage-abattage", "haie", "Élagage et abattage")] if artisan.ACTIF else []))

def liens_detail():
    return "".join(f'<li><a href="{q["slug"]}.html">{q["nom"]}</a></li>' for q in PAGES)

def paire(s, lazy=True, cls=""):
    ld = ' loading="lazy"' if lazy else ""
    c = f' class="paire {cls}"' if cls else ' class="paire"'
    return f"""<figure{c}>
  <div class="photos">
    <div class="ph"><img src="photos/avant-{s['slug']}.webp" alt="Avant : {s['avant']}" width="600" height="600"{ld}><span class="badge av">AVANT</span></div>
    <div class="ph"><img src="photos/apres-{s['slug']}.webp" alt="Après : {s['apres']}" width="600" height="600"{ld}><span class="badge ap">APRÈS</span></div>
  </div>
  <figcaption><b>{s['nom']}</b><span class="pc"> : {s['apres']}.</span></figcaption>
</figure>"""

# ---------------------------------------------------------------- ACCUEIL
def accueil():
    tuiles = "\n".join(
        f'    <a class="tuile" href="devis-{s["slug"]}.html" data-travaux="{s["slug"]}" data-nom="{s["nom"]}">'
        f'<img src="photos/action-{s["slug"]}.webp" alt="" width="46" height="46"{FOC(s)}><span>{s["bouton"]}</span></a>'
        for s in SERVICES)
    paires = "\n".join(paire(s, cls="pc" if i == 3 else "") for i, s in enumerate(SERVICES))
    cartes = "\n".join(f"""<article class="carte-s">
  <div class="img"><img src="photos/action-{s['slug']}.webp" alt="{s['nom']} en cours, près de Lens" width="1600" height="1000" loading="lazy"{FOC(s)}>
    <div class="leg"><h3>{s['nom']}</h3><p>{s['intro']}</p></div></div>
  <ul class="pc">{''.join(f'<li>{c}</li>' for c in s['cas'])}</ul>
  <a class="btn" href="devis-{s['slug']}.html">Devis {s['court'].lower()} →</a>
  <a class="lien-plus" href="{PAGE_DE[s['slug']]}.html">En savoir plus sur {s['nom'].lower()}</a>
</article>""" for s in SERVICES)
    communes = "".join(f'<li{" class=\"pc\"" if i >= 8 else ""}>{c}</li>' for i, c in enumerate(COMMUNES))
    faq = [
        ("Vais-je être harcelé de coups de fil ?",
         "Non. On vous appelle pour préciser votre projet, puis pour fixer la visite sur place : c'est tout. Pas d'appels à répétition, et vos coordonnées ne sont jamais revendues."),
        ("Le devis est-il vraiment gratuit ?",
         "Oui. Le déplacement et le devis sont gratuits et sans engagement. Vous recevez un devis écrit et détaillé, et vous décidez tranquillement."),
        ("Sous quel délai pouvez-vous intervenir ?",
         "On vous rappelle sous 24 h pour fixer la visite, que vous soyez à Lens, Béthune, Arras ou Liévin. La date des travaux dépend de la saison et de l'ampleur du chantier : elle est fixée avec vous et écrite sur le devis."),
        ("Que deviennent les déchets verts et la terre ?",
         "On les évacue. Branches, tontes, souches, terre en trop : tout est ramassé et le chantier est rendu propre. C'est précisé sur le devis."),
        ("Faut-il une autorisation pour une clôture ou une terrasse ?",
         "Dans le Pas-de-Calais, c'est votre commune qui décide. Une clôture, un mur ou une terrasse surélevée peuvent demander une déclaration préalable en mairie, et près d'un monument historique, comme dans le centre d'Arras, l'accord de l'architecte des Bâtiments de France est aussi nécessaire. On regarde avec vous ce que prévoit votre commune avant les travaux."),
        ("Quelle est la meilleure période ?",
         "Les plantations se font idéalement de l'automne au début du printemps, hors gel. Le gazon se sème au printemps ou en début d'automne. Terrasses, allées et clôtures se font presque toute l'année, hors grosses pluies et gel."),
        ("Mon jardin est difficile d'accès, c'est possible ?",
         "Le plus souvent, oui : passage étroit, jardin à l'arrière, pas d'accès camion… On regarde tout ça lors de la visite et on adapte le matériel."),
        ("Qui réalise les travaux ?",
         "Des professionnels du métier, installés dans le secteur et assurés. On vous rappelle pour préciser votre projet, puis l'artisan passe voir votre jardin, fait le devis et réalise les travaux."),
    ]
    faq_html = "\n".join(f"<details name=\"faq\"><summary>{q}</summary><p>{r}</p></details>" for q, r in faq)
    prest_footer = liens_detail()

    return head("Paysagiste Lens, Béthune, Arras | Allô Paysagiste Artois",
                "Paysagiste à Lens, Béthune, Arras : aménagement, terrasse, entretien, clôture. On vous rappelle sous 24 h, devis et déplacement gratuits.",
                f"photos/{HERO}.webp", css=CSS_ACCUEIL.replace("HERO_IMG", HERO).replace("HERO_POS", artisan.HERO_POS if artisan.ACTIF else "center"), canon=BASE + "/",
                ld={"@context": "https://schema.org", "@graph": [dict(ENTREPRISE_LD, description="Création, aménagement et entretien de jardins, terrasses, allées et clôtures à Lens, Béthune, Arras et alentours. Devis et déplacement gratuits."),
                    {"@type": "WebSite", "name": NOM, "url": BASE + "/"}]}) + f"""<body>

<header class="top">
  <div class="wrap">
    <a class="marque" href="index.html">{LOGO}{NOM}</a>
    <nav class="ancres" aria-label="Sections"><a href="#avant-apres">Avant / après</a><div class="sous"><a href="#prestations" aria-haspopup="true">Prestations<span class="fl" aria-hidden="true"></span></a><div class="sous-menu">{SOUS_MENU}</div></div><a href="#zone">Zone</a><a href="#faq">FAQ</a></nav>
    <div class="h-tel">Appelez-nous{tel()}</div>
    <a class="btn" href="devis.html">Devis gratuit</a>
  </div>
</header>

<main>
<section class="hero" data-photo-travaux>
  <div class="wrap">
    <div>
      <h1><span data-titre-travaux>Paysagiste</span> à {VILLES} et 40 km autour</h1>
      <p class="phrase">On vous rappelle : devis et déplacement gratuits sous 24 h.</p>
      <p class="sous pc" id="sous-hero">Pas de formulaire à rallonge ni d'appels à répétition : deux clics pour décrire vos travaux, on vous rappelle pour préciser votre projet, et vous décidez sans pression.</p>
      {tel("btn btn-blanc", TEL_IC + "Appeler le " + TEL_AFF)}
      <ul class="puces pc"><li>Professionnels assurés</li><li>Devis écrit avant travaux</li><li>Chantier rendu propre</li></ul>
    </div>
<div class="form-card" id="devis-bloc" data-cacher-barre>
  <h2>Recevez votre devis gratuit</h2>
  <div class="prog" aria-hidden="true"><i></i></div>
  <p class="pas">Étape 1 sur 2 · 30 secondes</p>
  <p class="question">Remplissez le formulaire pour obtenir un prix en 2 minutes</p>
  <div class="choix">
{tuiles}
    <a class="tuile" href="devis.html">Autre / je ne sais pas</a>
  </div>
{CONFIANCE}
</div>
  </div>
</section>

<section class="s" id="avant-apres">
  <div class="wrap">
    <p class="kicker">La preuve en images</p>
    <h2 class="t">Avant, après : la différence se voit tout de suite</h2>
    <p class="intro"><span class="pc">Un aperçu de ce qu'on fait dans les jardins du secteur : création, terrasse, entretien, clôture.</span><span class="mo">Création, terrasse, entretien, clôture : le résultat en images.</span></p>
    <div class="aa">
{paires}
    </div>
    <div class="remonte"><span>Votre jardin pourrait être le prochain.</span><a class="btn" href="devis.html">Recevoir mon devis gratuit →</a></div>
  </div>
</section>

<section class="s sombre">
  <div class="wrap">
    <p class="kicker">Nos engagements</p>
    <h2 class="t">Votre jardin entre de bonnes mains</h2>
    <div class="eng">
      <div>{ic(ICONES['rappel'])}<h3>Rappel sous 24 h, devis gratuit</h3><p class="pc">Vous laissez votre demande, on vous rappelle, puis on vient voir le terrain. Gratuit et sans engagement.</p></div>
      <div>{ic(ICONES['gratuit'])}<h3>Prix fixé avant de commencer</h3><p class="pc">Vous recevez un devis écrit et détaillé avant les travaux. Pas de mauvaise surprise sur la facture.</p></div>
      <div>{ic(ICONES['assure'])}<h3>Assurés et équipés</h3><p class="pc">Mini-pelle, plaque vibrante, taille-haie, broyeur : le bon outil pour chaque chantier.</p></div>
      <div>{ic(ICONES['propre'])}<h3>Chantier rendu propre</h3><p class="pc">Déchets verts et gravats évacués, allées balayées. Vous retrouvez un jardin net.</p></div>
    </div>
  </div>
</section>

<section class="s">
  <div class="wrap pres">
    <div class="visu">
      <img class="grande" src="photos/equipe.webp" alt="L'équipe de paysagistes devant son camion" width="1600" height="1200" loading="lazy">
      <img class="petite pc" src="photos/chantier-propre.webp" alt="Chantier de jardin nettoyé en fin de journée" width="800" height="600" loading="lazy">
      <div class="carte">Professionnels assurés</div>
    </div>
    <div>
      <p class="kicker">Travail d'artisan</p>
      <h2 class="t">Un jardin bien pensé, posé dans les règles</h2>
      <p class="intro"><span class="pc">Avant de planter ou de poser quoi que ce soit, on regarde votre terrain : la terre, l'eau, le soleil, l'usage que vous voulez en faire.</span><span class="mo">On étudie votre terrain avant de planter ou de poser quoi que ce soit.</span></p>
      <div class="pc" style="margin-top:18px">
        <p>Dans le Pas-de-Calais, les sols sont souvent lourds et gorgés d'eau l'hiver. On prépare donc le terrain en conséquence : décaissement, drainage si besoin, apport de terre végétale, fondations stables pour les terrasses et les allées.</p>
        <p>Pour les haies et les massifs, on choisit des végétaux qui tiennent dans la région : charmille, hêtre, photinia, laurier, troène, arbustes à fleurs. Et on vous explique comment les entretenir.</p>
        <p>À la fin, le chantier est nettoyé : déchets verts, terre en trop et gravats sont évacués.</p>
      </div>
      <ul class="garanties pc">
        <li>Déplacement gratuit</li><li>Végétaux adaptés à votre sol</li>
        <li>Matériel adapté à chaque chantier</li><li>Déchets verts évacués</li>
      </ul>
    </div>
  </div>
</section>

<section class="s sable" id="prestations">
  <div class="wrap">
    <p class="kicker">Nos prestations</p>
    <h2 class="t">De la création à l'entretien, tout votre extérieur</h2>
    <p class="intro"><span class="pc">Quatre métiers à Lens, Béthune, Arras et 40 km autour, et un seul contact pour tout votre projet : on vous suit du premier appel à la fin du chantier.</span><span class="mo">Quatre métiers, un seul contact pour tout votre projet.</span></p>
    <div class="presta">
{cartes}
    </div>
    <details class="detail" open><summary><h3>Toutes nos prestations en détail</h3></summary><ul>{liens_detail()}</ul></details>
  </div>
</section>

<section class="bande" aria-label="Notre façon de travailler">
  <img class="fond" src="photos/materiel.webp" alt="" width="1600" height="1000" loading="lazy">
  <div class="wrap">
    <p class="gros">Un jardin bien fait, ça se voit <em>des années</em> après.</p>
    <p class="ctx">Fondations, drainage, finitions : on ne bâcle aucune étape, même celles qu'on ne voit plus.</p>
  </div>
</section>

<section class="urgence">
  <div class="wrap">
    <div>
      <h2>Clôture couchée par le vent, arbre tombé dans le jardin ?</h2>
      <p>Appelez-nous, ou choisissez « Urgent » dans le formulaire : on vous rappelle en priorité.</p>
    </div>
    <div class="act">
      {tel("btn", TEL_IC + "Appeler maintenant")}
      <a class="lien" href="devis.html">ou décrire la situation par écrit →</a>
    </div>
  </div>
</section>

<section class="s sec-methode">
  <div class="wrap methode">
    <div class="photo"><img src="photos/conseil-client.webp" alt="Le paysagiste conseille un propriétaire dans son jardin" width="1200" height="1500" loading="lazy"></div>
    <div>
      <p class="kicker">Notre méthode</p>
      <h2 class="t">Quatre étapes, sans surprise</h2>
      <p class="intro"><span class="pc">Vous savez à chaque moment ce qui va se passer, et combien ça coûte.</span><span class="mo">À chaque étape, vous savez ce qui se passe et ce que ça coûte.</span></p>
      <ol class="etapes">
        <li><span class="n">01</span><div><h3>Vous décrivez votre projet</h3><p class="pc">Deux clics sur le site, ou un appel. Quelques lignes suffisent.</p></div></li>
        <li><span class="n">02</span><div><h3>On vous rappelle sous 24 h</h3><p class="pc">On pose les bonnes questions et on fixe une visite chez vous.</p></div></li>
        <li><span class="n">03</span><div><h3>Devis écrit avant travaux</h3><p class="pc">Un devis détaillé, poste par poste. Vous prenez le temps de décider.</p></div></li>
        <li><span class="n">04</span><div><h3>Travaux soignés, chantier propre</h3><p class="pc">On réalise le chantier comme prévu, puis on nettoie tout avant de partir.</p></div></li>
      </ol>
    </div>
  </div>
</section>

<section class="s sable sec-regles">
  <div class="wrap">
    <p class="kicker">On vous guide</p>
    <h2 class="t">Les règles à connaître, on s'en occupe</h2>
    <p class="intro"><span class="pc">Planter, clôturer, construire une terrasse : quelques règles s'appliquent. On vous les explique avant de commencer.</span><span class="mo">Haie, clôture, terrasse : on vérifie les règles avant de commencer.</span></p>
    <div class="regles">
      <div class="regle">{ic(ICONES['distance'])}<div><h3>Distances de plantation</h3><p class="pc">Une haie de plus de 2 m de haut se plante à 2 m au moins de la limite du voisin, sinon à 50 cm (Code civil). On en tient compte dès le plan.</p><p class="mo">On plante à la bonne distance du voisin.</p></div></div>
      <div class="regle">{ic(ICONES['autorisation'])}<div><h3>Autorisations en mairie</h3><p class="pc">Clôture, mur, terrasse surélevée : chaque commune du Pas-de-Calais a ses règles, et une déclaration préalable peut être demandée. On vérifie pour la vôtre.</p><p class="mo">On vérifie ce que demande votre commune.</p></div></div>
      <div class="regle">{ic(ICONES['securite'])}<div><h3>Sécurité du chantier</h3><p class="pc">Réseaux enterrés repérés avant de creuser, zone de travail balisée, matériel rangé chaque soir.</p><p class="mo">Réseaux repérés, chantier balisé.</p></div></div>
    </div>
    <div class="remonte"><span>Une question sur votre projet ?</span><a class="btn" href="devis.html">Recevoir mon devis gratuit →</a></div>
  </div>
</section>

<section class="s zone sombre" id="zone">
  <div class="wrap">
    <p class="kicker">Zone d'intervention</p>
    <h2 class="t">Lens, Béthune, Arras et tout l'Artois</h2>
    <p class="intro"><span class="pc">On intervient dans le bassin de Lens, autour de Béthune et dans l'Arrageois.</span><span class="mo">Bassin de Lens, Béthunois et Arrageois.</span></p>
    <div class="grille">
      <ul class="communes">{communes}</ul>
      <div class="zone-droite">
        <div class="encart verif">
          <h3>Vous êtes dans la zone ?</h3>
          <p>Tapez votre commune, on vous répond tout de suite.</p>
          <form class="verif-form" id="verif-form" novalidate>
            <label for="v-commune" class="sr-only">Votre commune</label>
            <input id="v-commune" type="text" placeholder="ex. Liévin, Bruay…" autocomplete="address-level2" enterkeyhint="search">
            <button type="submit" class="btn">Vérifier</button>
          </form>
          <div class="verif-res" id="verif-res" aria-live="polite" hidden></div>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="s" id="faq">
  <div class="wrap faq">
    <div class="gauche">
      <p class="kicker">Questions fréquentes</p>
      <h2 class="t">Vos questions, nos réponses</h2>
      <p class="intro"><span class="pc">Une autre question ? Le plus simple, c'est d'en parler de vive voix : laissez votre numéro juste en dessous.</span><span class="mo">Une autre question ? Laissez votre numéro juste en dessous.</span></p>
    </div>
    <div>
{faq_html}
    </div>
  </div>
</section>

<section class="express" aria-label="Rappel express">
  <div class="wrap">
    <div class="txt"><h2>Pas le temps d'écrire ?</h2><p>Laissez votre numéro : on vous rappelle, gratuitement.</p></div>
<form class="rappel-express" data-moteur="rappel" data-service="Paysagiste" novalidate>
  <div class="champ"><label for="r-nom">Votre prénom</label>
    <input id="r-nom" type="text" name="nom" autocomplete="given-name" required></div>
  <div class="champ"><label for="r-tel">Votre téléphone</label>
    <input id="r-tel" type="tel" name="tel" inputmode="tel" autocomplete="tel"
      placeholder="06 12 34 56 78" pattern="[\\s.\\-\\(\\)]*(?:\\+[1-9](?:[\\s.\\-\\(\\)]*[0-9]){{7,14}}|0?[\\s.\\-\\(\\)]*[1-9](?:[\\s.\\-\\(\\)]*[0-9]){{8}})[\\s.\\-\\(\\)]*" required><small class="aide-tel">Il manque des chiffres, par exemple 06 12 34 56 78</small></div>
  <div aria-hidden="true" style="position:absolute;left:-6000px"><label>Laisser vide <input type="text" name="site_web" tabindex="-1" autocomplete="off"></label></div>
  <button type="submit">Être rappelé →</button>
</form>
  </div>
</section>

<section class="final">
  <img class="fond" src="photos/equipe.webp" alt="" width="1600" height="1000" loading="lazy">
  <div class="wrap">
    <h2>Un devis clair, un chantier propre, un suivi du premier appel à la fin</h2>
    <p>Devis et déplacement gratuits, sans engagement. On vous rappelle sous 24 h.</p>
    <div class="final-act"><a class="btn" href="devis.html">Recevoir mon devis gratuit</a>{tel("btn btn-blanc", TEL_IC + "Appeler le " + TEL_AFF)}</div>
  </div>
</section>
</main>

<footer class="pied">
  <div class="wrap">
    <div class="cols">
      <div>
        <a class="marque" href="index.html">{LOGO}{NOM}</a>
        <p class="pied-desc">Paysagiste à Lens, Béthune, Arras et 40 km autour : jardins, terrasses, clôtures et entretien. Devis gratuit, rappel sous 24 h.</p>
        <p class="tel">{tel()}</p>
      </div>
      <div class="pied-presta"><h4>Prestations</h4><ul>{prest_footer}</ul></div>
      <div class="pc"><h4>Zone</h4><ul><li>Lens, Liévin, Hénin-Beaumont</li><li>Béthune, Bruay-la-Buissière</li><li>Arras, Achicourt, Beaurains</li><li>Carvin, Avion, Lillers</li></ul></div>
      <div><h4>Informations</h4><ul><li class="pc"><a href="devis.html">Devis gratuit</a></li><li><a href="mentions-legales.html">Mentions légales</a></li><li><a href="confidentialite.html">Confidentialité</a></li></ul></div>
    </div>
    <div class="bas"><span>Travaux réalisés par des professionnels assurés. Photos d'illustration.</span><span>© {NOM}</span></div>
  </div>
</footer>

<div class="barre" data-barre><a class="btn" href="devis.html">Devis gratuit →</a></div>
</body>
</html>
"""

# ---------------------------------------------------------------- TUNNEL
def entete():
    return f"""<header class="entete"><div class="wrap"><a href="index.html">← Retour</a><span class="nom">{NOM}</span></div></header>"""

def mini():
    return """<footer class="mini">Travaux réalisés par des professionnels assurés. Photos d'illustration.<br>
<a href="mentions-legales.html">Mentions légales</a> · <a href="confidentialite.html">Confidentialité</a></footer>"""

# 24/12 : exemple de description qui s'adapte au choix de l'étape 1 (blocs [data-pour] du moteur, sans script ajouté)
EXEMPLES = {
    "Créer ou refaire tout le jardin": "jardin de 300 m² à refaire, pelouse et massifs, pour le printemps",
    "Planter une haie, des massifs": "20 m de haie de charmes le long de la clôture",
    "Gazon, pelouse": "150 m² de pelouse à refaire, terrain bosselé",
    "Arrosage ou bassin": "bassin de 2 m à nettoyer, ou arrosage automatique pour 200 m²",
    "Terrasse bois ou composite": "terrasse de 20 m² en composite, à côté de la cuisine",
    "Terrasse dallage ou pierre": "25 m² de dalles le long de la maison, terrain en pente",
    "Allée, cour, entrée de garage": "allée de 15 m en pavés jusqu'au garage",
    "Muret, enrochement, talus": "muret de 8 m pour retenir un talus",
    "Élagage, abattage d'arbre": "2 sapins de 12 m près de la maison, bois à évacuer",
    "Taille de haies": "30 m de haie de thuyas, 2 m de haut, à tailler",
    "Tonte, entretien régulier": "pelouse de 400 m², une tonte toutes les 2 semaines",
    "Remise en état d'un jardin négligé": "jardin laissé à l'abandon depuis 2 ans, plein de ronces",
    "Débroussaillage, évacuation": "terrain de 500 m² envahi de ronces, déchets à évacuer",
    "Urgent : arbre dangereux, tempête": "arbre penché sur la maison après le coup de vent",
    "Clôture neuve": "25 m de grillage rigide vert, 1,50 m de haut, côté voisin",
    "Portail ou portillon": "portail battant de 3,50 m et un portillon, en alu",
    "Remplacer une clôture abîmée": "15 m d'ancien grillage à enlever et remplacer",
    "Urgent : dégâts, tempête": "3 panneaux tombés avec le vent, un poteau cassé",
    "Élaguer, tailler un arbre": "chêne de 15 m, branches au-dessus du toit",
    "Abattre un arbre": "sapin de 12 m près de la maison, bois à évacuer",
    "Haie trop haute à rabattre": "30 m de thuyas de 4 m à ramener à 2 m",
    "Broyage, évacuation du bois": "tas de branches après élagage, à broyer et évacuer",
}

def ex_blocs(f):
    """Un exemple par choix de l'étape 1 (montré par le moteur selon le data-travaux du bouton choisi)."""
    l = list(f["reponses"]) + ([("urgent", f["urgent"][0])] if f.get("urgent") else [])
    return "".join(f'\n    <p class="ex-desc" data-pour="{i}" hidden>Par ex. : {EXEMPLES[r]}</p>' for i, r in l if r in EXEMPLES)

def etape2(exemple, visible=False, choisi="", ex=""):
    return f"""  <div data-etape="2"{"" if visible else " hidden"}>
    <div class="prog" aria-hidden="true"><i></i></div>
    <p class="pas">Étape 2 sur 2 · 30 secondes pour obtenir votre prix</p>
    <p class="question resume"><span class="resume-lab">Votre projet</span> <b data-choisi>{choisi}</b>
      <button type="button" data-retour aria-label="Modifier mon choix de travaux"><span aria-hidden="true">← </span>Modifier</button></p>
    <input type="hidden" name="service" value="{choisi}">
    <p class="rassure">Un seul appel, et on fixe le rendez-vous quand ça vous arrange. Devis gratuit.</p>
    <label for="f-nom">Votre nom et prénom</label>
    <input id="f-nom" type="text" name="nom" autocomplete="name" required>
    <label for="f-tel">Votre téléphone</label>
    <input id="f-tel" type="tel" name="tel" inputmode="tel" autocomplete="tel"
      placeholder="06 12 34 56 78" pattern="[\\s.\\-\\(\\)]*(?:\\+[1-9](?:[\\s.\\-\\(\\)]*[0-9]){{7,14}}|0?[\\s.\\-\\(\\)]*[1-9](?:[\\s.\\-\\(\\)]*[0-9]){{8}})[\\s.\\-\\(\\)]*" required>
    <small class="aide-tel">Il manque des chiffres, par exemple 06 12 34 56 78</small>
    <label for="f-commune">Votre commune</label>
    <input id="f-commune" type="text" name="commune" placeholder="ex. Liévin, Béthune, Arras…" required>
    <label for="f-desc">Un mot sur le chantier <small>(facultatif)</small></label>{ex}
    <textarea id="f-desc" name="description"
      placeholder="{exemple}"></textarea>
    <div aria-hidden="true" style="position:absolute;left:-6000px"><label>Laisser vide <input type="text" name="site_web" tabindex="-1" autocomplete="off"></label></div>
    <button type="submit">Recevoir mon devis gratuit</button>
  </div>"""

def tunnel(s):
    photo = f"photos/action-{s['slug']}.webp"
    rep = "\n".join(f'      <button type="button" data-service="{s["nom"]} — {r}" data-ic="{i}" data-travaux="{i}">{r}</button>' for i, r in s["reponses"])
    if s.get("urgent"):
        rep += f'\n      <button type="button" class="urgent" data-service="URGENT — {s["nom"]} — {s["urgent"][1]}" data-ic="urgent" data-travaux="urgent">{s["urgent"][0]}</button>'
    return head(f"{s['nom']} en Artois : devis gratuit sous 24 h | {NOM}",
                f"{s['nom']} à {VILLES} : décrivez votre projet en 2 étapes, on vous rappelle sous 24 h. Devis et déplacement gratuits.",
                photo, noindex=True, css=CSS_TUNNEL) + f"""<body>
{entete()}
<div class="bandeau" style="background-image:url('{photo}');background-position:{s.get('focus','center')}">
  <div class="wrap">
    <h1>{s['nom']} en Artois : {s['benefice']}</h1>
    <p>On vous rappelle : devis et déplacement gratuits sous 24 h</p>
  </div>
</div>
<main class="t">
<div class="carte-form">
<form id="devis" data-moteur="devis" data-tel="{TEL_LIEN}" novalidate>
  <div data-etape="1">
    <div class="prog" aria-hidden="true"><i></i></div>
    <p class="pas">Étape 1 sur 2 · 30 secondes</p>
    <p class="local">Votre projet dans le Pas-de-Calais : Lens, Béthune, Arras et alentours.</p>
    <p class="question">Remplissez le formulaire pour obtenir un prix en 2 minutes</p>
    <div class="choix">
{rep}
      <button type="button" data-service="{s['nom']}" data-ic="autre">{s.get('autre', 'Autre / je ne sais pas')}</button>
    </div>
  </div>
{etape2(s['exemple'], ex=ex_blocs(s))}
{CONFIANCE}
</form>
</div>
<div class="t-preuve">
{paire(s)}
</div>
</main>
{mini()}
</body>
</html>
"""

def devis():
    photo = "photos/equipe.webp"
    liens = "\n".join(f'      <a href="devis-{s["slug"]}.html"><img src="photos/action-{s["slug"]}.webp" alt="" width="46" height="46"{FOC(s)}><span>{s["bouton"]}</span></a>' for s in SERVICES)
    return head(f"Paysagiste en Artois : devis gratuit sous 24 h | {NOM}",
                f"Votre devis paysagiste gratuit à {VILLES} : 2 étapes, on vous rappelle sous 24 h.",
                photo, noindex=True, css=CSS_TUNNEL) + f"""<body>
{entete()}
<div class="bandeau" style="background-image:url('{photo}')">
  <div class="wrap">
    <h1>Votre devis gratuit, en 1 minute</h1>
    <p>On vous rappelle : devis et déplacement gratuits sous 24 h</p>
  </div>
</div>
<main class="t">
<div class="carte-form">
<form id="devis" data-moteur="devis" data-tel="{TEL_LIEN}" novalidate>
  <div data-etape="1">
    <div class="prog" aria-hidden="true"><i></i></div>
    <p class="pas">Étape 1 sur 2 · 30 secondes</p>
    <p class="local">Votre projet dans le Pas-de-Calais : Lens, Béthune, Arras et alentours.</p>
    <p class="question">Remplissez le formulaire pour obtenir un prix en 2 minutes</p>
    <div class="choix">
{liens}
      <button type="button" data-service="Autre" data-ic="autre">Autre / je ne sais pas</button>
    </div>
  </div>
{etape2("ex. jardin d'environ 200 m², terrasse et haie à faire, pour le printemps…")}
{CONFIANCE}
</form>
</div>
</main>
{mini()}
</body>
</html>
"""

# ---------------------------------------------------------------- LÉGAL
CSS_LEGAL = """
.entete{background:var(--sauge-n);color:#fff}.entete .wrap{display:flex;align-items:center;gap:20px;min-height:56px}
.entete a{color:#fff;text-decoration:none;font-weight:600}
.legal{max-width:820px;margin:0 auto;padding:50px 22px 70px}
.legal h1{font-size:clamp(32px,4vw,46px);color:var(--sauge-n);margin-bottom:26px}
.legal h2{font-size:24px;color:var(--sauge-n);margin:36px 0 10px;letter-spacing:-.02em}
.legal p,.legal li{color:#3a3a36}
.legal .todo{background:#FCEFD9;padding:1px 5px;border-radius:4px;font-weight:600}
.mini{text-align:center;font-size:14px;color:var(--gris);padding:0 16px 40px}.mini a{color:var(--gris)}
"""

def legal(title, h1, corps):
    return head(f"{h1} | {NOM}", f"{h1} du site {NOM}.", None, css=CSS_LEGAL, canon=f"{BASE}/{title}.html") + f"""<body>
<header class="entete"><div class="wrap"><a href="index.html">← {NOM}</a></div></header>
<main class="legal">
<h1>{h1}</h1>
{corps}
</main>
<footer class="mini"><a href="mentions-legales.html">Mentions légales</a> · <a href="confidentialite.html">Confidentialité</a></footer>
</body>
</html>
"""

T = lambda s: f'<span class="todo">[À COMPLÉTER : {s}]</span>'

MENTIONS = f"""
<h2>Éditeur du site</h2>
<p>Le site <b>allopaysagisteartois.fr</b> (« {NOM} ») est édité par :<br>
Koffi James Eklou, particulier (personne physique)<br>
Adresse : 174b avenue des 2 Gares, 74970 Marignier<br>
E-mail : <a href="mailto:k.eklou.contact@gmail.com">k.eklou.contact@gmail.com</a> · Téléphone : {TEL_AFF}<br>
Directeur de la publication : Koffi James Eklou</p>

<h2>Qui réalise les travaux</h2>
<p>{NOM} est le nom de ce site. Les devis et les travaux sont assurés par une entreprise locale indépendante du secteur, assurée pour son activité, à qui votre demande est transmise. Le nom de cette entreprise vous est communiqué lors de notre appel et figure sur le devis. Le devis vous est remis directement par cette entreprise, qui en est seule responsable.</p>

<h2>Hébergement</h2>
<p>Vercel Inc., 440 N Barranca Ave #4133, Covina, CA 91723, États-Unis (vercel.com).<br>
Les demandes envoyées par le formulaire sont stockées chez Upstash (base de données hébergée dans l'Union européenne).</p>

<h2>Propriété intellectuelle</h2>
<p>Les textes et la mise en page de ce site sont la propriété de l'éditeur. Les photos présentes sur le site sont des photos d'illustration.</p>

<h2>Données personnelles</h2>
<p>Voir notre <a href="confidentialite.html">politique de confidentialité</a>.</p>
"""

CONFID = f"""
<h2>Qui est responsable de vos données</h2>
<p>L'éditeur du site : Koffi James Eklou, 174b avenue des 2 Gares, 74970 Marignier, <a href="mailto:k.eklou.contact@gmail.com">k.eklou.contact@gmail.com</a>.</p>

<h2>Ce que nous collectons, et pourquoi</h2>
<p>Quand vous remplissez un formulaire : votre nom (ou prénom), votre téléphone, votre commune, le type de travaux et, si vous le souhaitez, quelques mots sur votre chantier. Ces informations servent uniquement à vous rappeler et à établir votre devis. Base légale : votre demande de devis (mesures précontractuelles).</p>

<h2>Qui reçoit vos données</h2>
<p>Seulement l'éditeur du site et l'entreprise qui réalise les travaux dans votre zone, une entreprise locale indépendante et assurée à qui votre demande est transmise pour vous rappeler et faire votre devis. Vos coordonnées ne sont jamais revendues ni partagées avec d'autres. Prestataires techniques : Vercel (hébergement du site), Upstash (stockage des demandes, dans l'Union européenne) et une messagerie de notification utilisée par l'éditeur pour être prévenu de chaque demande.</p>

<h2>Combien de temps nous les gardons</h2>
<p>3 ans après notre dernier échange, puis elles sont supprimées.</p>

<h2>Mesure d'audience et cookies</h2>
<p>Ce site n'utilise <b>aucun outil de mesure d'audience</b>.</p>
<p>Les clics sur notre numéro de téléphone et sur WhatsApp sont comptés <b>sans cookie</b> (page, heure, type d'appareil), pour vérifier les appels reçus.</p>
<p>Les annonces Google Ads sont mesurées (formulaire envoyé, appels) : pour cela, Google dépose des cookies publicitaires sur votre appareil, conservés 13 mois au plus. Vous pouvez les bloquer ou les supprimer à tout moment dans les réglages de votre navigateur, et gérer vos préférences publicitaires sur <a href="https://adssettings.google.com" rel="noopener">adssettings.google.com</a>. Pour en savoir plus sur Google : <a href="https://policies.google.com/privacy" rel="noopener">policies.google.com/privacy</a>.</p>

<h2>Vos droits</h2>
<p>Vous pouvez demander à consulter, corriger ou supprimer vos données, ou vous opposer à leur utilisation, en écrivant à <a href="mailto:k.eklou.contact@gmail.com">k.eklou.contact@gmail.com</a>. Si vous estimez que vos droits ne sont pas respectés, vous pouvez saisir la CNIL (cnil.fr).</p>
"""


# ---------------------------------------------------------------- PAGES SERVICES (référencement naturel)
CSS_SERVICE = """
.ariane{font-size:14px;color:var(--gris);padding-top:16px;padding-bottom:16px}
.ariane a{color:var(--gris);text-decoration:none}.ariane a:hover{color:var(--texte)}
.ariane span{color:var(--texte);font-weight:600}
.sv-hero{position:relative;min-height:470px;display:flex;align-items:flex-end;background:var(--sauge-f) center/cover no-repeat;color:#fff}
.sv-hero::before{content:"";position:absolute;inset:0;background:linear-gradient(100deg,rgba(34,42,36,.9) 0%,rgba(34,42,36,.65) 55%,rgba(34,42,36,.25) 100%)}
.sv-hero .wrap{position:relative;width:100%;padding-top:70px;padding-bottom:60px}
.sv-hero .kicker{color:#C9D6CB}
.sv-hero h1{font-size:clamp(34px,4.8vw,58px);max-width:820px}
.sv-hero .phrase{font-size:20px;font-weight:600;margin:18px 0 6px}
.sv-hero .sous{color:rgba(255,255,255,.85);max-width:620px;margin:0 0 24px}
.sv-hero .act{display:flex;flex-wrap:wrap;gap:12px}
.sv-intro{max-width:820px}
.sv-hero-g{display:grid;grid-template-columns:minmax(0,1fr) 500px;gap:48px;align-items:center}
@media(min-width:821px){
.sv-hero .carte-devis{padding:22px 24px 18px}
.sv-hero .carte-devis>p,.sv-hero .carte-devis>.tel{display:none}
.sv-hero .carte-devis h3{margin:0 0 10px;font-size:22px}
.sv-hero [data-etape="2"]:not([hidden]){display:grid;grid-template-columns:1fr 1fr;column-gap:14px;grid-template-areas:"prog prog" "pas pas" "res res" "ra ra" "ln lt" "in it" ". at" "lc lc" "ic ic" "ld ld" "lx lx" "td td" "sub sub"}
.sv-hero [data-etape="2"] .prog{grid-area:prog;margin-bottom:8px}
.sv-hero [data-etape="2"] .pas{grid-area:pas}
.sv-hero [data-etape="2"] .resume{grid-area:res;padding:8px 12px}
.sv-hero [data-etape="2"] .rassure{grid-area:ra;margin:4px 0 0}
.sv-hero [for=f-nom]{grid-area:ln}.sv-hero #f-nom{grid-area:in}
.sv-hero [for=f-tel]{grid-area:lt}.sv-hero #f-tel{grid-area:it}.sv-hero .aide-tel{grid-area:at}
.sv-hero [for=f-commune]{grid-area:lc}.sv-hero #f-commune{grid-area:ic}
.sv-hero [for=f-desc]{grid-area:ld}.sv-hero #f-desc{grid-area:td;min-height:64px;height:64px}
.sv-hero [data-etape="2"] button[type=submit]{grid-area:sub;margin-top:14px;min-height:52px}
.sv-hero .carte-devis form label{margin:10px 0 5px;font-size:15.5px}
.sv-hero .carte-devis input{min-height:48px;padding:10px 12px}
.sv-hero .confiance{display:flex;flex-wrap:wrap;gap:4px 16px;margin-top:12px;font-size:13.5px}
.sv-hero .carte-devis .choix{grid-template-columns:1fr 1fr;gap:10px}
.sv-hero .carte-devis .question{margin:4px 0 12px}
}
.sv-hero .carte-devis{color:var(--texte);position:static}
.sv-hero .carte-devis h3{color:var(--sauge-n)}
.sv-hero-g h1{font-size:clamp(32px,3.8vw,52px)}
.sv-intro p{margin:0 0 16px}
.carte-devis{background:#fff;border-radius:var(--r);padding:26px;box-shadow:var(--ombre)}
.carte-devis h3{font-size:24px;color:var(--sauge-n);letter-spacing:-.02em}
.carte-devis p{color:var(--gris);margin:8px 0 18px;font-size:16px}
.carte-devis .btn{width:100%}
.carte-devis form label{display:block;font-weight:600;font-size:17px;margin:14px 0 6px}
.carte-devis label small{font-weight:400;color:var(--gris)}
.carte-devis textarea{min-height:90px;resize:vertical}
.carte-devis .pas{margin:0 0 6px;font-size:13px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--brique)}
.carte-devis .question{font-size:20px}
.carte-devis button[type=submit]{width:100%;min-height:58px;margin-top:18px;border:0;border-radius:12px;background:var(--brique);color:#fff;font:700 18px Inter,sans-serif;cursor:pointer;transition:background .3s ease}
.carte-devis button[type=submit]:hover{background:var(--brique-f)}
.carte-devis .choix{grid-template-columns:1fr}
.carte-devis .question{color:var(--texte)}
.form-ok::after{font-weight:500}
.carte-devis .tel{display:block;text-align:center;margin-top:12px;font-weight:700;color:var(--sauge-n);text-decoration:none}
.sv-var{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:40px}
.sv-var article{background:#fff;border-radius:var(--r);overflow:hidden;box-shadow:var(--ombre);display:flex;flex-direction:column}
.sv-var img{aspect-ratio:4/3;object-fit:cover;width:100%}
.sv-var h3{font-size:21px;color:var(--sauge-n);letter-spacing:-.02em;margin:18px 20px 6px}
.sv-var p{margin:0 20px 14px;color:var(--gris);font-size:16px}
.sv-var a{margin:auto 20px 20px;font-weight:700;color:var(--brique);text-decoration:none}
.sv-inclus{display:grid;grid-template-columns:.9fr 1.1fr;gap:50px;align-items:center}
.sv-mini{display:none}
@media(max-width:820px){.sv-mini{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.sv-mini img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px}}
.sombre .garanties{border-top-color:rgba(255,255,255,.18);color:#fff}
.sombre .garanties li::before{color:#F2B9A2}
.sv-autres ul{list-style:none;margin:30px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.sv-autres a{display:block;height:100%;background:#fff;border-radius:14px;padding:18px;font-weight:700;text-decoration:none;color:var(--sauge-n);box-shadow:var(--ombre)}
.sv-autres a::after{content:" →";color:var(--brique)}
.sv-zone .zone-txt{max-width:820px;color:var(--gris);font-size:18px;margin:16px 0 0}
.conseils{grid-template-columns:repeat(2,1fr)}
@media(max-width:820px){
 .sv-hero{min-height:0}.sv-hero .wrap{padding-top:150px;padding-bottom:30px}
 .sv-hero::before{background:linear-gradient(to bottom,rgba(34,42,36,.15) 0,rgba(34,42,36,.85) 150px,var(--sauge-f) 230px)}
 .sv-hero h1{font-size:29px}.sv-hero .phrase{font-size:17px}.sv-hero .act .btn{width:100%}
 .sv-intro,.sv-inclus{grid-template-columns:1fr;gap:24px}
 .sv-hero-g{grid-template-columns:1fr;gap:28px}
 /* 12/12 : sur mobile, les choix de l'étape 1 dès le 1er écran (photo réduite, accroche masquée, bouton d'appel compact : la barre du bas se cache quand le formulaire est visible) */
 .ariane{padding-top:8px;padding-bottom:8px;font-size:13px}
 .sv-hero .wrap{padding-top:72px;padding-bottom:22px}
 .sv-hero::before{background:linear-gradient(to bottom,rgba(34,42,36,.1) 0,rgba(34,42,36,.85) 72px,var(--sauge-f) 130px)}
 .sv-hero h1{font-size:25px}.sv-hero .phrase{font-size:16px;margin:10px 0 0}
 .sv-hero .sous,.sv-hero aside.carte-devis>p{display:none}
 .sv-hero .act{margin-top:12px}.sv-hero .act .btn{min-height:46px;font-size:16px;padding:8px 14px}
 .sv-hero-g{gap:14px}.sv-hero .carte-devis{padding:16px 16px 14px}.sv-hero .carte-devis h3{font-size:20px;margin:0 0 6px}
 .carte-devis{position:static}
 .sv-var{grid-template-columns:1fr;gap:16px;margin-top:20px}
 .sv-autres ul{grid-template-columns:1fr 1fr;gap:10px;margin-top:18px}
 .regles .regle{display:block}
 .conseils{grid-template-columns:1fr}
 .sv-zone .zone-txt{font-size:16.5px}
}
"""

def entete_site(devis_href):
    return f"""<header class="top">
  <div class="wrap">
    <a class="marque" href="index.html">{LOGO}{NOM}</a>
    <nav class="ancres" aria-label="Sections"><a href="index.html#avant-apres">Avant / après</a><div class="sous"><a href="index.html#prestations" aria-haspopup="true">Prestations<span class="fl" aria-hidden="true"></span></a><div class="sous-menu">{SOUS_MENU}</div></div><a href="index.html#zone">Zone</a><a href="index.html#faq">FAQ</a></nav>
    <div class="h-tel">Appelez-nous{tel()}</div>
    <a class="btn" href="{devis_href}">Devis gratuit</a>
  </div>
</header>"""

def pied_site(devis_href):
    return f"""<footer class="pied">
  <div class="wrap">
    <div class="cols">
      <div>
        <a class="marque" href="index.html">{LOGO}{NOM}</a>
        <p class="pied-desc">Paysagiste à Lens, Béthune, Arras et 40 km autour : jardins, terrasses, clôtures et entretien. Devis gratuit, rappel sous 24 h.</p>
        <p class="tel">{tel()}</p>
      </div>
      <div class="pied-presta"><h4>Prestations</h4><ul>{liens_detail()}</ul></div>
      <div class="pc"><h4>Zone</h4><ul><li>Lens, Liévin, Hénin-Beaumont</li><li>Béthune, Bruay-la-Buissière</li><li>Arras, Achicourt, Beaurains</li><li>Carvin, Avion, Lillers</li></ul></div>
      <div><h4>Informations</h4><ul><li class="pc"><a href="{devis_href}">Devis gratuit</a></li><li><a href="mentions-legales.html">Mentions légales</a></li><li><a href="confidentialite.html">Confidentialité</a></li></ul></div>
    </div>
    <div class="bas"><span>Travaux réalisés par des professionnels assurés. Photos d'illustration.</span><span>© {NOM}</span></div>
  </div>
</footer>
<div class="barre" data-barre><a class="btn" href="{devis_href}">Devis gratuit →</a></div>"""

def page_service(q):
    url = f"{BASE}/{q['slug']}.html"
    devis_href = "#devis"
    sv = dict({x["slug"]: x for x in SERVICES}[q["tunnel"]], **q.get("form", {}))
    rep_sv = "\n".join(f'      <button type="button" data-service="{sv["nom"]} — {r}" data-ic="{i}" data-travaux="{i}">{r}</button>' for i, r in sv["reponses"])
    if sv.get("urgent"):
        rep_sv += f'\n      <button type="button" class="urgent" data-service="URGENT — {sv["nom"]} — {sv["urgent"][1]}" data-ic="urgent" data-travaux="urgent">{sv["urgent"][0]}</button>'
    rep_sv += f'\n      <button type="button" data-service="{sv["nom"]}" data-ic="autre">{sv.get("autre", "Autre / je ne sais pas")}</button>'
    focus = q.get("focus", "center")
    par = "".join(f"<p>{x}</p>" for x in q["intro"])
    var = "".join(f"""<article><div class="ph"><img src="photos/{ph}.webp" alt="{t}" width="800" height="600" loading="lazy"{' style="object-position:' + focus + '"' if ph == q['photo'] and q.get('focus') else ''}></div>
  <h3>{t}</h3><p>{d}</p><a href="{devis_href}">Demander un devis gratuit →</a></article>""" for ph, t, d in q["variantes"])
    inclus = "".join(f"<li>{x}</li>" for x in q["inclus"])
    # téléphone : la photo du haut est cachée derrière le formulaire, on la montre ici en petit, avec 2 photos de la galerie
    mini = [q["photo"]] + [ph for ph, _, _ in q["variantes"] if ph != q["photo"]][:2]
    mini = "".join(f'<img src="photos/{ph}.webp" alt="" width="200" height="200" loading="lazy">' for ph in mini)
    mini = f'    <div class="sv-mini" aria-hidden="true">{mini}</div>' if artisan.LOOK == "B" else ""  # version B du test « look »
    conseils = "".join(f'<div class="regle"><h3>{t}</h3><p>{d}</p></div>' for t, d in q["conseils"])
    faq = "\n".join(f"<details name=\"faq\"><summary>{a}</summary><p>{b}</p></details>" for a, b in q["faq"])
    par_slug = {x["slug"]: x for x in PAGES}
    autres = "".join(f'<li><a href="{l}.html">{par_slug[l]["nom"]}</a></li>' for l in q["liens"] if l in par_slug)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": q["nom"], "serviceType": q["nom"], "description": q["desc"], "url": url,
         "provider": ENTREPRISE_LD, "areaServed": [{"@type": "City", "name": v} for v in VILLES_LD]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Prestations", "item": BASE + "/#prestations"},
            {"@type": "ListItem", "position": 3, "name": q["nom"], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in q["faq"]]},
    ]}
    return head(q["title"], q["desc"], f"photos/{q['photo']}.webp", css=CSS_ACCUEIL + CSS_SERVICE, canon=url, ld=ld) + f"""<body>
{entete_site(devis_href)}
<nav class="ariane wrap" aria-label="Fil d'Ariane"><a href="index.html">Accueil</a> › <a href="index.html#prestations">Prestations</a> › <span>{q['nom']}</span></nav>
<main>
<section class="sv-hero" style="background-image:url('photos/{q['photo']}.webp');background-position:{focus}">
  <div class="wrap sv-hero-g">
  <div>
    <p class="kicker">{q['cat']}</p>
    <h1>{q['h1']}</h1>
    <p class="phrase">On vous rappelle : devis et déplacement gratuits sous 24 h.</p>
    <p class="sous">{q['accroche']}</p>
    <div class="act">{tel("btn btn-blanc", TEL_IC + "Appeler le " + TEL_AFF)}</div>
  </div>
    <aside class="carte-devis">
      <h3>Votre devis gratuit</h3>
      <p>Votre projet dans le Pas-de-Calais : on vous rappelle sous 24 h pour en parler.</p>
<form id="devis" data-moteur="devis" data-tel="{TEL_LIEN}" data-service="{q['nom']}" novalidate AB_A>
  <div data-etape="1" hidden>
    <div class="prog" aria-hidden="true"><i></i></div>
    <p class="pas">Étape 1 sur 2 · 30 secondes</p>
    <p class="question">Remplissez le formulaire pour obtenir un prix en 2 minutes</p>
    <div class="choix">
{rep_sv}
    </div>
  </div>
{etape2(sv['exemple'], visible=True, choisi=q['nom'], ex=ex_blocs(sv))}
{CONFIANCE}
</form>
      {tel("tel", "ou appelez le " + TEL_AFF)}
    </aside>
  </div>
</section>

<section class="s">
  <div class="wrap sv-intro">
    <div>
      <p class="kicker">Ce que nous faisons</p>
      <h2 class="t">{q['nom']} : notre façon de travailler</h2>
      <div style="margin-top:22px">{par}</div>
    </div>
  </div>
</section>

<section class="s sable">
  <div class="wrap">
    <p class="kicker">Nos réalisations types</p>
    <h2 class="t">Ce qu'on réalise pour vous</h2>
    <div class="sv-var">{var}</div>
  </div>
</section>

<section class="s sombre">
  <div class="wrap sv-inclus">
    <div><p class="kicker">Ce qui est inclus</p><h2 class="t">Tout est compris, de la visite au nettoyage</h2></div>
    <ul class="garanties">{inclus}</ul>
{mini}
  </div>
</section>

<section class="s">
  <div class="wrap">
    <p class="kicker">Bon à savoir</p>
    <h2 class="t">Nos conseils avant de vous lancer</h2>
    <div class="regles conseils">{conseils}</div>
  </div>
</section>

<section class="s sable" id="faq">
  <div class="wrap faq">
    <div class="gauche">
      <p class="kicker">Questions fréquentes</p>
      <h2 class="t">{q['court']} : vos questions</h2>
      <a class="btn btn-2" href="{devis_href}">Être rappelé gratuitement</a>
    </div>
    <div>
{faq}
    </div>
  </div>
</section>

<section class="s sv-zone">
  <div class="wrap">
    <p class="kicker">Zone d'intervention</p>
    <h2 class="t">{q['nom']} à Lens, Béthune, Arras et alentours</h2>
    <p class="zone-txt">On intervient dans le bassin de Lens (Liévin, Hénin-Beaumont, Avion, Carvin, Harnes), autour de Béthune (Bruay-la-Buissière, Beuvry, Nœux-les-Mines, Lillers) et dans l'Arrageois (Achicourt, Beaurains, Saint-Laurent-Blangy, Vimy). Votre commune n'est pas citée ? Demandez quand même : si vous êtes dans le secteur, on se déplace.</p>
    <div class="sv-autres"><ul>{autres}</ul></div>
  </div>
</section>

<section class="final">
  <img class="fond" src="photos/equipe.webp" alt="" width="1600" height="1000" loading="lazy">
  <div class="wrap">
    <h2>Parlons de votre projet</h2>
    <p>Devis et déplacement gratuits, sans engagement.</p>
    <div class="final-act"><a class="btn" href="{devis_href}">Recevoir mon devis gratuit</a>{tel("btn btn-blanc", TEL_IC + "Appeler le " + TEL_AFF)}</div>
  </div>
</section>
</main>
{pied_site(devis_href)}
</body>
</html>
"""

pages = {"index.html": accueil(), "devis.html": devis(),
         "mentions-legales.html": legal("mentions-legales", "Mentions légales", MENTIONS),
         "confidentialite.html": legal("confidentialite", "Politique de confidentialité", CONFID)}
for s in SERVICES:
    pages[f"devis-{s['slug']}.html"] = tunnel(s)
def ab_prestation(h):
    """Pages de prestations : formulaire ouvert à l'étape 1 (version B du test « etape1-prestations », appliquée à tous le 09/12)."""
    import re as _r
    m = _r.search(r'<form id="devis"[^>]*AB_A>.*?</form>', h, _r.S)
    f = m.group(0).replace(" AB_A>", ">", 1)
    f = _r.sub(r' data-service="[^"]*"( novalidate)', r'\1', f, count=1)
    f = f.replace('<div data-etape="1" hidden>', '<div data-etape="1">', 1).replace('<div data-etape="2">', '<div data-etape="2" hidden>', 1)
    return h.replace(m.group(0), f, 1)


def ab_phrase(h):
    """Test « phrase-etape2 » : A = « c'est presque fini », B = « 30 secondes pour obtenir votre prix » (toutes les pages à formulaire)."""
    if AB_TEST != "phrase-etape2" or PAS_A not in h:
        return h
    h = h.replace(PAS_A, PAS_A.replace('<p class="pas"', '<p class="pas" data-ab="A"', 1) + PAS_B.replace('<p class="pas"', '<p class="pas" data-ab="B"', 1))
    return h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + AB_HEAD.format(t=AB_TEST, pageB='', pageA=''), 1)

for q in PAGES:
    pages[f"{q['slug']}.html"] = ab_prestation(page_service(q))
with open(os.path.join(OUT, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nDisallow: /demandes\nDisallow: /api/\n\nSitemap: {BASE}/sitemap.xml\n")
urls = [BASE + "/"] + [f"{BASE}/{q['slug']}.html" for q in PAGES]
# llms.txt : présentation du site pour les assistants IA (format llmstxt.org)
with open(os.path.join(OUT, "llms.txt"), "w") as f:
    f.write(f"# {NOM}\n\n"
            f"> Paysagiste à Lens, Béthune, Arras et alentours (Pas-de-Calais) : aménagement de jardin, terrasses et allées, "
            f"entretien de jardin, clôtures et portails. Devis et déplacement gratuits, sans engagement, rappel sous 24 h.\n\n"
            f"## Demander un devis\n\n"
            f"- [Formulaire de devis]({BASE}/devis.html): demande en 2 minutes (travaux, nom, téléphone, commune), rappel sous 24 h\n"
            f"- Téléphone : {TEL_AFF}\n\n"
            f"## Prestations\n\n"
            + "".join(f"- [{q['nom']}]({BASE}/{q['slug']}.html): {q['desc']}\n" for q in PAGES)
            + f"\n## Informations\n\n"
            f"- [Accueil]({BASE}/): zone d'intervention, avant/après, questions fréquentes\n"
            f"- [Mentions légales]({BASE}/mentions-legales.html)\n"
            f"- [Confidentialité]({BASE}/confidentialite.html)\n")
with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"  <url><loc>{u}</loc><lastmod>2026-11-21</lastmod></url>\n" for u in urls) + "</urlset>\n")
import re as _re
_PH = os.path.join(OUT, "photos")
def _variantes(nom):
    v = [(f"photos/w/{nom}-{w}.webp", w) for w in (200, 400, 600, 800) if os.path.exists(os.path.join(_PH, "w", f"{nom}-{w}.webp"))]
    return v
def _sizes(w):
    return {"46": "(max-width:480px) 40vw, 46px", "200": "31vw", "600": "(max-width:820px) 46vw, 290px", "800": "(max-width:820px) 92vw, 380px",
            "1200": "(max-width:820px) 92vw, 470px"}.get(w, "(max-width:820px) 92vw, 580px")
def _img(m):
    tag = m.group(0)
    if "srcset=" in tag: return tag
    src = _re.search(r'src="photos/([a-z0-9-]+)\.webp"', tag)
    if not src or src.group(1).startswith("logo"): return tag
    nom = src.group(1); v = _variantes(nom)
    if not v: return tag
    from PIL import Image as _I
    ow = _I.open(os.path.join(_PH, nom + ".webp")).width
    ss = ", ".join(f"{u} {w}w" for u, w in v) + f", photos/{nom}.webp {ow}w"
    w = _re.search(r'width="(\d+)"', tag); w = w.group(1) if w else ""
    prio = ' fetchpriority="low"' if w == "46" else ""
    return tag[:-1] + f' srcset="{ss}" sizes="{_sizes(w)}"{prio}>'
def _fond(m):
    nom = m.group(1); v = dict((w, u) for u, w in _variantes(nom))
    mob = v.get(600) or v.get(800) or f"photos/{nom}.webp"
    return f"--bgm:url('{mob}');background-image:url('photos/{nom}.webp')"
def _preload(m):
    nom = m.group(1); v = dict((w, u) for u, w in _variantes(nom))
    mob = v.get(600) or v.get(800) or f"photos/{nom}.webp"
    return (f'<link rel="preload" as="image" href="{mob}" media="(max-width:820px)" fetchpriority="high">\n'
            f'<link rel="preload" as="image" href="photos/{nom}.webp" media="(min-width:821px)" fetchpriority="high">')
FOND_MOBILE = ("<style>@media(max-width:820px){.bandeau,.sv-hero{background-image:var(--bgm)!important}"
               ".hero{background-image:url('" + (dict((w, u) for u, w in _variantes(HERO)).get(600) or "photos/" + HERO + ".webp") + "')}"
               "}</style>")
TEL_JS = "<script>document.querySelectorAll('input[name=tel]').forEach(function(i){i.addEventListener('input',function(){if(i.selectionStart!==i.value.length)return;var v=i.value,d=v.replace(/\\D/g,''),f;if(/^\\s*\\+/.test(v)){if(d.indexOf('33')!==0)return;var r=d.slice(2).replace(/^0/,'');f='+33'+(r?' '+r.charAt(0):'')+(r.length>1?' '+r.slice(1,9).replace(/(\\d{2})(?=\\d)/g,'$1 '):'');}else if(d.charAt(0)==='0'){f=d.slice(0,10).replace(/(\\d{2})(?=\\d)/g,'$1 ');}else if(d){f=d.charAt(0)+(d.length>1?' '+d.slice(1,9).replace(/(\\d{2})(?=\\d)/g,'$1 '):'');}else return;if(f!==v)i.value=f;});});document.addEventListener('submit',function(e){var i=e.target.querySelector&&e.target.querySelector('input[name=tel]');if(i){var v=i.value,d=v.replace(/\\D/g,''),r=null;if(/^\\s*\\+/.test(v)){if(d.indexOf('33')===0)r=d.slice(2).replace(/^0/,'');}else if(d.length===10&&d.charAt(0)==='0')r=d.slice(1);else if(d.length===9&&d.charAt(0)!=='0')r=d;if(r&&r.length===9)i.value='+33 '+r.charAt(0)+' '+r.slice(1).replace(/(\\d{2})(?=\\d)/g,'$1 ');}},true);</script>"
# WhatsApp dans l'en-tête (ordinateur), suivi comme un clic sur le numéro (Telegram + /demandes)
WA_NUM = "33756951325"
WA_LIEN = "https://wa.me/" + WA_NUM + "?text=" + "Bonjour%2C%20je%20souhaite%20un%20devis%20pour%20des%20travaux%20de%20jardin."
WA_BTN = ('<a class="h-wa" href="' + WA_LIEN + '" target="_blank" rel="noopener" aria-label="Nous écrire sur WhatsApp">'
          '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>WhatsApp</a>')
WA_JS = ("<script>document.addEventListener('click',function(e){var a=e.target&&e.target.closest&&e.target.closest('a.h-wa');if(!a)return;"
         "var s='';try{s=sessionStorage.getItem('suivi-src')||''}catch(x){}"
         "var d=JSON.stringify({page:location.pathname,numero:'+" + WA_NUM + "',appareil:/Mobi|Android|iPhone|iPad/i.test(navigator.userAgent)?'mobile':'ordinateur',source:('WhatsApp '+s).trim().slice(0,30)});"
         "try{if(!(navigator.sendBeacon&&navigator.sendBeacon('/api/appel',new Blob([d],{type:'application/json'}))))fetch('/api/appel',{method:'POST',headers:{'Content-Type':'application/json'},body:d,keepalive:true})}catch(x){}},true)</script>")
# Sous-titre de l'accueil adapté à l'annonce cliquée (?travaux=…), comme le titre
SOUS_TRAVAUX = {
    "cloture-portail": "Clôture rigide, brise-vue, portail : poteaux scellés au béton, ancienne clôture démontée et évacuée. Décrivez votre projet en deux clics.",
    "terrasse-allee": "Terrasse, allée, cour, muret : une base solide et des finitions nettes. Décrivez votre projet en deux clics.",
    "entretien-jardin": "Élagage, abattage et démontage d'arbres, taille de haies, débroussaillage : en sécurité, bois broyé ou évacué. Décrivez vos travaux en deux clics.",
    "amenagement-jardin": "Création de jardin, gazon, haies, plantations : on vous conseille sur place. Décrivez votre projet en deux clics.",
}
DETAIL_JS = "<script>if(matchMedia('(max-width:820px)').matches){var d=document.getElementById('detail-presta');if(d)d.open=false}</script>"
SOUS_JS = ("<script>(function(){try{var t=new URLSearchParams(location.search).get('travaux'),m="
           + json.dumps(SOUS_TRAVAUX, ensure_ascii=False)
           + ",e=document.getElementById('sous-hero');if(e&&t&&m[t])e.textContent=m[t];}catch(x){}})()</script>")
# Sur ordinateur, WhatsApp ne s'ouvre pas toujours : fenêtre avec QR code (à scanner avec le téléphone) + WhatsApp Web
WA_TEXTE = "Bonjour%2C%20je%20souhaite%20un%20devis%20pour%20des%20travaux%20de%20jardin."
WA_MODALE = ('<div class="wa-modale" id="wa-modale" hidden role="dialog" aria-modal="true" aria-labelledby="wa-titre">'
  '<div class="wa-boite"><button type="button" class="wa-fermer" aria-label="Fermer">×</button>'
  '<h3 id="wa-titre">Écrivez-nous sur WhatsApp</h3>'
  '<img src="photos/whatsapp-qr.svg" alt="QR code WhatsApp" width="210" height="210">'
  '<p>Scannez ce code avec l\'appareil photo de votre téléphone : la conversation s\'ouvre directement.</p>'
  '<a class="btn wa-web" href="https://web.whatsapp.com/send?phone=' + WA_NUM + '&amp;text=' + WA_TEXTE + '" target="_blank" rel="noopener">Ouvrir WhatsApp Web</a>'
  '<p class="wa-num">Ou depuis votre téléphone : <b>' + TEL_AFF + '</b></p></div></div>')
WA_MODALE_JS = ("<script>(function(){var m=document.getElementById('wa-modale');if(!m)return;"
  "function fermer(){m.hidden=true;}"
  "document.addEventListener('click',function(e){var a=e.target&&e.target.closest&&e.target.closest('a.h-wa');"
  "if(a&&matchMedia('(hover:hover) and (pointer:fine)').matches){e.preventDefault();m.hidden=false;return;}"
  "if(e.target===m||(e.target.closest&&e.target.closest('.wa-fermer')))fermer();});"
  "document.addEventListener('keydown',function(e){if(e.key==='Escape')fermer();});})()</script>")
# Section Zone : carte dessinée (ordinateur) + vérificateur de commune (40 km de Lens, Béthune ou Arras)
VERIF_JS = ("<script>(function(){var f=document.getElementById('verif-form'),o=document.getElementById('verif-res');if(!f)return;"
 "var V=[['Lens',50.4329,2.8317],['Béthune',50.5303,2.6408],['Arras',50.291,2.7775]];"
 "var L={lens:[50.4329,2.8317,'Lens'],bethune:[50.5303,2.6408,'Béthune'],arras:[50.291,2.7775,'Arras'],lievin:[50.42,2.78,'Liévin'],'henin-beaumont':[50.421,2.95,'Hénin-Beaumont'],'bruay-la-buissiere':[50.483,2.55,'Bruay-la-Buissière'],carvin:[50.492,2.958,'Carvin'],avion:[50.41,2.833,'Avion'],'bully-les-mines':[50.443,2.727,'Bully-les-Mines'],harnes:[50.446,2.905,'Harnes'],'noeux-les-mines':[50.48,2.665,'Nœux-les-Mines'],lillers:[50.562,2.482,'Lillers'],beuvry:[50.52,2.68,'Beuvry'],mericourt:[50.402,2.866,'Méricourt'],achicourt:[50.274,2.757,'Achicourt'],beaurains:[50.266,2.793,'Beaurains'],'saint-laurent-blangy':[50.295,2.808,'Saint-Laurent-Blangy'],vimy:[50.372,2.811,'Vimy']};"
 "function n(t){return t.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/œ/g,'oe').replace(/[^a-z]+/g,'-').replace(/^-|-$/g,'');}"
 "function d(a,b,c,e){var r=Math.PI/180,x=Math.sin((c-a)*r/2),y=Math.sin((e-b)*r/2);return 12742*Math.asin(Math.sqrt(x*x+Math.cos(a*r)*Math.cos(c*r)*y*y));}"
 "var T='" + TEL_LIEN + "',TA='" + TEL_AFF + "';"
 "function aff(cls,html){o.className='verif-res '+cls;o.innerHTML=html;o.hidden=false;}"
 "function res(nom,la,lo){var m=null;V.forEach(function(v){var k=d(la,lo,v[1],v[2]);if(!m||k<m[1])m=[v[0],k];});var km=Math.round(m[1]);"
 "if(m[1]<=40)aff('ok','<b>✓ Oui, on intervient à '+nom+'</b> (environ '+km+' km de '+m[0]+').<a class=\"btn\" href=\"devis.html\">Recevoir mon devis gratuit</a>');"
 "else aff('loin','<b>'+nom+' est à environ '+km+' km de '+m[0]+'</b> : un peu loin, mais appelez-nous, on regarde ensemble.<a class=\"btn\" href=\"tel:'+T+'\">Appeler le '+TA+'</a>');}"
 "function inconnu(q){aff('loin','<b>On n\\'a pas trouvé « '+q.replace(/[<>&\"]/g,'')+' ».</b> Vérifiez l\\'orthographe, ou appelez-nous : on vous répond tout de suite.<a class=\"btn\" href=\"tel:'+T+'\">Appeler le '+TA+'</a>');}"
 "f.addEventListener('submit',function(e){e.preventDefault();var q=document.getElementById('v-commune').value.trim();if(q.length<2)return;"
 "var l=L[n(q)];aff('wait','Recherche…');var ok=false,t=setTimeout(function(){if(!ok){ok=true;l?res(l[2],l[0],l[1]):inconnu(q);}},4000);"
 "fetch('https://geo.api.gouv.fr/communes?nom='+encodeURIComponent(q)+'&fields=nom,centre,codeDepartement&boost=population&limit=8')"
 ".then(function(r){return r.json();}).then(function(a){if(ok)return;ok=true;clearTimeout(t);"
 "var c=(a||[]).filter(function(x){return x.centre&&(x.codeDepartement==='62'||x.codeDepartement==='59');})[0]||(a||[]).filter(function(x){return x.centre;})[0];"
 "if(c)res(c.nom,c.centre.coordinates[1],c.centre.coordinates[0]);else if(l)res(l[2],l[0],l[1]);else inconnu(q);})"
 ".catch(function(){if(ok)return;ok=true;clearTimeout(t);l?res(l[2],l[0],l[1]):inconnu(q);});});})()</script>")
def optim(h):
    if '<details class="detail" open>' in h:
        h = h.replace('<details class="detail" open>', '<details class="detail" open id="detail-presta">').replace('id="detail-presta">', 'id="detail-presta">', 1)
        h = h.replace('</details>\n    </div>\n  </div>\n</section>', '</details>' + DETAIL_JS + '\n    </div>\n  </div>\n</section>', 1)
    if 'id="verif-form"' in h:
        h = h.replace("</body>", VERIF_JS + "\n</body>", 1)
    h = _re.sub(r"(>[^<]*?)24 h", lambda m: m.group(1) + "24\u00a0h", h)
    h = h.replace(">Aménagement, plantations<", ">Aménage&shy;ment, plantations<")
    if 'id="sous-hero"' in h:
        h = h.replace('id="sous-hero">', 'id="sous-hero">', 1)
        h = _re.sub(r'(<p class="sous pc" id="sous-hero">.*?</p>)', lambda m: m.group(1) + SOUS_JS, h, count=1, flags=_re.S)
    if '<header class="top">' in h:
        h = _re.sub(r'(<header class="top">.*?<a class="btn" href="[^"]*">Devis gratuit</a>)', lambda m: m.group(1) + WA_BTN, h, count=1, flags=_re.S)
        h = h.replace("</body>", WA_MODALE + WA_JS + WA_MODALE_JS + "\n</body>", 1)
    # Liens internes vers l'accueil : "/" (et non index.html, dont la canonical pointe vers "/")
    h = h.replace('href="index.html#', 'href="/#').replace('href="index.html"', 'href="/"')
    # Navigation agentique (WebMCP) : formulaires décrits pour les assistants IA
    h = h.replace('data-moteur="rappel"', 'data-moteur="rappel" toolname="demander_rappel" tooldescription="Être rappelé gratuitement par Allô Paysagiste Artois pour un projet de jardin dans le Pas-de-Calais (prénom et téléphone)."')
    h = h.replace('data-moteur="devis"', 'data-moteur="devis" toolname="demander_devis" tooldescription="Demander un devis gratuit et sans engagement pour des travaux de jardin à Lens, Béthune, Arras et alentours : nom, téléphone, commune et description du chantier."')
    for nom, d in [("nom", "Nom de la personne"), ("tel", "Numéro de téléphone français, par exemple 06 12 34 56 78"),
                   ("commune", "Commune où se trouve le chantier"), ("description", "Description du chantier et délais souhaités (facultatif)")]:
        h = _re.sub(r'(<(?:input|textarea) [^>]*name="' + nom + r'")', r'\1 toolparamdescription="' + d + '"', h)
    h = h.replace('<div class="barre" data-barre><a class="btn"', '<div class="barre" data-barre>' + tel("btn btn-appel", TEL_IC + "Appeler") + '<a class="btn"')
    if 'name="tel"' in h:
        h = h.replace("</body>", TEL_JS + "\n</body>", 1)
    h = h.replace(">Débroussaillage, évacuation</button>", ">Débrous&shy;saillage, évacuation</button>")
    h = _re.sub(r"<img [^>]*>", _img, h)
    h = _re.sub(r"background-image:url\('photos/([a-z0-9-]+)\.webp'\)", _fond, h)
    h = _re.sub(r'<link rel="preload" as="image" href="photos/([a-z0-9-]+)\.webp" fetchpriority="high">', _preload, h)
    return h.replace("</head>", FOND_MOBILE + "\n</head>", 1)
for n, h in pages.items():
    h = ab_phrase(optim(artisan.appliquer(n, h)))
    h = "\n".join(l for l in h.split("\n") if l.strip() != "")  # retire les lignes vides
    with open(os.path.join(OUT, n), "w", encoding="utf-8") as f:
        f.write(h + "\n")
    print(n, len(h))

# Test A/B « look » : ce passage (version B, par défaut) fabrique aussi la version A (LOOK=A, dans un dossier à part),
# puis met A sous le nom normal de chaque page et B sous <page>-b.html.
if AB_TEST == "look" and "LOOK" not in os.environ:
    import subprocess, tempfile, shutil, re as _re
    NOMS_B = {"index.html": "accueil-b.html", **{f"{q['slug']}.html": f"{q['slug']}-b.html" for q in PAGES}}
    def _liens_b(h):  # dans les pages B, les liens vers les autres pages du test restent en B (pas d'aller-retour)
        h = _re.sub(r'href="/(?=["#])', 'href="accueil-b.html', h)
        return _re.sub(r'href="([a-z0-9-]+\.html)(?=["#])', lambda m: f'href="{NOMS_B.get(m.group(1), m.group(1))}', h)
    def _tete(h, **k):
        return h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + AB_HEAD.format(t=AB_TEST, **k), 1)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, "-I", os.path.abspath(__file__), tmp], check=True, stdout=subprocess.DEVNULL,
                       env=dict(os.environ, LOOK="A"))
        for n, nb in NOMS_B.items():
            b = open(os.path.join(OUT, n), encoding="utf-8").read()
            a = open(os.path.join(tmp, n), encoding="utf-8").read()
            b = _tete(_liens_b(b), pageB="", pageA=("./" if n == "index.html" else n)).replace(
                '<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">', 1)
            with open(os.path.join(OUT, nb), "w", encoding="utf-8") as f:
                f.write(b)
            with open(os.path.join(OUT, n), "w", encoding="utf-8") as f:
                f.write(_tete(a, pageB=nb, pageA=""))
        for n in os.listdir(tmp):  # pages hors test (formulaires devis-*, mentions…) : version A
            if n.endswith(".html") and n not in NOMS_B:
                shutil.copy(os.path.join(tmp, n), os.path.join(OUT, n))
    print("test look : A =", len(NOMS_B), "pages, B =", ", ".join(NOMS_B.values()))
