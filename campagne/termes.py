# -*- coding: utf-8 -*-
"""Recherches tapées par les gens (Aménagement + Élagage) — LECTURE SEULE, rien n'est modifié.

    python3 campagne/termes.py

Pour chaque groupe : les recherches qui ont coûté de l'argent depuis le lancement, triées par coût,
avec clics et demandes. Sert à repérer les recherches qui paient des clics sans jamais donner de demande
(futurs mots-clés négatifs). Donne aussi la dépense du groupe Élagage depuis le 07/12 (nouvelle page).
"""
import datetime, os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1 import NOM, DEBUT, trouver_pack  # noqa: E402

GROUPES = ["Aménagement & création", "Élagage, abattage & haies"]
DEBUT_PAGE_ELAGAGE = "2026-12-07"


def main():
    pack = trouver_pack(None)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id
    auj = datetime.date.today().isoformat()
    print(f"Recherches · {NOM} · {DEBUT} → {auj} · lecture seule")

    lignes = {}
    for r in cl.search(cid, "SELECT search_term_view.search_term, ad_group.name, metrics.clicks, metrics.cost_micros, "
                            "metrics.conversions, metrics.impressions FROM search_term_view "
                            f"WHERE campaign.name = '{NOM}' AND segments.date BETWEEN '{DEBUT}' AND '{auj}'"):
        g = r["adGroup"]["name"]
        if g not in GROUPES:
            continue
        m = r.get("metrics", {})
        x = lignes.setdefault(g, {}).setdefault(r["searchTermView"]["searchTerm"], [0, 0, 0.0, 0.0])
        x[0] += int(m.get("impressions", 0)); x[1] += int(m.get("clicks", 0))
        x[2] += int(m.get("costMicros", 0)) / 1e6; x[3] += float(m.get("conversions", 0))

    for g in GROUPES:
        t = sorted(((k, v) for k, v in lignes.get(g, {}).items() if v[2] > 0), key=lambda kv: -kv[1][2])
        cout = sum(v[2] for _, v in t); conv = sum(v[3] for _, v in t)
        print(f"\n== {g} · {len(t)} recherches payantes · {cout:.2f} € · {conv:.1f} demande(s)")
        print(f"   {'Recherche':45} {'Impr.':>5} {'Clics':>5} {'Coût':>8} {'Dem.':>4}")
        for k, (i, c, e, v) in t[:40]:
            print(f"   {k[:45]:45} {i:5d} {c:5d} {e:7.2f}€ {v:4.1f}")
        if len(t) > 40:
            reste = t[40:]
            print(f"   … {len(reste)} autres : {sum(v[2] for _, v in reste):.2f} €, {sum(v[3] for _, v in reste):.1f} demande(s)")

    r = cl.search(cid, "SELECT ad_group.name, metrics.clicks, metrics.cost_micros, metrics.conversions FROM ad_group "
                       f"WHERE campaign.name = '{NOM}' AND ad_group.name = '{GROUPES[1]}' "
                       f"AND segments.date BETWEEN '{DEBUT_PAGE_ELAGAGE}' AND '{auj}'")
    c = sum(int(x.get("metrics", {}).get("clicks", 0)) for x in r)
    e = sum(int(x.get("metrics", {}).get("costMicros", 0)) for x in r) / 1e6
    v = sum(float(x.get("metrics", {}).get("conversions", 0)) for x in r)
    print(f"\nÉlagage depuis le 07/12 (nouvelle page) : {c} clics · {e:.2f} € · {v:.1f} demande(s)")
    print("\nRien n'a été modifié. Envoie ce texte à Claude.")


if __name__ == "__main__":
    main()
