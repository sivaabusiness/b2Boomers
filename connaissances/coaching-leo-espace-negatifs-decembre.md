# Coaching de Léo de décembre 2026 — « Nouvel espace + mots-clés négatifs »

Source : récap de Léo, collé par l'utilisateur le 16/12/2026. Date exacte du coaching NON DONNÉE : après le 06/12
(le 06/12 Léo demandait encore des Looms, ici « plus besoin de Loom »). À confirmer par l'utilisateur.
Original : connaissances/sources/coaching_leo_espace_negatifs_decembre.txt.
Durée de vie : la partie décembre vaut jusqu'à fin janvier ; le reste tant que le pack ne change pas.
Le plus récent gagne sur les autres connaissances ; le skill gagne sur tout. Contradictions listées en bas.

## Termes de recherche (P4) — « le réglage qui a le plus d'impact »
- Sur une campagne d'élagage : 316 € sur 700 € (45 %) payés sur des recherches non ciblées. En 2 minutes de lecture en live : 13 € perdus.
- AU MOINS une fois par semaine (le skill dit 2 fois : on garde 2 fois).
- Méthode dans Google Ads : Vue d'ensemble → Termes de recherche → 200 lignes, TRIÉES PAR COÛT.
- On garde : intention forte ; un terme qui a converti ne s'enlève JAMAIS.
- Dehors : noms de concurrents ; « combien ça rapporte », prix à l'heure (emploi) ; achat d'un produit (« résine drainante prix m² ») ;
  tout terme dont l'intention est douteuse (« si t'es pas certain, ça dégage ») ; en paysagisme, un terme qui a coûté
  quelques euros sans convertir.
- Exclusions au niveau de la CAMPAGNE.
- Claude présélectionne (environ 50 sur 600), l'utilisateur relit et décide. Claude ne propose JAMAIS un terme qui a converti.
  (Chez nous : p4.py ne propose déjà que des termes à 0 conversion — vérifié le 16/12.)

## Enchères
- Règle des 10 clics par jour : l'enchère doit permettre au moins 10 clics/jour avec le budget (10 €/jour → pas de clic au-dessus de 1 €).
  Chez nous : 20 €/jour → repère 2 €. CPC moyen 1,44 € au 12/12 (≈ 14 clics/jour) : OK. Abattage 2,09 € et élagueur 2,02 € sont à la limite.
- Campagne qui paie trop cher (Le Havre) : le groupe « entretien » mangeait tout → mis en veille : l'entretien est rentable pour
  le paysagiste (régulier), mais nous ne sommes payés qu'UNE fois, et les clics sont chers.
  Chez nous : à garder en tête pour la TONTE (prix de la demande pas encore fixé, elle rapporte moins à l'artisan).
- Mettre en veille, jamais supprimer (supprimer efface les données).
- Taux d'impressions bas (1 recherche sur 4) → +20 % d'enchère.
- Être premier : seulement quand on sait quels mots-clés ramènent des demandes.
- Une campagne qui marche, on n'y touche pas ; on coupe seulement les groupes inutiles pour tout centrer sur ce qui marche.
- Appareils : tablette qui convertit bien avec peu de volume → +50 % ; ordinateur 2 fois meilleur → on ATTEND janvier et plus
  de données. (Confirme notre choix du 16/12 : pas d'ajustement ordinateur pour l'instant.)
- « Une demande, de quel groupe ? » : Claude peut le retrouver (groupe d'annonces enregistré par le moteur du site).

## Décembre, zones
- On ne coupe pas ce qui marche. Campagne récente : 50 € sans rien → on coupe.
- Janvier mieux que décembre ; février à mai sans commune mesure (travaux extérieurs).
- Courbe en dents de scie : certains jours ont plus de recherches, pas de panique.
- Une campagne par département ; les lancer une par une.

## Site et stats
- Les demandes de TEST faussent les stats : les retirer, et tester avec l'ajout en fin d'adresse prévu par le moteur
  (chez nous : ?moi=1 ; ?moi=0 pour annuler).
- Stats du site sur /demandes, avec le mot de passe.

## Le nouvel espace de Léo (à remplir par l'utilisateur)
- Budget de départ exact ; tous les artisans (en test ou payants) et ce que chacun a payé ; lien du site ; demandes rangées
  (où ça en est avec chaque artisan) ; fiche de chaque artisan ; encaissements (l'espace calcule pub / Urssaf / ce qu'on peut se verser).
- L'onglet Optimisation liste chaque modification de campagne : il faut la JUSTIFIER (notre journal sert à ça : recopier la raison).
- Relances automatiques sur l'accueil et sur Telegram : demande pas encore donnée à un artisan, changement de campagne pas expliqué.
- Site pas à jour → phrase en vert, stats qui ne remontent pas : retélécharger le modèle de l'étape 2 et demander à Claude la mise à jour.
- Léo enverra une checklist à donner à Claude.
- Bouton « Enregistrer l'appel » (clé Gemini) : écoute l'appel avec l'artisan et remplit la fiche.
  ATTENTION : prévenir l'artisan qu'il est enregistré avant de lancer l'enregistrement.
- Données clients : la règle de CLAUDE.md (jamais de nom ou téléphone de client dans un service externe) vaut pour Claude.
  Si l'utilisateur saisit des demandes à la main dans l'espace, c'est sa décision ; Claude n'y recopie pas de coordonnées.

## Argent et artisans
- Premier paiement, même petit : c'est bien, l'artisan paie, et il paiera plus si on envoie de la qualité.
- Rentable avec 5 à 10 zones actives depuis 2 mois ; « chercher des clients qui paient tous les mois », pas la rentabilité tout de suite.
  Objectif type : 5-6 artisans à 1 500 € TTC/mois pour 3 000 € de pub.
- Le PACK SE VEND AVANT que les demandes tombent (sinon elles périment). Condition : l'artisan a signé au moins une demande gratuite.
- Artisan qui a encaissé un chantier grâce à une demande gratuite : plus rien de gratuit, « faut passer à la caisse ».
  Même un chantier signé pour plus tard (devis + acompte) compte.
- Période de test : rappeler les particuliers pour savoir comment ça s'est passé ; un artisan qui traite mal ses clients ne rachètera pas.
- Briefer les artisans : 20-30 minutes avec le client, s'intéresser au projet, petit geste offert ; jamais « 3 heures × 50 € ».
- Demande floue : c'est toujours une demande ; prévenir l'artisan, demander une photo au particulier (vendable sur photo).
- Deux artisans par zone, c'est le mieux s'il y a du volume (si l'un part, il reste l'autre). Chez nous : Reyes + JS, avec des services
  distincts (une demande ne va qu'à UNE entreprise).
- Artisan multi-métiers : pas de campagnes « pour ses beaux yeux » tant qu'il n'a pas payé.
- Vérification de l'identité de l'annonceur Google Ads : à faire tout de suite si pas fait (publicité politique UE : non).

## Ce qui contredit le skill ou nos règles
1. Fréquence des négatifs : « au moins 1 fois par semaine » ici, 2 fois par semaine dans le skill → on garde 2 fois (le plus exigeant).
2. Campagne qui ne dépense RIEN : +50 % sur tous les mots-clés. Skill : +20-30 % maxi une fois que la campagne tourne, gros coups
   seulement au lancement (P2). Pas notre cas (la campagne dépense tout son budget). Si ça arrive : le skill gagne, l'utilisateur tranche.
3. « Un terme qui a coûté quelques euros sans convertir dégage » est plus dur que le skill (« prix », « tarif », « combien » ne sont
   PAS des négatifs). On garde la règle du skill pour ces mots-là : ce sont des gens qui veulent un prix pour un service.
