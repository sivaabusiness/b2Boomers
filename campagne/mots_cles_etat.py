# -*- coding: utf-8 -*-
"""État des mots-clés (diffusion limitée, enchère 1re page, niveau de qualité) — LECTURE SEULE.

    python3 campagne/mots_cles_etat.py

Pour chaque mot-clé actif : groupe, enchère, enchère demandée pour la 1re page (« rouge » si l'enchère est en dessous),
statut de diffusion (« rarement diffusé » = diffusion limitée), niveau de qualité /10 et ses 3 notes
(CTR attendu · pertinence de l'annonce · page de destination), impressions et clics des 30 derniers jours.
"""
import os, sys

NOM = "Paysagiste Artois"
NOTE = {"ABOVE_AVERAGE": "+", "AVERAGE": "=", "BELOW_AVERAGE": "-"}


def trouver_pack():
    for p in [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"), os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable (ou env.local.txt manquant).")


def main():
    pack = trouver_pack()
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id
    lignes = {}
    for r in cl.search(cid,
            "SELECT ad_group.name, ad_group_criterion.criterion_id, ad_group_criterion.keyword.text, "
            "ad_group_criterion.system_serving_status, ad_group_criterion.effective_cpc_bid_micros, "
            "ad_group_criterion.position_estimates.first_page_cpc_micros, ad_group_criterion.quality_info.quality_score, "
            "ad_group_criterion.quality_info.search_predicted_ctr, ad_group_criterion.quality_info.creative_quality_score, "
            "ad_group_criterion.quality_info.post_click_quality_score FROM ad_group_criterion "
            "WHERE campaign.name = '" + NOM + "' AND ad_group_criterion.type = 'KEYWORD' AND ad_group_criterion.negative = FALSE "
            "AND ad_group_criterion.status = 'ENABLED' AND ad_group.status = 'ENABLED'"):
        c = r["adGroupCriterion"]; q = c.get("qualityInfo", {})
        lignes[(r["adGroup"]["name"], c["keyword"]["text"])] = {
            "id": c["criterionId"], "ench": int(c.get("effectiveCpcBidMicros", 0)) / 1e6,
            "p1": int(c.get("positionEstimates", {}).get("firstPageCpcMicros", 0) or 0) / 1e6,
            "rare": c.get("systemServingStatus") == "RARELY_SERVED", "qs": q.get("qualityScore"),
            "notes": "".join(NOTE.get(q.get(k), "?") for k in ("searchPredictedCtr", "creativeQualityScore", "postClickQualityScore")),
            "impr": 0, "clics": 0}
    for r in cl.search(cid, "SELECT ad_group.name, ad_group_criterion.keyword.text, metrics.impressions, metrics.clicks "
                            "FROM keyword_view WHERE campaign.name = '" + NOM + "' AND segments.date DURING LAST_30_DAYS"):
        x = lignes.get((r["adGroup"]["name"], r["adGroupCriterion"]["keyword"]["text"]))
        if x:
            m = r.get("metrics", {}); x["impr"] += int(m.get("impressions", 0)); x["clics"] += int(m.get("clicks", 0))
    print(f"{'Groupe':22} {'Enchère':>7} {'1re page':>8} {'Rouge':>5} {'Limité':>6} {'QS':>3} {'Notes':>5} {'Impr':>5} {'Clics':>5}  Mot-clé")
    for (g, kw), x in sorted(lignes.items(), key=lambda kv: (kv[0][0], -kv[1]["impr"])):
        rouge = "oui" if x["p1"] and x["ench"] < x["p1"] else ""
        print(f"{g[:22]:22} {x['ench']:7.2f} {x['p1']:8.2f} {rouge:>5} {'oui' if x['rare'] else '':>6} {str(x['qs'] or '—'):>3} "
              f"{x['notes']:>5} {x['impr']:5d} {x['clics']:5d}  {kw}")
    print("\nNotes = CTR attendu · pertinence de l'annonce · page de destination (+ au-dessus, = dans la moyenne, - en dessous).")
    print("Rien n'a été modifié. Envoie ce texte à Claude.")


if __name__ == "__main__":
    main()
