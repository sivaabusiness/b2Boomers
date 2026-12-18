# -*- coding: utf-8 -*-
"""Ecrit dans l'espace membre B2Boomers l'optimisation qui vient d'etre faite
sur une campagne : ce qui a change, pourquoi, et ce qu'on en attend.

Le membre n'a rien a recopier : la ligne apparait dans son espace
(Ma route > sa zone > onglet Optimisation), ou la mesure avant / apres se
fait toute seule a J+3, J+7 et J+14. Il peut y modifier le « pourquoi » a la
main. Lecture seule cote Google Ads : ce script ne touche pas au compte.

A lancer par le skill juste apres chaque ecriture confirmee (le --apply a ete
execute ET la relecture du compte montre le changement), avant rapport.py.
Jamais pour la creation de la campagne (c'est son lancement, pas une
optimisation) ni pour les mots-cles negatifs seuls (P4).

Usage (une des deux formes) :
    python google-ads-locale/scripts/noter_changement.py --json <client>/changement.json
    python google-ads-locale/scripts/noter_changement.py --campagne 1234567890 ^
        --pourquoi "Je baisse le CPC du groupe X : 34 clics, aucune demande" ^
        --attente cout_conv --sens baisse --resume "CPC max groupe X : 1,80 -> 1,40" --procedure P5

Le fichier JSON (forme conseillee : pas de souci de guillemets) :
    {"campagne": "1234567890", "procedure": "P5",
     "resume": ["CPC max du groupe Abattage : 1,80 EUR -> 1,40 EUR"],
     "pourquoi": "34 clics sans demande sur ce groupe : je baisse l'enchere de 22 %.",
     "attente": "cout_conv", "sens": "baisse"}

    attente : clics | impr | ctr | cpc | conv | cout_conv | cout  (facultatif)
    sens    : hausse | baisse
    date    : AAAA-MM-JJ si le changement date d'un jour precedent (7 jours maxi)
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from google_ads_client import load_env  # noqa: E402

ENV_PATH = os.path.join(os.getcwd(), "env.local.txt")
BASE = os.environ.get("B2B_URL", "https://b2boomers-espace.vercel.app")
ATTENTES = {"clics": "les clics", "impr": "les impressions", "ctr": "le CTR", "cpc": "le CPC moyen",
            "conv": "les conversions", "cout_conv": "le cout par conversion", "cout": "la depense"}


def lire_arguments():
    p = argparse.ArgumentParser(description="Note une optimisation dans l'espace membre B2Boomers.")
    p.add_argument("--json", help="fichier JSON qui decrit le changement (forme conseillee)")
    p.add_argument("--campagne", help="identifiant Google Ads de la campagne (chiffres)")
    p.add_argument("--pourquoi", help="pourquoi ce changement, en une ou deux phrases simples")
    p.add_argument("--attente", choices=sorted(ATTENTES), help="le chiffre qu'on attend de voir bouger")
    p.add_argument("--sens", choices=["hausse", "baisse"], default="hausse")
    p.add_argument("--resume", action="append", default=[], help="une ligne « avant -> apres » (repetable)")
    p.add_argument("--procedure", default="", help="P2, P3, P5, P6...")
    p.add_argument("--date", default="", help="AAAA-MM-JJ si ce n'est pas aujourd'hui")
    a = p.parse_args()
    d = {}
    if a.json:
        with open(a.json, "r", encoding="utf-8-sig") as f:
            d = json.load(f)
    note = {
        "campagne_id": str(a.campagne or d.get("campagne") or d.get("campagne_id") or "").strip(),
        "pourquoi": str(a.pourquoi or d.get("pourquoi") or "").strip(),
        "resume": [str(x).strip() for x in (a.resume or d.get("resume") or []) if str(x).strip()][:8],
        "procedure": str(a.procedure or d.get("procedure") or "").strip(),
        "date": str(a.date or d.get("date") or "").strip(),
    }
    metrique = a.attente or d.get("attente") or ""
    if metrique:
        if metrique not in ATTENTES:
            sys.exit("attente inconnue : %s (choix : %s)" % (metrique, ", ".join(sorted(ATTENTES))))
        note["attente"] = {"metrique": metrique, "sens": d.get("sens") if (not a.attente and d.get("sens") in ("hausse", "baisse")) else a.sens}
    if not note["campagne_id"].isdigit():
        sys.exit("Il manque l'identifiant de la campagne (--campagne, des chiffres).")
    if len(note["pourquoi"]) < 10:
        sys.exit("Il manque le pourquoi (--pourquoi) : une phrase simple, que l'utilisateur comprend.")
    return note


def a_coller(note):
    """Le meme message, pret a etre colle a la main dans l'espace si l'envoi n'a pas pu se faire."""
    lignes = ["Optimisation du %s (campagne %s)" % (note["date"] or "jour", note["campagne_id"])]
    lignes += ["- " + x for x in note["resume"]]
    lignes.append("Pourquoi : " + note["pourquoi"])
    if note.get("attente"):
        lignes.append("J'en attends : %s en %s" % (ATTENTES[note["attente"]["metrique"]], note["attente"]["sens"]))
    return "\n".join(lignes)


# (2.10.0, 01/12) Les notes qui n'ont pas pu partir (l'espace n'a pas encore Ma route, pas de connexion) attendent
# sur l'ordinateur, dans notes_en_attente.json (dossier du pack) ; rapport.py les renvoie a chaque rapport.
ATTENTE_PATH = os.path.join(os.getcwd(), "notes_en_attente.json")
GARDER_JOURS = 30


def envoyer_note(code, note, en_attente=False):
    """POST /api/route {action: changement}. -> 'ok' | 'refusee' (note invalide) | 'plus_tard' (espace pas pret, reseau)."""
    corps = dict(note, action="changement")
    if en_attente:
        corps["en_attente"] = True
    req = urllib.request.Request(BASE + "/api/route", data=json.dumps(corps).encode("utf-8"), method="POST",
                                 headers={"Authorization": "Bearer " + code, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            rep = json.load(r)
        return "ok" if rep.get("ok") else "refusee"
    except urllib.error.HTTPError as e:
        return "refusee" if e.code in (400, 422) else "plus_tard"
    except Exception:
        return "plus_tard"


def _lire_attente():
    try:
        with open(ATTENTE_PATH, "r", encoding="utf-8") as f:
            l = json.load(f)
        return l if isinstance(l, list) else []
    except (OSError, ValueError):
        return []


def _ecrire_attente(l):
    if l:
        with open(ATTENTE_PATH, "w", encoding="utf-8") as f:
            json.dump(l, f, ensure_ascii=False, indent=1)
    elif os.path.exists(ATTENTE_PATH):
        os.remove(ATTENTE_PATH)


def garder(note):
    import datetime
    if not note.get("date"):
        note["date"] = datetime.date.today().isoformat()
    l = _lire_attente()
    l.append(note)
    _ecrire_attente(l)


def vider_attente(code):
    """Renvoie les notes en attente (appele par rapport.py). -> nombre de notes arrivees dans l'espace."""
    import datetime
    l, restent, n = _lire_attente(), [], 0
    limite = (datetime.date.today() - datetime.timedelta(days=GARDER_JOURS)).isoformat()
    for note in l:
        if str(note.get("date") or "") < limite:
            continue  # trop vieille pour etre mesuree : on la laisse tomber
        etat = envoyer_note(code, note, en_attente=True)
        if etat == "ok":
            n += 1
        elif etat == "plus_tard":
            restent.append(note)
    _ecrire_attente(restent)
    return n


def main():
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    note = lire_arguments()
    code = load_env(ENV_PATH).get("B2B_CODE_MEMBRE", "").strip()
    if not code.upper().startswith("B2B-"):
        sys.exit("B2B_CODE_MEMBRE manque dans env.local.txt : impossible d'ecrire dans ton espace.")
    etat = envoyer_note(code, note)
    if etat == "plus_tard":
        garder(note)
        print("Note gardee sur l'ordinateur (notes_en_attente.json) : ton espace ne peut pas la recevoir")
        print("pour l'instant. Elle partira toute seule au prochain rapport, des que Ma route est en ligne.")
        print("Rien a faire de ton cote.")
        return
    if etat == "refusee":
        print("L'ESPACE A REFUSE CETTE NOTE (identifiant de campagne ou pourquoi manquant).")
        print("Corrige la note et relance ; sinon, donne ce texte a l'utilisateur, il le colle dans son espace")
        print("(Ma route > sa zone > Optimisation > « Note une optimisation ») :\n")
        print(a_coller(note))
        sys.exit(1)
    print("Note dans l'espace : Ma route > la zone > onglet Optimisation.")
    print("La mesure avant / apres se fera toute seule a J+3, J+7 et J+14.")
    print("L'utilisateur peut y modifier le pourquoi a la main (« Modifier le pourquoi »).")


if __name__ == "__main__":
    main()
