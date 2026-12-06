# -*- coding: utf-8 -*-
"""Groupe « Entretien de jardin » → « Élagage, abattage & haies » (campagne « Paysagiste Artois »).

    python3 campagne/elagage.py --dry     -> montre tout et fait vérifier par Google, RIEN ne change
    python3 campagne/elagage.py --apply   -> applique tout en UNE transaction

Ce que fait le script (enchères des fiches Atlas Élagage Lens / Béthune / Arras) :
  1. ajoute les mots-clés d'élagage au groupe, en expression, avec leur enchère ;
  2. remplace les 15 titres et la description 1 de l'annonce (2 titres épinglés en position 1) ;
  3. ajoute les négatifs (formation, location, salaire, emploi, cordiste, tronçonneuse) à la liste de la campagne ;
  4. renomme le groupe en « Élagage, abattage & haies » ;
  5. passe le budget de la campagne à 20 €/jour (option --sans-budget pour ne pas y toucher).
Avant l'écriture, l'état d'avant est enregistré dans campagne/journal_elagage_<date>.json.
"""
import argparse, datetime, json, os, sys, unicodedata

NOM = "Paysagiste Artois"
GROUPE = "Entretien de jardin"
NOUVEAU_NOM = "Élagage, abattage & haies"
BUDGET = 20.0
MOTS = {  # mot-clé (expression) -> enchère en €
    "abattage arbre": 2.09, "prix abattage arbre": 2.09, "démontage arbre": 2.09, "arbre dangereux": 2.09,
    "élagueur": 2.02, "élagueur lens": 2.02, "élagueur béthune": 2.02, "élagueur arras": 2.02, "entreprise élagage": 2.02,
    "élagage arbre": 1.56, "prix élagage": 1.56, "tarif élagage": 1.56, "devis élagage": 1.56, "élagage nacelle": 1.56,
    "taille arbre": 1.56, "débroussaillage terrain": 1.38, "dessouchage": 1.19,
}
TITRES = [  # (texte, épinglé en position 1 ?)
    ("Élagueur {LOCATION(City):Lens}", True), ("Élagage Arbre {LOCATION(City):Lens}", True),
    ("Élagage Et Abattage D'arbres", False), ("Arbre Trop Haut ? On Élague", False), ("Démontage Près Des Maisons", False),
    ("Élagage À La Nacelle", False), ("Abattage En Sécurité", False), ("Arbre Dangereux ? Urgent", False),
    ("Bois Broyé Ou Évacué", False), ("Taille De Haies", False), ("Devis Gratuit Sur Place", False),
    ("On Vous Rappelle Sous 24 h", False), ("Appelez-Nous Maintenant", False), ("Prix Fixé Avant De Commencer", False),
    ("Artisans Du Pas-De-Calais", False),
]
DESC1 = "Élagage, abattage, démontage près des maisons, taille de haies : bois broyé ou évacué."
NEGATIFS = ["formation", "location", "salaire", "emploi", "cordiste", "tronçonneuse", "tronconneuse"]


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def bloque(neg, corr, q):
    n, w = norm(neg).split(), norm(q).split()
    if corr == "EXACT":
        return n == w
    if corr == "PHRASE":
        return any(w[i:i + len(n)] == n for i in range(len(w) - len(n) + 1))
    return all(x in w for x in n)


def visible(t):
    return t.replace("{LOCATION(City):", "").replace("}", "")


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
    ap.add_argument("--sans-budget", action="store_true"); ap.add_argument("--pack", default=None)
    a = ap.parse_args()

    erreurs = [f"titre trop long ({len(visible(t))}) : {t}" for t, _ in TITRES if len(visible(t)) > 30]
    if len(DESC1) > 90:
        erreurs.append(f"description trop longue ({len(DESC1)})")
    if erreurs:
        sys.exit("STOP :\n  " + "\n  ".join(erreurs))

    pack = trouver_pack(a.pack)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id

    camp = cl.search(cid, "SELECT campaign.id, campaign.campaign_budget, campaign_budget.amount_micros, "
                          "campaign_budget.explicitly_shared FROM campaign "
                          f"WHERE campaign.name = '{NOM}' AND campaign.status != 'REMOVED'")
    if len(camp) != 1:
        sys.exit(f"STOP : campagne « {NOM} » introuvable.")
    camp_id = camp[0]["campaign"]["id"]
    budget_res = camp[0]["campaign"]["campaignBudget"]
    budget_avant = int(camp[0].get("campaignBudget", {}).get("amountMicros", 0)) / 1e6
    partage = camp[0].get("campaignBudget", {}).get("explicitlyShared", False)

    g = [r for r in cl.search(cid, "SELECT ad_group.resource_name, ad_group.name FROM ad_group "
                                   f"WHERE campaign.id = {camp_id} AND ad_group.status != 'REMOVED'")
         if r["adGroup"]["name"] in (GROUPE, NOUVEAU_NOM)]
    if len(g) != 1:
        sys.exit(f"STOP : groupe « {GROUPE} » introuvable.")
    ag = g[0]["adGroup"]["resourceName"]

    existants = {norm(r["adGroupCriterion"]["keyword"]["text"]) for r in cl.search(cid,
                 "SELECT ad_group_criterion.keyword.text FROM ad_group_criterion "
                 f"WHERE ad_group.resource_name = '{ag}' AND ad_group_criterion.type = 'KEYWORD' "
                 "AND ad_group_criterion.negative = FALSE AND ad_group_criterion.status != 'REMOVED'")}
    negs, liste = [], None
    for r in cl.search(cid, "SELECT campaign_shared_set.shared_set FROM campaign_shared_set "
                            f"WHERE campaign.id = {camp_id} AND campaign_shared_set.status = 'ENABLED'"):
        s = r["campaignSharedSet"]["sharedSet"]
        for x in cl.search(cid, "SELECT shared_criterion.keyword.text, shared_criterion.keyword.match_type, shared_set.type "
                                f"FROM shared_criterion WHERE shared_set.resource_name = '{s}' AND shared_criterion.type = 'KEYWORD'"):
            liste = liste or s
            k = x["sharedCriterion"]["keyword"]; negs.append((k["text"], k["matchType"]))
    for r in cl.search(cid, "SELECT campaign_criterion.keyword.text, campaign_criterion.keyword.match_type FROM campaign_criterion "
                            f"WHERE campaign.id = {camp_id} AND campaign_criterion.negative = TRUE AND campaign_criterion.type = 'KEYWORD'"):
        k = r["campaignCriterion"]["keyword"]; negs.append((k["text"], k["matchType"]))

    ads = cl.search(cid, "SELECT ad_group_ad.ad.resource_name, ad_group_ad.ad.responsive_search_ad.headlines, "
                         "ad_group_ad.ad.responsive_search_ad.descriptions FROM ad_group_ad "
                         f"WHERE ad_group.resource_name = '{ag}' AND ad_group_ad.status != 'REMOVED' "
                         "AND ad_group_ad.ad.type = 'RESPONSIVE_SEARCH_AD'")
    if len(ads) != 1:
        sys.exit(f"STOP : {len(ads)} annonce(s) dans le groupe (1 attendue).")
    ad = ads[0]["adGroupAd"]["ad"]
    rsa = ad["responsiveSearchAd"]

    ops, journal = [], {"date": datetime.datetime.now().isoformat(timespec="seconds"), "groupe": ag,
                        "budget_avant": budget_avant, "titres_avant": rsa["headlines"], "descriptions_avant": rsa["descriptions"],
                        "mots_ajoutes": [], "negatifs_ajoutes": []}
    print(f"== Groupe « {GROUPE} » → « {NOUVEAU_NOM} »")
    print("\n1. Mots-clés (expression) :")
    for kw, cpc in MOTS.items():
        if norm(kw) in existants:
            print(f"   = {kw} (déjà là)"); continue
        bl = [n for n, c in negs if bloque(n, c, kw)]
        if bl:
            print(f"   ⚠ {kw} : BLOQUÉ par le négatif {bl} — non ajouté, à vérifier"); continue
        print(f"   + \"{kw}\"  {cpc:.2f} €")
        journal["mots_ajoutes"].append(kw)
        ops.append({"adGroupCriterionOperation": {"create": {"adGroup": ag, "status": "ENABLED",
                    "keyword": {"text": kw, "matchType": "PHRASE"}, "cpcBidMicros": str(int(round(cpc * 100)) * 10000)}}})

    print("\n2. Titres de l'annonce :")
    titres = [dict({"text": t}, **({"pinnedField": "HEADLINE_1"} if p else {})) for t, p in TITRES]
    for t, p in TITRES:
        print(f"   {'📌' if p else '  '} {t}  ({len(visible(t))})")
    desc = [dict(d) for d in rsa["descriptions"]]
    desc[0] = dict(desc[0], text=DESC1)
    print(f"   Description 1 : {DESC1}")
    ops.append({"adOperation": {"update": {"resourceName": ad["resourceName"],
                "responsiveSearchAd": {"headlines": titres, "descriptions": desc}},
                "updateMask": "responsive_search_ad.headlines,responsive_search_ad.descriptions"}})

    print("\n3. Négatifs (liste de la campagne, expression) :")
    if not liste:
        sys.exit("STOP : aucune liste de négatifs liée à la campagne.")
    for n in NEGATIFS:
        if any(norm(x) == norm(n) and c == "PHRASE" for x, c in negs):
            print(f"   = {n} (déjà là)"); continue
        print(f"   + {n}")
        journal["negatifs_ajoutes"].append(n)
        ops.append({"sharedCriterionOperation": {"create": {"sharedSet": liste, "keyword": {"text": n, "matchType": "PHRASE"}}}})

    print(f"\n4. Nom du groupe : « {NOUVEAU_NOM} »")
    ops.append({"adGroupOperation": {"update": {"resourceName": ag, "name": NOUVEAU_NOM}, "updateMask": "name"}})

    if a.sans_budget:
        print(f"\n5. Budget : inchangé ({budget_avant:.2f} €/jour)")
    elif partage:
        print("\n5. Budget : partagé avec d'autres campagnes → non modifié, à faire à la main")
    else:
        print(f"\n5. Budget : {budget_avant:.2f} € → {BUDGET:.2f} €/jour")
        ops.append({"campaignBudgetOperation": {"update": {"resourceName": budget_res,
                    "amountMicros": str(int(BUDGET * 1e6))}, "updateMask": "amount_micros"}})

    print(f"\n{len(ops)} opération(s), dans UNE transaction.")
    chemin = None
    if a.apply:
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"journal_elagage_{datetime.date.today().isoformat()}.json")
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
          else "OK : groupe Élagage en place. Ne plus toucher à la campagne pendant 72 h (sauf négatifs).")


if __name__ == "__main__":
    main()
