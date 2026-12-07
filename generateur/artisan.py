# -*- coding: utf-8 -*-
"""Artisan qui réalise les travaux (Reyes élagage) : note Google, avis, bloc entreprise.

Désactivé par défaut. Activation (après l'autorisation signée) :  ARTISAN=1 python3 -I generateur/gen_site.py site-paysagiste-artois
Règles du pack : avis mot pour mot (prénom + initiale), attribués à l'entreprise par son nom, lien vers la fiche,
« sélection » écrit en clair ; jamais « artisan partenaire », « mise en relation » ni « réseau » côté visiteur.
"""
import html, os, re

ACTIF = os.environ.get("ARTISAN") == "1"

NOM = "Reyes élagage"
VILLE = "Lens"
NOTE, NB, RELEVE = None, None, "décembre 2026"  # à remplir quand on a la note Google (ex. "4,9", 37)
FICHE = "https://www.google.com/maps?cid=4250217460974700339"
POINTS = [
    ("Depuis 2009", "Entreprise de Lens, créée en 2009 : élagage, abattage et entretien."),
    ("Élagage à la nacelle", "Le bon outil pour les arbres hauts, sans abîmer le jardin."),
    ("Abattage en démontage", "Arbre découpé par morceaux, même tout près d'une maison."),
]
# Vraies photos de Reyes élagage (photos/*-reyes-elagage.webp) : texte alternatif = ce que montre la photo
PH = {
    "elagage-sapin-nacelle-reyes-elagage": "Élagage d'un grand sapin depuis la nacelle",
    "elagage-chene-carvin-avant-apres-reyes-elagage": "Élagage d'un chêne à Carvin : avant et après",
    "abattage-sapin-jardin-avant-apres-reyes-elagage": "Abattage d'un grand sapin près d'une maison : avant et après",
    "abattage-saule-pleureur-avant-apres-reyes-elagage": "Abattage d'un saule pleureur dans un jardin : avant et après",
    "elagage-alignement-peupliers-avant-apres-reyes-elagage": "Élagage d'un alignement de peupliers le long d'une allée : avant et après",
    "taille-haie-arbustes-avant-apres-reyes-elagage": "Taille de haie et d'arbustes : avant et après",
    "dessouchage-rogneuse-souche-reyes-elagage": "Dessouchage à la rogneuse de souche",
    "remise-en-etat-cour-avant-apres-reyes-elagage": "Cour envahie par les herbes remise en état : avant et après",
    "pose-gazon-rouleau-sallaumines-avant-apres-reyes-elagage": "Pose de 100 m² de gazon en rouleau à Sallaumines : avant et après",
    "arrachage-thuya-devant-maison-avant-apres-reyes-elagage": "Thuya arraché devant une maison, souche retirée : avant et après",
    "abattage-sapin-bleu-avant-apres-reyes-elagage": "Abattage d'un sapin bleu dans un jardin de ville : avant et après",
    "taille-arbres-tetard-avant-apres-reyes-elagage": "Taille d'arbres en têtard dans un jardin : avant et après",
}
PHOTOS = ["elagage-sapin-nacelle-reyes-elagage", "elagage-chene-carvin-avant-apres-reyes-elagage",
          "abattage-sapin-jardin-avant-apres-reyes-elagage", "abattage-saule-pleureur-avant-apres-reyes-elagage",
          "elagage-alignement-peupliers-avant-apres-reyes-elagage", "dessouchage-rogneuse-souche-reyes-elagage",
          "taille-haie-arbustes-avant-apres-reyes-elagage", "pose-gazon-rouleau-sallaumines-avant-apres-reyes-elagage"]
PHOTOS_PAGE = {
    "elagage-abattage.html": ["elagage-sapin-nacelle-reyes-elagage", "elagage-chene-carvin-avant-apres-reyes-elagage",
                              "abattage-sapin-jardin-avant-apres-reyes-elagage", "abattage-saule-pleureur-avant-apres-reyes-elagage",
                              "elagage-alignement-peupliers-avant-apres-reyes-elagage", "abattage-sapin-bleu-avant-apres-reyes-elagage",
                              "taille-arbres-tetard-avant-apres-reyes-elagage", "dessouchage-rogneuse-souche-reyes-elagage",
                              "arrachage-thuya-devant-maison-avant-apres-reyes-elagage"],
    "entretien-jardin.html": ["taille-haie-arbustes-avant-apres-reyes-elagage", "remise-en-etat-cour-avant-apres-reyes-elagage",
                              "elagage-sapin-nacelle-reyes-elagage"],
    "plantations-massifs-haies.html": ["taille-haie-arbustes-avant-apres-reyes-elagage", "arrachage-thuya-devant-maison-avant-apres-reyes-elagage"],
    "gazon-engazonnement.html": ["pose-gazon-rouleau-sallaumines-avant-apres-reyes-elagage"],
}
LOGO = "logo-reyes-elagage"

AVIS = {}  # à remplir avec les avis Google de Reyes élagage (prénom + initiale -> texte mot pour mot)
ACCUEIL = []
PAR_PAGE = {p: [] for p in PHOTOS_PAGE}  # pages où Reyes élagage réalise vraiment les travaux
TUNNELS = {"devis-cloture-portail.html", "devis-entretien-jardin.html"}

E = lambda s: html.escape(s, quote=True)
G = ('<svg class="g" viewBox="0 0 48 48" width="18" height="18" aria-hidden="true">'
     '<path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/>'
     '<path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/>'
     '<path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/>'
     '<path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>')
CARROUSEL_JS = ("<script>document.querySelectorAll('[data-carrousel]').forEach(function(c){var l=c.querySelector('.piste');"
                "c.querySelectorAll('[data-dir]').forEach(function(b){b.addEventListener('click',function(){"
                "var w=l.firstElementChild.offsetWidth+16;l.scrollBy({left:+b.dataset.dir*w,behavior:'smooth'});});});});</script>")


def etoiles(cls="et"):
    return f'<span class="{cls}" aria-hidden="true">★★★★★</span>'


def pastille(lien):
    if not NOTE:
        return ""
    t = f'{G}{etoiles()}<b>{NOTE}/5</b> · {NB} avis Google'
    if lien:
        return f'<a class="pastille" href="#avis" aria-label="Note Google de {NOM} : {NOTE} sur 5, {NB} avis">{t}</a>'
    return f'<p class="pastille" aria-label="Note Google de {NOM} : {NOTE} sur 5, {NB} avis">{t}</p>'


def carte(cle, cls=""):
    nom, txt = AVIS[cle]
    return (f'<figure class="avis-c{cls}"><figcaption><span class="ini" aria-hidden="true">{E(nom[0])}</span>'
            f'<b>{E(nom)}</b>{etoiles()}{G}</figcaption><blockquote>{E(re.sub(r"\s+", " ", txt).strip())}</blockquote></figure>')


def section(cles, accueil):
    cartes = "".join(carte(c) for c in cles)
    fleches = (f'<div class="avis-fl{" peu" if len(cles) <= 3 else ""}"><button type="button" data-dir="-1" aria-label="Avis précédents">←</button>'
               '<button type="button" data-dir="1" aria-label="Avis suivants">→</button></div>') if len(cles) > 1 else ""
    return f"""<section class="s avis" id="avis">
  <div class="wrap avis-g">
    <div class="avis-tete">
      <p class="kicker">{G} Avis Google</p>
      <h2 class="t">Ce que disent ses clients</h2>
      <p class="avis-note">{NOTE}<small>/5</small></p>
      {etoiles("et et-gros")}
      <p class="avis-nb">{NB} avis Google · note relevée en {RELEVE}</p>
      <p class="avis-qui">Les avis Google de <b>{NOM}</b>, à {VILLE} : l'entreprise qui intervient chez vous.</p>
    </div>
    <div class="avis-car" data-carrousel><div class="avis-liste piste">{cartes}</div>{fleches}</div>
    <p class="avis-mention">Sélection d'avis publiés sur Google par les clients de {NOM}. Ils ne sont ni rédigés ni modifiés par nous ; retrouvez-les tous sur <a href="{FICHE}" target="_blank" rel="noopener">sa fiche Google</a>.</p>
  </div>
</section>
"""


def fleches(n, peu):
    if n < 2:
        return ""
    return (f'<div class="avis-fl{" peu" if n <= peu else ""}"><button type="button" data-dir="-1" aria-label="Précédent">←</button>'
            '<button type="button" data-dir="1" aria-label="Suivant">→</button></div>')


ENTIER = ' class="entier"'


def galerie(photos):
    if not photos:
        return ""
    figs = "".join(f'<figure><img{ENTIER if "avant-apres" in p else ""} src="photos/{p}.webp" alt="{E(PH[p] + ' – ' + NOM + ', ' + VILLE + ' (Pas-de-Calais)')}" width="800" height="1000" loading="lazy">'
                   f'<figcaption>Chantier réalisé par {NOM}</figcaption></figure>' for p in photos)
    return f'<div class="gal" data-carrousel><div class="gal-piste piste">{figs}</div>{fleches(len(photos), 4)}</div>'


def section_photos(photos):
    return f"""<section class="s chantiers">
  <div class="wrap">
    <p class="kicker">En images</p>
    <h2 class="t">Des chantiers réalisés par {NOM}</h2>
    {galerie(photos)}
  </div>
</section>
"""


def pastille_bloc():
    if not NOTE:
        return ""
    lien = ' href="#avis"' if AVIS else f' href="{FICHE}" target="_blank" rel="noopener"'
    return f'<a class="pastille pastille-clair"{lien}>{G}{etoiles()}<b>{NOTE}/5</b> · {NB} avis Google</a>'


def bloc_entreprise():
    pts = "".join(f"<li><b>{E(t)}</b><span>{E(d)}</span></li>" for t, d in POINTS)
    marque = (f'<img class="ent-logo" src="photos/{LOGO}.webp" alt="Logo {NOM}" width="120" height="120">' if LOGO
              else f'<span class="ent-mono" aria-hidden="true">AG</span>')
    visu = galerie(PHOTOS)
    return f"""<section class="s entreprise">
  <div class="wrap">
    <div class="ent-tete">{marque}<div><p class="kicker">L'entreprise qui intervient chez vous</p>
      <h2 class="t">{NOM}, à {VILLE}</h2>
      {pastille_bloc()}</div></div>
    <ul class="ent-points">{pts}</ul>
    {visu}
  </div>
</section>
"""


CSS = """
.pastille{display:inline-flex;align-items:center;gap:8px;margin:0 0 14px;padding:7px 14px;border-radius:999px;background:rgba(255,255,255,.94);color:#1f2420;font-size:15px;line-height:1.2;text-decoration:none;box-shadow:0 6px 18px -8px rgba(0,0,0,.35)}
.pastille b{font-weight:700}
.pastille-clair{background:#fff;border:1px solid #E7E2D6;box-shadow:none;margin-top:6px}
.et{color:#E0A100;letter-spacing:1px;font-size:15px}
a.pastille:hover{background:#fff}
.avis{background:#fff;border-top:1px solid #E7E2D6;border-bottom:1px solid #E7E2D6}
.avis-g{display:grid;grid-template-columns:minmax(260px,330px) 1fr;gap:28px 48px;align-items:start}
.avis-note{font:800 64px/1 "Bricolage Grotesque",sans-serif;letter-spacing:-.03em;color:var(--sauge-n);margin:6px 0 4px}
.avis-note small{font-size:24px;color:var(--gris);font-weight:600}
.et-gros{font-size:26px}
.avis-nb{margin:6px 0 12px;color:var(--gris);font-size:15px}
.avis-qui{margin:0 0 14px}
.avis-lien{font-weight:600;color:var(--brique)}
.avis-car{min-width:0}
.avis-liste{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding:0;padding:2px 2px 6px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.avis-liste::-webkit-scrollbar{display:none}
.avis-liste>.avis-c{flex:0 0 calc((100% - 32px)/3);scroll-snap-align:start}
.avis-fl{display:flex;gap:10px;justify-content:flex-end;margin-top:12px}
.avis-fl button{width:44px;height:44px;border-radius:50%;border:1.5px solid #D9D3C4;background:#fff;color:var(--sauge-n);font-size:18px;cursor:pointer;transition:background .3s ease}
.avis-fl button:hover{background:#F2F6F1}
.avis-fl.peu{display:none}
.g{flex:none;vertical-align:-3px}
.kicker .g{width:16px;height:16px;margin-right:4px}
.avis-c figcaption .g{grid-column:3;grid-row:1/3;align-self:center}
.avis-c{margin:0;padding:18px;border:1px solid #E7E2D6;border-radius:14px;background:#FCFBF8;display:flex;flex-direction:column;gap:10px}
.avis-c figcaption{display:grid;grid-template-columns:38px 1fr auto;column-gap:10px;align-items:center}
.avis-c .ini{grid-row:span 2;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:var(--sauge);color:#fff;font-weight:700}
.avis-c figcaption .et{font-size:13px;line-height:1}
.avis-c blockquote{margin:0;font-size:15.5px;line-height:1.55;color:#33382F}
.avis-mention{grid-column:1/-1;margin:4px 0 0;font-size:13.5px;color:var(--gris)}
.avis-liste.deux>.avis-c{flex-basis:calc((100% - 16px)/2)}
.avis-liste.un>.avis-c{flex-basis:100%;max-width:640px}
.entreprise .ent-tete{display:flex;align-items:center;gap:22px;margin-bottom:24px}
.ent-mono{flex:none;width:96px;height:96px;border-radius:24px;display:grid;place-items:center;background:var(--sauge-n);color:#fff;font:800 34px "Bricolage Grotesque",sans-serif}
.ent-logo{flex:none;width:96px;height:96px;object-fit:contain;border-radius:18px;background:#fff}
.ent-points{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.ent-points li{padding:18px 20px;border-radius:14px;background:#fff;border:1px solid #E7E2D6;display:flex;flex-direction:column;gap:6px}
.ent-points b{font-size:18px;color:var(--sauge-n)}
.gal{margin-top:22px;min-width:0}
.gal-piste{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.gal-piste::-webkit-scrollbar{display:none}
.gal-piste figure{margin:0;flex:0 0 calc((100% - 48px)/4);scroll-snap-align:start}
.gal-piste img{width:100%;aspect-ratio:4/5;height:auto;object-fit:cover;border-radius:14px;display:block;background:#E7E2D6}
.gal-piste figcaption{font-size:13.5px;color:var(--gris);margin-top:6px}
.chantiers .gal{margin-top:10px}
.gal-piste img.entier{object-fit:contain;background:#fff}
@media(max-width:820px){.avis-fl.peu{display:flex}.avis-g{grid-template-columns:1fr}.avis-liste>.avis-c,.avis-liste.deux>.avis-c{flex-basis:86%}.avis-liste.un>.avis-c{flex-basis:100%}
.ent-points{grid-template-columns:1fr}.gal-piste figure{flex-basis:72%}.entreprise .ent-tete{flex-direction:column;align-items:flex-start}
.ent-points li{padding:14px 16px}.entreprise .ent-tete{gap:14px}.ent-mono,.ent-logo{width:72px;height:72px;font-size:26px}
.avis-note{font-size:52px}.pastille{font-size:14px}}
"""


def appliquer(nom, h):
    """Ajoute pastille, avis et bloc entreprise à une page déjà générée (si ACTIF)."""
    if not ACTIF:
        return h
    if nom == "index.html":
        h = h.replace('<h1><span data-titre-travaux>', pastille(True) + '\n      <h1><span data-titre-travaux>', 1)
        # le bloc « équipe » (présentation) est remplacé par le bloc entreprise
        h = re.sub(r'<section class="s">\s*<div class="wrap pres">.*?</section>\n', lambda m: bloc_entreprise(), h, count=1, flags=re.S)
        if ACCUEIL:
            h = re.sub(r'(<section class="s sable" id="prestations">.*?</section>\n)', lambda m: m.group(1) + section(ACCUEIL, True), h, count=1, flags=re.S)
    elif nom in PAR_PAGE:
        cles = PAR_PAGE[nom]
        if nom == "entretien-jardin.html":  # photo d'illustration pour la tonte (pas un chantier de l'artisan)
            h = h.replace('src="photos/apres-entretien-jardin.webp" alt="Pelouse et haie impeccables"',
                          'src="photos/tonte-pelouse-tondeuse.webp" alt="Tonte de la pelouse à la tondeuse"', 1)
            h = h.replace("<h3>Pelouse et haie impeccables</h3>", "<h3>Tonte de la pelouse</h3>", 1)
        h = re.sub(r'(<section class="sv-hero"[^>]*>\s*<div class="wrap sv-hero-g">\s*<div>\s*<p class="kicker">[^<]*</p>)',
                   lambda m: m.group(1) + "\n    " + pastille(True), h, count=1)
        sec = "" if not cles else section(cles, False).replace('class="avis-liste piste"', 'class="avis-liste piste' + {1: ' un', 2: ' deux'}.get(len(cles), '') + '"')
        sec = section_photos(PHOTOS_PAGE.get(nom, [])) + sec if PHOTOS_PAGE.get(nom) else sec
        h = h.replace('<section class="s sable" id="faq">', sec + '<section class="s sable" id="faq">', 1)
    elif nom == "mentions-legales.html":
        return h.replace("<h2>Hébergement</h2>", f"<p>Les travaux d'élagage, d'abattage, de dessouchage, de taille de haies, de débroussaillage et de pose de gazon sont réalisés par <b>{NOM}</b> (Manolo Reyes, entrepreneur individuel, SIRET 511 517 419 00012, 17 bis place Jean Jaurès, 62300 Lens).</p>\n\n<h2>Hébergement</h2>", 1)
    elif nom in TUNNELS:
        h = re.sub(r'(<div class="bandeau"[^>]*>\s*<div class="wrap">)', lambda m: m.group(1) + "\n    " + pastille(False), h, count=1)
    else:
        return h
    if 'data-carrousel' in h:
        h = h.replace("</body>", CARROUSEL_JS + "\n</body>", 1)
    return h.replace("</style>", CSS + "</style>", 1)
