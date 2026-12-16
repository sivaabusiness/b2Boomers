# Tests A/B — allopaysagisteartois.fr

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

## phrase-etape2 (EN COURS — lancé le 16/12/2026)
- Idée n°6 / IDEES_TESTS_AB.md n°4. Fuite visée (stats du 16/12) : 29 services choisis → 6 formulaires commencés (79 % s'arrêtent à l'étape 2).
- A : « Étape 2 sur 2 · c'est presque fini » · B : « Étape 2 sur 2 · 30 secondes pour obtenir votre prix » (formulation de Léo : « 30 secondes » + promesse de prix, cohérente avec les recherches « prix »). Rien d'autre ne change.
- Où : les 15 pages à formulaire (prestations, devis-*, devis.html), mobile et ordinateur.
- Lancé le 16/12 (mise en ligne avec le moteur 2). Le générateur l'allume par défaut ; AB=0 pour l'éteindre (fin du test, M4).
- 1re lecture : 23/12. Verdict au plus tôt : 50 visites par version ET 7 jours ; au plus tard le 27/01/2027 (42 jours), puis on garde A.
- Verdict : contacts (formulaires + clics). Minimum 50 visites par version et 7 jours ; 42 jours maximum, puis on garde A.
- À savoir : avec ~13 visites de pub par jour, seul un très gros écart sera détectable ; un résultat « pas de gagnant » est probable.
