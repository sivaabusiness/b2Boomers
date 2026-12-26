# -*- coding: utf-8 -*-
"""Dépense totale du compte depuis le début — LECTURE SEULE, rien n'est modifié.

    python3 campagne/depense.py

Pour l'offre « 400 € offerts » : affiche la date de la première dépense, la dépense totale
(hors taxes, toutes campagnes du compte) et la dépense mois par mois.
L'API Google Ads ne donne PAS l'offre elle-même (montant à atteindre, date limite, crédit reçu) :
ça se lit seulement dans Google Ads › Facturation › Promotions.
"""
import datetime, os, sys
from collections import OrderedDict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1 import trouver_pack  # noqa: E402


def main():
    pack = trouver_pack(None)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id

    fin = datetime.date.today()
    debut = fin - datetime.timedelta(days=365)
    rows = cl.search(cid, "SELECT segments.date, metrics.cost_micros FROM customer "
                          f"WHERE segments.date BETWEEN '{debut}' AND '{fin}'")
    jours = sorted((r["segments"]["date"], int(r["metrics"].get("costMicros", 0)) / 1e6) for r in rows)
    jours = [(d, c) for d, c in jours if c > 0]
    print(f"Dépense du compte {cid} · lecture seule · montants hors taxes\n")
    if not jours:
        print("Aucune dépense sur les 12 derniers mois.")
        return
    total = sum(c for _, c in jours)
    print(f"Première dépense : {jours[0][0]}")
    print(f"Dernière dépense : {jours[-1][0]}")
    print(f"Dépense totale   : {total:.2f} €\n")
    mois = OrderedDict()
    for d, c in jours:
        mois[d[:7]] = mois.get(d[:7], 0) + c
    for m, c in mois.items():
        print(f"   {m} : {c:.2f} €")
    j60 = datetime.date.fromisoformat(jours[0][0]) + datetime.timedelta(days=60)
    print(f"\nRepère : 60 jours après la première dépense = {j60} "
          "(la vraie date limite est celle de la page Promotions).")
    print("L'offre elle-même (seuil, date limite, crédit) : Google Ads › Facturation › Promotions.")
    print("\nRien n'a été modifié. Envoie ce texte à Claude.")


if __name__ == "__main__":
    main()
