# -*- coding: utf-8 -*-
"""Corrige 4 des 6 liens annexes (sitelinks) de la campagne : ils menaient aux pages
tunnel devis-*.html (courtes, 0 demande) au lieu des vraies pages de service qui convertissent.

    python3 campagne/corriger_sitelinks.py --dry     -> montre avant/après, Google vérifie, rien ne change
    python3 campagne/corriger_sitelinks.py --apply   -> applique, puis relit le compte pour vérifier

Repéré par campagne/liens.py le 25/12. Les 2 autres sitelinks (« Arrosage et bassin »,
« Devis en 2 minutes ») sont de vraies pages à part : non touchés.
"""
import argparse, datetime, json, os, sys

NOM = "Paysagiste Artois"

# link_text du sitelink -> nouvelle URL (la vraie page de service, avec ?travaux= comme les annonces)
CORRECTIONS = {
    "Devis Clôture & Portail": "https://allopaysagisteartois.fr/clotures-portails.html?travaux=cloture-portail",
    "Devis Terrasse & Allée": "https://allopaysagisteartois.fr/terrasses.html?travaux=terrasse-allee",
    "Devis Aménagement Jardin": "https://allopaysagisteartois.fr/creation-jardin.html?travaux=amenagement-jardin",
    "Devis Entretien Jardin": "https://allopaysagisteartois.fr/elagage-abattage.html?travaux=entretien-jardin",
}


def trouver_pack(arg):
    for p in ([arg] if arg else []) + [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"),
                                        os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if p and os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) \
                and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable. Indique-le avec --pack CHEMIN")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", default=None)
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--dry", action="store_true")
    m.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    pack = trouver_pack(a.pack)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id

    ops, journal, vus = [], [], set()
    for r in cl.search(cid, "SELECT campaign_asset.status, asset.resource_name, asset.sitelink_asset.link_text, "
                             "asset.final_urls FROM campaign_asset "
                             f"WHERE campaign.name = '{NOM}' AND campaign_asset.field_type = 'SITELINK' "
                             "AND campaign_asset.status != 'REMOVED'"):
        a_res = r["asset"]
        texte = a_res.get("sitelinkAsset", {}).get("linkText", "")
        if texte not in CORRECTIONS:
            print(f"   =  {texte:30} inchangé")
            continue
        vus.add(texte)
        avant = a_res.get("finalUrls", [])
        apres = CORRECTIONS[texte]
        if avant == [apres]:
            print(f"   =  {texte:30} déjà bon ({apres})")
            continue
        print(f"   ✏ {texte:30} {avant} → {apres}")
        journal.append({"resource": a_res["resourceName"], "texte": texte, "avant": avant, "apres": apres})
        ops.append({"assetOperation": {"update": {"resourceName": a_res["resourceName"], "finalUrls": [apres]},
                    "updateMask": "final_urls"}})

    manquants = set(CORRECTIONS) - vus
    for texte in manquants:
        print(f"   (introuvable dans le compte : {texte})")

    if not ops:
        sys.exit("Rien à faire : déjà dans l'état voulu.")

    if a.apply:
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               f"journal_sitelinks_{datetime.date.today().isoformat()}.json")
        with open(chemin, "w") as f:
            json.dump(journal, f, ensure_ascii=False, indent=1)
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé. Relis, puis lance avec --apply." if a.dry
          else "OK : sitelinks corrigés. Relance campagne/liens.py pour vérifier.")


if __name__ == "__main__":
    main()
