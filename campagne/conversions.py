# -*- coding: utf-8 -*-
"""P6 (lecture) + seuils pour couper — LECTURE SEULE, rien n'est modifié.

    python3 campagne/conversions.py

1. Les actions de conversion du compte : type, état, principale ou secondaire.
   Règle de Léo : seules les VRAIES demandes comptent (formulaire, appels ≥ 30 s depuis le site
   et depuis les annonces). Un « clic sur le numéro » (CLICK_TO_CALL) doit être SECONDAIRE.
2. Les conversions par groupe ET par action depuis le lancement : d'où viennent les demandes comptées.
3. Par groupe actif : dépensé depuis le 06/12 (réorganisation) et conversions principales,
   face aux seuils pour couper (60 € sans demande ; 1 demande puis 100-150 € sans la 2e ;
   plus de 50 € la demande ; une semaine sans demande).
Envoie le texte affiché à Claude.
"""
import datetime, os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1 import NOM, DEBUT, trouver_pack  # noqa: E402

DEPUIS = "2026-12-06"


def main():
    pack = trouver_pack(None)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id
    auj = datetime.date.today().isoformat()
    print(f"Conversions · {NOM} · {auj} · lecture seule")

    print("\n== 1. Actions de conversion du compte")
    for r in cl.search(cid, "SELECT conversion_action.name, conversion_action.type, conversion_action.status, "
                            "conversion_action.primary_for_goal, conversion_action.counting_type, conversion_action.category "
                            "FROM conversion_action WHERE conversion_action.status != 'REMOVED'"):
        c = r["conversionAction"]
        prim = "PRINCIPALE" if c.get("primaryForGoal") else "secondaire"
        alerte = "  ⚠ clic sur le numéro compté comme demande" if c.get("type") == "CLICK_TO_CALL" and c.get("primaryForGoal") else ""
        print(f"   {c.get('name', '')[:40]:40} {c.get('type', ''):28} {c.get('status', ''):8} {prim:10} {c.get('countingType', '')}{alerte}")

    print(f"\n== 2. Conversions par groupe et par action ({DEBUT} → {auj})")
    for r in cl.search(cid, "SELECT ad_group.name, segments.conversion_action_name, metrics.conversions, metrics.all_conversions "
                            f"FROM ad_group WHERE campaign.name = '{NOM}' AND segments.date BETWEEN '{DEBUT}' AND '{auj}'"):
        m = r.get("metrics", {})
        if float(m.get("allConversions", 0)) == 0:
            continue
        print(f"   {r['adGroup']['name'][:28]:28} {r['segments'].get('conversionActionName', '')[:40]:40} "
              f"comptées {float(m.get('conversions', 0)):4.1f} · toutes {float(m.get('allConversions', 0)):4.1f}")

    print(f"\n== 3. Seuils pour couper (depuis le {DEPUIS[8:]}/{DEPUIS[5:7]})")
    for r in cl.search(cid, "SELECT ad_group.name, ad_group.status, metrics.cost_micros, metrics.clicks, metrics.conversions "
                            f"FROM ad_group WHERE campaign.name = '{NOM}' AND segments.date BETWEEN '{DEPUIS}' AND '{auj}'"):
        m = r.get("metrics", {})
        e = int(m.get("costMicros", 0)) / 1e6; v = float(m.get("conversions", 0)); c = int(m.get("clicks", 0))
        if v == 0:
            verdict = "COUPER (plus de 60 € sans demande)" if e > 60 else "pas encore 60 €"
        else:
            cpa = e / v
            verdict = f"{cpa:.2f} €/demande" + ("  → COUPER (plus de 50 €)" if cpa > 50 else "")
        print(f"   {r['adGroup']['name'][:28]:28} [{r['adGroup']['status']}] {e:7.2f} € · {c} clics · {v:.1f} demande(s) Google · {verdict}")
    print("\nÀ recouper avec les VRAIES demandes (Telegram, /demandes) avant de couper.")
    print("Rien n'a été modifié. Envoie ce texte à Claude.")


if __name__ == "__main__":
    main()
