# Mémoire du projet — Allô Paysagiste Artois (lu à chaque session)

Ce fichier contient ce qui ne change pas souvent. Les chiffres du jour vont dans
campagne/JOURNAL_CAMPAGNE.md (le lire au début de chaque session, dernières lignes).

## Le modèle
- Site de demandes de devis allopaysagisteartois.fr + campagne Google Ads « Paysagiste Artois »
  (compte 2913512599, CPC manuel, budget partagé 20 €/jour). Les demandes sont vendues à des artisans.
- Une demande n'est transmise qu'à UNE entreprise (mentions légales : « transmise à une entreprise locale »).
  Le site promet « vos coordonnées ne sont jamais revendues » : ne jamais vendre la même demande à deux artisans.
- Artisans (qui achète quoi, à quel prix) :
  - Reyes élagage (Manolo Reyes, Lens) : élagage, abattage, haies, tonte. 126 €/demande. Avis et photos autorisés.
  - JS Aménagement (Jonathan Sueur, Avion) : clôtures, portails, terrasses, création, gazon, tonte. Pack de 5 = 935 € (187 €/demande).
    Autorisation photos/logo/avis PAS signée : rien de JS sur le site tant qu'elle ne l'est pas.
  - Prix d'une demande de tonte : à fixer avec eux (elle rapporte moins à l'artisan).

## Règles de décision (Ads)
- Coût par demande maximum = la moitié de ce que paie l'artisan (élagage 63 €, JS ~93 €).
- Un seul changement à la fois par groupe ; 72 h sans toucher après un changement de titres/enchères
  (les négatifs et les corrections de liens cassés restent permis).
- Groupe qui convertit mais un peu trop cher → baisser les enchères (−15 à −20 %).
  Groupe qui ne convertit presque pas alors que d'autres convertissent et manquent de budget → pause.
- Juger un groupe sur le coût par demande (appels compris), pas sur le CTR ni le CPC.
- Seuil pour juger : dépense ≈ 2 × coût par demande maximum (élagage : 120 €).
- Avant de conseiller, vérifier : qui achète ces demandes, le coût par demande, les recherches tapées
  (termes.py), l'accord annonce / page d'arrivée.

## Règles du site
- Voir site-paysagiste-artois/CLAUDE.md (règles du kit : moteur api/ lib/ demandes.html intouchable
  sans prompt du kit, un seul test A/B, pas de faux avis ni fausse urgence, pas de pop-up ni d'outil externe).
- Champ « nom » obligatoire pour le moteur : un test qui le retire demande un prompt du kit.
- Trafic ≈ 12-15 visites de pub/jour : un test A/B ne peut viser que tout le site ; un test d'une seule
  page est impossible (Léo : 10 clics/jour minimum sur le groupe). Les changements évidents s'appliquent sans test.
- Les pages par service restent : ce sont elles qui convertissent (clôture ≈ 9 %) et elles servent au référencement.

## Façon de travailler
- L'utilisateur lance les scripts Google Ads sur son Mac depuis ~/Desktop/b2Boomers-claude-gracious-hypatia-tvrggh
  (ZIP de la branche, pas un clone git : il faut retélécharger le ZIP après chaque nouveau script ;
  mettre l'ancien dossier à la corbeille d'abord). Identifiants : ~/Desktop/B2Boomers/Pack_B2Boomers/env.local.txt
  (jamais affiché, jamais commité). Les --apply sont lancés par l'utilisateur, après un --dry.
- Mise en ligne du site (vercel --prod) seulement après un « oui » de l'utilisateur, captures avant/après d'abord.
- Jamais de nom ou téléphone de client dans le dépôt ni dans un service externe.
- Répondre en français simple. Dire franchement quand une idée de l'utilisateur est mauvaise, avec les chiffres ;
  dire « je ne sais pas » quand l'info manque, et demander la donnée plutôt que deviner.

## Ce qui manque encore (à demander)
- Capacité des artisans (combien de demandes par mois ils peuvent prendre), prix de la tonte.
- Prix de départ de JS (fourchettes pour la page creation-jardin).
- Combien de demandes ont abouti à un chantier (taux de signature) : c'est ce qui dit si l'artisan rachètera.
- Saisonnalité par service (quels mois pour création, gazon, élagage, clôture).
