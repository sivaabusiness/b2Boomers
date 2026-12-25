# Tests A/B — allopaysagisteartois.fr

## look (PRÉPARÉ le 25/12/2026, PAS LANCÉ — lancement après le 31/12, avec le « oui » de l'utilisateur)
- Idée : la présentation du site (vraies photos de Reyes en haut de page et dans les choix, haut de page « version C »
  + vert pâle sur ordinateur, photo nette derrière le titre sur téléphone, petites photos sous « Ce qui est inclus »).
- A : le site en ligne au 25/12, où seule la fausse photo d'équipe IA est remplacée (chantier-propre ; équipe de Reyes
  sur Élagage, Haies, Entretien). B : la nouvelle présentation (PR 19). Commun à A et B : la coche « Un seul appel pour fixer le rendez-vous ».
- Pages : l'accueil et les 10 pages de services. B = pages à part (accueil-b.html, <page>-b.html, noindex) ; le petit script
  du haut de la page A y envoie les visiteurs B (adresse de la pub gardée, gclid compris). Les formulaires devis-* : A pour tous.
- Mesure principale : part des visiteurs qui choisissent un service (« Service choisi », tableau A/B de /demandes).
  Il y a trop peu de formulaires envoyés pour trancher dessus.
- Durée : environ 4 semaines (~13 visites de pub/jour) ; seul un gros écart sera visible (ex. 26 % contre 40 %).
  Si A et B sont proches : on garde B (vraies photos).
- Générateur : AB_TEST = "look" (gen_site.py) fabrique A et B d'un coup ; AB_TEST=0 = pas de test, A pour tous ;
  LOOK=B AB_TEST=0 = B pour tous (fin du test si B gagne, prompt M4 : passer B dans le générateur, retirer les pages -b).
- Au lancement : mettre « look » dans la section « Test A/B en cours » de CLAUDE.md, puis plus AUCUN changement visible.

## etape1-prestations (pas lancé : version B appliquée à tous le 09/12/2026)
- Décision du 09/12 : test abandonné, trafic trop faible pour conclure (plusieurs semaines pour 50 visites par version).
  Le format B (étape 1 visible) marche déjà sur les pages devis-*, et A ne produisait aucun formulaire commencé.
  Suivi : formulaires commencés sur ces 11 pages, 2 semaines avant / 2 semaines après le 09/12 (tendance, pas preuve).
  La place du test est libre pour une autre idée (voir IDEES_TESTS_AB.md).
- Sorte : petit test (un seul élément : l'étape où démarre le formulaire).
- Pages : les 11 pages de prestations (creation-jardin, terrasses, entretien-jardin, elagage-abattage, allees-cours-pavage,
  gazon-engazonnement, murets-enrochement, clotures-portails, plantations-massifs-haies, arrosage-automatique-bassin).
- A (actuelle) : le formulaire s'ouvre à l'étape 2 (nom, téléphone, commune), la prestation déjà choisie.
- B : le formulaire s'ouvre à l'étape 1 (choix précis du travail en gros boutons), puis l'étape 2.
- Pourquoi (M2 du 09/12) : sur mobile, 37 visites de pub, aucune demande ; creation-jardin : 12 vues, personne ne commence le formulaire.
- Ce qu'on attend : plus de formulaires commencés et envoyés en B.
- Fin au plus tôt : 50 visites par version ET 7 jours. Fin au plus tard : 42 jours, puis on garde A.
- Mise en ligne : AB=1 python3 -I generateur/gen_site.py site-paysagiste-artois, puis vercel --prod.
- Fin du test (prompt M4) : regénérer sans AB=1 et, si B gagne, passer la version B dans le générateur.

## phrase-etape2 (ARRÊTÉ le 19/12/2026 — B gardé pour tous)
- Arrêt décidé par l'utilisateur le 19/12 : site en panne 46 h les 17-18/12 (2 jours sur 3 perdus), trafic trop faible
  pour trancher, et le formulaire mobile (choix sous l'écran) devait être corrigé tout de suite. Pas de gagnant mesuré :
  B gardé parce que c'est la formulation de Léo (skill), pas sur les chiffres.
- En même temps (même mise en ligne) : formulaire entier dans le 1er écran mobile, « Étape 1 sur 2 · 30 secondes »,
  « Remplissez le formulaire pour obtenir un prix en 2 minutes », choix en gras avec flèche. Mesure 7 jours avant le test suivant.
- Test suivant prévu : « look » (photo du haut, fond des pages services, photos des choix, couleur du bouton Appeler).
- Idée n°6 / IDEES_TESTS_AB.md n°4. Fuite visée (stats du 16/12) : 29 services choisis → 6 formulaires commencés (79 % s'arrêtent à l'étape 2).
- A : « Étape 2 sur 2 · c'est presque fini » · B : « Étape 2 sur 2 · 30 secondes pour obtenir votre prix » (formulation de Léo : « 30 secondes » + promesse de prix, cohérente avec les recherches « prix »). Rien d'autre ne change.
- Où : les 15 pages à formulaire (prestations, devis-*, devis.html), mobile et ordinateur.
- Lancé le 16/12 (mise en ligne avec le moteur 2). Le générateur l'allume par défaut ; AB=0 pour l'éteindre (fin du test, M4).
- 1re lecture : 23/12. Verdict au plus tôt : 50 visites par version ET 7 jours ; au plus tard le 27/01/2027 (42 jours), puis on garde A.
- Verdict : contacts (formulaires + clics). Minimum 50 visites par version et 7 jours ; 42 jours maximum, puis on garde A.
- À savoir : avec ~13 visites de pub par jour, seul un très gros écart sera détectable ; un résultat « pas de gagnant » est probable.
