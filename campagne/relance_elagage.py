# -*- coding: utf-8 -*-
"""Relance resserrée du groupe « Élagage, abattage & haies » (mis en pause le 24/12 : 169,75 €/demande).

    python3 campagne/relance_elagage.py --dry     -> montre avant/après, Google vérifie, rien ne change
    python3 campagne/relance_elagage.py --apply   -> applique, puis relit le compte pour vérifier

Décidé le 24/12 avec l'utilisateur : Reyes veut élagage + abattage en priorité (pas haie, dessouchage,
broyage, tonte pour l'instant). Budget partagé inchangé (pas de campagne séparée). Enchères reprises
des fiches Atlas du 06/12 (campagne/fiches_elagage/), pas inventées :
élagueur (cœur) 2,02 € · abattage/démontage 2,09 € · taille/élagage d'arbre 1,56 €.
Le groupe repasse ENABLED ; les mots-clés hors cible restent dans le compte mais en PAUSE (jamais supprimés).
Règle de Léo : un changement puis 72 h (pas pour les négatifs, mais ceci en est un).
"""
import argparse, datetime, json, os, sys

NOM = "Paysagiste Artois"
GROUPE = "Élagage, abattage & haies"

# (mot-clé, enchère en €) : repart des fiches Atlas (06/12), pas des enchères héritées
GARDE = {
    "élagueur": 2.02, "entreprise élagage": 2.02, "élagueur arras": 2.02,
    "élagueur lens": 2.02, "élagueur béthune": 2.02,
    "abattage arbre": 2.09, "prix abattage arbre": 2.09, "démontage arbre": 2.09, "arbre dangereux": 2.09,
    "élagage arbre": 1.56, "taille arbre": 1.56, "devis élagage": 1.56, "tarif élagage": 1.56,
    "prix élagage": 1.56, "élagage nacelle": 1.56,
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

    ag = cl.search(cid, "SELECT ad_group.id, ad_group.resource_name, ad_group.status FROM ad_group "
                        f"WHERE campaign.name = '{NOM}' AND ad_group.name = '{GROUPE}' AND ad_group.status != 'REMOVED'")
    if len(ag) != 1:
        sys.exit(f"STOP : groupe « {GROUPE} » introuvable.")
    ag_res = ag[0]["adGroup"]["resourceName"]
    ops, journal = [], {"groupe": GROUPE, "date": datetime.date.today().isoformat(), "mots": []}

    if ag[0]["adGroup"]["status"] != "ENABLED":
        print(f"Groupe « {GROUPE} » : {ag[0]['adGroup']['status']} → ENABLED")
        ops.append({"adGroupOperation": {"update": {"resourceName": ag_res, "status": "ENABLED"},
                    "updateMask": "status"}})
        journal["groupe_avant"] = ag[0]["adGroup"]["status"]
    else:
        print(f"Groupe « {GROUPE} » : déjà ENABLED")

    vus = set()
    for r in cl.search(cid, "SELECT ad_group_criterion.resource_name, ad_group_criterion.keyword.text, "
                             "ad_group_criterion.status, ad_group_criterion.cpc_bid_micros FROM ad_group_criterion "
                             f"WHERE campaign.name = '{NOM}' AND ad_group.name = '{GROUPE}' "
                             "AND ad_group_criterion.type = 'KEYWORD' AND ad_group_criterion.negative = FALSE "
                             "AND ad_group_criterion.status != 'REMOVED'"):
        c = r["adGroupCriterion"]
        mot, statut = c["keyword"]["text"], c["status"]
        res = c["resourceName"]
        avant_cpc = int(c.get("cpcBidMicros", 0))
        vus.add(mot)
        if mot in GARDE:
            cible_cpc = int(round(GARDE[mot] * 1e6))
            champs, maj = {}, []
            if statut != "ENABLED":
                champs["status"] = "ENABLED"; maj.append("status")
            if avant_cpc != cible_cpc:
                champs["cpcBidMicros"] = str(cible_cpc); maj.append("cpc_bid_micros")
            if champs:
                print(f"   ✅ {mot:32} {statut:8} {avant_cpc/1e6:.2f} € → ENABLED {GARDE[mot]:.2f} €")
                journal["mots"].append({"resource": res, "texte": mot, "avant_statut": statut, "avant_cpc_micros": avant_cpc})
                ops.append({"adGroupCriterionOperation": {"update": {"resourceName": res, **champs},
                            "updateMask": ",".join(maj)}})
            else:
                print(f"   =  {mot:32} déjà bon ({statut}, {avant_cpc/1e6:.2f} €)")
        else:
            if statut != "PAUSED":
                print(f"   ⏸ {mot:32} {statut:8} → PAUSED (hors cible élagage/abattage)")
                journal["mots"].append({"resource": res, "texte": mot, "avant_statut": statut, "pause": True})
                ops.append({"adGroupCriterionOperation": {"update": {"resourceName": res, "status": "PAUSED"},
                            "updateMask": "status"}})
            else:
                print(f"   .  {mot:32} déjà en pause")

    manquants = set(GARDE) - vus
    for mot in manquants:
        print(f"   (introuvable dans le compte, à créer à la main si besoin : {mot})")

    if not ops:
        sys.exit("Rien à faire : déjà dans l'état voulu.")

    if a.apply:
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               f"journal_relance_elagage_{datetime.date.today().isoformat()}.json")
        with open(chemin, "w") as f:
            json.dump(journal, f, ensure_ascii=False, indent=1)
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé. Relis, puis lance avec --apply." if a.dry
          else "OK : groupe relancé, resserré. Ensuite 72 h sans toucher (sauf négatifs). "
               "Pense à noter_changement.py.")


if __name__ == "__main__":
    main()
