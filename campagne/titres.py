# -*- coding: utf-8 -*-
"""Remplace des titres d'annonces (P3) dans la campagne « Paysagiste Artois ».

    python3 titres.py --dry    -> montre avant/après et fait vérifier par Google, ne change rien
    python3 titres.py --apply  -> applique (lancé par l'utilisateur)

Options : --pack CHEMIN (dossier Pack_B2Boomers), --env CHEMIN (env.local.txt).
Avant toute écriture, les titres actuels sont enregistrés dans journal_titres_<date>.json.
Les épingles (titre n°1) sont conservées. Règle : ensuite 72 h sans toucher.
"""
import argparse
import datetime
import json
import os
import re
import sys

NOM = "Paysagiste Artois"
APPAREIL = "{=IF(device=mobile,Appelez-Nous Maintenant):Remplissez Le Formulaire}"

# groupe d'annonces -> {ancien titre: nouveau titre}
CHANGEMENTS = {
    "Clôture & portail": {
        "Contactez-Nous": APPAREIL,
        "Remplissez Le Formulaire": "Obtenez Un Prix Aujourd'hui",
        "Devis Gratuit Sous 24 h": "On Vous Rappelle Sous 24 h",
        "Grillage Abîmé, Remplacé": "Clôture Abîmée Par Le Vent ?",
    },
    "Terrasse, allées & murets": {
        "Contactez-Nous": APPAREIL,
        "Remplissez Le Formulaire": "Terrasse Qui S'affaisse ?",
        "Devis Gratuit Sous 24 h": "On Vous Rappelle Sous 24 h",
    },
    "Entretien de jardin": {
        "Contactez-Nous": APPAREIL,
        "Remplissez Le Formulaire": "Obtenez Un Prix Aujourd'hui",
        "Devis Sans Engagement": "Devis Écrit Avant Travaux",
    },
    "Aménagement & création": {
        "Contactez-Nous": APPAREIL,
        "Remplissez Le Formulaire": "Obtenez Un Prix Aujourd'hui",
        "Arrosage Automatique": "Jardin Clé En Main",
    },
}


def textes_affiches(t):
    """Ce que Google peut afficher : les deux branches d'un IF, la valeur par défaut d'un {LOCATION}."""
    m = re.fullmatch(r"\{=IF\([^,]+,(.*)\):(.*)\}", t)
    if m:
        return [m.group(1), m.group(2)]
    return [re.sub(r"\{LOCATION\(City\):([^}]*)\}", r"\1", t)]


def main():
    ap = argparse.ArgumentParser()
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--dry", action="store_true")
    m.add_argument("--apply", action="store_true")
    ap.add_argument("--pack", default=os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers"))
    ap.add_argument("--env", default=None)
    a = ap.parse_args()
    sys.path.insert(0, os.path.join(a.pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient  # noqa: E402

    cl = GoogleAdsClient(a.env or os.path.join(a.pack, "env.local.txt"))
    cid = cl.customer_id
    ads = cl.search(cid,
        "SELECT ad_group.name, ad_group_ad.ad.resource_name, ad_group_ad.ad.responsive_search_ad.headlines, "
        "ad_group_ad.status FROM ad_group_ad "
        f"WHERE campaign.name = '{NOM}' AND ad_group_ad.status != 'REMOVED' "
        "AND ad_group_ad.ad.type = 'RESPONSIVE_SEARCH_AD'")
    if not ads:
        sys.exit(f"STOP : aucune annonce trouvée dans « {NOM} ».")

    journal = {"date": datetime.datetime.now().isoformat(timespec="seconds"), "annonces": []}
    ops, erreurs = [], []
    for r in ads:
        groupe = r["adGroup"]["name"]
        ad = r["adGroupAd"]["ad"]
        avant = [{k: h[k] for k in ("text", "pinnedField") if k in h}
                 for h in ad["responsiveSearchAd"]["headlines"]]
        regles = CHANGEMENTS.get(groupe)
        if regles is None:
            print(f"\n== {groupe} : pas de changement prévu, on n'y touche pas.")
            continue
        textes = [h["text"] for h in avant]
        manquants = [old for old in regles if old not in textes]
        if manquants:
            erreurs.append(f"{groupe} : titre(s) introuvable(s) {manquants}")
            continue
        apres = [dict(h, text=regles.get(h["text"], h["text"])) for h in avant]
        nouveaux = [h["text"] for h in apres]
        if len(set(nouveaux)) != len(nouveaux):
            erreurs.append(f"{groupe} : un titre apparaît deux fois")
        for t in nouveaux:
            for aff in textes_affiches(t):
                if len(aff) > 30:
                    erreurs.append(f"{groupe} : « {aff} » fait {len(aff)} caractères (30 max)")
        print(f"\n== {groupe}")
        for h0, h1 in zip(avant, apres):
            if h0["text"] != h1["text"]:
                print(f"   - {h0['text']}\n   + {h1['text']}")
        journal["annonces"].append({"groupe": groupe, "resource": ad["resourceName"], "titres_avant": avant})
        ops.append({"adOperation": {"update": {"resourceName": ad["resourceName"],
                                               "responsiveSearchAd": {"headlines": apres}},
                                    "updateMask": "responsive_search_ad.headlines"}})
    if erreurs:
        print("\nSTOP, rien n'a été envoyé :\n  " + "\n  ".join(erreurs))
        sys.exit(1)
    print(f"\n{len(ops)} annonce(s) à modifier, dans UNE transaction.")

    if a.apply:
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              f"journal_titres_{datetime.date.today().isoformat()}.json")
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(journal, f, ensure_ascii=False, indent=1)
        print(f"Titres d'avant enregistrés : {chemin}")

    print("Envoi à Google :", "VÉRIFICATION (--dry, rien ne change)" if a.dry else "MODIFICATION RÉELLE (--apply)")
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        print("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
        sys.exit(1)
    print("OK : Google a validé, rien n'a changé. Lance maintenant avec --apply." if a.dry
          else "OK : titres modifiés. Ne plus toucher à la campagne pendant 72 h (sauf mots-clés négatifs).")


if __name__ == "__main__":
    main()
