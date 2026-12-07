# -*- coding: utf-8 -*-
"""Groupe Élagage → page Élagage du site. --dry : vérifie, --apply : applique."""
import argparse, datetime, json, os, sys

NOM = "Paysagiste Artois"
GROUPE = "Élagage, abattage & haies"
PAGE = "https://allopaysagisteartois.fr/elagage-abattage.html?travaux=entretien-jardin"


def main():
    ap = argparse.ArgumentParser()
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--dry", action="store_true"); m.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    pack = os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")
    if not os.path.exists(os.path.join(pack, "env.local.txt")):
        sys.exit("STOP : pack introuvable (ou env.local.txt manquant).")
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id
    ads = cl.search(cid, "SELECT ad_group_ad.ad.resource_name, ad_group_ad.ad.final_urls FROM ad_group_ad "
                         f"WHERE campaign.name = '{NOM}' AND ad_group.name = '{GROUPE}' AND ad_group_ad.status != 'REMOVED' "
                         "AND ad_group_ad.ad.type = 'RESPONSIVE_SEARCH_AD'")
    if len(ads) != 1:
        sys.exit(f"STOP : {len(ads)} annonce(s) trouvée(s) dans « {GROUPE} » (1 attendue).")
    ad = ads[0]["adGroupAd"]["ad"]; avant = ad.get("finalUrls", [])
    print(f"{GROUPE} :\n   {avant[0] if avant else '—'}\n → {PAGE}")
    if avant == [PAGE]:
        sys.exit("Rien à faire : déjà en place.")
    if a.apply:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"journal_page_elagage_{datetime.date.today().isoformat()}.json"), "w") as f:
            json.dump({"resource": ad["resourceName"], "final_urls_avant": avant}, f, indent=1)
    try:
        cl.mutate(cid, [{"adOperation": {"update": {"resourceName": ad["resourceName"], "finalUrls": [PAGE]}, "updateMask": "final_urls"}}],
                  validate_only=a.dry)
    except RuntimeError as e:
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé. Lance maintenant avec --apply." if a.dry else "OK : le groupe Élagage envoie vers la page Élagage.")


if __name__ == "__main__":
    main()
