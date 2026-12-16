# Atelier Ads en direct de Léo (25/10/2026) — ce qu'il ajoute au skill

Source : ressource de Léo « Atelier Ads en direct » (session live du 25/10/2026), collée par l'utilisateur le 16/12/2026.
Original : connaissances/sources/atelier_ads_direct_2026-10-25.txt.
Durée de vie : c'est le plus ANCIEN des documents de Léo qu'on a (le coaching et « Analyser une campagne » sont du 07/11).
En cas de différence : le skill gagne, puis les documents du 07/11, puis celui-ci.

## Les prompts L1 à L4 (« Prompts session optimisation Google Ads »)
Pas dans le dépôt : ils sont dans l'espace de Léo (Ressources → outil rouge). Chez nous, leur travail est déjà couvert :
| Prompt | Ce qu'il fait | Chez nous |
|---|---|---|
| L1 état des lieux | chiffres, titres, zones, termes hors sujet + ce qu'ils ont coûté | P1 (p1.py, termes.py). Ajouter « combien j'ai dépensé dans le vent » au P4 |
| L2 personnalisateurs | ville de la personne dans le titre + condition mobile / PC | FAIT : {LOCATION(City)} et {=IF(device=mobile,…)} dans rsa.json |
| L3 zones de l'Atlas | +15/+20 % sur les communes recommandées, exclusion des autres | PAS FAIT (voir « Écart » ci-dessous) |
| L4 négatifs | AJOUTER les termes hors sujet en négatifs (les lister ne sert à rien) | P4 (negatifs.py, p4.py) |

## Ce qui est nouveau ou plus précis
- Après une grosse séance de réglages : 3 jours sans rien toucher. Avec un petit budget, plutôt PLUS de 3 jours entre deux changements.
- Négatifs : l'effet boule de neige (un mauvais terme en ramène 3 le lendemain, 15 le surlendemain). Ordres de grandeur
  vus en live : 5 % à 35 % du budget dans le vent les premiers jours. 1 à 2 fois par semaine ; une fois par mois = on brûle de l'argent.
  Campagne qui démarre avec « zéro négatif à ajouter » = normal, attendre 2-3 jours.
- Taux d'impressions RR (colonne « RR » dans Mots-clés → Colonnes) : à 34 %, la zone peut donner environ 3 fois plus
  de demandes ; à 85 %, la zone est petite, pas la campagne. Plus fiable que le « zone épuisée à X €/jour » de l'Atlas.
  À lire seulement après avoir vraiment dépensé.
- Rouge partout + très peu d'impressions + budget pas dépensé = enchères vraiment trop basses (là seulement, on monte).
- Campagne qui ne dépense pas : manip à la main (Mots-clés → tout cocher → Modifier → CPC max 1,80 €, puis 2 €).
  Chez nous, c'est le P2 du skill (kickstart seulement si elle ne dépense RIEN ; sinon +20-30 % maxi). Pas notre cas.
- Une campagne met 2-3 jours à vraiment dépenser ; un jour de tempête, Google dépense plus (élagage : normal).
- Lecture par groupe : un petit groupe à très fort CTR (dessouchage à 45 %) = personne n'enchérit, demandes faciles : on garde.
- Conversions par mot-clé : regarder ce qu'a coûté chaque mot-clé qui a converti, mais ne rien enlever tant que la dépense est faible.
- Petit volume (budget jamais dépensé malgré des CPC élevés) : ajouter un service. Avec 10-15 €/jour, 4 services maxi ;
  un groupe de plus seulement si le budget n'est pas dépensé (cohérent avec « 3-4 groupes » du skill).
- Gros chantiers (création de jardin : 2-3 semaines par chantier) : moins de demandes, vendues plus cher.
  Un forfait de 10 par mois en gros chantiers suffit à remplir un artisan.
- Prix par TYPE de demande : certaines niches se vendent avec une valeur différente selon la demande (exemple de Léo :
  une demande « Diogène » compte double). Utile pour fixer le prix de la tonte (moins cher) et de la création (plus cher).
- Petite zone (~2 000 recherches/mois) : guère plus qu'un forfait de 3-5 demandes par artisan. Grande zone que l'artisan
  ne couvre qu'en partie : un 2e artisan sur l'autre moitié.

## Artisans (prospection et vente)
- Au-delà de Maps : Pages Jaunes, annuaires, Instagram (« élagage + ville » : petits comptes de jeunes).
- Ne pas prendre le premier : en appeler plusieurs et choisir.
- Au téléphone, insister : la valeur se comprend à la 3e-4e explication.
- Prospect qui ne répond pas : « on avait un rendez-vous, je ne peux pas laisser ça périmer, dispo ce soir ? sinon je vois quelqu'un d'autre ».
- « On me vendait déjà des demandes à 20 € » → « pourquoi tu as arrêté ? »

## Site
- Encadrés « déplacement et devis gratuits sous 24 h » bien visibles : oui.
- Avis « exemple », faux réseaux sociaux, fausse fiche Maps : jamais (déjà la règle du kit).

## Écarts avec notre campagne (à trancher avec l'utilisateur, je ne décide pas seul)
1. Enchères par commune de l'Atlas (L3). Léo dit « le réflexe à chaque lancement, avant de lancer » ; le skill aussi
   (SKILL.md : appliquer les ajustements de la fiche dès la création, +25 % maxi, « à exclure » → −30 %). Nous, le 06/12,
   on les a repoussés au P5 (après 10-15 demandes). Les fiches sont déjà là (campagne/fiches_elagage/).
   À faire, si l'utilisateur est d'accord : un seul changement, puis 72 h, et JAMAIS de commune hors des 40-50 km de Reyes/JS
   (Léo : « compare avec mes zones actuelles, n'ajoute pas de communes qui étaient exclues »). Le skill gagne sur Léo : −30 %, pas exclusion.
2. « Mets "dans tout le [département]" sur le site » et « prends le département » pour le ciblage : NON chez nous
   (écart déjà décidé, voir CLAUDE.md) : les artisans couvrent 40-50 km autour de Lens, pas Calais ni Boulogne.
   Le conseil sous-jacent reste bon : peu de place pour les villes en haut du site, le formulaire doit remonter.
3. « Couper la zone si 130 € pour 2 demandes et budget ric-rac » : les seuils du skill (07/11) priment
   (> 50 € la demande, 1 demande puis 100-150 € sans la 2e…).
