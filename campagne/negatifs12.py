# -*- coding: utf-8 -*-
"""Négatifs du 12/12 (lus dans termes.py : achats d'objets, concurrents, hors zone, emploi). --dry : vérifie, --apply : applique.

Ajoutés à la liste de négatifs de la campagne, en « expression ». Un négatif qui bloquerait un de nos
mots-clés actifs n'est pas ajouté (le script le signale).
"""
import argparse, os, sys, unicodedata

NOM = "Paysagiste Artois"
NEGATIFS = [
    # achat d'objets, pas de travaux
    "acheter", "pas cher", "banc de jardin", "sculpture", "bassin a poisson", "rocher", "pierre pour muret",
    "hydrostar", "plein soleil",
    # concurrents et structures d'insertion
    "perenia", "jardilex", "amenagement concept", "lev burbure", "esat", "la vie active",
    # hors zone, emploi de particulier, prestation non vendue
    "paysagiste 60", "oise", "jardinier particulier", "tonte",
]


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def bloque(neg, q):  # négatif en expression : les mots du négatif se suivent dans la recherche
    n, w = norm(neg).split(), norm(q).split()
    return any(w[i:i + len(n)] == n for i in range(len(w) - len(n) + 1))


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
    camp = cl.search(cid, f"SELECT campaign.id FROM campaign WHERE campaign.name = '{NOM}' AND campaign.status != 'REMOVED'")
    if len(camp) != 1:
        sys.exit(f"STOP : campagne « {NOM} » introuvable.")
    camp_id = camp[0]["campaign"]["id"]

    mots = [r["adGroupCriterion"]["keyword"]["text"] for r in cl.search(cid,
            "SELECT ad_group_criterion.keyword.text FROM ad_group_criterion "
            f"WHERE campaign.id = {camp_id} AND ad_group_criterion.type = 'KEYWORD' "
            "AND ad_group_criterion.negative = FALSE AND ad_group_criterion.status = 'ENABLED'")]
    liste, deja = None, set()
    for r in cl.search(cid, "SELECT campaign_shared_set.shared_set FROM campaign_shared_set "
                            f"WHERE campaign.id = {camp_id} AND campaign_shared_set.status = 'ENABLED'"):
        s = r["campaignSharedSet"]["sharedSet"]
        for x in cl.search(cid, "SELECT shared_criterion.keyword.text FROM shared_criterion "
                                f"WHERE shared_set.resource_name = '{s}' AND shared_criterion.type = 'KEYWORD'"):
            liste = liste or s
            deja.add(norm(x["sharedCriterion"]["keyword"]["text"]))
    if not liste:
        sys.exit("STOP : aucune liste de négatifs liée à la campagne.")

    ops = []
    print(f"Négatifs · {NOM} · {len(mots)} mots-clés actifs vérifiés\n")
    for n in NEGATIFS:
        if norm(n) in deja:
            print(f"   = {n} (déjà là)"); continue
        bl = [k for k in mots if bloque(n, k)]
        if bl:
            print(f"   ⚠ {n} : bloquerait {bl} — NON ajouté"); continue
        print(f"   + \"{n}\"")
        ops.append({"sharedCriterionOperation": {"create": {"sharedSet": liste, "keyword": {"text": n, "matchType": "PHRASE"}}}})
    if not ops:
        sys.exit("\nRien à faire.")
    print(f"\n{len(ops)} négatif(s) · envoi à Google :", "VÉRIFICATION (--dry, rien ne change)" if a.dry else "MODIFICATION RÉELLE (--apply)")
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé. Lance maintenant avec --apply." if a.dry else "OK : négatifs ajoutés.")


if __name__ == "__main__":
    main()
