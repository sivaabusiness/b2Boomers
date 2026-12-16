# Analyser une campagne (PDF de Léo) + prompt A1 — ce qu'ils ajoutent au skill

Sources : connaissances/sources/Analyser_une_campagne_Google_Ads.pdf et A1_audit_campagne.txt
(donnés par l'utilisateur le 16/12/2026 ; MAJ Léo du 07/11, pack 2.8.0). Durée de vie : tant que le pack reste en 2.8.x.
Le skill gagne en cas de différence. Le A1 = le P1 du skill (même ordre d'audit) : « fais le P1 » suffit.

## Quand l'utilisateur demande « analyse ma campagne » / « où j'en suis » / « fais le A1 »
Suivre l'ordre des 8 étapes du A1 (= P1 de pilotage-campagne.md) :
1 dépense · 2 conversions (vraies demandes) · 3 groupes · 4 taux d'impressions RR · 5 mots-clés de tête ·
6 annonces · 7 termes de recherche · 8 UNE décision (laisser / accélérer / diffuser / resserrer / couper).
Variables à demander si elles manquent : vraies demandes depuis le lancement (Telegram, /demandes),
état de l'artisan (pas encore / en test / closé), dernier changement et sa date.
Rendu : un tableau court par étape, « MA DÉCISION » en 3 lignes (laquelle, le chiffre, quand regarder),
les 3 titres les plus nuls, les 5 termes à exclure. Aucune écriture.
Chez nous : p1.py + termes.py + conversions.py couvrent les étapes 1, 2, 3, 4, 7 ; il manque encore les
étapes 5 (mots-clés de tête : rouge, CPC max vs moyen → mots_cles_etat.py) et 6 (titres : à lire).

## Les 5 règles qui encadrent tout
1. On ne touche qu'à ce qui a un problème. Une campagne qui marche, on n'y touche pas.
2. Un changement puis 72 h (une modif d'enchère = 3-4 jours de réapprentissage). Négatifs exceptés.
3. Budget quand ça marche, enchères quand ça ne diffuse pas. Jamais l'inverse.
4. On décide sur du volume : coût par demande à partir de 4-5 demandes ; 3 clics par groupe, ça ne s'analyse pas.
5. On coupe vite (vraies demandes) : > 60 € sans demande ; 1 demande puis 100-150 € sans la 2e ; > 50 € la
   demande ; une semaine sans demande. Pause, jamais suppression.

## Lecture fine (ce que le skill dit moins)
- Taux d'impressions RR : 30-45 % = de la marge ; ~80 % très bien (plafond, pas un objectif) ; 90 % = tout capté,
  seul levier le CTR. Bas + budget non dépensé → enchères +20 %. Bas + budget dépensé + demandes → budget +5 €.
- Opportunité : petit groupe à 20 % de CTR, 13 % de taux d'impressions, clic à 1,33 € (exemple de Léo : le portail)
  → presque personne n'enchérit : on le garde, on cherche l'artisan qui le fait. (Chez nous : Clôture & portail.)
- Rouge « enchère insuffisante » = bon signe. Pas de rouge + CTR énorme = surpayé → baisser (1,60 → 1,30 → 1,10).
  Enchère réclamée énorme = le concurrent n°1 (souvent en enchères auto) : indicatif, on ne le suit pas.
- CPC max ≠ CPC payé. Regarder l'enchère au niveau du mot-clé, pas du groupe.
- Mot à gros panier sans impression (réclamé 6 €, on est à 1,80) → +20-30 %, 72 h, puis +20 % si rien.
- Groupes : bien réparti = 20-40 € par groupe ; un groupe qui mange tout = normal s'il rapporte ;
  dilué (15 groupes, 3-4 clics) = rien d'analysable avant 500 € et 3 semaines. 100-150 mots-clés pour la campagne, 200 = trop.
- Mots-clés avec intention seulement : « entreprise d'aménagement paysagiste » oui ; « mur en pierre »,
  « terrasse extérieure en pierre » non (curieux qui veulent voir des photos). Un mot principal qui regroupe
  (« entretien de jardin ») vaut mieux que dix mots précis.
- Conversions : Google > demandes reçues = clics fantômes ou doublons (appel + formulaire = 2) ; conversion à 0,75 =
  clic attribué en partie ; Google < demandes = cookies refusés. Coût par demande = dépense ÷ VRAIES demandes.
  « 9 € la demande, c'est la chance du débutant, on ne généralise pas. »
- Décision LAISSER : budget dépensé, CTR ≥ 10 %, demandes qui tombent, coût par demande ≤ 40 €.
- RESSERRER : budget dilué → 3-4 groupes, le reste en veille, concentrer sur ce qui fait signer vite.
- Une zone qui a déçu deux fois : « mode sécurité » ou rien. Jamais 20-30 €/jour sur une zone qui a déçu deux fois.

## Annonces (étape 6)
- Score : « médiocre » = mauvais ; « moyen » = ça va ; « excellent » ne sert à rien. LIRE ses annonces.
- Bons titres : « Devis & Déplacement Gratuits », « Visite & Devis Gratuits », « Devis Sans Engagement »,
  « Devis Écrit Avant Travaux », « On Vous Rappelle Sous 24 h », « Artisan Local Assuré » (si vrai),
  « Obtenez Un Prix Aujourd'hui », « Contactez-Nous ». Accroche problème (« Branche Qui Touche La Maison »).
- Poubelle : « Un Humain Vous Répond », technique (corde, nacelle, étêtage, déchets broyés, bois mort retiré),
  « mise en relation », « partenaire », « votre devis par téléphone ».
- Cohérence mot-clé ↔ titre ↔ page : si on cible « prix / tarif », le mot prix dans un titre ET sur la page
  (« remplissez le formulaire pour obtenir un prix en 2 minutes ») → score de qualité ↑, clic moins cher.
- « pas cher » attire les radins : ne pas l'écrire ; dire « prix honnête », « tarif raisonnable », promettre un prix.
  (Donc le négatif « pas cher » ajouté le 12/12 est cohérent avec Léo : on le GARDE.)
- Images : un compte neuf est refusé, réessayer chaque semaine ; ça monte le CTR.

## Termes de recherche (étape 7)
Tous les groupes, 100 lignes par page, toute la période. Hors service / hors zone / noms propres → négatif
campagne en expression ; 2-3 bons termes non ciblés → mots-clés. Un mauvais terme en ramène 3 le lendemain : 2 fois par semaine.

## Demandes et artisans (« ce qui vaut de l'or »)
- Réactivité après l'envoi : noter la date du rendez-vous, rappeler le client dans l'heure après (« ça s'est passé comment ? »).
- Relancer aussi par mail (les gens âgés lisent leurs mails).
- Un artisan qui ne rappelle pas deux demandes gratuites, ou ne veut que des chantiers à 20 k€ : on le remplace.
- Artisan qui trouve la zone trop loin : lui demander un collègue qui prend ce secteur.
- Une demande annulée (« c'est à la commune de payer ») : prendre le numéro de qui gère, l'envoyer à l'artisan.
  La commune paie plus cher qu'un particulier.
- Un seul compte Google Ads pour toutes les zones ; une zone = une campagne, jamais deux départements fusionnés.
- Les estimations (Atlas) restent des estimations : seules les campagnes disent la vérité.

## Site
- A/B test à nombre de clics égal, jamais « je teste 1-2 jours ». Aucun pop-up.
- Bandeau devis en haut de page et encadrés « déplacement et devis gratuits sous 24 h » : demandes pas chères.
- La page promet un prix : « remplissez le formulaire pour obtenir un prix en 2 minutes ».

## Outillage
- Manips simples (budget +5 €, +20 % sur toutes les enchères, images) : à la main en 2 clics, pas besoin de script.
- Mode expert dans Google Ads (Paramètres) si des colonnes manquent.
- Regarder sur PC, dates « depuis le début de la campagne », Telegram ouvert à côté pour compter les vraies demandes.
