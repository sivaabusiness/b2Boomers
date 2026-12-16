# -*- coding: utf-8 -*-
"""Groupe « Terrasse, allées & murets » : nouveaux titres + descriptions, négatifs des fiches, vérification.

    python3 campagne/terrasse.py --verif   -> lit le compte et montre l'état (aucune écriture)
    python3 campagne/terrasse.py --dry     -> montre avant/après, Google vérifie, rien ne change
    python3 campagne/terrasse.py --apply   -> applique, puis relit le compte pour vérifier

Les épingles sont gardées. Les titres d'avant sont enregistrés dans campagne/journal_terrasse_<date>.json.
Règle de Léo : ensuite 72 h sans toucher (les négatifs ne comptent pas).
"""
import argparse, datetime, json, os, re, sys, unicodedata

NOM = "Paysagiste Artois"
GROUPE = "Terrasse, allées & murets"

# 15 titres : les 2 épinglés (ville du visiteur) sont repris tels quels depuis l'annonce
TITRES_LIBRES = [
    "Dalles, Bois Ou Composite",
    "Pose Sur Plots Réglables",
    "Mur De Soutènement",
    "Entrée De Garage Pavée",
    "Enrochement De Talus",
    "Pavés Qui Bougent ?",
    "De Niveau, Sans Flaque",
    "Devis & Déplacement Gratuits",
    "On Vous Rappelle Sous 24 h",
    "Devis Écrit Avant Travaux",
    "Chantier Rendu Propre",
    "Obtenez Un Prix Aujourd'hui",
    "Appelez-Nous Maintenant",
]
DESCRIPTIONS = [
    "Terrasse bois, composite ou dalles, allée, cour, muret : base solide et finitions nettes.",
    "Remplissez le formulaire en 2 minutes pour obtenir votre prix. On vous rappelle sous 24 h.",
    "Entreprise assurée partout en Artois. Devis écrit avant travaux, chantier rendu propre.",
    "Appelez-nous ou laissez votre demande : devis et déplacement gratuits, sans engagement.",
]

# Négatifs des fiches de lancement (Lens = Béthune = Arras). Les « portail électrique » sont
# VOLONTAIREMENT gardés : ce sont des gens qui veulent faire poser un portail (le métier).
FICHES = """achat et pose portail electrique|amazon luminaire exterieur|clôture sur muret leroy merlin|entreprise de portail électrique|installateur de portail électrique|installation portail electrique|installation portail électrique coulissant|installation portail électrique prix|installation porte de garage electrique|lame composite brico dépôt|lame composite castorama|lame composite leroy merlin|lame de terrasse composite brico dépôt|lame de terrasse composite castorama|lame de terrasse composite leroy merlin|lame de terrasse leroy merlin|lame terrasse composite castorama|lame terrasse composite leroy merlin|lame terrasse leroy merlin|leroy merlin clôture pvc sur muret|leroy merlin eclairage exterieur|leroy merlin terrasse composite|luminaire de jardin extérieur électrique|pelouse action|plot terrasse leroy merlin|pose de portail électrique|pose portail electrique|poseur de portail électrique|poseur portail electrique|prix d un portail électrique avec pose|prix installation portail electrique|prix portail electrique pose|prix portail électrique avec pose|prix portail électrique coulissant avec pose|prix porte de garage électrique avec pose|prix porte garage électrique avec pose|prix pose grillage rigide leroy merlin|prix pose porte de garage leroy merlin|tarif pose motorisation portail leroy merlin|terrasse composite leroy merlin|éclairage extérieur terrasse sans fil|achat et pose portail""".split("|")
GARDES = ("portail electrique", "portail électrique", "achat et pose portail")
# ce qu'il faut ajouter pour couvrir le reste des fiches (au niveau de la campagne)
AJOUTS = [("porte de garage", "PHRASE"), ("porte garage", "PHRASE"), ("action", "BROAD")]
# les négatifs conseillés dans nos échanges : on vérifie qu'ils sont bien là
CONSEILLES = ["pje", "perenia", "pérénia", "jardilex", "edelman", "carnel", "ehtre", "vie active", "ab paysage",
              "job", "jobs", "alternance", "stage", "galet", "galets", "déco", "deco", "simulateur",
              "fixation", "arbuste pour", "arbustes pour", "arbre pour", "serre", "modele", "modèle", "exemple",
              "horaire", "horaires", "photinia", "grès", "gres", "beton bois", "a poisson", "gabion", "carrelage",
              "moderne"]


def mots(t):
    return t.lower().replace("'", " ").split()


def couvre(neg, corr, requete):
    n, q = mots(neg), mots(requete)
    if corr == "EXACT":
        return n == q
    if corr == "PHRASE":
        return any(q[i:i + len(n)] == n for i in range(len(q) - len(n) + 1))
    return all(w in q for w in n)


def longueur(t):
    return len(re.sub(r"\{LOCATION\(City\):([^}]*)\}", r"\1", t))


def trouver_pack(arg):
    for p in ([arg] if arg else []) + [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"),
                                       os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if p and os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) \
                and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable (google_ads_client.py + env.local.txt). Indique-le avec --pack CHEMIN")


def lire(cl, cid):
    camp = cl.search(cid, f"SELECT campaign.id FROM campaign WHERE campaign.name = '{NOM}' AND campaign.status != 'REMOVED'")
    if len(camp) != 1:
        sys.exit(f"STOP : campagne « {NOM} » introuvable.")
    camp_id = camp[0]["campaign"]["id"]
    ads = [r for r in cl.search(cid,
        "SELECT ad_group.name, ad_group_ad.ad.resource_name, ad_group_ad.ad.responsive_search_ad.headlines, "
        "ad_group_ad.ad.responsive_search_ad.descriptions, ad_group_ad.policy_summary.approval_status "
        f"FROM ad_group_ad WHERE campaign.id = {camp_id} AND ad_group_ad.status != 'REMOVED' "
        "AND ad_group_ad.ad.type = 'RESPONSIVE_SEARCH_AD'") if r["adGroup"]["name"] == GROUPE]
    negs = []
    for r in cl.search(cid, "SELECT campaign_criterion.keyword.text, campaign_criterion.keyword.match_type "
                            f"FROM campaign_criterion WHERE campaign.id = {camp_id} AND campaign_criterion.negative = TRUE "
                            "AND campaign_criterion.type = 'KEYWORD' AND campaign_criterion.status != 'REMOVED'"):
        k = r["campaignCriterion"]["keyword"]
        negs.append((k["text"], k["matchType"]))
    sets = [r["campaignSharedSet"]["sharedSet"] for r in cl.search(cid,
            "SELECT campaign_shared_set.shared_set FROM campaign_shared_set "
            f"WHERE campaign.id = {camp_id} AND campaign_shared_set.status = 'ENABLED'")]
    for s in sets:
        for r in cl.search(cid, "SELECT shared_criterion.keyword.text, shared_criterion.keyword.match_type "
                                f"FROM shared_criterion WHERE shared_set.resource_name = '{s}' "
                                "AND shared_criterion.type = 'KEYWORD'"):
            k = r["sharedCriterion"]["keyword"]
            negs.append((k["text"], k["matchType"]))
    return camp_id, ads, negs


def bilan(ads, negs):
    print(f"\n=== Annonce « {GROUPE} »")
    for r in ads:
        a = r["adGroupAd"]["ad"]["responsiveSearchAd"]
        print("  État :", r["adGroupAd"].get("policySummary", {}).get("approvalStatus", "?"))
        for h in a["headlines"]:
            print(f"   T {longueur(h['text']):2} {'[épinglé 1] ' if h.get('pinnedField') else ''}{h['text']}")
        for d in a["descriptions"]:
            print(f"   D {len(d['text']):2} {d['text']}")
    print(f"\n=== Mots-clés négatifs : {len(negs)} dans la campagne (liste partagée + campagne)")
    non_couverts = [q for q in FICHES if not any(couvre(t, c, q) for t, c in negs)]
    gardes = [q for q in non_couverts if any(g in q.lower() for g in GARDES)]
    manquants = [q for q in non_couverts if q not in gardes]
    print(f"  Fiches : {len(FICHES) - len(non_couverts)}/{len(FICHES)} bloqués, {len(gardes)} gardés exprès (pose de portail électrique)")
    for q in manquants:
        print("  MANQUANT (fiche) :", q)
    textes = {t.lower() for t, _ in negs}
    absents = [c for c in CONSEILLES if c.lower() not in textes]
    print(f"  Nos négatifs conseillés : {len(CONSEILLES) - len(absents)}/{len(CONSEILLES)} présents")
    if absents:
        print("  ABSENTS :", ", ".join(absents))
    for mauvais in ("plot", "plots"):
        if mauvais in textes:
            print(f"  À RETIRER : « {mauvais} » bloque ton mot-clé « pose terrasse sur plot »")
    return manquants, absents


def main():
    ap = argparse.ArgumentParser()
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--verif", action="store_true")
    m.add_argument("--dry", action="store_true")
    m.add_argument("--apply", action="store_true")
    ap.add_argument("--pack", default=None)
    a = ap.parse_args()
    pack = trouver_pack(a.pack)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt"))
    cid = cl.customer_id
    camp_id, ads, negs = lire(cl, cid)
    if len(ads) != 1:
        sys.exit(f"STOP : {len(ads)} annonce(s) trouvée(s) dans « {GROUPE} » (1 attendue).")
    if a.verif:
        bilan(ads, negs)
        return

    ad = ads[0]["adGroupAd"]["ad"]
    avant = ad["responsiveSearchAd"]
    epingles = [{"text": h["text"], "pinnedField": h["pinnedField"]} for h in avant["headlines"] if h.get("pinnedField")]
    titres = epingles + [{"text": t} for t in TITRES_LIBRES]
    erreurs = []
    if len(titres) != 15:
        erreurs.append(f"{len(titres)} titres au lieu de 15")
    for t in titres:
        if longueur(t["text"]) > 30:
            erreurs.append(f"titre trop long ({longueur(t['text'])}) : {t['text']}")
    for d in DESCRIPTIONS:
        if len(d) > 90:
            erreurs.append(f"description trop longue ({len(d)}) : {d}")
    if erreurs:
        sys.exit("STOP, rien n'a été envoyé :\n  " + "\n  ".join(erreurs))

    print(f"=== {GROUPE} : titres")
    anciens = {h["text"] for h in avant["headlines"]}
    for t in titres:
        print(f"   {'   ' if t['text'] in anciens else 'NEW'} {t['text']}")
    for h in avant["headlines"]:
        if h["text"] not in {t["text"] for t in titres}:
            print(f"   ret {h['text']}")
    print("=== descriptions")
    for d0, d1 in zip(avant["descriptions"], DESCRIPTIONS):
        print(f"   - {d0['text']}\n   + {d1}" if d0["text"] != d1 else f"     {d1}")

    textes = {(t.lower(), c) for t, c in negs}
    ajouts = [(t, c) for t, c in AJOUTS if (t.lower(), c) not in textes]
    print("=== négatifs ajoutés à la campagne :", ", ".join(f"{t} ({c})" for t, c in ajouts) or "aucun (déjà là)")

    ops = [{"adOperation": {"update": {"resourceName": ad["resourceName"],
                                       "responsiveSearchAd": {"headlines": titres,
                                                              "descriptions": [{"text": d} for d in DESCRIPTIONS]}},
                            "updateMask": "responsive_search_ad.headlines,responsive_search_ad.descriptions"}}]
    camp_rn = f"customers/{cid}/campaigns/{camp_id}"
    for t, c in ajouts:
        ops.append({"campaignCriterionOperation": {"create": {"campaign": camp_rn, "negative": True,
                                                              "keyword": {"text": t, "matchType": c}}}})
    if a.apply:
        chemin = os.path.join("campagne", f"journal_terrasse_{datetime.date.today().isoformat()}.json")
        os.makedirs("campagne", exist_ok=True)
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump({"avant": avant}, f, ensure_ascii=False, indent=1)
        print("Annonce d'avant enregistrée :", chemin)
    print("\nEnvoi à Google :", "VÉRIFICATION (--dry, rien ne change)" if a.dry else "MODIFICATION RÉELLE (--apply)")
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    if a.dry:
        print("OK : Google a validé, rien n'a changé. Lance maintenant avec --apply.")
        return
    print("OK : appliqué. Vérification dans le compte :")
    _, ads2, negs2 = lire(cl, cid)
    manquants, _ = bilan(ads2, negs2)
    print("\nTOUT EST EN PLACE." if not manquants else "\nATTENTION : des négatifs des fiches manquent encore (voir plus haut).")
    print("Ne plus toucher aux annonces, enchères et budget pendant 72 h (sauf négatifs).")


if __name__ == "__main__":
    main()
