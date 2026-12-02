# -*- coding: utf-8 -*-
"""P4 — Termes de recherche et mots-clés négatifs (campagne « Paysagiste Artois »).

    python3 campagne/p4.py --lire                 -> lit TOUS les termes (7 jours + depuis le lancement), aucune écriture
    python3 campagne/p4.py --ajouter "mot1;mot2" --dry    -> Google vérifie l'ajout, rien ne change
    python3 campagne/p4.py --ajouter "mot1;mot2" --apply  -> ajoute à la liste de négatifs de la campagne

Les négatifs vont dans la liste partagée liée à la campagne (expression par défaut ; « [mot] » = exact, « +mot » = large).
Règle de Léo : les négatifs ne comptent pas comme un changement (pas d'attente de 72 h).
"""
import argparse, datetime, os, re, sys, unicodedata

NOM = "Paysagiste Artois"
CATEGORIES = [
    ("emploi / formation", r"\b(job|jobs|emploi|recrut|salaire|alternance|stage|cap|bts|formation|cv|offre)\b"),
    ("curieux / soi-même", r"\b(comment|tuto|astuce|idee|idees|exemple|modele|soi meme|diy|quand|peut on|faut il|distance|reglementation|photo|photos)\b"),
    ("matériel / produits", r"\b(leroy|merlin|castorama|brico|amazon|action|gedimat|lidl|tronconneuse|location|louer|kit|plot|plots|galet|galets|gabion|carrelage|serre|abri|bac|fontaine|luminaire|eclairage|deco|achat|acheter|catalogue)\b"),
    ("plantes à acheter", r"\b(arbuste|arbustes|arbre pour|photinia|thuya|thuyas|laurier|persistant|graine|semence)\b"),
    ("gratuit / aides", r"\b(gratuit|aide|aides|subvention)\b"),
]
METIER = r"(paysag|jardin|cloture|portail|terrasse|allee|muret|mur|haie|gazon|pelouse|entretien|elag|amenag|pave|dalle|enrochement|talus|bassin|arrosage|espace vert)"


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn").replace("œ", "oe")


def couvre(neg, corr, q):
    n, w = norm(neg).split(), norm(q).split()
    if corr == "EXACT":
        return n == w
    if corr == "PHRASE":
        return any(w[i:i + len(n)] == n for i in range(len(w) - len(n) + 1))
    return all(x in w for x in n)


def categorie(q):
    nq = norm(q)
    for nom, motif in CATEGORIES:
        if re.search(motif, nq):
            return nom
    if not re.search(METIER, nq):
        return "hors métier / nom propre ?"
    return ""


def trouver_pack(arg):
    for p in ([arg] if arg else []) + [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"),
                                       os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if p and os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) \
                and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable. Indique-le avec --pack CHEMIN")


def lire_negatifs(cl, cid, camp_id):
    negs, liste = [], None
    for r in cl.search(cid, "SELECT campaign_criterion.keyword.text, campaign_criterion.keyword.match_type "
                            f"FROM campaign_criterion WHERE campaign.id = {camp_id} AND campaign_criterion.negative = TRUE "
                            "AND campaign_criterion.type = 'KEYWORD' AND campaign_criterion.status != 'REMOVED'"):
        k = r["campaignCriterion"]["keyword"]; negs.append((k["text"], k["matchType"]))
    for r in cl.search(cid, "SELECT campaign_shared_set.shared_set, shared_set.type FROM campaign_shared_set "
                            f"WHERE campaign.id = {camp_id} AND campaign_shared_set.status = 'ENABLED'"):
        s = r["campaignSharedSet"]["sharedSet"]
        if r.get("sharedSet", {}).get("type", "NEGATIVE_KEYWORDS") == "NEGATIVE_KEYWORDS":
            liste = liste or s
        for x in cl.search(cid, "SELECT shared_criterion.keyword.text, shared_criterion.keyword.match_type "
                                f"FROM shared_criterion WHERE shared_set.resource_name = '{s}' AND shared_criterion.type = 'KEYWORD'"):
            k = x["sharedCriterion"]["keyword"]; negs.append((k["text"], k["matchType"]))
    return negs, liste


def termes(cl, cid, camp_id, periode):
    lignes = {}
    for r in cl.search(cid, "SELECT search_term_view.search_term, ad_group.name, metrics.impressions, metrics.clicks, "
                            "metrics.cost_micros, metrics.conversions FROM search_term_view "
                            f"WHERE campaign.id = {camp_id} AND {periode}"):
        t = r["searchTermView"]["searchTerm"]; m = r.get("metrics", {})
        x = lignes.setdefault(t, {"groupe": r["adGroup"]["name"], "impr": 0, "clics": 0, "cout": 0.0, "conv": 0.0})
        x["impr"] += int(m.get("impressions", 0)); x["clics"] += int(m.get("clicks", 0))
        x["cout"] += int(m.get("costMicros", 0)) / 1e6; x["conv"] += float(m.get("conversions", 0))
    return lignes


def tableau(titre, lignes, negs):
    print(f"\n=== {titre} : {len(lignes)} termes")
    tot = sum(x["cout"] for x in lignes.values())
    vent = 0.0
    print(f"{'Coût':>7} {'Clics':>5} {'Impr':>5} {'Conv':>4}  {'Catégorie':26} Terme")
    for t, x in sorted(lignes.items(), key=lambda kv: (-kv[1]["cout"], -kv[1]["impr"])):
        bloque = any(couvre(n, c, t) for n, c in negs)
        cat = "déjà exclu" if bloque else categorie(t)
        if cat and cat != "déjà exclu" and x["conv"] == 0:
            vent += x["cout"]
        print(f"{x['cout']:7.2f} {x['clics']:5d} {x['impr']:5d} {x['conv']:4.1f}  {cat:26} {t}  [{x['groupe']}]")
    prix = [t for t in lignes if re.search(r"\b(prix|tarif|cout|combien|devis)\b", norm(t))]
    print(f"Total {tot:.2f} € · candidats négatifs sans conversion : {vent:.2f} € · termes « prix/tarif/combien/devis » : {len(prix)}")


def main():
    ap = argparse.ArgumentParser()
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--lire", action="store_true")
    m.add_argument("--ajouter", metavar="LISTE")
    ap.add_argument("--dry", action="store_true"); ap.add_argument("--apply", action="store_true")
    ap.add_argument("--pack", default=None)
    a = ap.parse_args()
    pack = trouver_pack(a.pack)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id
    camp = cl.search(cid, f"SELECT campaign.id FROM campaign WHERE campaign.name = '{NOM}' AND campaign.status != 'REMOVED'")
    if len(camp) != 1:
        sys.exit(f"STOP : campagne « {NOM} » introuvable.")
    camp_id = camp[0]["campaign"]["id"]
    negs, liste = lire_negatifs(cl, cid, camp_id)

    if a.lire:
        print(f"Campagne {NOM} · {len(negs)} négatifs en place · lecture seule ({datetime.date.today()})")
        tableau("7 derniers jours", termes(cl, cid, camp_id, "segments.date DURING LAST_7_DAYS"), negs)
        tableau("Depuis le lancement", termes(cl, cid, camp_id, f"segments.date BETWEEN '2026-11-20' AND '{datetime.date.today().isoformat()}'"), negs)
        print("\nRien n'a été modifié. Envoie ce texte à Claude pour la liste finale.")
        return

    if a.dry == a.apply:
        sys.exit("Précise --dry ou --apply.")
    if not liste:
        sys.exit("STOP : aucune liste de négatifs liée à la campagne.")
    ops, deja = [], []
    for brut in [x.strip() for x in a.ajouter.split(";") if x.strip()]:
        if brut.startswith("[") and brut.endswith("]"):
            texte, corr = brut[1:-1], "EXACT"
        elif brut.startswith("+"):
            texte, corr = brut[1:], "BROAD"
        else:
            texte, corr = brut, "PHRASE"
        if any(norm(n) == norm(texte) and c == corr for n, c in negs):
            deja.append(texte); continue
        ops.append({"sharedCriterionOperation": {"create": {"sharedSet": liste,
                    "keyword": {"text": texte, "matchType": corr}}}})
        print(f"  + {texte} ({corr})")
    if deja:
        print("  déjà présents :", ", ".join(deja))
    if not ops:
        sys.exit("Rien à ajouter.")
    print("Envoi à Google :", "VÉRIFICATION (--dry)" if a.dry else "AJOUT RÉEL (--apply)")
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé." if a.dry else f"OK : {len(ops)} négatif(s) ajouté(s).")


if __name__ == "__main__":
    main()
