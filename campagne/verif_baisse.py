# -*- coding: utf-8 -*-
"""Vérifie si baisse.py a été appliqué — LECTURE SEULE, ne change rien.

    python3 campagne/verif_baisse.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from baisse import NOM, MOTS, PAUSE, BUDGET

pack = os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")
if not os.path.exists(os.path.join(pack, "env.local.txt")):
    sys.exit("STOP : pack introuvable (ou env.local.txt manquant).")
sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
from google_ads_client import GoogleAdsClient
cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id

b = cl.search(cid, f"SELECT campaign_budget.amount_micros FROM campaign WHERE campaign.name = '{NOM}' AND campaign.status != 'REMOVED'")
bud = int(b[0].get("campaignBudget", {}).get("amountMicros", 0)) / 1e6 if b else 0
print(f"Budget : {bud:.2f} €/jour  ->  {'OK' if bud >= BUDGET else 'PAS APPLIQUÉ (attendu ' + str(BUDGET) + ' €)'}")
print("\nEnchères des mots-clés baissés (attendu : environ 25 % de moins qu'avant le 09/12) :")
for r in cl.search(cid, "SELECT ad_group.name, ad_group_criterion.keyword.text, ad_group_criterion.status, "
                        "ad_group_criterion.effective_cpc_bid_micros FROM ad_group_criterion "
                        f"WHERE campaign.name = '{NOM}' AND ad_group_criterion.type = 'KEYWORD' "
                        "AND ad_group_criterion.negative = FALSE AND ad_group_criterion.status != 'REMOVED'"):
    cle = (r["adGroup"]["name"], r["adGroupCriterion"]["keyword"]["text"])
    st = r["adGroupCriterion"]["status"]
    if cle in MOTS:
        print(f"   {cle[1]:32} {int(r['adGroupCriterion'].get('effectiveCpcBidMicros', 0)) / 1e6:.2f} €   ({st})")
    if cle in PAUSE:
        print(f"\nPause « {cle[1]} » : {'OK (en pause)' if st == 'PAUSED' else 'PAS APPLIQUÉ (encore actif)'}")
