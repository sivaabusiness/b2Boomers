# Relier la page Facebook à Claude Code (sur le Mac)

Paquet : `@thenavidm/facebook-mcp-cli`, version 0.3.0 (vérifiée le 24/12/2026 : ne contacte que graph.facebook.com,
lecture seule par défaut). Auteur indépendant, paquet publié en octobre 2026 : on fixe la version, on ne met pas à jour sans relire.
Ne fonctionne que dans Claude Code sur le Mac, pas dans les discussions du cloud.
JAMAIS de jeton ni de clé secrète dans une discussion, une capture d'écran ou ce dépôt.

## 1. Application Meta (navigateur)
1. Créer d'abord la page Facebook.
2. https://developers.facebook.com/apps/creation/ → cas d'utilisation « Gérer tout sur votre Page » (filtre « Tout »).
3. Cas d'utilisation → Autorisations : ajouter `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`. Rien d'autre.
4. Si un portefeuille professionnel est choisi, la page doit être dans le même.
5. **Passer l'application en mode « En ligne » (Live).** En mode Développement, les publications ne sont visibles que par
   vous. Adresse de confidentialité si demandée : https://allopaysagisteartois.fr/confidentialite.html
6. https://developers.facebook.com/tools/explorer/ → choisir l'application, les 3 autorisations, « Generate Access Token ».

## 2. Terminal, une commande à la fois
Après chaque `read`, coller la valeur (rien ne s'affiche, c'est voulu) puis Entrée.

    node -v
    read -r FACEBOOK_APP_ID && export FACEBOOK_APP_ID
    read -rs FACEBOOK_APP_SECRET && export FACEBOOK_APP_SECRET
    read -rs FB_TOKEN
    npx -y @thenavidm/facebook-mcp-cli@0.3.0 login "$FB_TOKEN"
    unset FB_TOKEN FACEBOOK_APP_SECRET FACEBOOK_APP_ID
    npx -y @thenavidm/facebook-mcp-cli@0.3.0 doctor
    claude mcp add facebook --scope user --transport stdio --env FACEBOOK_ALLOW_WRITE=true -- npx -y @thenavidm/facebook-mcp-cli@0.3.0
    claude mcp list

Node 22 minimum. `--scope user` : la connexion reste valable quand le dossier ZIP change.
La suppression reste bloquée (FACEBOOK_ALLOW_DELETE non activé).
Les jetons sont dans `~/.facebook-mcp/pages.json` : ne pas copier ni envoyer ce fichier.

## 3. Premier essai
1. « Montre-moi mes pages Facebook. »
2. Programmer la publication n° 1 seulement, la relire dans Meta Business Suite.
3. Une fois publiée, l'ouvrir en navigation privée : invisible = application encore en mode Développement.
4. Alors seulement, programmer les 11 autres (heure de Paris).

L'outil prend les photos par adresse web, pas depuis le Mac : utiliser celles du site
(https://allopaysagisteartois.fr/photos/NOM-reyes-elagage.webp). Si Facebook refuse le format webp, ajouter les JPG à la
main dans Meta Business Suite.

Débrancher : `claude mcp remove --scope user facebook`, supprimer `~/.facebook-mcp`, puis supprimer l'application chez Meta.
