# -*- coding: utf-8 -*-
"""Qualité des mots-clés : pages de destination, titres faibles de Clôture, 3 mots-clés à 1/10 en pause.

    python3 campagne/qualite.py --dry     -> montre avant/après et fait vérifier par Google, RIEN ne change
    python3 campagne/qualite.py --apply   -> applique en UNE transaction

1. Chaque groupe envoie vers SA page de service (le ?travaux= est gardé pour l'onglet Stats).
   Le groupe Élagage reste sur l'accueil tant que la page Élagage n'est pas en ligne.
2. Clôture : seuls les titres faibles sont remplacés (le groupe a le meilleur CTR, on garde le reste).
3. Pause (jamais de suppression) des 3 mots-clés notés 1/10.
L'état d'avant est enregistré dans campagne/journal_qualite_<date>.json.
"""
import argparse, datetime, json, os, sys

NOM = "Paysagiste Artois"
SITE = "https://allopaysagisteartois.fr/"
PAGES = {
    "Clôture & portail": "clotures-portails.html?travaux=cloture-portail",
    "Aménagement & création": "creation-jardin.html?travaux=amenagement-jardin",
    "Terrasse, allées & murets": "terrasses.html?travaux=terrasse-allee",
}
TITRES_CLOTURE = {  # ancien titre -> nouveau (seulement s'il est présent)
    "Contactez-Nous": "Pose De Clôture Rigide",
    "Remplissez Le Formulaire": "Obtenez Un Prix Aujourd'hui",
    "Devis Gratuit Sous 24 h": "On Vous Rappelle Sous 24 h",
    "Entreprise Assurée": "Poseur De Clôture Local",
}
PAUSE = {
    ("Élagage, abattage & haies", "petit travaux de jardinage chez particulier"),
    ("Élagage, abattage & haies", "jardinier paysagiste"),
    ("Terrasse, allées & murets", "mur de soutènement"),
}


def trouver_pack(arg):
    for p in ([arg] if arg else []) + [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"),
                                       os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if p and os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) \
                and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable (ou env.local.txt manquant). Indique-le avec --pack CHEMIN")


def main():
    ap = argparse.ArgumentParser()
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--dry", action="store_true"); m.add_argument("--apply", action="store_true")
    ap.add_argument("--pack", default=None)
    a = ap.parse_args()
    pack = trouver_pack(a.pack)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id

    ops, journal = [], {"date": datetime.datetime.now().isoformat(timespec="seconds"), "annonces": [], "pauses": []}
    print("1-2. Annonces :")
    for r in cl.search(cid, "SELECT ad_group.name, ad_group_ad.ad.resource_name, ad_group_ad.ad.final_urls, "
                            "ad_group_ad.ad.responsive_search_ad.headlines FROM ad_group_ad "
                            f"WHERE campaign.name = '{NOM}' AND ad_group_ad.status != 'REMOVED' "
                            "AND ad_group_ad.ad.type = 'RESPONSIVE_SEARCH_AD'"):
        g = r["adGroup"]["name"]; ad = r["adGroupAd"]["ad"]
        urls = ad.get("finalUrls", [])
        champs, maj = [], {"resourceName": ad["resourceName"]}
        print(f"\n== {g}")
        if g in PAGES:
            nouvelle = SITE + PAGES[g]
            print(f"   page : {urls[0] if urls else '—'}\n       → {nouvelle}")
            if urls != [nouvelle]:
                maj["finalUrls"] = [nouvelle]; champs.append("final_urls")
        else:
            print(f"   page inchangée : {urls[0] if urls else '—'}")
        if g == "Clôture & portail":
            avant = ad["responsiveSearchAd"]["headlines"]
            apres = []
            for h in avant:
                t = h["text"]
                nv = TITRES_CLOTURE.get(t)
                if nv is None and t.startswith("{=IF(") and "Remplissez" in t:
                    nv = TITRES_CLOTURE["Remplissez Le Formulaire"]
                if nv:
                    print(f"   - {t}\n   + {nv}")
                apres.append(dict(h, text=nv or t))
            textes = [h["text"] for h in apres]
            if len(set(textes)) != len(textes):
                sys.exit("STOP : un titre apparaîtrait deux fois dans Clôture.")
            if apres != avant:
                maj["responsiveSearchAd"] = {"headlines": apres}; champs.append("responsive_search_ad.headlines")
        if champs:
            journal["annonces"].append({"groupe": g, "resource": ad["resourceName"], "final_urls_avant": urls,
                                        "titres_avant": ad["responsiveSearchAd"]["headlines"]})
            ops.append({"adOperation": {"update": maj, "updateMask": ",".join(champs)}})

    print("\n3. Mots-clés mis en pause :")
    trouves = set()
    for r in cl.search(cid, "SELECT ad_group.name, ad_group_criterion.resource_name, ad_group_criterion.keyword.text "
                            f"FROM ad_group_criterion WHERE campaign.name = '{NOM}' AND ad_group_criterion.type = 'KEYWORD' "
                            "AND ad_group_criterion.negative = FALSE AND ad_group_criterion.status = 'ENABLED'"):
        cle = (r["adGroup"]["name"], r["adGroupCriterion"]["keyword"]["text"])
        if cle in PAUSE:
            trouves.add(cle); print(f"   ⏸ {cle[1]}  [{cle[0]}]")
            journal["pauses"].append(r["adGroupCriterion"]["resourceName"])
            ops.append({"adGroupCriterionOperation": {"update": {"resourceName": r["adGroupCriterion"]["resourceName"],
                        "status": "PAUSED"}, "updateMask": "status"}})
    for cle in PAUSE - trouves:
        print(f"   (introuvable ou déjà en pause : {cle[1]})")

    if not ops:
        sys.exit("\nRien à faire.")
    print(f"\n{len(ops)} opération(s), dans UNE transaction.")
    chemin = None
    if a.apply:
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"journal_qualite_{datetime.date.today().isoformat()}.json")
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(journal, f, ensure_ascii=False, indent=1)
        print(f"État d'avant enregistré : {chemin}")
    print("Envoi à Google :", "VÉRIFICATION (--dry, rien ne change)" if a.dry else "MODIFICATION RÉELLE (--apply)")
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        if chemin:
            os.remove(chemin)
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé. Lance maintenant avec --apply." if a.dry
          else "OK : pages, titres et pauses appliqués. Ensuite, 72 h sans toucher (sauf négatifs).")


if __name__ == "__main__":
    main()
