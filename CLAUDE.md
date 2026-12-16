# Mémoire du projet — Allô Paysagiste Artois (lu à chaque session)

Ce fichier contient ce qui ne change pas souvent. Les chiffres du jour vont dans
campagne/JOURNAL_CAMPAGNE.md (le lire au début de chaque session, dernières lignes).

## Avant de répondre à « qu'est-ce que je fais ? » ou à une question Ads / site
Croiser, dans cet ordre :
1. Les skills de Léo : B2Boomers/Pack_B2Boomers/google-ads-locale/SKILL.md + references/pilotage-campagne.md
   (Ads) et site-paysagiste-artois/CLAUDE.md (site).
2. Le dossier connaissances/ : ce que l'utilisateur m'a donné en plus (coachings, discussions en live).
   Chaque fichier dit sa source et sa durée de vie. Le plus récent gagne ; le skill gagne sur tout le reste.
3. Ce fichier (faits du projet) et les dernières lignes du journal (chiffres du moment).
Puis répondre avec la règle appliquée et le chiffre qui la justifie. Si une info manque, le dire.

Fichiers de connaissances :
- connaissances/coaching-leo-google-ads.md : le document de Léo « lire, réagir, optimiser » (stades, seuils,
  annonces, site P7, négatifs, conversions, où cliquer, routine).
- connaissances/analyser-une-campagne.md : PDF « Analyser une campagne » + prompt A1 (= P1) : l'audit en 8 étapes,
  lecture fine (taux d'impressions, rouge, CPC payé), symptôme → action, artisans. Originaux dans connaissances/sources/.
- connaissances/atelier-ads-direct-2026-10-25.md : atelier live de Léo du 25/10 (prompts L1-L4, personnalisateurs,
  enchères par commune de l'Atlas, négatifs « dans le vent », taux d'impressions RR, prospection artisans). Le plus ancien :
  les documents du 07/11 gagnent. Écart ouvert : ajustements Atlas par commune repoussés au P5 alors que Léo et le skill
  les veulent dès le lancement.
- connaissances/coaching-leo-2026-12-06.md : coaching du 06/12, LE PLUS RÉCENT (décembre creux : couper vers le 15 ce qui ne
  donne rien, relancer en janvier, pas de hausse de budget en saison creuse ; 10 clics/jour mini ; âge/appareils ; choix du
  formulaire en lignes 4 → 18 % ; estimation du prix ; artisans). 5 points contraires au skill listés en bas du fichier,
  dont le bouton « Appeler » compté en conversion (le skill dit secondaire) : décidé le 16/12 : on ne change rien.
- connaissances/coaching-leo-espace-negatifs-decembre.md : coaching de décembre (date à confirmer, après le 06/12) : termes de
  recherche triés par coût, jamais un terme qui a converti ; 10 clics/jour ; entretien = payé une fois ; le nouvel espace de Léo
  (artisans, encaissements, justifier chaque changement) ; vendre le pack avant ; ?moi=1 pour tester sans fausser les stats.
- connaissances/kit-mesures-tests-ab.md : kit Mesures & Tests A/B (12/11, complété après le 11/12) : lecture des stats du site,
  règles des tests A/B, pages par service seulement à 10 clics/jour par groupe, NOUVEAU modèle « page unique ». ÉCART OUVERT :
  Léo dit « ancien modèle + fuite entre service choisi et formulaire commencé → ne rien tester, passer à la page unique » :
  c'est notre cas, et le test phrase-etape2 du 23/12 va contre. À trancher avec l'utilisateur.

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
  - ArboGrimp (cité dans le journal du 03 au 05/12) : n'achète plus de demandes (confirmé par l'utilisateur le 16/12).
    Ses mentions dans le journal sont de l'historique ; les demandes d'élagage/entretien vont à Reyes.
  - Bassin : AUCUN acheteur. La seule demande bassin (25/11) a été gérée par ArboGrimp ; aucune autre reçue depuis
    (utilisateur, 16/12). Les mots-clés bassin du groupe Aménagement paient des demandes invendables.
- Zone d'intervention : 40-50 km autour de Lens.
- Conversions Google : vérifiées par l'utilisateur le 16/12 (clic sur le numéro pas compté comme demande).
- Alertes Telegram du rapport quotidien : reçues chaque jour par l'utilisateur (seuils de coupe, clic tél., CTR…).

## Règles de décision (Ads) — la référence, c'est le skill de Léo
- LIRE AVANT TOUT CONSEIL Google Ads : B2Boomers/Pack_B2Boomers/google-ads-locale/references/pilotage-campagne.md
  (pack 2.8.0, coachings de Léo). En cas de différence avec ce fichier ou avec mes habitudes, LE SKILL GAGNE.
  Si les chiffres du compte contredisent une règle du skill, le dire à l'utilisateur, ne pas trancher seul.
- L'essentiel : un changement puis 72 h (négatifs exceptés) ; enchères +20-30 % maxi, jamais ×2 ;
  accélérer = +5 €/jour de budget (plafond tapé tous les jours ou artisan closé), jamais +10 € d'un coup ;
  100 clics avant toute décision d'enchère, 10-15 VRAIES demandes avant P5 ; 3-4 groupes maxi.
- Couper (pause, jamais supprimer) : > 60 € sans demande ; 1 demande puis 100-150 € sans la 2e ;
  > 50 € la demande ; une semaine sans demande. L'argent libéré va dans ce qui marche (+5 €).
- Repères : CTR < 7 % mauvais, < 10 % = titres à retravailler (P3), 15-25 % très bon ;
  conversion 2-3 % correct, 10 %+ très bien ; coût par demande 20-40 € normal, > 50 € on coupe.
- Vraies demandes = formulaires + appels reçus (Telegram, /demandes). Un clic sur le numéro n'est PAS
  une demande ; la conversion « clic sur le numéro » doit être secondaire (P6).
- Négatifs (P4) 2 fois par semaine, avec ET sans accents. « prix », « tarif », « combien », « devis gratuit »
  ne sont PAS des négatifs.
- Ne jamais comparer la campagne à d'autres (autres membres, « prix du marché »). Jamais une recommandation Google.
- Titre épinglé n°1 = service + {LOCATION(City):…}, pas de ville en dur, ≤ 25 caractères.
- Avant de conseiller, vérifier aussi : qui achète ces demandes, et l'accord annonce / page d'arrivée.

## Écarts connus avec le skill (décidés avec l'utilisateur, à garder en tête)
- Les annonces mènent aux pages de service (le skill dit : accueil ?travaux=). Gardé car la page Clôture
  convertit à ~9 % et l'accueil à 0 sur 13 visites de pub. Les liens annexes vers les tunnels devis-*
  sont contraires au skill (« jamais une page tunnel ») et à 0 demande : à corriger.
- 1er écran : Léo veut « service + département », mais les artisans couvrent 40-50 km autour de Lens, pas
  tout le Pas-de-Calais (Calais, Boulogne sont hors zone). On garde « Lens, Béthune, Arras et 40 km autour » :
  écrire « tout le Pas-de-Calais » serait faux.

- Seuils de coupe : Léo les donne par zone (= par campagne). On les applique AUSSI par groupe d'annonces, sur toute
  la vie du groupe, pour séparer ce qui marche de ce qui ne marche pas (décidé avec l'utilisateur ; Aménagement mis
  en pause le 16/12 à ~80 €/demande). Possible parce que le budget est limité (part perdue « budget » ~47 % au 12/12) :
  l'argent du groupe coupé part dans Clôture et Élagage. Si la campagne ne dépensait plus son budget, revoir (Léo, 05/12 :
  ne pas mettre de groupe en pause pour que la campagne dépense).

## Règles du site
- Voir site-paysagiste-artois/CLAUDE.md (règles du kit : moteur api/ lib/ demandes.html intouchable
  sans prompt du kit, un seul test A/B, pas de faux avis ni fausse urgence, pas de pop-up ni d'outil externe).
- Champ « nom » obligatoire pour le moteur : un test qui le retire demande un prompt du kit.
- Trafic ≈ 12-15 visites de pub/jour : un test A/B ne peut viser que tout le site ; un test d'une seule
  page est impossible (Léo : 10 clics/jour minimum sur le groupe). Léo : un seul changement de site à la fois.
- Corrections P7 de Léo pas encore faites : bouton « ← Modifier » de l'étape 2 (« tunnel sans bouton retour »),
  « Étape 1 sur 2 · 30 secondes », phrase « Remplissez le formulaire pour obtenir un prix en 2 minutes »,
  avis juste sous le 1er écran.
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
