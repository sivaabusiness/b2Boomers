# -*- coding: utf-8 -*-
"""Baisse de 25 % des enchères des mots-clés surpayés. --dry : vérifie, --apply : applique.
Ne touche à aucun mot d'élagage ajouté le 06/12 (pas encore de données)."""
import argparse, datetime, json, os, sys

NOM = "Paysagiste Artois"
BAISSE = 0.75
MOTS = {  # (groupe, mot-clé)
    ("Élagage, abattage & haies", "entreprise de jardinage"),
    ("Élagage, abattage & haies", "entretien haie"),
    ("Élagage, abattage & haies", "entreprise taille haie"),
    ("Élagage, abattage & haies", "jardinier taille haie"),
    ("Élagage, abattage & haies", "devis pour tailler une haie"),
    ("Élagage, abattage & haies", "tarif taille de haie 3 faces"),
}
PLANCHER = 0.70  # jamais en dessous
PAUSE = {("Aménagement & création", "amenagement exterieur")}  # niveau de qualité 1/10, 22 clics, 0 demande
BUDGET = 20.0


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
    ops, journal, vus = [], [], set()
    for r in cl.search(cid, "SELECT ad_group.name, ad_group_criterion.resource_name, ad_group_criterion.keyword.text, "
                            "ad_group_criterion.effective_cpc_bid_micros FROM ad_group_criterion "
                            f"WHERE campaign.name = '{NOM}' AND ad_group_criterion.type = 'KEYWORD' "
                            "AND ad_group_criterion.negative = FALSE AND ad_group_criterion.status = 'ENABLED'"):
        cle = (r["adGroup"]["name"], r["adGroupCriterion"]["keyword"]["text"])
        if cle in PAUSE:
            print(f"   ⏸ {cle[1]} : mis en pause   [{cle[0]}]")
            journal.append({"resource": r["adGroupCriterion"]["resourceName"], "texte": cle[1], "pause": True})
            ops.append({"adGroupCriterionOperation": {"update": {"resourceName": r["adGroupCriterion"]["resourceName"],
                        "status": "PAUSED"}, "updateMask": "status"}}); continue
        if cle not in MOTS:
            continue
        vus.add(cle)
        avant = int(r["adGroupCriterion"].get("effectiveCpcBidMicros", 0))
        apres = max(int(round(avant * BAISSE / 10000)) * 10000, int(PLANCHER * 1e6))
        if apres >= avant:
            print(f"   = {cle[1]} : {avant / 1e6:.2f} € (déjà au plancher)"); continue
        print(f"   {cle[1]:32} {avant / 1e6:.2f} € → {apres / 1e6:.2f} €   [{cle[0]}]")
        journal.append({"resource": r["adGroupCriterion"]["resourceName"], "texte": cle[1], "cpc_micros_avant": avant})
        ops.append({"adGroupCriterionOperation": {"update": {"resourceName": r["adGroupCriterion"]["resourceName"],
                    "cpcBidMicros": str(apres)}, "updateMask": "cpc_bid_micros"}})
    for cle in MOTS - vus:
        print(f"   (introuvable ou en pause : {cle[1]})")
    b = cl.search(cid, f"SELECT campaign.campaign_budget, campaign_budget.amount_micros FROM campaign WHERE campaign.name = '{NOM}' AND campaign.status != 'REMOVED'")
    if b:
        avant = int(b[0].get("campaignBudget", {}).get("amountMicros", 0))
        if avant < BUDGET * 1e6:
            print(f"   Budget : {avant / 1e6:.2f} € → {BUDGET:.2f} €/jour")
            journal.append({"budget_avant_micros": avant})
            ops.append({"campaignBudgetOperation": {"update": {"resourceName": b[0]["campaign"]["campaignBudget"],
                        "amountMicros": str(int(BUDGET * 1e6))}, "updateMask": "amount_micros"}})
    if not ops:
        sys.exit("Rien à faire.")
    if a.apply:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"journal_baisse_{datetime.date.today().isoformat()}.json"), "w") as f:
            json.dump(journal, f, ensure_ascii=False, indent=1)
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé. Lance maintenant avec --apply." if a.dry
          else "OK : enchères baissées. Ensuite 72 h sans toucher (sauf négatifs).")


if __name__ == "__main__":
    main()
