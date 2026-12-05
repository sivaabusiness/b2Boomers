# -*- coding: utf-8 -*-
"""Recherche de mots-clés « Élagage & abattage » (Keyword Planner) — LECTURE SEULE, rien n'est créé.

    python3 campagne/elagage_recherche.py

Zone : Lens, Béthune, Arras (comme les fiches de lancement). Enregistre tout dans
campagne/elagage_idees.json et affiche le top des idées. Envoie le texte affiché à Claude.
"""
import json, os, sys

VILLES = ["Lens", "Béthune", "Arras"]
GRAINES = ["élagage", "élagueur", "élagage arbre", "abattage arbre", "prix élagage arbre", "tarif élagage",
           "devis élagage", "abattage arbre prix", "démontage arbre", "dessouchage", "arbre dangereux",
           "taille arbre"]
COMBOS = ["élagueur", "élagage", "abattage arbre"]
COMMUNES = ["Lens", "Béthune", "Arras", "Liévin", "Hénin-Beaumont", "Bruay-la-Buissière", "Carvin", "Avion",
            "Noeux-les-Mines", "Lillers", "Beuvry", "Harnes", "Achicourt", "Beaurains", "Saint-Laurent-Blangy"]


def trouver_pack(arg=None):
    for p in ([arg] if arg else []) + [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"),
                                       os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if p and os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) \
                and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable (ou env.local.txt manquant).")


def eur(v):
    return f"{int(v) / 1e6:.2f}" if v not in (None, "") else "n/d"


def main():
    pack = trouver_pack(sys.argv[1] if len(sys.argv) > 1 else None)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id
    geos = cl.suggest_geos(VILLES)
    res = [g["resource"] for g in geos.values() if g.get("resource")]
    print("Zone :", ", ".join(f"{g['name']} ({g['type']})" for g in geos.values()))
    if not res:
        sys.exit("STOP : villes introuvables.")

    idees = {}
    for r in cl.generate_ideas(cid, res, keywords=GRAINES):
        m = r.get("keywordIdeaMetrics", {})
        idees[r["text"]] = {"vol": int(m.get("avgMonthlySearches", 0) or 0), "conc": m.get("competition", "?"),
                            "bas": eur(m.get("lowTopOfPageBidMicros")), "haut": eur(m.get("highTopOfPageBidMicros"))}
    combos = [f"{c} {v.lower()}" for c in COMBOS for v in COMMUNES]
    for r in cl.historical_metrics(cid, combos, res):
        m = r.get("keywordMetrics", {})
        idees.setdefault(r["text"], {"vol": int(m.get("avgMonthlySearches", 0) or 0), "conc": m.get("competition", "?"),
                                     "bas": eur(m.get("lowTopOfPageBidMicros")), "haut": eur(m.get("highTopOfPageBidMicros"))})

    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "elagage_idees.json")
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(idees, f, ensure_ascii=False, indent=1)
    tri = sorted(idees.items(), key=lambda kv: -kv[1]["vol"])
    print(f"\n{len(idees)} idées · enregistrées dans {chemin}\n")
    print(f"{'Vol/mois':>8} {'Conc.':>7} {'Haut de page (bas–haut)':>24}  Mot-clé")
    for k, x in tri[:90]:
        print(f"{x['vol']:8d} {str(x['conc'])[:7]:>7} {x['bas'] + ' – ' + x['haut'] + ' €':>24}  {k}")
    print("\nRien n'a été créé ni modifié. Envoie ce texte à Claude.")


if __name__ == "__main__":
    main()
