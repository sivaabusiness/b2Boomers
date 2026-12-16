# -*- coding: utf-8 -*-
"""P1 — Diagnostic de la campagne « Paysagiste Artois ». LECTURE SEULE, rien n'est modifié.

    python3 campagne/p1.py

Compare chaque groupe d'annonces AVANT les nouveaux titres (lancement → 29/11)
et APRÈS (01/12 → aujourd'hui), puis donne les chiffres utiles à la décision suivante
(clics du groupe Clôture, part d'impressions perdue au classement / au budget).
"""
import argparse, datetime, os, sys

NOM = "Paysagiste Artois"
DEBUT, FIN_AVANT, DEBUT_APRES = "2026-11-20", "2026-11-29", "2026-12-01"


def trouver_pack(arg):
    for p in ([arg] if arg else []) + [os.path.join(os.getcwd(), "B2Boomers", "Pack_B2Boomers"),
                                       os.path.expanduser("~/Desktop/B2Boomers/Pack_B2Boomers")]:
        if p and os.path.exists(os.path.join(p, "google-ads-locale", "scripts", "google_ads_client.py")) \
                and os.path.exists(os.path.join(p, "env.local.txt")):
            return p
    sys.exit("STOP : pack introuvable. Indique-le avec --pack CHEMIN")


def groupes(cl, cid, camp_id, d1, d2):
    res = {}
    for r in cl.search(cid, "SELECT ad_group.name, metrics.impressions, metrics.clicks, metrics.cost_micros, "
                            "metrics.conversions FROM ad_group "
                            f"WHERE campaign.id = {camp_id} AND segments.date BETWEEN '{d1}' AND '{d2}'"):
        m = r.get("metrics", {})
        x = res.setdefault(r["adGroup"]["name"], {"impr": 0, "clics": 0, "cout": 0.0, "conv": 0.0})
        x["impr"] += int(m.get("impressions", 0)); x["clics"] += int(m.get("clicks", 0))
        x["cout"] += int(m.get("costMicros", 0)) / 1e6; x["conv"] += float(m.get("conversions", 0))
    return res


def pct(a, b):
    return f"{100 * a / b:5.2f} %" if b else "   —   "


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--pack", default=None)
    pack = trouver_pack(ap.parse_args().pack)
    sys.path.insert(0, os.path.join(pack, "google-ads-locale", "scripts"))
    from google_ads_client import GoogleAdsClient
    cl = GoogleAdsClient(os.path.join(pack, "env.local.txt")); cid = cl.customer_id
    camp = cl.search(cid, f"SELECT campaign.id FROM campaign WHERE campaign.name = '{NOM}' AND campaign.status != 'REMOVED'")
    if len(camp) != 1:
        sys.exit(f"STOP : campagne « {NOM} » introuvable.")
    camp_id = camp[0]["campaign"]["id"]
    auj = datetime.date.today().isoformat()
    print(f"P1 · {NOM} · {auj} · lecture seule")

    av, ap_ = groupes(cl, cid, camp_id, DEBUT, FIN_AVANT), groupes(cl, cid, camp_id, DEBUT_APRES, auj)
    tot = groupes(cl, cid, camp_id, DEBUT, auj)
    print(f"\n{'Groupe':28} {'CTR avant':>10} {'CTR après':>10} {'Impr. après':>11} {'Clics total':>11} {'Coût total':>10} {'Conv.':>5}")
    for g in sorted(set(av) | set(ap_) | set(tot)):
        a, b, t = av.get(g, {}), ap_.get(g, {}), tot.get(g, {})
        print(f"{g[:28]:28} {pct(a.get('clics', 0), a.get('impr', 0)):>10} {pct(b.get('clics', 0), b.get('impr', 0)):>10} "
              f"{b.get('impr', 0):11d} {t.get('clics', 0):11d} {t.get('cout', 0):9.2f}€ {t.get('conv', 0):5.1f}")
    print(f"\n{'Groupe':28} {'CPC moy.':>8} {'Taux conv.':>10} {'Coût/conv.':>10}")
    for g in sorted(tot):
        t = tot[g]
        cpc = t["cout"] / t["clics"] if t["clics"] else 0
        cpa = f"{t['cout'] / t['conv']:.2f} €" if t["conv"] else "—"
        print(f"{g[:28]:28} {cpc:7.2f}€ {pct(t['conv'], t['clics']):>10} {cpa:>10}")
    T = {k: sum(x[k] for x in tot.values()) for k in ("impr", "clics", "cout", "conv")}
    print(f"\nCampagne depuis le lancement : {T['cout']:.2f} € · {T['clics']} clics · CTR {pct(T['clics'], T['impr']).strip()} · "
          f"{T['conv']:.1f} conversions Google · CPC moyen {T['cout'] / T['clics'] if T['clics'] else 0:.2f} €")

    for titre, d1 in (("7 derniers jours", "LAST_7_DAYS"),):
        r = cl.search(cid, "SELECT metrics.search_impression_share, metrics.search_rank_lost_impression_share, "
                           "metrics.search_budget_lost_impression_share, metrics.cost_micros FROM campaign "
                           f"WHERE campaign.id = {camp_id} AND segments.date DURING {d1}")
        if r:
            m = r[0].get("metrics", {})
            f = lambda k: f"{100 * float(m[k]):.2f} %" if k in m else "—"
            print(f"Part d'impressions ({titre}) : {f('searchImpressionShare')} · perdue classement {f('searchRankLostImpressionShare')}"
                  f" · perdue budget {f('searchBudgetLostImpressionShare')} · dépense {int(m.get('costMicros', 0)) / 1e6:.2f} €")
    print(f"\nPlace des annonces (7 derniers jours)\n   {'Groupe':28} part impr. · haut de page · 1re position · perdue classement")
    for r in cl.search(cid, "SELECT ad_group.name, metrics.search_impression_share, metrics.search_top_impression_share, "
                            "metrics.search_absolute_top_impression_share, metrics.search_rank_lost_impression_share FROM ad_group "
                            f"WHERE campaign.id = {camp_id} AND segments.date DURING LAST_7_DAYS"):
        m = r.get("metrics", {})
        f = lambda k: f"{100 * float(m[k]):6.2f} %" if k in m else "   —   "
        print(f"   {r['adGroup']['name'][:28]:28} {f('searchImpressionShare')} · {f('searchTopImpressionShare')} · "
              f"{f('searchAbsoluteTopImpressionShare')} · {f('searchRankLostImpressionShare')}")
    print("\nRien n'a été modifié. Envoie ce texte à Claude.")


if __name__ == "__main__":
    main()
