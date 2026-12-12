# -*- coding: utf-8 -*-
"""Où mènent les liens des annonces ? — LECTURE SEULE, rien n'est modifié.

    python3 campagne/liens.py

Liste l'adresse d'arrivée de chaque annonce et de chaque lien annexe (sitelink), au niveau
du groupe, de la campagne et du compte. Signale ⚠ les liens qui mènent à l'accueil ou qui n'ont
pas de ?travaux= (les visites « sans ?travaux= » des stats du site). Envoie le texte affiché à Claude.
"""
import os, sys
from urllib.parse import urlparse

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1 import NOM, trouver_pack  # noqa: E402


def alerte(u):
    p = urlparse(u)
    page = p.path.strip("/")
    if page in ("", "index.html"):
        return "⚠ ACCUEIL"
    if "travaux=" not in p.query:
        return "⚠ sans ?travaux="
    return ""


def main():
    pack = trouver_pack(None)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id
    print(f"Liens · {NOM} · lecture seule")

    print("\n== Annonces (adresse finale)")
    for r in cl.search(cid, "SELECT campaign.name, ad_group.name, ad_group.status, ad_group_ad.status, ad_group_ad.ad.final_urls FROM ad_group_ad "
                            f"WHERE campaign.name = '{NOM}' AND ad_group_ad.status != 'REMOVED'"):
        for u in r["adGroupAd"]["ad"].get("finalUrls", []):
            print(f"   {r['adGroup']['name'][:28]:28} [{r['adGroupAd']['status']}] {u}  {alerte(u)}")

    def assets(niveau, table, filtre):
        q = (f"SELECT {table}.field_type, {table}.status, asset.resource_name, asset.type, asset.sitelink_asset.link_text, "
             f"asset.final_urls{', ad_group.name' if table == 'ad_group_asset' else ''}{', campaign.name' if table != 'customer_asset' else ''} FROM {table} WHERE {filtre} "
             f"AND {table}.status != 'REMOVED'")
        try:
            rows = cl.search(cid, q)
        except RuntimeError as e:
            print(f"   (lecture impossible : {str(e)[:120]})"); return
        n = 0
        for r in rows:
            a = r.get("asset", {}); urls = a.get("finalUrls", [])
            if not urls:
                continue
            n += 1
            t = a.get("sitelinkAsset", {}).get("linkText", a.get("type", ""))
            ou = r.get("adGroup", {}).get("name", niveau)
            k = "campaignAsset" if table == "campaign_asset" else ("adGroupAsset" if table == "ad_group_asset" else "customerAsset")
            for u in urls:
                print(f"   {ou[:28]:28} {r[k].get('fieldType', ''):10} « {t} » [{r[k].get('status', '')}] {u}  {alerte(u)}")
        if not n:
            print("   (aucun lien)")

    print("\n== Liens annexes du groupe")
    assets("groupe", "ad_group_asset", f"campaign.name = '{NOM}'")
    print("\n== Liens annexes de la campagne")
    assets("campagne", "campaign_asset", f"campaign.name = '{NOM}'")
    print("\n== Liens annexes du compte (s'affichent sur toutes les campagnes)")
    assets("compte", "customer_asset", "customer_asset.field_type = 'SITELINK'")
    print("\nRien n'a été modifié. Envoie ce texte à Claude.")


if __name__ == "__main__":
    main()
