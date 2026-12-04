# -*- coding: utf-8 -*-
"""P6 — L'objectif « Itinéraire » (Actions locales) ne doit plus compter comme une demande.

    python3 campagne/itineraire.py --lire    -> montre les objectifs de conversion et ce qui compte (rien ne change)
    python3 campagne/itineraire.py --dry     -> Google vérifie le changement, rien ne change
    python3 campagne/itineraire.py --apply   -> l'Itinéraire passe en secondaire (ne compte plus dans « Conversions »)

Seul l'objectif GET_DIRECTIONS (Itinéraire) est touché, au niveau du compte et de la campagne.
Les formulaires et les appels ne bougent pas. Ne touche ni aux enchères ni au budget.
"""
import argparse, os, sys

NOM = "Paysagiste Artois"
CAT = "GET_DIRECTIONS"


def trouver_pack(arg):
    for p in ([arg] if arg else []) + [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"),
                                       os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if p and os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) \
                and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable. Indique-le avec --pack CHEMIN")


def main():
    ap = argparse.ArgumentParser()
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--lire", action="store_true"); m.add_argument("--dry", action="store_true"); m.add_argument("--apply", action="store_true")
    ap.add_argument("--pack", default=None)
    a = ap.parse_args()
    pack = trouver_pack(a.pack)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id

    camp = cl.search(cid, "SELECT campaign.id, campaign.conversion_goal_config.goal_config_level FROM campaign "
                          f"WHERE campaign.name = '{NOM}' AND campaign.status != 'REMOVED'")
    if len(camp) != 1:
        sys.exit(f"STOP : campagne « {NOM} » introuvable.")
    camp_id = camp[0]["campaign"]["id"]
    niveau = camp[0]["campaign"].get("conversionGoalConfig", {}).get("goalConfigLevel", "?")

    print("Actions de conversion (principale = compte dans « Conversions ») :")
    for r in cl.search(cid, "SELECT conversion_action.name, conversion_action.category, conversion_action.primary_for_goal, "
                            "conversion_action.status FROM conversion_action WHERE conversion_action.status = 'ENABLED'"):
        c = r["conversionAction"]
        print(f"   {'principale' if c.get('primaryForGoal') else 'secondaire':10}  {c.get('category', '?'):18}  {c['name']}")

    cible = []
    print("\nObjectifs du compte (enchérissable = compte comme conversion) :")
    for r in cl.search(cid, "SELECT customer_conversion_goal.resource_name, customer_conversion_goal.category, "
                            "customer_conversion_goal.origin, customer_conversion_goal.biddable FROM customer_conversion_goal"):
        g = r["customerConversionGoal"]
        print(f"   {'OUI' if g.get('biddable') else 'non':4} {g['category']:22} {g['origin']}")
        if g["category"] == CAT and g.get("biddable"):
            cible.append({"customerConversionGoalOperation": {"update": {"resourceName": g["resourceName"], "biddable": False},
                                                              "updateMask": "biddable"}})
    print(f"\nObjectifs de la campagne (réglage : {niveau}) :")
    for r in cl.search(cid, "SELECT campaign_conversion_goal.resource_name, campaign_conversion_goal.category, "
                            "campaign_conversion_goal.origin, campaign_conversion_goal.biddable FROM campaign_conversion_goal "
                            f"WHERE campaign.id = {camp_id}"):
        g = r["campaignConversionGoal"]
        print(f"   {'OUI' if g.get('biddable') else 'non':4} {g['category']:22} {g['origin']}")
        if g["category"] == CAT and g.get("biddable"):
            cible.append({"campaignConversionGoalOperation": {"update": {"resourceName": g["resourceName"], "biddable": False},
                                                              "updateMask": "biddable"}})

    if a.lire:
        print(f"\n{len(cible)} réglage(s) « Itinéraire » à passer en secondaire. Rien n'a été modifié.")
        return
    if not cible:
        sys.exit("\nRien à faire : l'Itinéraire ne compte déjà plus comme conversion.")
    print(f"\nEnvoi à Google : {len(cible)} réglage(s) Itinéraire → secondaire —",
          "VÉRIFICATION (--dry, rien ne change)" if a.dry else "MODIFICATION RÉELLE (--apply)")
    try:
        cl.mutate(cid, cible, validate_only=a.dry)
    except RuntimeError as e:
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé. Lance maintenant avec --apply." if a.dry
          else "OK : l'Itinéraire ne compte plus comme conversion. Formulaires et appels inchangés.")


if __name__ == "__main__":
    main()
