# Kit Mesures & Tests A/B de Léo — « Optimiser son site : mesurer, lire ses stats, tester deux versions »

Source : guide du kit (coaching n°8 du 12/11/2026), complété après le 11/12/2026 (il parle du nouveau modèle de site
« en une seule page »). Collé par l'utilisateur le 16/12/2026. Original : connaissances/sources/kit_mesures_tests_ab_2026-11-12.txt.
Les prompts M2 à M5 du kit ne sont PAS dans le dépôt (à demander à l'utilisateur s'il faut les suivre à la lettre).
Durée de vie : tant que le modèle de site ne change pas. Règle de site : ce kit + site-paysagiste-artois/CLAUDE.md.

## Avant tout : est-ce bien le site le problème ?
- CTR sous 7 % → ce sont les annonces, pas le site. Moins de 5 visites de pub/jour → la campagne et l'artisan d'abord.
- Le site n'est jamais une raison d'attendre.

## Repères
- Conversion (formulaires envoyés ÷ visites de pub) : 3 % = minimum rentable ; 5-10 % = objectif ; 10 %+ = excellent, on n'y touche plus.
  Chez nous au 16/12 : 4 formulaires / 145 visites de pub = 2,8 % → SOUS le minimum : il y a une fuite, c'est la priorité.
- Lire seulement à partir de ~50 visites de pub (pas tous les matins : variance).
- Ordre de lecture (filtre Pub Google) : 1 volume par groupe ; 2 conversion ; 3 haut de page (« ne choisissent jamais de service »,
  temps) ; 4 tunnel (service → commencé → téléphone → envoyé) ; 5 mobile contre ordinateur.
- Diagnostics :
  - 70 % ne choisissent aucun service + moins de 15 s sur le site → titre, photo, preuve ou 1er bouton… OU de mauvais visiteurs :
    regarder d'abord les termes de recherche (négatifs). (Chez nous : piste du trafic Aménagement, voir le journal du 16/12.)
  - Perte entre « service choisi » et « commencé » → la 2e étape ne rassure pas (trop de questions, trop de champs).
  - Perte avant « téléphone saisi » → donner son numéro fait peur.
  - Beaucoup d'« info manquante » → un champ mal compris (souvent code postal / commune).
  - Mobile 2 fois plus bas que l'ordinateur → affichage : relecture sur téléphone, pas un test.
  - Bouton sous 1 % des vues → petit test (autre texte ou autre place).
- Un clic sur le numéro n'est JAMAIS une demande (même règle que le skill).
- Microsoft Clarity inutile (bandeau cookies).

## NOUVEAU MODÈLE (depuis le 11/12) : le site en une seule page — CONCERNE DIRECTEMENT NOTRE SITE
- Une seule page, le devis tout en haut, en deux temps dans la même page (tuiles du service, puis 1-2 questions, téléphone, code postal).
- Règle de Léo : site encore sur l'ancien modèle (accueil + pages devis-…) ET la plupart des visiteurs s'arrêtent entre
  « service choisi » et « formulaire commencé » → NE RIEN TESTER, passer d'abord à la page unique (dernier pack de l'étape 2,
  prompt A), en dehors de tout test.
- Chez nous : ancien modèle (accueil + 11 pages de service + devis-*), et la fuite est exactement là (16/12 : 29 services choisis
  → 6 formulaires commencés, 79 % s'arrêtent). Donc, selon Léo, le test phrase-etape2 du 23/12 ne devrait pas être lancé.
  Le dernier pack de l'étape 2 (prompt A, page unique) n'est pas dans le dépôt. Voir « Écarts » en bas.

## Le test A/B (le kit est déjà installé chez nous : AB=1 dans generateur/gen_site.py, TESTS-AB.md)
- 50/50 tiré au sort à l'arrivée, depuis les mêmes annonces ; le visiteur garde sa version.
- Verdict sur les CONTACTS (formulaires + clics sur le numéro) ÷ visites ; gagnant à 95 % de chances ; minimum 50 visites par version
  (les jours ne comptent pas) ; pas de gagnant à 100 par version → on garde A.
- Petit test (UN élément, dès le lancement) ; test de page (blocs en plus/en moins, ou page recentrée sur un service) seulement
  si le groupe d'annonces fait 10 clics/jour, même base (on ne réécrit pas les textes).
- Un seul changement à la fois (tolérance : deux changements très proches). Pendant un test : on ne touche ni au site, ni aux
  mots-clés, zones et annonces ; le budget peut bouger.
- Ordre des idées : titre ; bouton principal (« Recevoir mon devis gratuit », couleur jaune/vert) ; photo du haut (vraie photo
  ou paysage du département) ; preuve (note Google + 2 avis sous le formulaire) ; tuiles (verbes ou noms) ; phrase du formulaire
  (« Remplissez le formulaire pour obtenir un prix en deux minutes ») ; questions de la 2e étape (téléphone et code postal tout
  de suite) ; barre du bas mobile ; page service ; longueur.
- Les avis ne se testent pas : on les met dès que l'artisan est closé (chez nous : Reyes a autorisé avis et photos ; JS non).
- Chaque test fini va dans TESTS-AB.md.

## Pages par service : seulement avec du volume
- ?travaux= : une seule page qui s'adapte (titre du service, sa tuile en 1er, groupe d'annonces mesuré).
- Une page par service ne sert à rien sous 10 clics/jour PAR GROUPE. Deux cas seulement : un groupe prend le dessus (≥ 10 clics/jour)
  → test de page « page service » contre la page actuelle (M3) ; gros budget où chaque groupe a ≥ 10 clics/jour (M5).
- Jamais de bascule directe vers une page dédiée : toujours un test contre la page actuelle.

## Écrire, montrer (revue des sites du 12/11)
- Pour la grand-mère sans lunettes sur son téléphone : titre = quoi, où, en combien de temps. Moins à lire = plus d'action.
- Les mots de la recherche dans le titre (« prix » → la page parle de prix).
- Un verbe sur chaque bouton ; bouton principal le plus visible (jaune ou vert), les autres plus discrets.
- Phrase d'appel au-dessus des tuiles : « Votre devis commence ici. De quoi avez-vous besoin ? », avec une flèche.
- Remonter l'info qui parle d'argent (prix, devis gratuit). Pas de bandeau ni de bannière inutile.
- Photo du haut = le service cherché ; vraies photos de l'artisan > images générées ; webp, la photo du haut chargée en premier.
- Chaîne de cohérence : mot-clé → titre d'annonce → titre de page → photo → boutons → message de merci.
- Crédit d'impôt 50 % seulement si l'artisan est déclaré services à la personne (chez nous : pas mentionné sur le site, vérifié le 16/12).
- Avant chaque mise en ligne : vérifier en vue téléphone (iPhone).

## En marge du coaching
- Zoomer par groupe avant de couper (un groupe à 130 € pour 1 demande peut fausser une campagne à 25-30 € la demande ailleurs).
  → C'est ce qu'on a fait avec Aménagement le 16/12.
- Une campagne saine (13 % de CTR, 1re demande à 18 €) : on n'y touche pas, on cherche l'artisan.
- S'entraîner au setting/closing sur des métiers qu'on ne ciblera jamais (pas des métiers d'autres membres).
- Artisan débutant : lui faire le calcul d'un gros chantier type (gazole, déplacement, location, prix de la demande).

## Écarts avec notre site (l'utilisateur tranche)
1. PAGE UNIQUE. Léo (après le 11/12) : notre cas (ancien modèle + fuite entre service choisi et formulaire commencé) → ne rien
   tester, passer d'abord à la page unique. Nous : test phrase-etape2 prévu le 23/12, et les annonces mènent aux pages de service.
   Il faudrait le dernier pack de l'étape 2 (prompt A). Grosse refonte : un seul changement de site à la fois, captures avant/après,
   « oui » de l'utilisateur.
2. PAGES PAR SERVICE. Léo : inutiles sous 10 clics/jour par groupe (chez nous ~14 clics/jour pour TOUTE la campagne) ; ?travaux=
   suffit. Nous : écart déjà décidé (clotures-portails ≈ 9 %, accueil 0 sur 13 visites de pub). Ce kit renforce la position du skill ;
   la page unique de Léo est une page différente de notre ancien accueil, donc l'argument « l'accueil fait 0 » ne vaut pas pour elle.
3. VERDICT DES TESTS. Notre TESTS-AB.md dit « 42 jours maximum, puis on garde A » ; le kit dit « 100 visites par version sans gagnant
   → on garde A » (les jours ne comptent pas). À aligner au prochain test.
