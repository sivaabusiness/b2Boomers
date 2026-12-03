# -*- coding: utf-8 -*-
"""Monte les enchères (CPC manuel) d'UN groupe d'annonces de +20 % (campagne « Paysagiste Artois »).

    python3 campagne/encheres.py --dry    -> montre avant/après et fait vérifier par Google, rien ne change
    python3 campagne/encheres.py --apply  -> applique (enchère par défaut du groupe + enchères propres des mots-clés)

Avant l'écriture, les enchères d'avant sont enregistrées dans journal_encheres_<date>.json.
Sécurité : si un journal d'enchères existe déjà pour ce groupe, le script s'arrête (pas de double +20 %).
Règle de Léo : +20 à +30 % maximum, puis 72 h sans toucher (sauf négatifs).
"""
import argparse, datetime, glob, json, os, sys

NOM = "Paysagiste Artois"
GROUPE = "Clôture & portail"
HAUSSE = 1.20


def trouver_pack(arg):
    for p in ([arg] if arg else []) + [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"),
                                       os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if p and os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) \
                and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable. Indique-le avec --pack CHEMIN")


def plus(micros):
    return int(round(int(micros) * HAUSSE / 10000)) * 10000   # arrondi au centime


def main():
    ap = argparse.ArgumentParser()
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--dry", action="store_true"); m.add_argument("--apply", action="store_true")
    ap.add_argument("--pack", default=None)
    a = ap.parse_args()
    ici = os.path.dirname(os.path.abspath(__file__))
    for j in glob.glob(os.path.join(ici, "journal_encheres_*.json")):
        if json.load(open(j, encoding="utf-8")).get("groupe") == GROUPE:
            sys.exit(f"STOP : enchères de « {GROUPE} » déjà montées ({os.path.basename(j)}). Rien n'est envoyé.")

    pack = trouver_pack(a.pack)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id

    g = cl.search(cid, "SELECT ad_group.resource_name, ad_group.cpc_bid_micros FROM ad_group "
                       f"WHERE campaign.name = '{NOM}' AND ad_group.name = '{GROUPE}' AND ad_group.status != 'REMOVED'")
    if len(g) != 1:
        sys.exit(f"STOP : groupe « {GROUPE} » introuvable.")
    ag = g[0]["adGroup"]
    journal = {"date": datetime.datetime.now().isoformat(timespec="seconds"), "groupe": GROUPE,
               "groupe_resource": ag["resourceName"], "groupe_cpc_micros": ag.get("cpcBidMicros"), "mots_cles": []}
    ops = []
    print(f"== {GROUPE} : +{round((HAUSSE - 1) * 100)} %")
    if ag.get("cpcBidMicros"):
        n = plus(ag["cpcBidMicros"])
        print(f"   enchère par défaut du groupe : {int(ag['cpcBidMicros']) / 1e6:.2f} € → {n / 1e6:.2f} €")
        ops.append({"adGroupOperation": {"update": {"resourceName": ag["resourceName"], "cpcBidMicros": str(n)},
                                         "updateMask": "cpc_bid_micros"}})

    kws = cl.search(cid, "SELECT ad_group_criterion.resource_name, ad_group_criterion.keyword.text, "
                         "ad_group_criterion.keyword.match_type, ad_group_criterion.cpc_bid_micros "
                         f"FROM ad_group_criterion WHERE ad_group.resource_name = '{ag['resourceName']}' "
                         "AND ad_group_criterion.type = 'KEYWORD' AND ad_group_criterion.negative = FALSE "
                         "AND ad_group_criterion.status != 'REMOVED'")
    propres = 0
    for r in kws:
        k = r["adGroupCriterion"]
        if not k.get("cpcBidMicros"):
            continue
        propres += 1
        n = plus(k["cpcBidMicros"])
        print(f"   {k['keyword']['text'][:45]:45} [{k['keyword']['matchType'][:6]}] {int(k['cpcBidMicros']) / 1e6:5.2f} € → {n / 1e6:5.2f} €")
        journal["mots_cles"].append({"resource": k["resourceName"], "texte": k["keyword"]["text"], "cpc_micros": k["cpcBidMicros"]})
        ops.append({"adGroupCriterionOperation": {"update": {"resourceName": k["resourceName"], "cpcBidMicros": str(n)},
                                                  "updateMask": "cpc_bid_micros"}})
    print(f"\n{len(kws)} mots-clés dans le groupe, dont {propres} avec leur propre enchère (les autres suivent l'enchère du groupe).")
    if not ops:
        sys.exit("STOP : aucune enchère trouvée à modifier (la campagne est-elle bien en CPC manuel ?).")

    if a.apply:
        chemin = os.path.join(ici, f"journal_encheres_{datetime.date.today().isoformat()}.json")
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(journal, f, ensure_ascii=False, indent=1)
        print(f"Enchères d'avant enregistrées : {chemin}")
    print("Envoi à Google :", "VÉRIFICATION (--dry, rien ne change)" if a.dry else "MODIFICATION RÉELLE (--apply)")
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        if a.apply:
            os.remove(chemin)
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé. Lance maintenant avec --apply." if a.dry
          else "OK : enchères montées. Ne plus toucher à la campagne pendant 72 h (sauf mots-clés négatifs).")


if __name__ == "__main__":
    main()
