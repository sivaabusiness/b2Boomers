# -*- coding: utf-8 -*-
"""Artisan qui réalise les travaux (ArboGrimp) : note Google, avis, bloc entreprise.

Désactivé par défaut. Activation (après l'autorisation signée) :  ARTISAN=1 python3 -I generateur/gen_site.py site-paysagiste-artois
Règles du pack : avis mot pour mot (prénom + initiale), attribués à l'entreprise par son nom, lien vers la fiche,
« sélection » écrit en clair ; jamais « artisan partenaire », « mise en relation » ni « réseau » côté visiteur.
"""
import html, os, re

ACTIF = os.environ.get("ARTISAN") == "1"

NOM = "ArboGrimp"
VILLE = "Béthune"
NOTE, NB, RELEVE = "4,9", 125, "décembre 2026"
FICHE = "https://www.google.com/maps?cid=18081145178400616216"
POINTS = [
    ("Depuis 2011", "Élagage et entretien d'arbres dans le Nord-Pas-de-Calais."),
    ("Entreprise familiale", "Basée à Béthune, le patron suit ses chantiers."),
    ("La sécurité avant tout", "Abattage par démontage, même près d'une maison ou en accès difficile."),
]
PHOTOS = []  # [("artisan-1", "Légende")] : vraies photos d'ArboGrimp, à déposer dans photos/ (en .webp)
LOGO = None  # "logo-arbogrimp" quand on l'a

AVIS = {  # prénom + initiale -> texte mot pour mot (espaces multiples réduits)
    "philippe": ("Philippe", "Je recommande la société arbo grimp à 100% ,pour un travail bien fait. Pour l abattages des deux peupliers de plus de 30 mètres  et 1.30 m de diamètre, avec les racines dans l eau ,et à moins de 20 mètres d une ligne haut tension,  et merci à leur grimpeur qui a fait un excellent travail."),
    "stephanie": ("Stéphanie P.", "Abattage d’une haie . Réponse rapide à la demande de devis, intervention proposée dans les 10 j suivants. Travail sérieux, équipe sympathique. Gérant à l’écoute, disponible. Ils sont réintervenus une deuxième fois pour me satisfaire sans supplément. Je recommande cette entreprise."),
    "nathalie": ("Nathalie C.", "Nous avons fait appel Arbogrimp pour l'abattage d'un cèdre dans notre jardin , le patron et son équipe sont très professionnels , le travail est fait minutieusement. Nous recommandons vraiment cette équipe, le patron connaît vraiment bien son métier et il nous explique chaque étape de l'avancement."),
    "marie": ("Marie B.", "Nous avons appelé cette entreprise pour enlever notre haie de tuyas et mettre des clôtures avec occultants. Le travail a été réalisé avec soin et serieux, je recommande."),
    "celine": ("Céline B.", "Entreprise sérieuse, professionnelle, à l’écoute et très ponctuelle! Nous avons fait faire le terrassement de notre jardin et la pose de rouleaux de gazon. Travail soigné avec de bons conseils! Je recommande vivement!"),
    "klothilde": ("Klothilde B.", "J'ai fais appel à la société arbogrimp pour l'abbatage d'une haie. J'ai été très satisfaite car le patron était à l'écoute et m'a bien conseillé. Il m'a bien expliqué la façon de procéder, avec une équipe professionnelle et dynamique ! Chantier suivi par le patron. Je recommande ! Société très compétente !"),
    "seb": ("Seb B.", "J'ai fait appel à la société arbogrimp j'avais le projet de faire abattre ma haie de laurier et de faire posé une clôture rigide le commercial de la société ma convaincu je lui et fait confiance et je suis ravie je recommande cette société personne très agréable et très professionnel"),
    "murielle": ("Murielle V.", "Intervenu fin juillet pour la taille de haies, très bon travail, soigné, bien débarrasser après travaux et personnel très sympathique qui répond à nos demandes. Je recommande cette société"),
    "bernard": ("Bernard B.", "Intervention rapide. équipe ponctuelle et très efficace. contact sympathique et chaleureux. Chantier rendu très propre après élimination des végétaux.Je recommande."),
    "mathieu": ("Mathieu L.", "Travail de qualité et soigné. Le chantier est effectué dans les conditions convenus puis nettoyé. Ils s'occupent de tout."),
    "alain": ("Alain P.", "Appelé en urgence pour l'élagage d'une haie de cyprès devenue dangereuse et difficile d'accès le travail soigné effectué par une équipe sérieuse et professionnelle a donné le résultat souhaité parfait merci pour la rapidité de votre intervention"),
}
ACCUEIL = ["philippe", "stephanie", "nathalie", "marie", "celine", "klothilde"]
# Pages où ArboGrimp réalise vraiment les travaux. Les autres (terrasses, allées, murets, arrosage, création) : rien.
PAR_PAGE = {
    "clotures-portails.html": ["marie", "seb"],
    "entretien-jardin.html": ["murielle", "bernard", "mathieu"],
    "plantations-massifs-haies.html": ["alain", "stephanie", "murielle"],
    "gazon-engazonnement.html": ["celine"],
}
TUNNELS = {"devis-cloture-portail.html", "devis-entretien-jardin.html"}

E = lambda s: html.escape(s, quote=True)


def etoiles(cls="et"):
    return f'<span class="{cls}" aria-hidden="true">★★★★★</span>'


def pastille(lien):
    t = f'{etoiles()}<b>{NOTE}/5</b> · {NB} avis Google'
    if lien:
        return f'<a class="pastille" href="#avis" aria-label="Note Google de {NOM} : {NOTE} sur 5, {NB} avis">{t}</a>'
    return f'<p class="pastille" aria-label="Note Google de {NOM} : {NOTE} sur 5, {NB} avis">{t}</p>'


def carte(cle, cls=""):
    nom, txt = AVIS[cle]
    return (f'<figure class="avis-c{cls}"><figcaption><span class="ini" aria-hidden="true">{E(nom[0])}</span>'
            f'<b>{E(nom)}</b>{etoiles()}</figcaption><blockquote>{E(re.sub(r"\s+", " ", txt).strip())}</blockquote></figure>')


def section(cles, accueil):
    cartes = "".join(carte(c, " pc" if accueil and i >= 3 else "") for i, c in enumerate(cles))
    return f"""<section class="s avis" id="avis">
  <div class="wrap avis-g">
    <div class="avis-tete">
      <p class="kicker">Avis Google</p>
      <h2 class="t">Ce que disent ses clients</h2>
      <p class="avis-note">{NOTE}<small>/5</small></p>
      {etoiles("et et-gros")}
      <p class="avis-nb">{NB} avis Google · note relevée en {RELEVE}</p>
      <p class="avis-qui">Les avis Google de <b>{NOM}</b>, à {VILLE} : l'entreprise qui intervient chez vous.</p>
      <a class="avis-lien" href="{FICHE}" target="_blank" rel="noopener">Voir tous ses avis sur Google →</a>
    </div>
    <div class="avis-liste">{cartes}</div>
    <p class="avis-mention">Sélection d'avis publiés sur Google par les clients de {NOM}. Ils ne sont ni rédigés ni modifiés par nous ; retrouvez-les tous sur <a href="{FICHE}" target="_blank" rel="noopener">sa fiche Google</a>.</p>
  </div>
</section>
"""


def bloc_entreprise():
    pts = "".join(f"<li><b>{E(t)}</b><span>{E(d)}</span></li>" for t, d in POINTS)
    marque = (f'<img class="ent-logo" src="photos/{LOGO}.webp" alt="Logo {NOM}" width="120" height="120">' if LOGO
              else f'<span class="ent-mono" aria-hidden="true">AG</span>')
    if PHOTOS:
        visu = "".join(f'<figure><img src="photos/{p}.webp" alt="{E(l)}" width="800" height="600" loading="lazy">'
                       f'<figcaption>Chantier réalisé par {NOM}</figcaption></figure>' for p, l in PHOTOS[:3])
        visu = f'<div class="ent-photos">{visu}</div>'
    else:
        visu = ""
    return f"""<section class="s entreprise">
  <div class="wrap">
    <div class="ent-tete">{marque}<div><p class="kicker">L'entreprise qui intervient chez vous</p>
      <h2 class="t">{NOM}, à {VILLE}</h2>
      <a class="pastille pastille-clair" href="#avis">{etoiles()}<b>{NOTE}/5</b> · {NB} avis Google</a></div></div>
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
.avis-liste{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.avis-c{margin:0;padding:18px;border:1px solid #E7E2D6;border-radius:14px;background:#FCFBF8;display:flex;flex-direction:column;gap:10px}
.avis-c figcaption{display:grid;grid-template-columns:38px 1fr;column-gap:10px;align-items:center}
.avis-c .ini{grid-row:span 2;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:var(--sauge);color:#fff;font-weight:700}
.avis-c figcaption .et{font-size:13px;line-height:1}
.avis-c blockquote{margin:0;font-size:15.5px;line-height:1.55;color:#33382F}
.avis-mention{grid-column:1/-1;margin:4px 0 0;font-size:13.5px;color:var(--gris)}
.avis-liste.deux{grid-template-columns:repeat(2,1fr)}
.avis-liste.un{grid-template-columns:1fr;max-width:640px}
.entreprise .ent-tete{display:flex;align-items:center;gap:22px;margin-bottom:24px}
.ent-mono{flex:none;width:96px;height:96px;border-radius:24px;display:grid;place-items:center;background:var(--sauge-n);color:#fff;font:800 34px "Bricolage Grotesque",sans-serif}
.ent-logo{flex:none;width:96px;height:96px;object-fit:contain;border-radius:18px;background:#fff}
.ent-points{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.ent-points li{padding:18px 20px;border-radius:14px;background:#fff;border:1px solid #E7E2D6;display:flex;flex-direction:column;gap:6px}
.ent-points b{font-size:18px;color:var(--sauge-n)}
.ent-photos{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:22px}
.ent-photos figure{margin:0}.ent-photos img{width:100%;height:auto;border-radius:14px;display:block}
.ent-photos figcaption{font-size:13.5px;color:var(--gris);margin-top:6px}
@media(max-width:820px){.avis-g{grid-template-columns:1fr}.avis-liste,.avis-liste.deux{grid-template-columns:1fr}
.ent-points,.ent-photos{grid-template-columns:1fr}.entreprise .ent-tete{gap:14px}.ent-mono,.ent-logo{width:72px;height:72px;font-size:26px}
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
        h = re.sub(r'(<section class="s sable" id="prestations">.*?</section>\n)', lambda m: m.group(1) + section(ACCUEIL, True), h, count=1, flags=re.S)
    elif nom in PAR_PAGE:
        cles = PAR_PAGE[nom]
        h = re.sub(r'(<section class="sv-hero"[^>]*>\s*<div class="wrap sv-hero-g">\s*<div>\s*<p class="kicker">[^<]*</p>)',
                   lambda m: m.group(1) + "\n    " + pastille(True), h, count=1)
        sec = section(cles, False).replace('class="avis-liste"', 'class="avis-liste' + {1: ' un', 2: ' deux'}.get(len(cles), '') + '"')
        h = h.replace('<section class="s sable" id="faq">', sec + '<section class="s sable" id="faq">', 1)
    elif nom == "mentions-legales.html":
        return h.replace("<h2>Hébergement</h2>", f"<p>Les travaux d'élagage, d'abattage, de taille, de tonte, de pose de gazon et de clôture sont réalisés par <b>{NOM}</b> (Christophe Hoffmann, entrepreneur individuel, SIRET 532 243 730 00027, 286 rue Fernand Bar, 62400 Béthune).</p>\n\n<h2>Hébergement</h2>", 1)
    elif nom in TUNNELS:
        h = re.sub(r'(<div class="bandeau"[^>]*>\s*<div class="wrap">)', lambda m: m.group(1) + "\n    " + pastille(False), h, count=1)
    else:
        return h
    return h.replace("</style>", CSS + "</style>", 1)
