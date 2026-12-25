# -*- coding: utf-8 -*-
"""Artisan qui réalise les travaux (Reyes élagage) : note Google, avis, bloc entreprise.

Désactivé par défaut. Activation (après l'autorisation signée) :  ARTISAN=1 python3 -I generateur/gen_site.py site-paysagiste-artois
Règles du pack : avis mot pour mot (prénom + initiale), attribués à l'entreprise par son nom, lien vers la fiche,
« sélection » écrit en clair ; jamais « artisan partenaire », « mise en relation » ni « réseau » côté visiteur.
"""
import html, os, re

ACTIF = os.environ.get("ARTISAN", "1") == "1"  # Reyes élagage : autorisation signée. ARTISAN=0 pour tout retirer

NOM = "Reyes élagage"
VILLE = "Lens"
NOTE, NB, RELEVE = "5,0", "+130",  "décembre 2026"  # NOTE à remplir avec la note Google affichée sur la fiche (ex. "4,9")
FICHE = "https://www.google.com/maps?cid=4250217460974700339"
HERO, HERO_POS = os.environ.get("HERO_ACCUEIL") or "grimpeur-tronconneuse-reyes-elagage", "center"  # photo du haut : None = illustration du site (HERO_ACCUEIL=… pour les captures d'essai)
POINTS = [
    ("Depuis 2009", "Plus de 17 ans d'expertise à Lens : élagage, abattage et entretien."),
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
    "dessouchage-rogneuse-souche-jardin-reyes-elagage": "Dessouchage d'une pelouse à la rogneuse de souche",
    "elagueur-grimpeur-pin-reyes-elagage": "Élagueur grimpeur en haut d'un pin, pendant le démontage",
    "taille-haie-cypres-echelle-reyes-elagage": "Taille d'une haie de cyprès en bord de rue, déchets sur bâche",
    "elagueur-grimpeur-saule-maison-reyes-elagage": "Élagueur grimpeur dans un saule à côté d'une maison",
    "elagueur-grimpeur-cime-epicea-reyes-elagage": "Élagueur grimpeur à la cime d'un grand épicéa",
    "equipe-reyes-elagage": "L'équipe d'élagueurs, tronçonneuse et casques",
    "taille-haie-thuyas-rue-avant-apres-reyes-elagage": "Haie de thuyas débordant sur la rue, taillée au-dessus du muret : avant et après",
    "abattage-pin-jardin-avant-apres-reyes-elagage": "Abattage d'un pin le long d'un mur de clôture : avant et après",
    "equipe-reyes-elagage-chantier-abattage": "L'équipe d'élagueurs sur un chantier d'abattage",
    "taille-haie-thuyas-jardin-avant-apres-reyes-elagage": "Taille d'une haie de thuyas le long d'un jardin, déchets sur bâche : avant et après",
    # photos ajoutées le 25/12 (choisies par l'utilisateur)
    "grimpeur-corde-conifere-reyes-elagage": "Élagueur grimpeur encordé en haut d'un arbre",
    "grimpeur-branche-reyes-elagage": "Élagueur grimpeur qui coupe une branche, encordé",
    "grimpeur-assis-pin-reyes-elagage": "Élagueur grimpeur en haut d'un pin, pendant le démontage",
    "grimpeur-tronconneuse-reyes-elagage": "Élagueur grimpeur à la tronçonneuse, encordé dans un arbre",
    "grimpeur-branche-miroir-reyes-elagage": "Élagueur grimpeur qui coupe une branche, encordé",
    "gazon-pose-sallaumines-reyes-elagage": "Gazon en rouleau posé dans un jardin à Sallaumines",
    "gazon-rouleau-sallaumines-avant-apres-reyes-elagage": "Pose de 100 m² de gazon en rouleau à Sallaumines : avant et après",
    "cloture-beton-avant-apres-reyes-elagage": "Pose d'une clôture en plaques de béton : pendant et après",
    "cloture-beton-posee-reyes-elagage": "Clôture en plaques de béton posée, terrain nettoyé",
    "nacelle-camion-haie-reyes-elagage": "Camion nacelle devant une haie",
    "taille-grande-haie-avant-apres-reyes-elagage": "Grande haie reprise et taillée droit : avant et après",
    "grande-haie-taillee-reyes-elagage": "Grande haie taillée droit",
    "taille-haie-longue-avant-apres-reyes-elagage": "Longue haie taillée le long d'une pelouse : avant et après",
    "haie-longue-taillee-reyes-elagage": "Longue haie taillée droit le long d'une pelouse",
    "tonte-herbes-hautes-avant-apres-reyes-elagage": "Herbes hautes coupées et pelouse tondue : avant et après",
    "jardin-tondu-reyes-elagage": "Jardin tondu et dégagé",
    "debroussaillage-pied-de-mur-avant-apres-reyes-elagage": "Pied de mur débroussaillé, le long d'un abri : avant et après",
    "abattage-tronc-debite-reyes-elagage": "Abattage d'un grand arbre : tronc débité et souche coupée net",
    "abattage-coniferes-avant-apres-reyes-elagage": "Abattage de grands conifères : avant et après",
    "elagage-arbre-jardin-avant-apres-reyes-elagage": "Élagage d'un grand arbre dans un jardin : avant et après",
}
PHOTOS = ["equipe-reyes-elagage", "elagage-sapin-nacelle-reyes-elagage", "elagueur-grimpeur-pin-reyes-elagage", "abattage-tronc-debite-reyes-elagage",
          "abattage-sapin-jardin-avant-apres-reyes-elagage", "taille-haie-cypres-echelle-reyes-elagage",
          "abattage-saule-pleureur-avant-apres-reyes-elagage", "elagage-alignement-peupliers-avant-apres-reyes-elagage",
          "dessouchage-rogneuse-souche-reyes-elagage", "gazon-rouleau-sallaumines-avant-apres-reyes-elagage"]
PHOTOS_PAGE = {
    "elagage-abattage.html": ["elagueur-grimpeur-pin-reyes-elagage", "elagage-sapin-nacelle-reyes-elagage",
                              "abattage-tronc-debite-reyes-elagage", "elagueur-grimpeur-saule-maison-reyes-elagage",
                              "grimpeur-tronconneuse-reyes-elagage", "abattage-coniferes-avant-apres-reyes-elagage",
                              "abattage-sapin-jardin-avant-apres-reyes-elagage", "abattage-pin-jardin-avant-apres-reyes-elagage",
                              "equipe-reyes-elagage-chantier-abattage",
                              "elagueur-grimpeur-cime-epicea-reyes-elagage",
                              "abattage-saule-pleureur-avant-apres-reyes-elagage", "abattage-sapin-bleu-avant-apres-reyes-elagage",
                              "elagage-alignement-peupliers-avant-apres-reyes-elagage", "taille-arbres-tetard-avant-apres-reyes-elagage",
                              "dessouchage-rogneuse-souche-reyes-elagage", "dessouchage-rogneuse-souche-jardin-reyes-elagage",
                              "arrachage-thuya-devant-maison-avant-apres-reyes-elagage"],
    "entretien-jardin.html": ["tonte-herbes-hautes-avant-apres-reyes-elagage", "taille-haie-thuyas-rue-avant-apres-reyes-elagage", "taille-haie-thuyas-jardin-avant-apres-reyes-elagage", "taille-haie-longue-avant-apres-reyes-elagage",
                              "debroussaillage-pied-de-mur-avant-apres-reyes-elagage"],
    "plantations-massifs-haies.html": ["taille-haie-cypres-echelle-reyes-elagage", "taille-haie-thuyas-rue-avant-apres-reyes-elagage", "taille-haie-thuyas-jardin-avant-apres-reyes-elagage", "taille-haie-longue-avant-apres-reyes-elagage",
                                       "arrachage-thuya-devant-maison-avant-apres-reyes-elagage"],
    "gazon-engazonnement.html": [],
}
LOGO = None  # logo retiré du site (fichier photos/logo-reyes-elagage.webp gardé)

# « Nos réalisations types » : photo d'illustration remplacée par un vrai chantier, seulement quand il montre la même chose
REMPLACE = {
    "entretien-jardin.html": {"action-entretien-jardin": "taille-haie-cypres-echelle-reyes-elagage",
                              "avant-entretien-jardin": "remise-en-etat-cour-avant-apres-reyes-elagage"},
    "gazon-engazonnement.html": {"gazon-rouleau": "gazon-rouleau-sallaumines-avant-apres-reyes-elagage"},
}

# Photos changées le 25/12 (revue de l'utilisateur) : (page ou "*" pour toutes, ancienne photo, nouvelle photo).
# Remplace toutes les apparitions de l'ancienne photo sur la page (haut de page, choix, cartes, galerie).
REMPLACE_PHOTOS = [
    ("*", "action-cloture-portail", "cloture-beton-posee-reyes-elagage"),        # pose de clôture (img 6)
    ("elagage-abattage.html", "equipe", "equipe-reyes-elagage"),                  # équipe / appel final (img 8) : seulement
    ("plantations-massifs-haies.html", "equipe", "equipe-reyes-elagage"),         # sur les pages des travaux de Reyes (25/12)
    ("entretien-jardin.html", "equipe", "equipe-reyes-elagage"),
    ("*", "equipe", "chantier-propre"),                                           # ailleurs : plus de fausse « équipe » IA
    ("index.html", "materiel", "nacelle-camion-haie-reyes-elagage"),              # bandeau « bien fait » (img 7)
    ("creation-jardin.html", "action-amenagement-jardin", "gazon-pose-sallaumines-reyes-elagage"),   # haut de page (img 11)
    ("entretien-jardin.html", "action-entretien-jardin", "haie-longue-taillee-reyes-elagage"),     # haut de page : haie taillée (img 10) ; l'avant/après 12 n'y était pas lisible
    ("plantations-massifs-haies.html", "haie-plantation", "grande-haie-taillee-reyes-elagage"),     # ouvrier à genoux (img 9)
]
# Textes des cartes « réalisations types » qui suivent leur nouvelle photo
REMPLACE_TEXTES = {
    "entretien-jardin.html": [("background-position:center 8%", "background-position:center 75%")],  # haie taillée visible, pas le ciel
    "index.html": [("Un jardin bien fait, ça se voit", "Un travail bien fait, ça se voit")],  # bandeau avec le camion nacelle (img 7)
    "clotures-portails.html": [("<h3>Pose des panneaux</h3>", "<h3>Clôture en plaques de béton</h3>"), ('alt="Pose des panneaux"', 'alt="Clôture en plaques de béton"'),
                               ("Poteaux alignés et scellés, panneaux fixés droit, à deux pour plus de précision.",
                                "Ancienne clôture retirée, plaques de béton posées droit, terrain nettoyé à la fin.")],
    "plantations-massifs-haies.html": [("<h3>Plantation d'une haie mélangée</h3>", "<h3>Haie remise en forme</h3>"), ('alt="Plantation d\'une haie mélangée"', 'alt="Haie remise en forme"'),
                                       ("Jeunes plants à racines nues plantés en ligne le long de la clôture, puis paillés.",
                                        "Une haie devenue trop large, reprise et taillée droit, déchets évacués.")],
}

# « La preuve en images » de l'accueil : vrais avant/après (nom, avant, après, légende)
PAIRES = [
    ("abattage-saule", "saule pleureur au milieu de la pelouse", "arbre abattu, pelouse dégagée", "Abattage d'un saule pleureur"),
    ("elagage-peupliers", "alignement de grands peupliers", "peupliers élagués, allée dégagée", "Élagage d'un alignement de peupliers"),
    ("taille-haie-thuyas", "haie de thuyas débordante", "haie taillée, pelouse propre", "Taille d'une haie de thuyas"),
    ("pelouse-sallaumines", "terrain nu après débroussaillage", "100 m² de gazon en rouleau posé", "Pose de gazon à Sallaumines"),
]


# Formulaires de devis : leur avant/après généré remplacé par un vrai chantier qui montre la même chose
PAIRE_TUNNEL = {"devis-entretien-jardin.html": ["abattage-saule", "taille-haie-thuyas"], "devis-amenagement-jardin.html": ["pelouse-sallaumines"]}

# Test A/B « look » (préparé le 25/12, lancement après le 31/12) : LOOK=A = le site en ligne au 25/12 (main), où seule la
# fausse photo d'équipe IA est remplacée ; LOOK=B (par défaut) = la nouvelle présentation (photos de Reyes, haut de page C,
# vert pâle sur ordinateur, photo en haut sur téléphone). gen_site.py fabrique les deux quand AB_TEST = "look".
LOOK = os.environ.get("LOOK", "B")
if LOOK == "A":
    HERO = None
    PHOTOS = ["equipe-reyes-elagage", "elagage-sapin-nacelle-reyes-elagage", "elagueur-grimpeur-pin-reyes-elagage", "elagage-chene-carvin-avant-apres-reyes-elagage",
              "abattage-sapin-jardin-avant-apres-reyes-elagage", "taille-haie-cypres-echelle-reyes-elagage",
              "abattage-saule-pleureur-avant-apres-reyes-elagage", "elagage-alignement-peupliers-avant-apres-reyes-elagage",
              "dessouchage-rogneuse-souche-reyes-elagage", "pose-gazon-rouleau-sallaumines-avant-apres-reyes-elagage"]
    PHOTOS_PAGE = dict(PHOTOS_PAGE)
    PHOTOS_PAGE["elagage-abattage.html"] = [x for x in PHOTOS_PAGE["elagage-abattage.html"]
                                            if x not in ("grimpeur-tronconneuse-reyes-elagage", "abattage-coniferes-avant-apres-reyes-elagage")]
    PHOTOS_PAGE["elagage-abattage.html"][2] = "elagage-chene-carvin-avant-apres-reyes-elagage"
    PHOTOS_PAGE["entretien-jardin.html"] = ["taille-haie-thuyas-rue-avant-apres-reyes-elagage", "taille-haie-thuyas-jardin-avant-apres-reyes-elagage",
                                            "taille-haie-arbustes-avant-apres-reyes-elagage", "elagage-sapin-nacelle-reyes-elagage"]
    PHOTOS_PAGE["plantations-massifs-haies.html"] = [x.replace("taille-haie-longue-avant-apres", "taille-haie-arbustes-avant-apres")
                                                     for x in PHOTOS_PAGE["plantations-massifs-haies.html"]]
    REMPLACE = dict(REMPLACE, **{"gazon-engazonnement.html": {"gazon-rouleau": "pose-gazon-rouleau-sallaumines-avant-apres-reyes-elagage"}})
    REMPLACE_PHOTOS = [x for x in REMPLACE_PHOTOS if x[1] == "equipe"]  # A : seulement la fausse équipe IA retirée
    REMPLACE_TEXTES = {}
    PAIRES = [x if x[0] != "pelouse-sallaumines" else ("gazon-sallaumines",) + x[1:] for x in PAIRES]
    PAIRE_TUNNEL = {"devis-entretien-jardin.html": ["abattage-saule", "taille-haie-thuyas"], "devis-amenagement-jardin.html": ["gazon-sallaumines"]}


def paires_vraies(seules=None):
    def ph(p, cote, alt, lab):
        return (f'<div class="ph"><img src="photos/{cote}-{p}-reyes-elagage.webp" alt="{E(("Avant : " if cote == "avant" else "Après : ") + alt)}" '
                f'width="600" height="600" loading="lazy"><span class="badge {"av" if cote == "avant" else "ap"}">{lab}</span></div>')
    return "\n".join(f'<figure class="paire">\n  <div class="photos">\n    {ph(p, "avant", av, "AVANT")}\n    {ph(p, "apres", ap, "APRÈS")}\n  </div>\n'
                     f'  <figcaption><b>{E(leg)}</b></figcaption>\n</figure>'
                     for p, av, ap, leg in PAIRES if seules is None or p in seules)


AVIS = {  # avis Google de Reyes élagage, mot pour mot ; nom affiché = prénom + initiale du nom
    "audrey": ("Audrey S.", "Un travail sérieux et soigné. Les arbres et la végétation n'avaient visiblement pas été entretenus depuis longtemps. Le travail a été difficile pour tout élaguer et arracher le lierre, mais le résultat est très satisfaisant ! Je recommande vivement, M. Reyes est disponible, de bon conseil et efficace ! En témoignent les photos avant/après 👍"),
    "sac2noeud": ("Sac2noeud L.", "Abattage d un arbre sur la commune de Montigny en gohelle\nFait avec une nacelle et avec le sourire\nTravail propre, coup de souffleur avant de repartir\nPersonne pro et sympa\nMerci"),
    "didier": ("Didier M.", "La société Reyes est intervenue pour la taille de mes haies et des travaux d'élagage dans mon jardin à Marcq en Baroeul. Les travaux ont été effectués en toute sécurité avec une nacelle élévatrice, ce qui était nécessaire vu la grande hauteur de mes haies. L'intervention a été effectuée à l'heure, dans les temps et avec un résultat de très grande qualité. Le service a été très sérieux et soigné. Je recommande fortement cette société que j'utiliserai à nouveau en toute confiance."),
    "nono": ("Nono", "⭐⭐⭐⭐⭐\nTrès satisfait du travail réalisé pour l’élagage du jardin ! Le jardin était vraiment dans un piteux état avant l’intervention, avec beaucoup de branches et de végétation à reprendre. L’équipe a fait un excellent travail, propre, efficace et soigné. Le résultat est vraiment impressionnant, le jardin a retrouvé une belle allure.\nJe recommande vivement pour leur sérieux et leur professionnalisme !"),
    "daniel": ("Daniel D.", "Nous avons sollicité la société REYES pour couper et évacuer 25 cyprés. De suite la communication est aisée et monsieur REYES est à l écoute de nos demandes.Courageux malgré des imprévues (météo et présence de ronces envahisantes), la bonne humeur reste intacte. Méritant, monsieur REYES respecte le contrat et j adresse toutes mes félicitations au travail accompli."),
    "jeanjacques": ("Jean-Jacques U.", "Un sapin de 20 mètres de haut en limite de propriété à couper, l’entreprise a fait un super travail, aucun déchets chez le voisin. Merci pour votre professionnalisme."),
    "pamela": ("Pamela M.", "Intervention en urgence sur un arbre menaçant de tomber, et je ne peux que recommander cette entreprise les yeux fermés\nUne équipe au top: sérieuse, professionnelle, réactive et respectueuse. Le travail a été réalisé rapidement et en toute sécurité\nUn grand merci Manolo, David, et Nolan pour votre efficacité et votre professionnalisme !"),
    "faustine": ("Faustine P.", "Je ne l'ai pas engagé moi-même, je suis juste une voisine chez qui il avait besoin de venir pour l'élagage d'un arbre. Et cependant, il a été très à l'écoute, a respecté mes exigences (je suis assistante maternelle), aussi bien sur les horaires que sur les passages dans le garage. Au top du top 👍🙏"),
    "romain": ("Romain L.", "Personne sérieuse et travail de qualité , sur son travail , sur la propreté chantier et ses conseils 👍 vous pouvez y aller les yeux fermés .\nMerci Reyes Élagage 👍"),
    "etienne": ("Etienne D.", "Équipe sympathique, efficace. Des professionnels sérieux que je vous conseil si vous avez besoin d'une prestation entrant dans leurs capacités.\nLe travail est rapide soigné et sans dégâts."),
    "korian": ("Korian B.", "Disponible , dynamique et très sympathique\nil a su revenir pour nous aider suite a un mauvais choix de notre part .\nJe recommande fortement\nLe travail et de qualité et le chantier bien nettoyé"),
    "martine": ("Martine V.", "Travaux d'abattage de bouleaux de très grande taille ( plus de 10 mètres voire 15 mètres)\nExcellente maîtrise de la technique d'abattage et une précision incroyable pour diriger la chute des troncs à l'endroit déterminé.\nMonsieur REYES est un professionnel affable, qui travaille en sécurité et qui communique très bien avec le client sur le déroulement des travaux. Tout simplement REMARQUABLE !"),
    "aurore": ("Aurore N.", "Excellente réactivité. Mr Reyes propose un travail de qualité. Il a dû passer les branches par notre maison, il a fait attention à ne rien abîmer et à tout nettoyé ensuite. Très bon contact, partage son expérience pour nous conseiller. Excellent rapport qualité-prix."),
    "mickael": ("Mickael V.", "M. Reyes est intervenu chez moi pour abattre 5 grands cèdres bleus à proximité immédiate de mon habitation ainsi que pour le rognage des souches. Travail rapide et soigné à un tarif très raisonnable. Chantier nettoyé avant son départ. M Reyes est à l'écoute du client et de bon conseil.\nN'hésitez pas à lui confier vos travaux !"),
}
ACCUEIL = ["martine", "audrey", "mickael", "jeanjacques", "pamela", "sac2noeud", "aurore", "didier"]
PAR_PAGE = {
    "elagage-abattage.html": ["martine", "mickael", "sac2noeud", "jeanjacques", "pamela", "aurore", "romain", "audrey", "daniel", "faustine"],
    "entretien-jardin.html": ["korian", "nono", "audrey", "etienne"],
    "plantations-massifs-haies.html": ["korian", "didier", "daniel"],
    "gazon-engazonnement.html": [],
}
TUNNELS = {"devis-entretien-jardin.html"}  # seulement les travaux de Reyes élagage

E = lambda s: html.escape(s, quote=True)
G = ('<svg class="g" viewBox="0 0 48 48" width="18" height="18" aria-hidden="true">'
     '<path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/>'
     '<path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/>'
     '<path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/>'
     '<path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>')
CARROUSEL_JS = "<script>(function(){document.querySelectorAll('[data-carrousel]').forEach(function(c){ var l=c.querySelector('.piste'),items=[].slice.call(l.children);if(items.length<2)return; function clone(el){var k=el.cloneNode(true);k.setAttribute('aria-hidden','true');k.setAttribute('inert','');k.classList.add('copie');return k;} items.forEach(function(el){l.appendChild(clone(el));}); items.slice().reverse().forEach(function(el){l.insertBefore(clone(el),l.firstChild);}); function pas(){return l.children[1].offsetLeft-l.children[0].offsetLeft;} function tour(){return pas()*items.length;} function saute(x){l.style.scrollSnapType='none';l.style.scrollBehavior='auto';l.scrollLeft=x;l.offsetHeight;l.style.scrollSnapType='';l.style.scrollBehavior='';} saute(tour()); var t;function recale(){var T=tour();if(l.scrollLeft<T*0.5)saute(l.scrollLeft+T);else if(l.scrollLeft>T*1.5)saute(l.scrollLeft-T);} l.addEventListener('scroll',function(){clearTimeout(t);t=setTimeout(recale,140);},{passive:true}); window.addEventListener('resize',function(){saute(tour()+((l.scrollLeft%tour())||0));}); c.querySelectorAll('[data-dir]').forEach(function(b){b.addEventListener('click',function(){recale();l.scrollBy({left:+b.dataset.dir*pas(),behavior:'smooth'});});});});document.querySelectorAll('.avis-c').forEach(function(c){var q=c.querySelector('blockquote'),b=c.querySelector('.avis-plus'); if(q&&b&&q.scrollHeight>q.clientHeight+4){b.hidden=false;b.addEventListener('click',function(){var o=c.classList.toggle('ouvert');b.textContent=o?'Réduire':'Lire la suite';});}});})();</script>"


def etoiles(cls="et"):
    return f'<span class="{cls}" aria-hidden="true">★★★★★</span>'


QUI_GEN = "Des professionnels du métier, installés dans le secteur et assurés. On vous rappelle pour préciser votre projet, puis l'artisan passe voir votre jardin, fait le devis et réalise les travaux."
QUI = ("Une entreprise de Lens, installée depuis 2009, pour l'élagage, l'abattage, les haies et l'entretien. "
       "On vous rappelle pour préciser votre projet, puis l'artisan passe voir votre jardin, fait le devis et réalise les travaux.")


def pastille(lien):
    if not NOTE:
        return ""
    t = f'{G}{etoiles()}<b>{NOTE}/5</b> · {NB} avis Google'
    if lien:
        return f'<a class="pastille" href="#avis" aria-label="Note Google : {NOTE} sur 5, plus de 130 avis">{t}</a>'
    return f'<p class="pastille" aria-label="Note Google : {NOTE} sur 5, plus de 130 avis">{t}</p>'


def carte(cle, cls=""):
    nom, txt = AVIS[cle]
    return (f'<figure class="avis-c{cls}"><figcaption><span class="ini" aria-hidden="true">{E(nom[0])}</span>'
            f'<b>{E(nom)}</b>{etoiles()}{G}</figcaption><blockquote>'
            + "".join(f"<p>{E(re.sub(r'[ \t]+', ' ', l).strip())}</p>" for l in txt.split("\n") if l.strip())
            + '</blockquote><button type="button" class="avis-plus" hidden>Lire la suite</button></figure>')


def section(cles, accueil):
    cartes = "".join(carte(c) for c in cles)
    fleches = (f'<div class="avis-fl{" peu" if len(cles) <= 3 else ""}"><button type="button" data-dir="-1" aria-label="Avis précédents">←</button>'
               '<button type="button" data-dir="1" aria-label="Avis suivants">→</button></div>') if len(cles) > 1 else ""
    return f"""<section class="s avis" id="avis">
  <div class="wrap avis-g">
    <div class="avis-tete">
      <p class="kicker">{G} Avis Google</p>
      <h2 class="t">Ce que disent ses clients</h2>
      {f'<p class="avis-note">{NOTE}<small>/5</small></p>' + etoiles("et et-gros") if NOTE else ""}
      <p class="avis-nb">Plus de 130 avis Google · relevé en {RELEVE}</p>
      <p class="avis-qui">Les avis Google de l'entreprise qui intervient chez vous, à {VILLE}.</p>
    </div>
    <div class="avis-car" data-carrousel><div class="avis-liste piste">{cartes}</div>{fleches}</div>
    <p class="avis-mention">Sélection d'avis publiés sur Google par les clients de {NOM} · <a href="{FICHE}" target="_blank" rel="noopener">voir tous les avis</a></p>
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
    figs = "".join(f'<figure><img{ENTIER if "avant-apres" in p else ""} src="photos/{p}.webp" alt="{E(PH[p] + ' – ' + VILLE + ' (Pas-de-Calais)')}" width="800" height="1000" loading="lazy">'
                   f'</figure>' for p in photos)
    return f'<div class="gal" data-carrousel><div class="gal-piste piste">{figs}</div>{fleches(len(photos), 4)}</div>'


def section_photos(photos):
    return f"""<section class="s chantiers">
  <div class="wrap">
    <p class="kicker">En images</p>
    <h2 class="t">Des chantiers réalisés près de chez vous</h2>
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
              else "")
    visu = galerie(PHOTOS)
    return f"""<section class="s entreprise">
  <div class="wrap">
    <div class="ent-tete">{marque}<div><p class="kicker">L'entreprise qui intervient chez vous</p>
      <h2 class="t">Une entreprise de {VILLE}, depuis 2009</h2>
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
.bandeau .pastille{color:#1f2420;font-weight:400}
.avis{background:#fff;border-top:1px solid #E7E2D6;border-bottom:1px solid #E7E2D6}
.avis-g{display:grid;grid-template-columns:minmax(260px,330px) 1fr;gap:28px 48px;align-items:start}
.avis-note{font:800 64px/1 "Bricolage Grotesque",sans-serif;letter-spacing:-.03em;color:var(--sauge-n);margin:6px 0 4px}
.avis-note small{font-size:24px;color:var(--gris);font-weight:600}
.et-gros{font-size:26px}
.avis-nb{margin:6px 0 12px;color:var(--gris);font-size:15px}
.avis-qui{margin:0 0 14px}
.avis-lien{font-weight:600;color:var(--brique)}
.avis-car{min-width:0;position:relative}
.avis-liste{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding:0;padding:2px 2px 6px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.avis-liste::-webkit-scrollbar{display:none}
.avis-liste>.avis-c{flex:0 0 calc((100% - 32px)/3);scroll-snap-align:start}
.avis-liste{align-items:stretch}
.avis-fl{position:absolute;inset:0;pointer-events:none;display:flex;justify-content:space-between;align-items:center;margin:0}
[data-carrousel]{touch-action:pan-x pan-y}
.avis-fl button{pointer-events:auto;touch-action:manipulation;width:52px;height:52px;margin:0 -10px;border-radius:50%;border:1.5px solid #D9D3C4;background:rgba(255,255,255,.96);box-shadow:0 8px 22px -10px rgba(0,0,0,.45);color:var(--sauge-n);font-size:22px;font-weight:700;cursor:pointer;transition:background .3s ease;-webkit-tap-highlight-color:transparent;user-select:none}
.avis-fl button:hover{background:#F2F6F1}
.avis-fl.peu{display:none}
.gal .avis-fl{position:static;pointer-events:auto;justify-content:center;gap:18px;margin-top:14px}.gal .avis-fl button{margin:0}
.g{flex:none;vertical-align:-3px}
.kicker .g{width:16px;height:16px;margin-right:4px}
.avis-c figcaption .g{grid-column:3;grid-row:1/3;align-self:center}
.avis-c{margin:0;padding:18px;border:1px solid #E7E2D6;border-radius:14px;background:#FCFBF8;display:flex;flex-direction:column;gap:10px}
.avis-c figcaption{display:grid;grid-template-columns:38px 1fr auto;column-gap:10px;align-items:center}
.avis-c .ini{grid-row:span 2;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:var(--sauge);color:#fff;font-weight:700}
.avis-c figcaption .et{font-size:13px;line-height:1}
.avis-c blockquote{margin:0;font-size:15.5px;line-height:1.6;color:#33382F;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:7;line-clamp:7;overflow:hidden}
.avis-c blockquote p{margin:0 0 .45em}.avis-c blockquote p:last-child{margin:0}
.avis-c.ouvert blockquote{display:block;-webkit-line-clamp:unset;overflow:visible}
.avis-plus{margin-top:auto;align-self:flex-start;background:none;border:0;padding:4px 0;font:600 14.5px Inter,sans-serif;color:var(--brique);cursor:pointer;text-decoration:underline;text-underline-offset:3px}
.avis-c{min-height:290px}
.avis-mention{grid-column:1/-1;margin:4px 0 0;font-size:13.5px;color:var(--gris)}
.avis-liste.deux>.avis-c{flex-basis:calc((100% - 16px)/2)}
.avis-liste.un>.avis-c{flex-basis:100%;max-width:640px}
.entreprise .ent-tete{display:flex;align-items:center;gap:22px;margin-bottom:24px}
.ent-mono{flex:none;width:96px;height:96px;border-radius:24px;display:grid;place-items:center;background:var(--sauge-n);color:#fff;font:800 34px "Bricolage Grotesque",sans-serif}
.ent-logo{flex:none;width:96px;height:96px;object-fit:contain;border-radius:18px;background:#fff}
.ent-points{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.ent-points li{padding:18px 20px;border-radius:14px;background:#fff;border:1px solid #E7E2D6;display:flex;flex-direction:column;gap:6px}
.ent-points b{font-size:18px;color:var(--sauge-n)}
.gal{margin-top:22px;min-width:0;position:relative}
.gal-piste{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.gal-piste::-webkit-scrollbar{display:none}
.gal-piste figure{margin:0;flex:0 0 calc((100% - 48px)/4);scroll-snap-align:start}
.gal-piste img{width:100%;aspect-ratio:4/5;height:auto;object-fit:cover;border-radius:14px;display:block;background:#E7E2D6}
.gal-piste figcaption{font-size:13.5px;color:var(--gris);margin-top:6px}
.chantiers .gal{margin-top:10px}
.gal-piste img.entier{object-fit:contain;background:#fff}
.sv-var .ph{position:relative}.sv-var .ph img.entier{object-fit:contain;background:#fff}
.sv-var .vrai{position:absolute;left:10px;bottom:10px;padding:4px 10px;border-radius:999px;background:rgba(255,255,255,.94);font-size:12.5px;font-weight:600;color:var(--sauge-n)}
@media(max-width:820px){.avis-fl.peu{display:flex}.avis-car .piste{padding-left:30px;scroll-padding-left:30px}.avis-car .avis-fl button{margin:0 -14px}.avis-g{grid-template-columns:1fr}.avis-liste>.avis-c,.avis-liste.deux>.avis-c{flex-basis:86%}.avis-liste.un>.avis-c{flex-basis:100%}
.ent-points{grid-template-columns:1fr}.gal-piste figure{flex-basis:72%}.entreprise .ent-tete{flex-direction:column;align-items:flex-start}
.ent-points li{padding:14px 16px}.entreprise .ent-tete{gap:14px}.ent-mono,.ent-logo{width:72px;height:72px;font-size:26px}
.avis-note{font-size:52px}.pastille{font-size:14px}}
"""


# Haut de page « version C » (choisie le 25/12, version B du test « look ») : sur ordinateur, titre et bouton Appeler en haut,
# formulaire à gauche, photo entière à droite, à peine plus haute que le formulaire. Téléphone : rien ne change.
# Fond « vert pâle » (25/12) sur ordinateur, texte foncé. Téléphone (piste 2) : la photo nette en haut, voile plus
# foncé derrière le titre seulement, puis vert foncé derrière le formulaire. Réglé pour 320 à 430 px de large.
POS_MOB = {"grimpeur-tronconneuse-reyes-elagage": "center -105px"}
# Pages où, sur téléphone, la photo se voit mieux nette au-dessus du titre (le formulaire tient encore en entier au 1er écran)
PHOTO_DESSUS = {"cloture-beton-posee-reyes-elagage", "gazon-pose-sallaumines-reyes-elagage"}
# Décalage vertical de la photo (téléphone) pour garder le sujet au-dessus du titre
DESSUS_Y = {"cloture-beton-posee-reyes-elagage": "-21vw"}
PHOTO_DESSUS_CSS = ("<style>@media(max-width:820px){{body .sv-hero{{background:linear-gradient(to bottom,rgba(47,59,51,0) 0,rgba(47,59,51,0) 30vw,#2F3B33 52vw),"
                    "url('photos/{img}.webp') center {y}/100% auto no-repeat,#2F3B33!important}}"
                    ".sv-hero::before{{background:linear-gradient(to bottom,rgba(20,28,22,0) 0,rgba(20,28,22,0) 26vw,rgba(20,28,22,.6) 38vw,rgba(20,28,22,0) 100%)!important}}"
                    ".sv-hero .wrap{{padding-top:30vw!important}}}}</style>")  # cadrage téléphone par photo (sinon : haut de la photo)


def fond_b(img):
    pos = POS_MOB.get(img, "center 0")
    return ("<style>@media(min-width:821px){.hero,.sv-hero{--sauge-f:#E3EDDA;color:#222A24}"
            ".hero h1,.sv-hero h1{color:#1F3A24}.hero h1 [data-titre-travaux]{color:#A04A30}.hero .phrase,.sv-hero .phrase{color:#2F3B33}"
            ".hero .btn-blanc,.sv-hero .btn-blanc{background:#2F5E35!important;color:#fff!important}"
            ".hero .form-card,.sv-hero .carte-devis{box-shadow:0 18px 40px -18px rgba(34,42,36,.35)!important}}"
            "@media(max-width:820px){"
            f"body .hero,body .sv-hero{{background:linear-gradient(to bottom,rgba(47,59,51,0) 0,rgba(47,59,51,0) 52vw,#2F3B33 78vw),url('photos/{img}.webp') {pos}/112% auto no-repeat,#2F3B33!important}}"
            ".hero::before,.sv-hero::before{background:linear-gradient(to bottom,rgba(20,28,22,.25) 0,rgba(20,28,22,.62) 30vw,rgba(20,28,22,.35) 60vw,rgba(20,28,22,0) 80vw)!important}"
            ".hero h1,.sv-hero h1,.hero .phrase,.sv-hero .phrase{text-shadow:0 1px 4px rgba(0,0,0,.85)!important}"
            ".hero h1 [data-titre-travaux]{color:#fff!important}"
            ".pastille{font-size:13.5px;padding:5px 11px;margin-bottom:8px!important;white-space:nowrap}}"
            "@media(max-width:380px){.pastille{font-size:12px;padding:4px 9px;gap:5px}.pastille .g{width:15px;height:15px}"
            ".marque{font-size:13.5px!important;max-width:128px!important}.logo{width:30px!important;height:30px!important}"
            ".hero .phrase,.sv-hero .phrase{font-size:13.5px!important}}"
            "@media(max-width:820px) and (max-height:620px){.hero .phrase,.sv-hero .phrase{display:none}}"
            "</style>")


def haut_c_accueil(img):
    return ("<style>@media(min-width:821px){"
            ".hero{background:var(--sauge-f)!important}.hero::before{display:none}"
            ".hero .wrap{grid-template-columns:1.05fr .95fr!important;column-gap:36px!important;row-gap:14px!important;align-items:start!important;min-height:0!important;padding-top:26px!important;padding-bottom:30px!important}"
            ".hero .wrap>div:first-child{grid-column:1/span 2;grid-row:1}.hero .wrap>.form-card{grid-column:1;grid-row:2;padding:20px}"
            f".hero .wrap::after{{content:\"\";grid-column:2;grid-row:2;align-self:stretch;margin:-12px 0;background:url('photos/{img}.webp') center 45%/cover;border-radius:20px}}"
            ".hero h1{font-size:38px!important}.hero .sous,.hero .puces{display:none!important}.hero .phrase{margin:6px 0 10px!important;font-size:17px!important}"
            ".hero .btn-blanc{min-height:44px!important;font-size:16px!important}}</style>")


def haut_c_service(img):
    return ("<style>@media(min-width:821px){"
            ".sv-hero{background:var(--sauge-f)!important;min-height:0!important}.sv-hero::before{display:none}"
            ".sv-hero .wrap.sv-hero-g{display:grid;grid-template-columns:1.05fr .95fr!important;column-gap:36px!important;row-gap:14px!important;align-items:start!important;padding-top:26px!important;padding-bottom:30px!important}"
            ".sv-hero-g>div:first-child{grid-column:1/span 2;grid-row:1}.sv-hero-g>.carte-devis{grid-column:1;grid-row:2}"
            f".sv-hero-g::after{{content:\"\";grid-column:2;grid-row:2;align-self:stretch;margin:-12px 0;background:url('photos/{img}.webp') center 45%/cover;border-radius:20px}}"
            ".sv-hero h1{font-size:32px!important}.sv-hero .kicker,.sv-hero .sous,.sv-hero .carte-devis h3{display:none!important}"
            ".sv-hero .pastille{margin-bottom:8px!important}.sv-hero .phrase{margin:4px 0 10px!important}.sv-hero .act .btn{min-height:44px!important;font-size:16px!important}"
            ".ariane{padding-top:8px;padding-bottom:8px}}</style>")


def appliquer(nom, h):
    """Ajoute pastille, avis et bloc entreprise à une page déjà générée (si ACTIF)."""
    if not ACTIF:
        return h
    for page, ancien, nouveau in REMPLACE_PHOTOS:
        if page in ("*", nom):
            # galerie : la photo de la carte « réalisations types » garde son texte (sauf REMPLACE_TEXTES)
            h = h.replace(f"photos/{ancien}.webp", f"photos/{nouveau}.webp")
    for ancien, nouveau in REMPLACE_TEXTES.get(nom, []):
        h = h.replace(ancien, nouveau)
    # FAQ « Qui réalise les travaux ? » : sur l'accueil et les pages des travaux de l'artisan
    if nom == "index.html" or nom in PAR_PAGE:
        h = h.replace(QUI_GEN, QUI)
    # pied de page de toutes les pages : qui réalise les travaux
    h = h.replace("Travaux réalisés par des professionnels assurés. Photos d'illustration.",
                  f"Élagage, abattage et entretien réalisés par une entreprise de {VILLE}, depuis 2009. Certaines photos sont des illustrations.")
    if nom == "index.html" and HERO and LOOK == "B":
        h = h.replace("</head>", haut_c_accueil(HERO) + fond_b(HERO) + "</head>", 1)
    m = LOOK == "B" and re.search(r"""<section class="sv-hero" style="background-image:url\('photos/([a-z0-9-]+)\.webp'\)""", h)
    if m:  # toutes les pages de services : même haut de page, avec la photo du haut de la page
        dessus = PHOTO_DESSUS_CSS.format(img=m.group(1), y=DESSUS_Y.get(m.group(1), "0")) if m.group(1) in PHOTO_DESSUS else ""
        h = h.replace("</head>", haut_c_service(m.group(1)) + fond_b(m.group(1)) + dessus + "</head>", 1)
    if nom == "index.html":
        # carte « Nos prestations » Élagage : vraie photo de Manolo (taille de haie)
        h = re.sub(r'<img src="photos/action-entretien-jardin\.webp" alt="[^"]+" width="1600" height="1000"',
                   f'<img src="photos/taille-haie-cypres-echelle-reyes-elagage.webp" alt="Taille d\'une haie de cyprès" width="1600" height="1000"', h, count=1)
        h = re.sub(r'<img src="photos/action-entretien-jardin\.webp" alt="" width="46" height="46"[^>]*>',
                   '<img src="photos/tuile-taille-haie-reyes-elagage.webp" alt="" width="46" height="46">', h, count=1)
        h = h.replace("Mini-pelle, plaque vibrante, taille-haie, broyeur : le bon outil pour chaque chantier.",
                      "Nacelle, broyeur, rogneuse de souche, taille-haie : le bon outil pour chaque chantier.", 1)
        h = h.replace('<h1><span data-titre-travaux>', pastille(True) + '\n      <h1><span data-titre-travaux>', 1)
        # le bloc « équipe » (présentation) est remplacé par le bloc entreprise
        h = re.sub(r'<section class="s">\s*<div class="wrap pres">.*?</section>\n', lambda m: bloc_entreprise(), h, count=1, flags=re.S)
        if PAIRES:
            h = re.sub(r'(<div class="aa">).*?(\n    </div>\n    <div class="remonte">)', lambda m: m.group(1) + "\n" + paires_vraies() + m.group(2), h, count=1, flags=re.S)
            h = h.replace("Un aperçu de ce qu'on fait dans les jardins du secteur : création, terrasse, entretien, clôture.",
                          "De vrais chantiers de l'entreprise qui intervient chez vous : élagage, abattage, haies, gazon.", 1)
            h = h.replace("Création, terrasse, entretien, clôture : le résultat en images.", "De vrais chantiers, en images.", 1)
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
        if len(PHOTOS_PAGE.get(nom, [])) >= 2:
            sec = section_photos(PHOTOS_PAGE[nom]) + sec
        for ancien, nouveau in REMPLACE.get(nom, {}).items():
            classe = ' class="entier"' if "avant-apres" in nouveau else ""
            h = re.sub(r'<img src="photos/' + ancien + r'\.webp" alt="[^"]*"',
                       lambda m: f'<img{classe} src="photos/{nouveau}.webp" alt="{E(PH[nouveau] + " – " + VILLE)}"', h, count=1)
        h = h.replace('<section class="s sable" id="faq">', sec + '<section class="s sable" id="faq">', 1)
    elif nom == "mentions-legales.html":
        return h.replace("<h2>Hébergement</h2>", f"<p>Les travaux d'élagage, d'abattage, de dessouchage, de taille de haies, de débroussaillage et de pose de gazon sont réalisés par <b>{NOM}</b> (Manolo Reyes, entrepreneur individuel, SIRET 511 517 419 00012, 17 bis place Jean Jaurès, 62300 Lens).</p>\n\n<h2>Hébergement</h2>", 1)
    elif nom in TUNNELS or nom in PAIRE_TUNNEL:
        if nom in TUNNELS:
            h = re.sub(r'(<div class="bandeau"[^>]*>\s*<div class="wrap">)', lambda m: m.group(1) + "\n    " + pastille(False), h, count=1)
        if nom in PAIRE_TUNNEL:
            h = re.sub(r'<figure class="paire">.*?</figure>', lambda m: paires_vraies(PAIRE_TUNNEL[nom]), h, count=1, flags=re.S)
        return h.replace("</style>", CSS + "</style>", 1)
    else:
        return h.replace("</style>", CSS + "</style>", 1) if "Certaines photos sont des illustrations" in h and 'class="avis' in h else h
    if 'data-carrousel' in h:
        h = h.replace("</body>", CARROUSEL_JS + "\n</body>", 1)
    return h.replace("</style>", CSS + "</style>", 1)
