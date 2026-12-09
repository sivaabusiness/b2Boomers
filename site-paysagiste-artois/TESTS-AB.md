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
