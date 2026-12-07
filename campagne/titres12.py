# -*- coding: utf-8 -*-
"""Titres faibles d'Aménagement et de Clôture (prévu le 12/12). --dry : vérifie, --apply : applique."""
import argparse, datetime, json, os, sys

NOM = "Paysagiste Artois"
CHANGEMENTS = {  # groupe -> {ancien titre: (nouveau titre, épinglé en position 1 ?)}
    "Aménagement & création": {
        "Partout En Artois": ("Aménagement Extérieur {LOCATION(City):Artois}", True),
        "Terrain Nu À Aménager": ("Du Terrain Nu Au Jardin Fini", False),
        "Entreprise Assurée": ("Devant De Maison Transformé", False),
        "Prix Clair Avant Travaux": ("Jardin En Pente ? On Aménage", False),
    },
    "Élagage, abattage & haies": {  # même texte de secours que les autres groupes
        "Élagueur {LOCATION(City):Lens}": ("Élagueur {LOCATION(City):Artois}", True),
        "Élagage Arbre {LOCATION(City):Lens}": ("Élagage Arbre {LOCATION(City):Artois}", True),
        "Artisans Du Pas-De-Calais": ("Élagueur Dans Le 62", False),
        "Arbre Dangereux ? Urgent": ("Arbre Dangereux ? On Sécurise", False),
        "Appelez-Nous Maintenant": ("Élagueur Disponible", False),
    },
    "Clôture & portail": {
        "Contactez-Nous": ("Pose De Clôture Rigide", False),
        "Grillage Abîmé, Remplacé": ("Remplacement De Grillage", False),
        "Remplissez Le Formulaire": ("Obtenez Un Prix Aujourd'hui", False),
        "Devis Gratuit Sous 24 h": ("On Vous Rappelle Sous 24 h", False),
        "Entreprise Assurée": ("Poseur De Clôture Local", False),
    },
}
DESC1 = {  # groupe -> nouvelle description 1 (remplace la 1re description)
    "Aménagement & création": "Terrain nu ou jardin à refaire : gazon, haies, massifs, allées. Un seul contact.",
    "Clôture & portail": "Clôture rigide, grillage, brise-vue, portail : poteaux alignés et scellés au béton.",
}


def visible(t):
    return t.replace("{LOCATION(City):", "").replace("}", "")


def trouver_pack():
    for p in [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"), os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable (ou env.local.txt manquant).")


def main():
    ap = argparse.ArgumentParser()
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--dry", action="store_true"); m.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    trop = [t for g in CHANGEMENTS.values() for t, _ in g.values() if len(visible(t)) > 30] + [d for d in DESC1.values() if len(d) > 90]
    if trop:
        sys.exit(f"STOP : trop long : {trop}")
    pack = trouver_pack()
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id

    ops, journal = [], {"date": datetime.datetime.now().isoformat(timespec="seconds"), "annonces": []}
    for r in cl.search(cid, "SELECT ad_group.name, ad_group_ad.ad.resource_name, ad_group_ad.ad.responsive_search_ad.headlines, "
                            "ad_group_ad.ad.responsive_search_ad.descriptions FROM ad_group_ad "
                            f"WHERE campaign.name = '{NOM}' AND ad_group_ad.status != 'REMOVED' AND ad_group_ad.ad.type = 'RESPONSIVE_SEARCH_AD'"):
        g = r["adGroup"]["name"]
        if g not in CHANGEMENTS:
            continue
        ad = r["adGroupAd"]["ad"]; rsa = ad["responsiveSearchAd"]
        regles = dict(CHANGEMENTS[g])
        print(f"\n== {g}")
        titres = []
        for h in rsa["headlines"]:
            t = h["text"]
            cle = t if t in regles else ("Remplissez Le Formulaire" if t.startswith("{=IF(") and "Remplissez" in t and "Remplissez Le Formulaire" in regles else None)
            if cle:
                nv, pin = regles.pop(cle)
                print(f"   - {t}\n   + {nv}{'  📌' if pin else ''}")
                titres.append(dict({"text": nv}, **({"pinnedField": "HEADLINE_1"} if pin else {})))
            else:
                titres.append(h)
        for old in regles:
            print(f"   (titre absent, ignoré : {old})")
        textes = [h["text"] for h in titres]
        if len(set(textes)) != len(textes):
            sys.exit(f"STOP : un titre apparaîtrait deux fois dans {g}.")
        desc = [dict(d) for d in rsa["descriptions"]]
        if g in DESC1:
            print(f"   description 1 : {desc[0]['text']}\n                 → {DESC1[g]}")
            desc[0] = dict(desc[0], text=DESC1[g])
        journal["annonces"].append({"groupe": g, "resource": ad["resourceName"], "titres_avant": rsa["headlines"], "descriptions_avant": rsa["descriptions"]})
        ops.append({"adOperation": {"update": {"resourceName": ad["resourceName"], "responsiveSearchAd": {"headlines": titres, "descriptions": desc}},
                                    "updateMask": "responsive_search_ad.headlines,responsive_search_ad.descriptions"}})
    if not ops:
        sys.exit("Rien à faire.")
    chemin = None
    if a.apply:
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"journal_titres12_{datetime.date.today().isoformat()}.json")
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(journal, f, ensure_ascii=False, indent=1)
        print(f"\nÉtat d'avant enregistré : {chemin}")
    print(f"\n{len(ops)} annonce(s) · envoi à Google :", "VÉRIFICATION (--dry, rien ne change)" if a.dry else "MODIFICATION RÉELLE (--apply)")
    try:
        cl.mutate(cid, ops, validate_only=a.dry)
    except RuntimeError as e:
        if chemin:
            os.remove(chemin)
        sys.exit("GOOGLE A REFUSÉ (rien n'a changé) :\n" + str(e))
    print("OK : Google a validé, rien n'a changé. Lance maintenant avec --apply." if a.dry else "OK : titres modifiés. Ensuite 72 h sans toucher (sauf négatifs).")


if __name__ == "__main__":
    main()
