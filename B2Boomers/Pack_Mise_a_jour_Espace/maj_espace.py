# -*- coding: utf-8 -*-
"""Pack de mise a jour de l'espace B2Boomers -- le script que lance Claude Code.

Il remet d'aplomb, depuis l'ordinateur du membre, ce que son espace ne sait pas encore :
ses sites (moteur a jour, demandes deja recues, stats), puis ses reponses (budget, artisans,
encaissements, demandes rangees, changements expliques).

    python maj_espace.py reperer
    python maj_espace.py etat
    python maj_espace.py sites
    python maj_espace.py moteur-copier --dossier <dossier du site> [--oui]
    python maj_espace.py demandes-lire
    python maj_espace.py demandes-envoyer --site <domaine> [--tests 3,7,12] [--oui]
    python maj_espace.py stats-envoyer
    python maj_espace.py ecrire <fichier.json> [--oui]
    python maj_espace.py compte-rendu <fichier.json> [--oui]

Regles du script :
  - rien ne part sans --oui (sans lui : il montre seulement ce qui partirait) ;
  - jamais le telephone, l'e-mail, l'adresse ni le message d'un particulier : une demande
    part avec son identifiant, sa date, son service, sa commune, son nom, son statut, sa page ;
  - le fichier acces-sites.txt (mots de passe de /demandes) est lu, jamais affiche ni recopie ;
  - le code membre est lu dans env.local.txt du pack Google Ads, jamais affiche en entier ;
  - relancer ne duplique rien (identifiant d'origine pour une demande, `ref` pour le reste) ;
  - un site en panne n'arrete pas les autres.

Bibliotheque standard seulement (Python 3.8+), Windows et Mac.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import socket
import ssl
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

VERSION = "1.0"
URL_DEFAUT = "https://b2boomers-espace.vercel.app"
ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER_PACK = "google-ads-locale"
DOSSIER_MOTEUR = "moteur-site"
PROFOND_MAX = 4
IGNORES = {"AppData", "Library", "node_modules", ".git", "Windows",
           "Program Files", "Program Files (x86)", "$Recycle.Bin",
           "Applications", "Musique", "Music", "Pictures", "Images", "Movies"}

# Les actions que le script accepte d'envoyer a POST /api/route (rien d'autre ne part).
ACTIONS = ("budget", "statut", "artisan", "encaissement", "apport", "demande_suivi",
           "demande_ajouter", "demande_test", "expliquer", "changement", "verif_main")
SUIVIS = ("nouvelle", "envoyee", "sans_reponse", "rdv", "devis", "signe")
STATUTS_ARTISAN = ("appel", "pitch", "test", "rdv", "chantier", "signe", "paiement", "client", "arrete")
STATUTS_JURIDIQUES = ("micro_franchise", "micro_tva", "societe")
# Ce qui ne part jamais avec une demande ou une fiche (donnees d'un particulier, transcriptions).
INTERDITS = ("tel", "telephone", "email", "mail", "adresse", "description", "message", "transcription")
REF_OK = re.compile(r"^[a-z0-9-]{1,40}$")
JOUR_OK = re.compile(r"^\d{4}-\d\d-\d\d$")


# ───────────────────────── affichage ─────────────────────────

def _console():
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def dire(*lignes):
    for ligne in lignes:
        try:
            print(ligne)
        except UnicodeEncodeError:
            print(str(ligne).encode("ascii", "replace").decode("ascii"))


def masquer(code):
    """B2B-Z78T8 -> B2B-Z*** (jamais le code en entier)."""
    code = str(code or "")
    return (code[:5] + "***") if len(code) >= 5 else "***"


class Arret(Exception):
    """Une erreur expliquee : on affiche le message, sans trace Python."""

    def __init__(self, message, code=2):
        Exception.__init__(self, message)
        self.code = code


# ───────────────────────── fichiers de travail ─────────────────────────

class Contexte:
    def __init__(self, a):
        self.url = (a.url or os.environ.get("B2B_URL") or URL_DEFAUT).rstrip("/")
        self.travail = os.path.abspath(a.travail or os.path.join(ICI, "maj-espace"))
        self.acces = os.path.abspath(a.acces or os.path.join(ICI, "acces-sites.txt"))
        self.pack_force = a.pack
        self.racine = getattr(a, "racine", None)
        self._code = None

    def chemin(self, nom):
        os.makedirs(self.travail, exist_ok=True)
        return os.path.join(self.travail, nom)

    def lire(self, nom, defaut=None):
        try:
            with open(os.path.join(self.travail, nom), encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return defaut

    def ecrire(self, nom, objet):
        with open(self.chemin(nom), "w", encoding="utf-8") as f:
            json.dump(objet, f, ensure_ascii=False, indent=2)

    def etat(self):
        e = self.lire("etat.json", {})
        return e if isinstance(e, dict) else {}

    def noter_site(self, hote, **champs):
        e = self.etat()
        e.setdefault("sites", {}).setdefault(hote, {}).update(champs)
        self.ecrire("etat.json", e)

    # le code membre : env.local.txt du pack Google Ads
    def code(self):
        if self._code:
            return self._code
        pack = self.pack_force or self.etat().get("pack")
        if not pack or not os.path.isfile(os.path.join(pack, "env.local.txt")):
            packs = trouver_packs(self.racine)
            pack = choisir_pack(packs)
        code = lire_env(pack).get("B2B_CODE_MEMBRE", "").strip()
        if not re.match(r"^B2B-[A-Za-z0-9]{3,12}$", code):
            raise Arret("Le code membre (B2B-XXXXX) manque dans env.local.txt du pack Google Ads.\n"
                        "  -> Le membre l'ajoute lui-meme (ligne B2B_CODE_MEMBRE=...), enregistre, puis on relance.")
        self._code = code.upper()
        return self._code


# ───────────────────────── reseau ─────────────────────────

class _SansRedirection(urllib.request.HTTPRedirectHandler):
    """On ne suit pas une redirection les yeux fermes : le mot de passe d'un site ne part que vers ce site."""

    def redirect_request(self, *args, **kwargs):
        return None


_OUVREUR = urllib.request.build_opener(_SansRedirection)


def http(methode, url, jeton=None, corps=None, delai=30, _saut=0):
    """-> {"status": int (0 = pas de reponse), "json": objet ou None, "erreur": ''|'reseau'|'delai'|'ssl'|'entete'}
    Une redirection vers le meme site (avec ou sans www, http -> https) est suivie, deux fois au plus."""
    r = _http(methode, url, jeton, corps, delai)
    vers = r.pop("vers", "")
    if r["status"] in (301, 302, 307, 308) and vers and _saut < 2:
        avant, apres = urllib.parse.urlsplit(url), urllib.parse.urlsplit(urllib.parse.urljoin(url, vers))
        if hote_propre(apres.netloc) and hote_propre(apres.netloc) == hote_propre(avant.netloc) \
                and (apres.scheme == "https" or apres.scheme == avant.scheme):
            return http(methode, urllib.parse.urlunsplit(apres), jeton, corps, delai, _saut + 1)
    return r


def _http(methode, url, jeton, corps, delai):
    donnees = None
    entetes = {"User-Agent": "B2Boomers-maj-espace/" + VERSION, "Accept": "application/json"}
    if jeton is not None:
        entetes["Authorization"] = "Bearer " + jeton
    if corps is not None:
        donnees = json.dumps(corps, ensure_ascii=False).encode("utf-8")
        entetes["Content-Type"] = "application/json"
    try:
        req = urllib.request.Request(url, data=donnees, headers=entetes, method=methode)
        with _OUVREUR.open(req, timeout=delai) as r:
            brut, status = r.read(), r.status
    except urllib.error.HTTPError as e:
        try:
            brut = e.read()
        except Exception:
            brut = b""
        status = e.code
        if status in (301, 302, 307, 308):
            return {"status": status, "json": None, "erreur": "", "vers": str(e.headers.get("Location") or "")}
    except UnicodeEncodeError:
        return {"status": 0, "json": None, "erreur": "entete"}
    except (socket.timeout, TimeoutError):
        return {"status": 0, "json": None, "erreur": "delai"}
    except urllib.error.URLError as e:
        raison = getattr(e, "reason", None)
        if isinstance(raison, (socket.timeout, TimeoutError)):
            return {"status": 0, "json": None, "erreur": "delai"}
        if isinstance(raison, ssl.SSLError):
            return {"status": 0, "json": None, "erreur": "ssl"}
        return {"status": 0, "json": None, "erreur": "reseau"}
    except ssl.SSLError:
        return {"status": 0, "json": None, "erreur": "ssl"}
    except (OSError, ValueError):
        return {"status": 0, "json": None, "erreur": "reseau"}
    try:
        j = json.loads(brut.decode("utf-8", "replace")) if brut else None
    except ValueError:
        j = None
    return {"status": status, "json": j, "erreur": ""}


def panne(r):
    """Le message pour une reponse sans statut (pas de reseau, delai, certificat)."""
    return {
        "delai": "pas de reponse a temps (delai depasse). Verifie la connexion internet et relance la meme commande.",
        "ssl": "connexion securisee refusee (souvent un antivirus qui filtre le web). Coupe son « analyse HTTPS » le temps de la mise a jour, ou relance plus tard.",
        "entete": "le mot de passe contient un caractere que le script ne sait pas envoyer. Le membre le verifie dans acces-sites.txt.",
    }.get(r.get("erreur"), "impossible de joindre le serveur. Verifie la connexion internet et l'adresse, puis relance.")


def erreur_espace(r):
    """Le message pour une reponse de l'espace qui n'est pas un succes."""
    s, j = r["status"], (r["json"] if isinstance(r["json"], dict) else {})
    if not s:
        return "L'espace : " + panne(r)
    if s == 401:
        return ("L'espace ne reconnait pas le code membre (401).\n"
                "  -> Le membre verifie la ligne B2B_CODE_MEMBRE de env.local.txt (son code est en haut de son espace).")
    if s == 403:
        return "L'espace refuse cette action pour ce compte (403). A noter dans le compte rendu."
    if s == 404:
        return "L'espace ne connait pas encore cette adresse (404) : il n'est pas a jour. Reessaie plus tard, et note-le dans le compte rendu."
    if s == 413:
        return "L'envoi est trop gros pour l'espace (413). Note-le dans le compte rendu."
    if s == 422:
        return "L'espace a refuse l'envoi (422, champ « %s »)." % str(j.get("error") or "?")
    if s >= 500:
        return "L'espace a eu une panne (%d). Attends une minute et relance la meme commande : rien ne sera en double." % s
    return "Reponse inattendue de l'espace (%d)." % s


# ───────────────────────── le pack Google Ads ─────────────────────────

def lire_env(pack):
    env = {}
    try:
        with open(os.path.join(pack, "env.local.txt"), encoding="utf-8-sig", errors="replace") as f:
            for ligne in f:
                if "=" in ligne and not ligne.strip().startswith("#"):
                    k, v = ligne.split("=", 1)
                    env[k.strip()] = v.strip()
    except OSError:
        pass
    return env


def _est_pack(chemin):
    return os.path.isfile(os.path.join(chemin, "env.local.txt")) and os.path.isdir(os.path.join(chemin, DOSSIER_PACK))


def _marcher(racine, profond=PROFOND_MAX):
    """os.walk borne en profondeur, sans les dossiers systeme ni caches."""
    racine = os.path.abspath(racine)
    base = racine.rstrip(os.sep).count(os.sep)
    for chemin, dossiers, fichiers in os.walk(racine):
        dossiers[:] = [d for d in dossiers if d not in IGNORES and not d.startswith(".")
                       and d not in ("maj-espace", DOSSIER_MOTEUR, "_sortie", "__pycache__")]
        if chemin.count(os.sep) - base >= profond:
            dossiers[:] = []
        yield chemin, dossiers, fichiers


def trouver_packs(racine=None):
    """Les dossiers du pack Google Ads (env.local.txt + google-ads-locale). D'abord autour de ce script
    (le dossier B2Boomers du membre), sinon sur l'ordinateur, comme mettre_a_jour.py."""
    trouves = []

    def voir(r, profond):
        if not os.path.isdir(r):
            return
        for chemin, dossiers, fichiers in _marcher(r, profond):
            if "env.local.txt" in fichiers and DOSSIER_PACK in dossiers:
                reel = os.path.realpath(chemin)
                if reel not in trouves:
                    trouves.append(reel)

    if racine:
        voir(racine, PROFOND_MAX)
        return trouves
    proches = []
    for depart in (ICI, os.getcwd()):
        d = depart
        for _ in range(3):
            if d not in proches:
                proches.append(d)
            parent = os.path.dirname(d)
            if parent == d:
                break
            d = parent
    maison = os.path.expanduser("~")
    for d in proches:
        if os.path.realpath(d) in (os.path.realpath(maison), os.path.realpath(os.path.dirname(maison))) or len(d) <= 3:
            continue          # jamais tout le disque ni tout le dossier personnel a ce stade
        voir(d, 3)
    if trouves:
        return trouves
    for d in ("Desktop", "Bureau", "Documents", "Downloads", "Téléchargements", "OneDrive"):
        voir(os.path.join(maison, d), PROFOND_MAX)
    if not trouves:
        voir(maison, PROFOND_MAX)
    return trouves


def pack_configure(pack):
    env = lire_env(pack)
    return bool(env.get("GOOGLE_ADS_REFRESH_TOKEN")) and "COLLE_ICI" not in env.get("GOOGLE_ADS_OAUTH_CLIENT_ID", "COLLE_ICI")


def choisir_pack(packs):
    if not packs:
        raise Arret("Je ne trouve pas le dossier du pack Google Ads (celui qui contient env.local.txt et google-ads-locale).\n"
                    "  -> Demande au membre ou il est, puis relance avec : --pack \"<chemin du dossier>\"")
    if len(packs) == 1:
        return packs[0]
    branches = [p for p in packs if pack_configure(p)]
    if len(branches) == 1:
        return branches[0]
    lignes = ["Plusieurs dossiers du pack Google Ads sur cet ordinateur :"]
    for p in packs:
        lignes.append("   - %s  (%s)" % (p, "connexion Google faite" if pack_configure(p) else "pas configure"))
    lignes.append("  -> Demande au membre lequel il utilise, puis relance avec : --pack \"<chemin du dossier>\"")
    raise Arret("\n".join(lignes))


# ───────────────────────── les dossiers de sites ─────────────────────────

def moteur_local(dossier):
    """La version du moteur d'un dossier de site (lib/echo.js), 0 si absente."""
    try:
        with open(os.path.join(dossier, "lib", "echo.js"), encoding="utf-8", errors="replace") as f:
            m = re.search(r"export\s+const\s+MOTEUR\s*=\s*(\d+)", f.read())
        return int(m.group(1)) if m else 0
    except OSError:
        return 0


def moteur_du_pack():
    """La version du moteur fournie avec ce pack (moteur-site/lib/echo.js)."""
    return moteur_local(os.path.join(ICI, DOSSIER_MOTEUR)) or 2


def _lire_texte(chemin):
    try:
        with open(chemin, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def test_ab(dossier):
    """(en cours ?, explication). Lit la section « Test A/B en cours » de CLAUDE.md ; sans CLAUDE.md,
    une page avec <meta name="ab-test"> vaut test en cours."""
    texte = _lire_texte(os.path.join(dossier, "CLAUDE.md"))
    m = re.search(r"^#+\s*Test A/B en cours\s*$(.*?)(?=^#|\Z)", texte, re.M | re.S | re.I)
    if m:
        corps = m.group(1).strip()
        if corps and not re.match(r"^aucun\b", corps, re.I):
            return True, "CLAUDE.md : " + corps.splitlines()[0][:120]
        return False, ""
    for nom in pages(dossier):
        if re.search(r"<meta[^>]+name=[\"']ab-test[\"']", _lire_texte(os.path.join(dossier, nom)), re.I):
            return True, "la page %s porte un test (<meta name=\"ab-test\">)" % nom
    return False, ""


def pages(dossier):
    """Les pages du site (les .html de la racine, sauf le back-office)."""
    try:
        return sorted(n for n in os.listdir(dossier) if n.lower().endswith(".html") and n.lower() != "demandes.html")
    except OSError:
        return []


def examiner_site(dossier):
    """Ce qu'on peut dire d'un dossier de site sans rien envoyer."""
    projet = ""
    try:
        with open(os.path.join(dossier, ".vercel", "project.json"), encoding="utf-8") as f:
            pj = json.load(f)
        projet = str(pj.get("projectName") or pj.get("projectId") or "relie")[:80]
    except (OSError, ValueError):
        pass
    liste = pages(dossier)
    sans, clarity = [], []
    for nom in liste:
        t = _lire_texte(os.path.join(dossier, nom))
        if "/api/suivi" not in t:
            sans.append(nom)
        if "/api/clarity" in t:
            clarity.append(nom)
    en_cours, quoi = test_ab(dossier)
    paquet = _lire_texte(os.path.join(dossier, "package.json"))
    return {
        "dossier": dossier,
        "moteur_present": os.path.isfile(os.path.join(dossier, "api", "demande.js")),
        "moteur_local": moteur_local(dossier),
        "projet_vercel": projet,
        "pages": len(liste),
        "pages_sans_suivi": sans,
        "pages_clarity": clarity,
        "test_ab": en_cours,
        "test_ab_detail": quoi,
        "type_module": bool(re.search(r"\"type\"\s*:\s*\"module\"", paquet)),
        "bat": os.path.isfile(os.path.join(dossier, "mettre-en-ligne.bat")),
    }


def trouver_sites(racines):
    """Les dossiers de sites : api/demande.js + lib/store.js, ou un .vercel/project.json avec des pages."""
    trouves = []
    for r in racines:
        if not r or not os.path.isdir(r):
            continue
        for chemin, dossiers, fichiers in _marcher(r, PROFOND_MAX):
            moteur = os.path.isfile(os.path.join(chemin, "api", "demande.js")) and os.path.isfile(os.path.join(chemin, "lib", "store.js"))
            relie = os.path.isfile(os.path.join(chemin, ".vercel", "project.json")) and any(f.lower().endswith(".html") for f in fichiers)
            if moteur or relie:
                reel = os.path.realpath(chemin)
                if reel not in trouves:
                    trouves.append(reel)
                dossiers[:] = []      # on ne descend pas dans un site
    return trouves


# ───────────────────────── acces-sites.txt ─────────────────────────

def hote_propre(v):
    v = str(v or "").strip().lower()
    v = re.sub(r"^https?://", "", v)
    v = re.sub(r"[/?#].*$", "", v)
    v = re.sub(r"^www\.", "", v)
    return v if re.match(r"^[a-z0-9.-]+(:\d+)?$", v) else ""


def adresse(hote):
    """https, sauf pour un serveur d'essai sur l'ordinateur (tests)."""
    local = re.match(r"^(127\.0\.0\.1|localhost)(:\d+)?$", hote)
    return ("http://" if local else "https://") + hote


def lire_acces(ctx, obligatoire=True):
    """{domaine: mot de passe}. Le fichier est lu, jamais affiche : aucun appelant n'affiche les valeurs."""
    if not os.path.isfile(ctx.acces):
        if not obligatoire:
            return {}
        raise Arret("Le fichier acces-sites.txt n'existe pas encore (attendu ici : %s).\n"
                    "  -> Le membre copie acces-sites.exemple.txt en acces-sites.txt et y ecrit LUI-MEME, pour chaque site,\n"
                    "     une ligne :  domaine = mot de passe de /demandes   (toi, tu n'ouvres pas ce fichier)." % ctx.acces)
    acces, ignorees = {}, 0
    with open(ctx.acces, encoding="utf-8-sig", errors="replace") as f:
        for ligne in f:
            ligne = ligne.strip()
            if not ligne or ligne.startswith("#"):
                continue
            if "=" not in ligne:
                ignorees += 1
                continue
            h, mdp = ligne.split("=", 1)
            h, mdp = hote_propre(h), mdp.strip()
            if not h or not mdp or h.startswith("ton-site") or "ton mot de passe" in mdp.lower():
                ignorees += 1
                continue
            acces[h] = mdp
    if ignorees:
        dire("(acces-sites.txt : %d ligne(s) ignoree(s), pas au format  domaine = mot de passe)" % ignorees)
    if not acces and obligatoire:
        raise Arret("acces-sites.txt ne contient aucune ligne  domaine = mot de passe.\n"
                    "  -> Le membre la remplit lui-meme, enregistre, puis on relance.")
    return acces


def nom_fichier(hote):
    return re.sub(r"[^a-z0-9.-]", "_", hote)


# ───────────────────────── reperer ─────────────────────────

def cmd_reperer(ctx, a):
    packs = [a.pack] if a.pack else trouver_packs(ctx.racine)
    if a.pack and not _est_pack(a.pack):
        raise Arret("Ce dossier n'est pas un pack Google Ads (il faut env.local.txt et google-ads-locale dedans) : %s" % a.pack)
    pack = os.path.realpath(choisir_pack(packs))
    code = lire_env(pack).get("B2B_CODE_MEMBRE", "").strip()
    dire("Pack Google Ads : %s" % pack)
    dire("   connexion Google : %s" % ("faite" if pack_configure(pack) else "PAS FAITE (le rapport Google Ads ne partira pas)"))
    dire("   code membre : %s" % (masquer(code) if code else "ABSENT de env.local.txt (le membre l'ajoute lui-meme)"))
    dire("   mettre_a_jour.py : %s" % ("present" if os.path.isfile(os.path.join(pack, "mettre_a_jour.py")) else "absent du dossier du pack"))

    racines = [ctx.racine] if ctx.racine else [os.path.dirname(ICI), os.path.dirname(pack), os.getcwd()]
    maison = os.path.realpath(os.path.expanduser("~"))
    racines = [r for r in racines if r and os.path.realpath(r) != maison and len(os.path.realpath(r)) > 3]
    sites = [examiner_site(d) for d in trouver_sites(racines)]
    dire("", "Dossiers de sites trouves : %d" % len(sites))
    requis = moteur_du_pack()
    for i, s in enumerate(sites, 1):
        dire(" %d. %s" % (i, s["dossier"]))
        dire("    moteur dans le dossier : %s" % (("version %d" % s["moteur_local"]) if s["moteur_local"] else
                                                 ("ancien (sans numero de version)" if s["moteur_present"] else "AUCUN (pas de api/demande.js)"))
             + ("  -> a mettre a jour (version %d dans ce pack)" % requis if s["moteur_local"] < requis else ""))
        dire("    relie a Vercel : %s" % (("oui (" + s["projet_vercel"] + ")") if s["projet_vercel"] else "NON (pas de .vercel/project.json : ne pas lancer vercel --prod sans le relier au bon projet)"))
        if s["test_ab"]:
            dire("    TEST A/B EN COURS : %s" % s["test_ab_detail"])
        if s["pages_sans_suivi"]:
            dire("    pages sans la ligne /api/suivi (pas de stats pour elles) : %s" % ", ".join(s["pages_sans_suivi"][:8]))
        if s["pages_clarity"]:
            dire("    pages avec l'ancienne ligne /api/clarity : %s" % ", ".join(s["pages_clarity"][:8]))
    if not sites:
        dire("  (aucun : demande au membre ou sont les dossiers de ses sites)")

    e = ctx.etat()
    e.update({"version": VERSION, "le": datetime.datetime.now().isoformat(timespec="seconds"), "pack": pack,
              "code": masquer(code) if code else "", "pack_configure": pack_configure(pack),
              "moteur_du_pack": requis, "sites_locaux": sites})
    ctx.ecrire("etat.json", e)
    dire("", "Note dans : %s" % ctx.chemin("etat.json"))
    return 0


# ───────────────────────── etat ─────────────────────────

ETIQUETTES = {"ok": "[OK]      ", "manque": "[A REGLER]", "main": "[A COCHER]", "info": "[INFO]    "}


def lire_verif(ctx):
    r = http("GET", ctx.url + "/api/route?vue=verif&pack=1", jeton=ctx.code(), delai=45)
    j = r["json"]
    if r["status"] != 200 or not isinstance(j, dict) or not j.get("ok"):
        raise Arret(erreur_espace(r), 1)
    ctx.ecrire("verif.json", j)
    return j


def cmd_etat(ctx, a):
    j = lire_verif(ctx)
    if j.get("pas_concerne"):
        dire("Ton espace dit : pas concerne pour l'instant (appel de demarrage pas encore fait, ou aucune zone attribuee).",
             "Rien a mettre a jour : arrete-toi la et dis-le au membre.")
        return 0
    points = j.get("points") or []
    dire("=== Ton espace : %s point(s) bon(s) sur %s%s ===" % (j.get("fait", "?"), j.get("total", "?"), "  -- TOUT EST BON" if j.get("pret") else ""))
    for p in points:
        if not isinstance(p, dict):
            continue
        ligne = " %s %s" % (ETIQUETTES.get(p.get("etat"), "[?]       "), p.get("titre") or p.get("cle") or "")
        if p.get("resume"):
            ligne += " -- " + str(p["resume"])
        dire(ligne)
        for d in (p.get("details") or [])[:8]:
            dire("              - " + str(d))
        if p.get("etat") in ("manque", "main"):
            if p.get("pack"):
                dire("              (ce pack sait le regler)")
            elif p.get("ou"):
                dire("              (a faire dans l'espace : %s)" % p["ou"])
    pk = j.get("pack") if isinstance(j.get("pack"), dict) else None
    if pk:
        def n(cle):
            return len(pk.get(cle) or [])
        dire("", "Pour les questions de l'etape 6 :",
             "   zones : %d   sites connus : %d   campagnes : %d" % (n("zones"), n("sites"), n("campagnes")),
             "   budget de depart : %s" % (str((pk.get("budget") or {}).get("montant") or "pas indique")),
             "   artisans : %d (dont %d avec des champs manquants)" % (n("artisans"), len([x for x in pk.get("artisans") or [] if isinstance(x, dict) and x.get("manque")])),
             "   demandes a ranger : %d   encaissements notes : %d   changements a expliquer : %d" % (n("demandes_a_ranger"), n("encaissements"), n("changements_a_expliquer")))
    dire("", "Detail complet (a lire pour l'etape 6) : %s" % ctx.chemin("verif.json"))
    return 0


# ───────────────────────── sites ─────────────────────────

def hotes_connus(ctx, acces):
    hotes = []
    v = ctx.lire("verif.json", {}) or {}
    for s in ((v.get("pack") or {}).get("sites") or []):
        h = hote_propre((s or {}).get("hote"))
        if h and h not in hotes:
            hotes.append(h)
    for h in list(acces) + list((ctx.etat().get("sites") or {})):
        if h and h not in hotes:
            hotes.append(h)
    return hotes


def cmd_sites(ctx, a):
    acces = lire_acces(ctx, obligatoire=False)
    hotes = hotes_connus(ctx, acces)
    if not hotes:
        raise Arret("Aucun site connu : lance d'abord  etat  (les sites que l'espace connait), ou fais remplir acces-sites.txt par le membre.")
    requis = moteur_du_pack()
    dire("Moteur attendu : version %d" % requis, "")
    pas_a_jour = 0
    for h in hotes:
        r = http("GET", adresse(h) + "/api/moteur", delai=20)
        j = r["json"] if isinstance(r["json"], dict) else {}
        if r["status"] == 200 and isinstance(j.get("moteur"), (int, float)):
            v = int(j["moteur"])
            ctx.noter_site(h, moteur=v)
            if v >= requis:
                dire(" [A JOUR]      %s -- moteur %d" % (h, v))
            else:
                pas_a_jour += 1
                dire(" [A METTRE A JOUR] %s -- moteur %d (il faut %d)" % (h, v, requis))
        elif r["status"] == 404 or (r["status"] == 200 and not j):
            pas_a_jour += 1
            ctx.noter_site(h, moteur=0)
            dire(" [ANCIEN MODELE] %s -- pas de /api/moteur : le moteur du site date d'avant decembre, a mettre a jour (etape 3)" % h)
        elif not r["status"]:
            pas_a_jour += 1
            dire(" [PAS DE REPONSE] %s -- %s" % (h, panne(r)))
        else:
            pas_a_jour += 1
            dire(" [ERREUR %d]   %s -- le site repond mal a /api/moteur. Verifie l'adresse (faute de frappe ?) et que le site est en ligne." % (r["status"], h))
    dire("", "%d site(s), %d a reprendre." % (len(hotes), pas_a_jour))
    return 1 if pas_a_jour else 0


# ───────────────────────── moteur-copier ─────────────────────────

def fichiers_moteur(source):
    """Les fichiers du moteur fournis par le pack, en chemins relatifs (sans vercel.json, fusionne a part)."""
    rel = []
    for d in ("api", "lib"):
        for chemin, _dirs, fichiers in os.walk(os.path.join(source, d)):
            for f in fichiers:
                rel.append(os.path.relpath(os.path.join(chemin, f), source))
    for f in ("demandes.html", "stats-vue.js"):
        if os.path.isfile(os.path.join(source, f)):
            rel.append(f)
    return sorted(rel)


def _pareil(a, b):
    try:
        with open(a, "rb") as fa, open(b, "rb") as fb:
            return fa.read().replace(b"\r\n", b"\n") == fb.read().replace(b"\r\n", b"\n")
    except OSError:
        return False


def _empreinte(chemin):
    try:
        with open(chemin, "rb") as f:
            return hashlib.sha1(f.read().replace(b"\r\n", b"\n")).hexdigest()
    except OSError:
        return ""


def versions_connues(source):
    """{chemin relatif: [empreintes des versions officielles deja distribuees]} (moteur-site/connus.json)."""
    try:
        with open(os.path.join(source, "connus.json"), encoding="utf-8") as f:
            d = json.load(f)
        return {k: set(v) for k, v in d.items() if isinstance(v, list)} if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


_IMPORT = re.compile(r"import\s*\{([^}]*)\}\s*from\s*['\"]\.\.?/(?:lib/)?([A-Za-z0-9_-]+)\.js['\"]")
_EXPORT = re.compile(r"export\s+(?:async\s+)?(?:function\*?|const|let|var|class)\s+([A-Za-z0-9_$]+)")


def incompatibles(source, cible, maison):
    """Un fichier retouche, garde tel quel, peut appeler dans lib/ une fonction que le nouveau moteur n'a plus :
    le site planterait une fois remis en ligne. -> ['api/demande.js : lireTruc (lib/store.js)']"""
    out = []
    for r in maison:
        try:
            with open(os.path.join(cible, r), encoding="utf-8", errors="replace") as f:
                texte = f.read()
        except OSError:
            continue
        for noms, lib in _IMPORT.findall(texte):
            neuf = os.path.join(source, "lib", lib + ".js")
            if not os.path.isfile(neuf):
                continue
            with open(neuf, encoding="utf-8", errors="replace") as f:
                fournis = set(_EXPORT.findall(f.read()))
            for n in [x.strip().split(" as ")[0].strip() for x in noms.split(",") if x.strip()]:
                if n not in fournis:
                    out.append("%s : %s (lib/%s.js)" % (r, n, lib))
    return out


def fusion_vercel(source, cible):
    """-> (action, texte a ecrire ou None). On n'ajoute que les `crons` qui manquent ; le reste du
    vercel.json du site n'est jamais touche."""
    try:
        with open(os.path.join(source, "vercel.json"), encoding="utf-8") as f:
            neuf = json.load(f)
    except (OSError, ValueError):
        return "rien (pas de vercel.json dans le pack)", None
    chemin = os.path.join(cible, "vercel.json")
    if not os.path.isfile(chemin):
        return "cree (le site n'en avait pas)", json.dumps(neuf, ensure_ascii=False, indent=2) + "\n"
    try:
        with open(chemin, encoding="utf-8-sig") as f:
            ancien = json.load(f)
        if not isinstance(ancien, dict):
            raise ValueError("forme")
    except (OSError, ValueError):
        return "PAS TOUCHE : le vercel.json du site ne se lit pas (a regarder a la main : il manque peut-etre l'envoi du matin)", None
    crons = ancien.get("crons") if isinstance(ancien.get("crons"), list) else []
    deja = {str((c or {}).get("path")) for c in crons if isinstance(c, dict)}
    ajout = [c for c in (neuf.get("crons") or []) if isinstance(c, dict) and str(c.get("path")) not in deja]
    if not ajout:
        return "inchange (l'envoi du matin y est deja)", None
    ancien["crons"] = crons + ajout
    return "envoi du matin ajoute (%s), le reste inchange" % ", ".join(str(c.get("path")) for c in ajout), \
        json.dumps(ancien, ensure_ascii=False, indent=2) + "\n"


def cmd_moteur_copier(ctx, a):
    source = os.path.join(ICI, DOSSIER_MOTEUR)
    cible = os.path.abspath(a.dossier)
    if not os.path.isfile(os.path.join(source, "api", "demande.js")):
        raise Arret("Le dossier moteur-site manque a cote de ce script : le pack est incomplet, retelecharge-le depuis l'espace.")
    if not os.path.isdir(cible):
        raise Arret("Ce dossier n'existe pas : %s" % cible)
    if os.path.realpath(cible) == os.path.realpath(source) or os.path.realpath(cible) == os.path.realpath(ICI):
        raise Arret("Ce dossier est celui du pack de mise a jour, pas celui d'un site.")
    s = examiner_site(cible)
    if not (s["moteur_present"] or s["projet_vercel"] or os.path.isfile(os.path.join(cible, "index.html"))):
        raise Arret("Ce dossier ne ressemble pas a un site (ni api/demande.js, ni .vercel/project.json, ni index.html) : %s" % cible)

    rel = fichiers_moteur(source)
    neufs = [r for r in rel if not os.path.exists(os.path.join(cible, r))]
    changes = [r for r in rel if os.path.exists(os.path.join(cible, r)) and not _pareil(os.path.join(source, r), os.path.join(cible, r))]
    # Un fichier du moteur que le membre (ou son Claude) a retouche — un scoring, un champ en plus — ne ressemble a
    # aucune version officielle : on ne le remplace PAS tout seul (il perdrait son reglage). Il est signale, et Claude
    # reporte a la main ce qui manque. Sans la liste des versions connues, tout fichier different est traite ainsi.
    connus = versions_connues(source)
    maison = [r for r in changes if _empreinte(os.path.join(cible, r)) not in connus.get(r.replace(os.sep, "/"), ())]
    if not getattr(a, "ecraser_maison", False):
        changes = [r for r in changes if r not in maison]
    else:
        maison = []
    action_vercel, texte_vercel = fusion_vercel(source, cible)
    en_plus = []
    if os.path.isdir(os.path.join(cible, "api")):
        fournis = {os.path.normcase(r) for r in rel}
        for chemin, _d, fichiers in os.walk(os.path.join(cible, "api")):
            for f in fichiers:
                r = os.path.relpath(os.path.join(chemin, f), cible)
                if os.path.normcase(r) not in fournis:
                    en_plus.append(r)

    dire("Site : %s" % cible,
         "Moteur du dossier : %s  ->  moteur du pack : version %d" % (("version %d" % s["moteur_local"]) if s["moteur_local"] else "ancien ou absent", moteur_du_pack()),
         "Fichiers du moteur : %d nouveau(x), %d remplace(s), %d retouche(s) laisse(s) en place, %d deja identique(s)"
         % (len(neufs), len(changes), len(maison), len(rel) - len(neufs) - len(changes) - len(maison)))
    for r in neufs:
        dire("   + %s" % r)
    for r in changes:
        dire("   ~ %s (une copie de l'ancien est gardee)" % r)
    for r in maison:
        dire("   ! %s (RETOUCHE : il ne ressemble a aucune version officielle, il n'est PAS remplace)" % r)
    dire("vercel.json : %s" % action_vercel)
    dire("Jamais touches : les pages (.html du site), les photos, CLAUDE.md, les variables Vercel, les demandes et les stats (elles sont dans la base, pas dans le dossier).")
    alertes = []
    casse = incompatibles(source, cible, maison)
    if casse:
        alertes.append("NE PAS REMETTRE CE SITE EN LIGNE TEL QUEL. Des fichiers retouches appellent une fonction que le nouveau moteur n'a plus : %s. "
                       "Avec le nouveau moteur, ces fichiers planteraient (formulaire en panne). Adapte-les d'abord (voir ci-dessous), verifie avec "
                       "node --check, et seulement ensuite remets en ligne. Si tu n'es pas sur : ne copie rien, note-le dans le compte rendu."
                       % " ; ".join(casse[:8]))
    if maison:
        alertes.append("FICHIERS RETOUCHES, laisses tels quels : %s. Ce site a un reglage maison dedans (un tri des demandes, un champ en plus...). "
                       "Les remplacer le ferait perdre. A faire avec le membre, fichier par fichier : ouvre le fichier du site ET celui du pack "
                       "(moteur-site/, meme chemin), et reporte dans le fichier du site ce que le pack apporte (l'envoi a l'espace : echoB2B, le nom du "
                       "particulier, les mesures), sans rien retirer de son reglage. Montre-lui le changement avant de l'enregistrer. Si tu n'es pas sur, "
                       "ne touche pas et note-le dans le compte rendu. (--ecraser-maison les remplace quand meme : seulement si le membre le demande.)"
                       % ", ".join(maison[:10]))
    if s["test_ab"]:
        alertes.append("TEST A/B EN COURS (%s). Le moteur ne change aucune page, mais remettre le site en ligne pendant un test "
                       "affiche l'alerte « site remis en ligne pendant le test » dans ses stats. A dire au membre AVANT : il choisit "
                       "(attendre la fin du test, ou le faire maintenant et le noter dans TESTS-AB.md)." % s["test_ab_detail"])
    if s["pages_sans_suivi"]:
        alertes.append("Pages sans la ligne <script src=\"/api/suivi\" defer></script> : %s. Elles marchent, mais ne remontent ni visite ni clic. "
                       "NE PAS les modifier ici : a noter dans le compte rendu (a faire avec le guide du site)." % ", ".join(s["pages_sans_suivi"][:8]))
    if s["pages_clarity"]:
        alertes.append("Pages avec l'ancienne ligne /api/clarity : %s. Meme chose : a noter, pas a modifier ici." % ", ".join(s["pages_clarity"][:8]))
    if en_plus:
        alertes.append("Fichiers de api/ qui ne viennent pas du moteur, laisses en place : %s. Si le site avait un reglage maison dans un fichier remplace, "
                       "il est dans la copie de sauvegarde." % ", ".join(en_plus[:8]))
    if not s["projet_vercel"]:
        alertes.append("Pas de .vercel/project.json : ce dossier n'est pas relie a un projet Vercel. NE PAS lancer « vercel --prod » tel quel "
                       "(il creerait un NOUVEAU site, sans base ni variables) : le relier d'abord au bon projet avec le membre (npx vercel link).")
    if not s["type_module"]:
        alertes.append("package.json absent ou sans \"type\": \"module\" : a signaler dans le compte rendu si /api/moteur ne repond pas apres la mise en ligne.")
    for x in alertes:
        dire("", "ATTENTION -- " + x)

    if not a.oui:
        dire("", "Rien n'est copie pour l'instant. Montre ce resume au membre, puis relance avec --oui"
             + (" --malgre-test (seulement s'il a dit oui pour le test A/B)" if s["test_ab"] else "") + ".")
        return 0
    if s["test_ab"] and not a.malgre_test:
        raise Arret("Test A/B en cours sur ce site : rien n'est copie. Si le membre est d'accord, relance avec --oui --malgre-test ; sinon passe au site suivant et note-le.", 1)

    if not neufs and not changes and texte_vercel is None:
        dire("", "Le dossier est deja au moteur du pack : rien a copier.")
        return 0
    horodatage = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    garde = ctx.chemin(os.path.join("sauvegardes", re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(cible.rstrip("\\/"))) + "-" + horodatage))
    a_garder = changes + (["vercel.json"] if texte_vercel is not None and os.path.isfile(os.path.join(cible, "vercel.json")) else [])
    for r in a_garder:
        dest = os.path.join(garde, r)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(os.path.join(cible, r), dest)
    for r in neufs + changes:
        dest = os.path.join(cible, r)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(os.path.join(source, r), dest)
    if texte_vercel is not None:
        with open(os.path.join(cible, "vercel.json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(texte_vercel)
    dire("", "Moteur copie : %d fichier(s)." % (len(neufs) + len(changes)) + ((" Anciens fichiers gardes dans : %s" % garde) if a_garder else ""),
         "Reste a faire : remettre le site en ligne depuis son dossier (npx vercel --prod), puis verifier avec  sites.")
    return 0


# ───────────────────────── demandes ─────────────────────────

_TEL = re.compile(r"\+?\d(?:[ .\-]?\d){8,}")
_MAIL = re.compile(r"\S+@\S+\.\S+")


def propre(v, maxi):
    """Un champ court, sans retour a la ligne, et sans numero de telephone ni e-mail glisse dedans."""
    t = re.sub(r"[\x00-\x1f<>]", " ", str(v if v is not None else ""))
    t = _MAIL.sub("", _TEL.sub("", t))
    return re.sub(r"\s+", " ", t).strip()[:maxi]


def evenement(d, hote, test=None):
    """Ce qui part pour une demande : uniquement ces champs, reconstruits un par un (jamais la fiche du site)."""
    e = {
        "evenement": "nouvelle",
        "id": re.sub(r"[^A-Za-z0-9]", "", str(d.get("id") or ""))[:40],
        "statut": propre(d.get("statut") or "nouvelle", 20),
        "service": propre(d.get("service"), 80),
        "commune": propre(d.get("commune"), 80),
        "nom": propre(d.get("nom"), 60),
        "page": propre(str(d.get("page") or "").split("?")[0].split("#")[0], 120),
        "site": hote,
        "rattrapage": True,
    }
    c = str(d.get("createdAt") or "")
    if re.match(r"^\d{4}-\d\d-\d\dT\d\d:\d\d", c):
        e["createdAt"] = c[:30]
    if test is not None:
        e["test"] = bool(test)
    return e


def tableau(demandes):
    lignes = ["%4s  %-16s  %-26s  %-22s  %-22s  %s" % ("N", "DATE", "SERVICE", "COMMUNE", "NOM", "STATUT"),
              "-" * 108]
    for d in demandes:
        c = str(d.get("createdAt") or "")
        lignes.append("%4d  %-16s  %-26s  %-22s  %-22s  %s" % (
            d["n"], c[:16].replace("T", " "), propre(d.get("service"), 26), propre(d.get("commune"), 22),
            propre(d.get("nom"), 22), propre(d.get("statut"), 12)))
    return lignes


def cmd_demandes_lire(ctx, a):
    acces = lire_acces(ctx)
    echecs = 0
    for h, mdp in acces.items():
        dire("", "=== %s ===" % h)
        r = http("GET", adresse(h) + "/api/demandes", jeton=mdp, delai=60)
        j = r["json"] if isinstance(r["json"], dict) else {}
        if r["status"] == 401:
            echecs += 1
            dire("Le site refuse le mot de passe (401).",
                 "  -> Le membre verifie LUI-MEME la ligne de ce site dans acces-sites.txt (c'est le mot de passe de sa page /demandes),",
                 "     enregistre, puis on relance  demandes-lire. On continue avec les autres sites.")
            continue
        if r["status"] == 404:
            echecs += 1
            dire("Ce site n'a pas de /api/demandes (404) : mauvaise adresse, ou site sans le moteur B2Boomers. A noter dans le compte rendu.")
            continue
        if r["status"] != 200 or not isinstance(j.get("demandes"), list):
            echecs += 1
            dire(("Pas de reponse : " + panne(r)) if not r["status"] else "Le site a repondu une erreur (%d). Reessaie dans une minute ; sinon, a noter dans le compte rendu." % r["status"])
            continue
        demandes = [d for d in j["demandes"] if isinstance(d, dict) and re.sub(r"[^A-Za-z0-9]", "", str(d.get("id") or ""))]
        demandes.sort(key=lambda d: (str(d.get("createdAt") or ""), str(d.get("id"))))
        for i, d in enumerate(demandes, 1):
            d["n"] = i
        ctx.ecrire("demandes_%s.json" % nom_fichier(h), {
            "_attention": "FICHIER PRIVE : copie complete des demandes du site (telephones, adresses, messages). "
                          "Ne pas l'ouvrir, ne pas l'afficher, ne pas l'envoyer. Seul maj_espace.py le lit.",
            "site": h, "lu_le": datetime.datetime.now().isoformat(timespec="seconds"), "demandes": demandes})
        lignes = tableau(demandes)
        with open(ctx.chemin("demandes_%s.txt" % nom_fichier(h)), "w", encoding="utf-8") as f:
            f.write("Demandes du site %s (sans telephone, e-mail, adresse ni message)\n\n" % h + "\n".join(lignes) + "\n")
        dire("%d demande(s) lue(s)." % len(demandes))
        for ligne in lignes[:202]:
            dire(ligne)
        if len(lignes) > 202:
            dire("... la suite du tableau est dans : %s" % ctx.chemin("demandes_%s.txt" % nom_fichier(h)))
        ctx.noter_site(h, demandes_lues=len(demandes))
    dire("", "Tableaux (a montrer au membre) : %s" % os.path.join(ctx.travail, "demandes_<site>.txt"),
         "Les fichiers demandes_<site>.json sont la copie complete, privee : ne les ouvre pas.")
    return 1 if echecs else 0


def numeros(texte, maxi):
    """« 3,7,12 » ou « 3-5,9 » -> {3, 7, 12}."""
    out = set()
    for bout in re.split(r"[,; ]+", str(texte or "").strip()):
        if not bout:
            continue
        m = re.match(r"^(\d+)(?:-(\d+))?$", bout)
        if not m:
            raise Arret("Numero de demande non compris : « %s ». Ecris par exemple  --tests 3,7,12  ou  --tests 3-5,9" % bout[:20])
        debut, fin = int(m.group(1)), int(m.group(2) or m.group(1))
        if debut < 1 or fin > maxi or fin < debut:
            raise Arret("Le numero %s n'existe pas dans le tableau de ce site (il va de 1 a %d)." % (bout, maxi))
        out.update(range(debut, fin + 1))
    return out


def cmd_demandes_envoyer(ctx, a):
    h = hote_propre(a.site)
    if not h:
        raise Arret("Adresse de site non comprise. Exemple :  --site elagage-dijon.fr")
    copie = ctx.lire("demandes_%s.json" % nom_fichier(h))
    if not isinstance(copie, dict) or not isinstance(copie.get("demandes"), list):
        raise Arret("Les demandes de %s n'ont pas encore ete lues. Lance d'abord :  demandes-lire" % h)
    demandes = copie["demandes"]
    tests = numeros(a.tests, len(demandes))
    non_tests = numeros(a.non_tests, len(demandes))
    if tests & non_tests:
        raise Arret("Un meme numero est a la fois dans --tests et dans --non-tests.")
    lot = []
    for d in demandes:
        marque = True if d.get("n") in tests else (False if d.get("n") in non_tests else None)
        e = evenement(d, h, marque)
        if e["id"]:
            lot.append(e)
    k = len([e for e in lot if e.get("test") is True])
    dire("Site %s : je vais envoyer %d demande(s) a l'espace -- pour chacune : service, commune, statut, nom, date, page du site, identifiant." % (h, len(lot)),
         "Jamais le telephone, l'e-mail, l'adresse ni le message.",
         "Dont %d marquee(s) « test » (elles sortent des compteurs)%s" % (k, (" : n. " + ", ".join(str(x) for x in sorted(tests))) if tests else "."))
    if non_tests:
        dire("Et %d dont la marque « test » est retiree : n. %s" % (len(non_tests), ", ".join(str(x) for x in sorted(non_tests))))
    if not lot:
        dire("Aucune demande a envoyer pour ce site.")
        ctx.noter_site(h, demandes=0)
        return 0
    if not a.oui:
        dire("", "Rien n'est parti. Montre ces lignes au membre ; s'il est d'accord, relance la meme commande avec --oui.")
        return 0
    code = ctx.code()
    recues = creees = refusees = 0
    for i in range(0, len(lot), 100):
        r = http("POST", ctx.url + "/api/demande", jeton=code, corps={"lot": lot[i:i + 100]}, delai=60)
        j = r["json"] if isinstance(r["json"], dict) else {}
        if r["status"] != 200 or not j.get("ok"):
            dire("", "Envoi arrete au lot %d : %s" % (i // 100 + 1, erreur_espace(r)),
                 "Deja recu avant l'arret : %d demande(s). Relancer la meme commande ne cree aucun doublon." % recues)
            if r["status"] == 422:
                dire("(Si l'espace repond « champs » pour un lot, c'est qu'il n'accepte pas encore les envois groupes : a noter dans le compte rendu.)")
            return 1
        recues += int(j.get("recues") or 0)
        creees += int(j.get("creees") or 0)
        refusees += int(j.get("refusees") or 0)
    e = ctx.etat()
    s = e.setdefault("sites", {}).setdefault(h, {})
    ids_tests = (set(s.get("tests_ids") or []) | {x["id"] for x in lot if x.get("test") is True}) - {x["id"] for x in lot if x.get("test") is False}
    s.update({"demandes": len(lot), "tests_ids": sorted(ids_tests)})
    ctx.ecrire("etat.json", e)
    dire("", "Envoye : %d demande(s). L'espace en a recu %d, dont %d nouvelle(s) pour lui%s." % (
        len(lot), recues, creees, (" et %d refusee(s)" % refusees) if refusees else ""))
    if recues != len(lot):
        dire("ATTENTION : l'espace n'a pas tout compte (%d sur %d). A noter dans le compte rendu." % (recues, len(lot)))
        return 1
    return 0


# ───────────────────────── stats ─────────────────────────

def cmd_stats_envoyer(ctx, a):
    acces = lire_acces(ctx)
    echecs = 0
    for h, mdp in acces.items():
        r = http("POST", adresse(h) + "/api/stats", jeton=mdp, corps={"envoyer": True}, delai=90)
        j = r["json"] if isinstance(r["json"], dict) else {}
        if r["status"] == 200 and j.get("ok"):
            jours = j.get("jours")
            if not isinstance(jours, int):
                g = http("GET", adresse(h) + "/api/stats", jeton=mdp, delai=45)
                gj = g["json"] if isinstance(g["json"], dict) else {}
                jours = len(gj.get("jours") or {}) if g["status"] == 200 else 0
            ctx.noter_site(h, stats_ok=True, stats_jours=int(jours or 0))
            dire(" [ENVOYE]  %s -- rapport de stats parti (%d jour(s) avec des visites)" % (h, int(jours or 0)))
            continue
        echecs += 1
        ctx.noter_site(h, stats_ok=False)
        if r["status"] == 401:
            dire(" [REFUSE]  %s -- le site refuse le mot de passe : le membre verifie sa ligne dans acces-sites.txt." % h)
        elif r["status"] in (404, 405):
            dire(" [ANCIEN]  %s -- ce site n'a pas le moteur de stats. Rien n'est retroactif pour les visites : elles se" % h,
                 "           comptent a partir de la mise a jour du moteur (etape 3). Les demandes, elles, sont bien remontees.")
        elif r["status"] == 200 and j.get("error") == "code":
            dire(" [PAS RELIE] %s -- le site n'a pas la variable B2B_CODE_MEMBRE sur Vercel : il n'envoie rien a l'espace." % h,
                 "           Le membre l'ajoute (Vercel > son projet > Settings > Environment Variables), puis on remet le site en ligne.")
        elif r["status"] == 200:
            dire(" [ECHEC]   %s -- le site a essaye, l'espace n'a pas accepte le rapport." % h,
                 "           Le plus probable : sur Vercel, la variable B2B_CODE_MEMBRE de CE site est mal ecrite (une faute, un espace,",
                 "           des guillemets). Elle doit valoir exactement le code du membre (en haut de son espace), comme sur ses",
                 "           autres sites. Le membre la corrige (Vercel > ce projet > Settings > Environment Variables), remet le site",
                 "           en ligne (Deployments > ... > Redeploy), puis on relance  stats-envoyer. Si elle est deja bonne : a noter.")
        elif not r["status"]:
            dire(" [PAS DE REPONSE] %s -- %s" % (h, panne(r)))
        else:
            dire(" [ERREUR %d] %s -- le site a repondu une erreur. A noter dans le compte rendu." % (r["status"], h))
    dire("", "%d site(s), %d rapport(s) parti(s)." % (len(acces), len(acces) - echecs))
    return 1 if echecs else 0


# ───────────────────────── ecrire ─────────────────────────

def norme(v):
    """Un texte ramene a sa forme stable : sans accent, minuscules, espaces simples."""
    t = unicodedata.normalize("NFD", str(v if v is not None else ""))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def montant(v):
    try:
        return round(float(str(v).replace("\u202f", "").replace("\xa0", "").replace(" ", "").replace(",", ".").replace("€", "")), 2)
    except (TypeError, ValueError):
        return None


def ref_de(prefixe, *morceaux):
    """Un `ref` stable derive du contenu : relancer le meme fichier donne les memes ref."""
    h = hashlib.sha1("|".join(norme(m) for m in morceaux).encode("utf-8")).hexdigest()[:12]
    return prefixe + "-" + h


def _fmt_montant(m):
    return ("%.2f" % m).rstrip("0").rstrip(".") if m is not None else ""


def charger_actions(chemin):
    try:
        with open(chemin, encoding="utf-8-sig") as f:
            j = json.load(f)
    except OSError:
        raise Arret("Fichier introuvable : %s" % chemin)
    except ValueError as e:
        raise Arret("Ce fichier n'est pas du JSON valide (%s). Corrige-le puis relance." % str(e)[:80])
    if isinstance(j, dict) and isinstance(j.get("actions"), list):
        j = j["actions"]
    if not isinstance(j, list) or not all(isinstance(x, dict) for x in j):
        raise Arret("Le fichier doit contenir une liste d'actions : [{\"action\": \"budget\", \"montant\": 600}, ...]")
    return j


def valider(i, b):
    """-> liste d'erreurs pour l'action n. i (vide = bonne)."""
    err, act = [], b.get("action")
    if act not in ACTIONS:
        return ["action n. %d : « %s » n'est pas dans la liste permise (%s)" % (i, str(act)[:30], ", ".join(ACTIONS))]

    def faux(msg):
        err.append("action n. %d (%s) : %s" % (i, act, msg))

    if "ref" in b and not REF_OK.match(str(b["ref"])):
        faux("ref invalide (1 a 40 caracteres : minuscules, chiffres, tirets)")
    if act == "budget":
        m = montant(b.get("montant"))
        if m is None or m < 250:
            faux("montant exact attendu, 250 au minimum")
    elif act == "statut":
        if b.get("statut") not in STATUTS_JURIDIQUES:
            faux("statut attendu : " + ", ".join(STATUTS_JURIDIQUES))
    elif act == "artisan":
        if not b.get("id") and not str(b.get("nom") or "").strip():
            faux("il faut le nom de l'artisan (ou son id)")
        if b.get("statut") is not None and b.get("statut") not in STATUTS_ARTISAN:
            faux("statut attendu : " + ", ".join(STATUTS_ARTISAN))
        for cle in ("setting", "qte"):
            if cle in b and not isinstance(b[cle], dict):
                faux("%s doit etre un objet" % cle)
    elif act in ("encaissement", "apport"):
        m = montant(b.get("montant"))
        if m is None or m <= 0:
            faux("montant attendu (un nombre plus grand que 0)")
        if not JOUR_OK.match(str(b.get("jour") or "")):
            faux("jour attendu au format AAAA-MM-JJ")
    elif act == "demande_suivi":
        if not b.get("id"):
            faux("il faut l'id de la demande")
        if b.get("suivi") is not None and b.get("suivi") not in SUIVIS:
            faux("suivi attendu : " + ", ".join(SUIVIS))
    elif act == "demande_ajouter":
        if not str(b.get("service") or "").strip():
            faux("il faut le service")
        if b.get("jour") is not None and not JOUR_OK.match(str(b.get("jour"))):
            faux("jour attendu au format AAAA-MM-JJ")
    elif act == "demande_test":
        if not b.get("id") or not isinstance(b.get("test"), bool):
            faux("il faut l'id de la demande et test: true ou false")
    elif act == "expliquer":
        if not b.get("cle") or not str(b.get("pourquoi") or "").strip():
            faux("il faut la cle du changement et le pourquoi")
    elif act == "changement":
        if not b.get("campagne_id") or not str(b.get("pourquoi") or "").strip():
            faux("il faut campagne_id et le pourquoi")
    elif act == "verif_main":
        if b.get("cle") not in ("identite", "moi") or not isinstance(b.get("fait"), bool):
            faux("il faut cle: identite ou moi, et fait: true ou false")
    return err


class Connus:
    """Ce que l'espace connait deja (bloc `pack` de la verification) : pour retrouver un artisan par son nom
    et ne rien creer en double."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.frais = False
        self.artisans, self.encaissements, self.demandes = [], [], []
        self.charger(ctx.lire("verif.json", {}) or {})

    def charger(self, verif):
        pk = verif.get("pack") if isinstance(verif.get("pack"), dict) else {}
        self.artisans = [x for x in pk.get("artisans") or [] if isinstance(x, dict)]
        self.encaissements = [x for x in pk.get("encaissements") or [] if isinstance(x, dict)]

    def rafraichir(self):
        try:
            self.charger(lire_verif(self.ctx))
            self.frais = True
            return True
        except Arret:
            return False

    def artisan(self, nom=None, zone=None, ref=None, ident=None):
        if ident:
            for x in self.artisans:
                if x.get("id") == ident:
                    return x
        if ref:
            for x in self.artisans:
                if x.get("ref") == ref:
                    return x
        if nom:
            memes = [x for x in self.artisans if norme(x.get("nom")) == norme(nom)]
            if zone:
                precis = [x for x in memes if not x.get("zone") or x.get("zone") == zone]
                memes = precis or []
            if len(memes) == 1:
                return memes[0]
        return None


def preparer(actions, connus):
    """Complete chaque action (ref stable, artisan retrouve, champs interdits retires).
    -> (liste de {corps, resume, attente, saute}, avertissements)."""
    prets, avert = [], []
    crees = {}       # nom norme -> ref des artisans crees par ce fichier
    for i, brut in enumerate(actions, 1):
        b = dict(brut)
        act = b["action"]
        for cle in list(b):
            if cle.lower() in INTERDITS and not (act == "artisan" and cle == "tel"):
                del b[cle]
                avert.append("action n. %d (%s) : le champ « %s » ne part jamais, il est retire." % (i, act, cle))
        p = {"corps": b, "resume": "", "attente": None, "saute": ""}
        if act == "budget":
            b["montant"] = int(montant(b["montant"]) + 0.5)      # arrondi comme l'espace
            p["resume"] = "budget de depart : %d EUR" % b["montant"]
        elif act == "statut":
            p["resume"] = "statut juridique : %s" % b["statut"] + ((" (cotisations %s %%)" % b["taux"]) if b.get("taux") is not None else "")
        elif act == "artisan":
            deja = connus.artisan(nom=b.get("nom"), zone=b.get("zone"), ref=b.get("ref"), ident=b.get("id"))
            if not b.get("id"):
                if deja and deja.get("id"):
                    b["id"] = deja["id"]
                    if deja.get("ref") and not b.get("ref"):
                        b["ref"] = deja["ref"]
                if not b.get("ref") and not b.get("id"):
                    b["ref"] = ref_de("art", b.get("nom"), b.get("zone") or "")
                if not b.get("id"):
                    crees[norme(b.get("nom"))] = b["ref"]
            nom = b.get("nom") or (deja or {}).get("nom") or b.get("id")
            p["resume"] = "artisan%s : %s (%s)%s" % (
                (" [" + b["ref"] + "]") if b.get("ref") else "", nom,
                ", ".join(x for x in ["zone " + str(b["zone"]) if b.get("zone") else "", "statut " + str(b["statut"]) if b.get("statut") else "",
                                      "site " + str(b["site"]) if b.get("site") else ""] if x) or "fiche",
                " -- mise a jour de sa fiche" if b.get("id") else " -- nouvel artisan")
        elif act in ("encaissement", "apport"):
            b["montant"] = montant(b["montant"])
            if act == "encaissement":
                nom = b.pop("artisan_nom", None)
                art = connus.artisan(ident=b.get("artisan")) if b.get("artisan") else (connus.artisan(nom=nom, zone=b.get("zone")) if nom else None)
                qui = (art or {}).get("nom") or nom or b.get("de") or ""
                if art:
                    b["artisan"] = art.get("id")
                    if not b.get("zone") and art.get("zone"):
                        b["zone"] = art["zone"]
                elif nom:
                    p["attente"] = {"nom": nom, "zone": b.get("zone"), "dans_ce_fichier": norme(nom) in crees}
                    b.setdefault("de", nom)
                if not b.get("ref"):
                    b["ref"] = ref_de("enc", qui, b["jour"], _fmt_montant(b["montant"]))
                for e in connus.encaissements:
                    meme_artisan = (e.get("artisan") == art.get("id")) if art else (not nom and not e.get("artisan"))
                    if not e.get("ref") and e.get("jour") == b["jour"] and montant(e.get("montant")) == b["montant"] and meme_artisan:
                        p["saute"] = "deja note dans l'espace (meme jour, meme montant) : pas renvoye"
                p["resume"] = "encaissement [%s] : %s EUR le %s%s" % (b["ref"], _fmt_montant(b["montant"]), b["jour"], (" de " + qui) if qui else "")
            else:
                if not b.get("ref"):
                    b["ref"] = ref_de("app", b["jour"], _fmt_montant(b["montant"]), b.get("de") or "")
                p["resume"] = "apport [%s] : %s EUR le %s%s" % (b["ref"], _fmt_montant(b["montant"]), b["jour"], (" (" + str(b["de"]) + ")") if b.get("de") else "")
        elif act == "demande_suivi":
            nom = b.pop("artisan_nom", None)
            if nom and not b.get("artisan"):
                art = connus.artisan(nom=nom, zone=b.get("zone"))
                if art:
                    b["artisan"] = art.get("id")
                else:
                    p["attente"] = {"nom": nom, "zone": b.get("zone"), "dans_ce_fichier": norme(nom) in crees}
            p["resume"] = "demande %s rangee : %s" % (b["id"], ", ".join(x for x in [
                "zone " + str(b["zone"]) if b.get("zone") else "", ("artisan " + str(nom or b.get("artisan"))) if (nom or b.get("artisan")) else "",
                "suivi " + str(b["suivi"]) if b.get("suivi") else ""] if x) or "(rien a changer)")
        elif act == "demande_ajouter":
            if not b.get("ref"):
                b["ref"] = ref_de("dem", b.get("jour") or "", b.get("service"), b.get("commune") or "", b.get("zone") or "")
            p["resume"] = "demande ajoutee a la main [%s] : %s%s%s" % (b["ref"], b["service"], (" a " + str(b["commune"])) if b.get("commune") else "",
                                                                    (" le " + str(b["jour"])) if b.get("jour") else "")
        elif act == "demande_test":
            p["resume"] = "demande %s : %s" % (b["id"], "marquee test (sort des compteurs)" if b["test"] else "n'est plus une demande de test")
        elif act == "expliquer":
            p["resume"] = "changement %s explique : %s" % (b["cle"], str(b["pourquoi"])[:90])
        elif act == "changement":
            p["resume"] = "changement note sur la campagne %s%s : %s" % (b["campagne_id"], (" le " + str(b["date"])) if b.get("date") else "", str(b["pourquoi"])[:90])
        elif act == "verif_main":
            p["resume"] = "case %s : %s" % ({"identite": "« identite de l'annonceur verifiee dans Google Ads »", "moi": "« sites ouverts avec ?moi=1 sur telephone et ordinateur »"}[b["cle"]],
                                            "cochee" if b["fait"] else "decochee")
        if p["attente"] and not p["attente"]["dans_ce_fichier"]:
            p["attente"]["inconnu"] = True
        prets.append(p)
    return prets, avert


def cmd_ecrire(ctx, a):
    actions = charger_actions(a.fichier)
    erreurs = []
    for i, b in enumerate(actions, 1):
        erreurs += valider(i, b)
    if erreurs:
        raise Arret("Rien n'est envoye : le fichier a des lignes refusees.\n   - " + "\n   - ".join(erreurs) + "\nCorrige le fichier puis relance.")
    if not actions:
        dire("Le fichier ne contient aucune action : rien a envoyer.")
        return 0
    connus = Connus(ctx)
    if not connus.rafraichir():
        dire("(Je n'ai pas pu relire l'espace a l'instant : je m'appuie sur le dernier  etat  garde sur l'ordinateur.)")
    prets, avert = preparer(actions, connus)
    dire("%d action(s) dans %s :" % (len(prets), os.path.basename(a.fichier)))
    for i, p in enumerate(prets, 1):
        dire(" %2d. %s" % (i, p["resume"]) + ((" -- " + p["saute"]) if p["saute"] else ""))
        if p["attente"] and p["attente"].get("inconnu"):
            dire("     ATTENTION : l'artisan « %s » n'est pas connu de l'espace ni cree plus haut dans ce fichier." % p["attente"]["nom"])
    for x in avert:
        dire("(" + x + ")")
    inconnus = [p for p in prets if p["attente"] and p["attente"].get("inconnu")]
    if inconnus:
        raise Arret("Rien n'est envoye : ajoute d'abord l'artisan (action « artisan ») avant les lignes qui le citent, ou corrige son nom.")
    if not a.oui:
        dire("", "Rien n'est parti. Montre ces lignes au membre ; s'il est d'accord, relance la meme commande avec --oui.")
        return 0

    code = ctx.code()
    ok = echecs = sautes = 0
    faits = {}
    for i, p in enumerate(prets, 1):
        if p["saute"]:
            sautes += 1
            continue
        b = p["corps"]
        if p["attente"]:
            art = connus.artisan(nom=p["attente"]["nom"], zone=p["attente"].get("zone"))
            if not art and connus.rafraichir():
                art = connus.artisan(nom=p["attente"]["nom"], zone=p["attente"].get("zone"))
            if art and art.get("id"):
                b["artisan"] = art["id"]
                if b["action"] == "encaissement" and not b.get("zone") and art.get("zone"):
                    b["zone"] = art["zone"]
            elif b["action"] == "demande_suivi":
                echecs += 1
                dire(" %2d. ECHEC : je ne retrouve pas l'artisan « %s » dans l'espace. Relance  etat  puis ce fichier." % (i, p["attente"]["nom"]))
                continue
        r = http("POST", ctx.url + "/api/route", jeton=code, corps=b, delai=45)
        j = r["json"] if isinstance(r["json"], dict) else {}
        if r["status"] == 200 and j.get("ok", True) is not False:
            ok += 1
            faits[b["action"]] = faits.get(b["action"], 0) + 1
            dire(" %2d. OK" % i)
            continue
        echecs += 1
        if r["status"] == 422 and j.get("error") == "action":
            dire(" %2d. ECHEC : l'espace ne connait pas encore l'action « %s » (il n'est pas a jour). A noter dans le compte rendu." % (i, b["action"]))
        elif r["status"] == 422:
            dire(" %2d. ECHEC : l'espace a refuse cette ligne (champ « %s »). Verifie-la avec le membre." % (i, str(j.get("error") or "?")))
        else:
            dire(" %2d. ECHEC : %s" % (i, erreur_espace(r)))
            if r["status"] == 401:
                break
    e = ctx.etat()
    cumul = e.setdefault("ecritures", {})
    for k, v in faits.items():
        cumul[k] = cumul.get(k, 0) + v
    ctx.ecrire("etat.json", e)
    dire("", "Envoye : %d   deja la : %d   en echec : %d" % (ok, sautes, echecs),
         "Relancer ce fichier ne cree aucun doublon (les lignes gardent le meme identifiant).")
    return 1 if echecs else 0


# ───────────────────────── compte rendu ─────────────────────────

def _lignes(v):
    if not isinstance(v, list):
        return []
    return [re.sub(r"\s+", " ", str(x)).strip()[:160] for x in v if str(x).strip()][:20]


def cmd_compte_rendu(ctx, a):
    try:
        with open(a.fichier, encoding="utf-8-sig") as f:
            j = json.load(f)
    except OSError:
        raise Arret("Fichier introuvable : %s" % a.fichier)
    except ValueError as e:
        raise Arret("Ce fichier n'est pas du JSON valide (%s)." % str(e)[:80])
    if not isinstance(j, dict):
        raise Arret("Le compte rendu doit etre un objet : {\"fait\": [\"...\"], \"manque\": [\"...\"]}")
    fait, manque = _lignes(j.get("fait")), _lignes(j.get("manque"))
    if not fait and not manque:
        raise Arret("Le compte rendu est vide : il faut au moins une ligne dans « fait » ou dans « manque ».")
    sites = []
    connus = ctx.etat().get("sites") or {}
    source = j.get("sites") if isinstance(j.get("sites"), list) else [dict(v, hote=h) for h, v in connus.items()]
    for s in source[:30]:
        if not isinstance(s, dict) or not hote_propre(s.get("hote")):
            continue
        base = connus.get(hote_propre(s.get("hote")), {})

        def nombre(cle, defaut=0):
            v = s.get(cle, base.get(cle, defaut))
            return int(v) if isinstance(v, (int, float)) else defaut
        sites.append({"hote": hote_propre(s.get("hote")), "moteur": nombre("moteur"), "demandes": nombre("demandes"),
                      "tests": nombre("tests", len(base.get("tests_ids") or [])), "stats_jours": nombre("stats_jours")})
    corps = {"action": "maj_pack", "version": VERSION, "fait": fait, "manque": manque, "sites": sites}
    dire("Compte rendu pour l'espace (et pour Leo) :", "", "FAIT (%d) :" % len(fait))
    for x in fait:
        dire("   + " + x)
    dire("RESTE A FAIRE (%d) :" % len(manque))
    for x in manque:
        dire("   - " + x)
    dire("SITES (%d) :" % len(sites))
    for s in sites:
        dire("   %s : moteur %d, %d demande(s) envoyee(s) dont %d test, %d jour(s) de stats" % (s["hote"], s["moteur"], s["demandes"], s["tests"], s["stats_jours"]))
    if not a.oui:
        dire("", "Rien n'est parti. Montre ce compte rendu au membre, puis relance avec --oui.")
        return 0
    r = http("POST", ctx.url + "/api/route", jeton=ctx.code(), corps=corps, delai=45)
    j = r["json"] if isinstance(r["json"], dict) else {}
    if r["status"] == 200 and j.get("ok", True) is not False:
        dire("", "Compte rendu envoye.")
        return 0
    if r["status"] == 422 and j.get("error") == "action":
        raise Arret("L'espace ne sait pas encore recevoir le compte rendu (il n'est pas a jour). Garde le fichier : on le renverra plus tard.", 1)
    raise Arret(erreur_espace(r), 1)


# ───────────────────────── entree ─────────────────────────

def analyseur():
    commun = argparse.ArgumentParser(add_help=False)
    commun.add_argument("--url", help="adresse de l'espace (defaut : %s, ou la variable B2B_URL)" % URL_DEFAUT)
    commun.add_argument("--pack", help="dossier du pack Google Ads (celui qui contient env.local.txt)")
    commun.add_argument("--travail", help="dossier de travail (defaut : maj-espace, a cote du script)")
    commun.add_argument("--acces", help="fichier des acces aux sites (defaut : acces-sites.txt, a cote du script)")
    p = argparse.ArgumentParser(prog="maj_espace.py", description="Pack de mise a jour de l'espace B2Boomers")
    sp = p.add_subparsers(dest="commande")

    s = sp.add_parser("reperer", parents=[commun], help="trouve le pack Google Ads, le code membre et les dossiers de sites")
    s.add_argument("--racine", help="ne chercher que dans ce dossier")
    sp.add_parser("etat", parents=[commun], help="lit dans l'espace ce qui manque")
    sp.add_parser("sites", parents=[commun], help="le moteur de chaque site est-il a jour ?")
    s = sp.add_parser("moteur-copier", parents=[commun], help="copie le dernier moteur dans le dossier d'un site (sans toucher aux pages)")
    s.add_argument("--dossier", required=True)
    s.add_argument("--oui", action="store_true")
    s.add_argument("--malgre-test", dest="malgre_test", action="store_true", help="copier meme si un test A/B tourne (le membre a dit oui)")
    s.add_argument("--ecraser-maison", dest="ecraser_maison", action="store_true", help="remplacer aussi les fichiers retouches (seulement si le membre le demande)")
    sp.add_parser("demandes-lire", parents=[commun], help="lit les demandes de chaque site d'acces-sites.txt")
    s = sp.add_parser("demandes-envoyer", parents=[commun], help="envoie a l'espace les demandes d'un site")
    s.add_argument("--site", required=True)
    s.add_argument("--tests", default="", help="numeros des demandes de test : 3,7,12 ou 3-5")
    s.add_argument("--non-tests", dest="non_tests", default="", help="numeros dont on retire la marque test")
    s.add_argument("--oui", action="store_true")
    sp.add_parser("stats-envoyer", parents=[commun], help="declenche l'envoi du rapport de stats de chaque site")
    s = sp.add_parser("ecrire", parents=[commun], help="envoie a l'espace une liste d'actions (fichier JSON)")
    s.add_argument("fichier")
    s.add_argument("--oui", action="store_true")
    s = sp.add_parser("compte-rendu", parents=[commun], help="envoie le compte rendu de fin")
    s.add_argument("fichier")
    s.add_argument("--oui", action="store_true")
    return p


COMMANDES = {"reperer": cmd_reperer, "etat": cmd_etat, "sites": cmd_sites, "moteur-copier": cmd_moteur_copier,
             "demandes-lire": cmd_demandes_lire, "demandes-envoyer": cmd_demandes_envoyer,
             "stats-envoyer": cmd_stats_envoyer, "ecrire": cmd_ecrire, "compte-rendu": cmd_compte_rendu}


def main(argv=None):
    _console()
    p = analyseur()
    a = p.parse_args(argv)
    if not a.commande:
        p.print_help()
        return 2
    try:
        return COMMANDES[a.commande](Contexte(a), a) or 0
    except Arret as e:
        dire("", "ARRET : " + str(e))
        return e.code
    except KeyboardInterrupt:
        dire("", "Interrompu.")
        return 130
    except Exception as e:      # jamais de trace Python (elle pourrait montrer une donnee privee)
        dire("", "Erreur inattendue (%s). Relance la commande ; si ca recommence, note-le dans le compte rendu." % type(e).__name__)
        return 3


if __name__ == "__main__":
    sys.exit(main())
