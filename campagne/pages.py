# -*- coding: utf-8 -*-
"""Pages de destination par groupe + pause des 3 mots-clés à 1/10. --dry : vérifie, --apply : applique."""
import argparse, datetime, json, os, sys

NOM = "Paysagiste Artois"
SITE = "https://allopaysagisteartois.fr/"
PAGES = {
    "Clôture & portail": "clotures-portails.html?travaux=cloture-portail",
    "Aménagement & création": "creation-jardin.html?travaux=amenagement-jardin",
    "Terrasse, allées & murets": "terrasses.html?travaux=terrasse-allee",
}
PAUSE = {
    ("Élagage, abattage & haies", "petit travaux de jardinage chez particulier"),
    ("Élagage, abattage & haies", "jardinier paysagiste"),
    ("Terrasse, allées & murets", "mur de soutènement"),
}


def trouver_pack():
    for p in [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"), os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable (ou env.local.txt manquant).")


def main():
    ap = argparse.ArgumentParser()
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--dry", action="store_true"); m.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    pack = trouver_pack()
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id
    ops, journal = [], {"date": datetime.datetime.now().isoformat(timespec="seconds"), "pages_avant": {}, "pauses": []}

    print("1. Pages de destination :")
    for r in cl.search(cid, "SELECT ad_group.name, ad_group_ad.ad.resource_name, ad_group_ad.ad.final_urls FROM ad_group_ad "
                            f"WHERE campaign.name = '{NOM}' AND ad_group_ad.status != 'REMOVED' AND ad_group_ad.ad.type = 'RESPONSIVE_SEARCH_AD'"):
        g = r["adGroup"]["name"]; ad = r["adGroupAd"]["ad"]; urls = ad.get("finalUrls", [])
        if g not in PAGES:
            print(f"   = {g} : inchangé ({urls[0] if urls else '—'})"); continue
        nouvelle = SITE + PAGES[g]
        print(f"   {g} :\n      {urls[0] if urls else '—'}\n    → {nouvelle}")
        if urls != [nouvelle]:
            journal["pages_avant"][ad["resourceName"]] = urls
            ops.append({"adOperation": {"update": {"resourceName": ad["resourceName"], "finalUrls": [nouvelle]}, "updateMask": "final_urls"}})

    print("\n2. Mots-clés mis en pause :")
    trouves = set()
    for r in cl.search(cid, "SELECT ad_group.name, ad_group_criterion.resource_name, ad_group_criterion.keyword.text "
                            f"FROM ad_group_criterion WHERE campaign.name = '{NOM}' AND ad_group_criterion.type = 'KEYWORD' "
                            "AND ad_group_criterion.negative = FALSE AND ad_group_criterion.status = 'ENABLED'"):
        cle = (r["adGroup"]["name"], r["adGroupCriterion"]["keyword"]["text"])
        if cle in PAUSE:
            trouves.add(cle); print(f"   ⏸ {cle[1]}  [{cle[0]}]")
            journal["pauses"].append(r["adGroupCriterion"]["resourceName"])
            ops.append({"adGroupCriterionOperation": {"update": {"resourceName": r["adGroupCriterion"]["resourceName"], "status": "PAUSED"},
                                                      "updateMask": "status"}})
    for cle in PAUSE - trouves:
        print(f"   (introuvable ou déjà en pause : {cle[1]})")
    if not ops:
        sys.exit("\nRien à faire.")

    chemin = None
    if a.apply:
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"journal_pages_{datetime.date.today().isoformat()}.json")
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(journal, f, ensure_ascii=False, indent=1)
        print(f"\nÉtat d'avant enregistré : {chemin}")
    print(f"\n{len(ops)} opération(s) · envoi à Google :", "VÉRIFICATION (--dry, rien ne change)" if a.dry else "MODIFICATION RÉELLE (--apply)")
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        if chemin:
            os.remove(chemin)
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé. Lance maintenant avec --apply." if a.dry else "OK : pages de destination et pauses appliquées.")


if __name__ == "__main__":
    main()
