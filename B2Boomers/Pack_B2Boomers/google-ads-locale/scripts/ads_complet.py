# -*- coding: utf-8 -*-
"""Le compte Google Ads « comme dans l'interface », pour la fiche membre de l'admin (Léo, 08/11/2026).

Appelé par rapport.py (bloc `ads` du rapport quotidien). LECTURE SEULE.
Pour chaque campagne : ciblage géographique, budget, statut de diffusion ;
groupes d'annonces et mots-clés (CPC max, état, estimation 1re page, qualité),
annonces RSA complètes (15 titres, 4 descriptions, épinglages, force),
images et extensions, historique détaillé des modifications (avant → après).
Toutes les métriques sur 3 fenêtres : 7 derniers jours, 30 derniers jours,
depuis le lancement — triables côté admin.

Pack 2.13.0 (version 4) : l'historique complet. Les campagnes supprimées (REMOVED) qui ont
dépensé ou eu des impressions sont gardées, avec leur statut tel quel ; celles qui n'ont
jamais diffusé restent dehors. La série par jour des campagnes part du lancement de la plus
ancienne campagne retenue (800 jours au plus) ; groupes : 92 jours, mots-clés : 30 jours.
Une campagne qui a des chiffres « tout » a toujours ses fenêtres 7j et 30j (des zéros
explicites quand il ne s'est rien passé).

Plafonds (taille du rapport) : 30 campagnes (celles qui tournent d'abord, puis les plus
dépensières), 60 groupes, 400 mots-clés, 60 annonces, 80 assets, 150 modifications.
Garde-fou : au-delà de 600 000 caractères, on rabote les séries (mots-clés, groupes, puis
campagnes ramenées aux 400 derniers jours) et on le note dans `rabote`.
Chaque requête est isolée : un champ refusé par l'API ne fait perdre que sa partie
(clé `erreurs`).
"""
import datetime
import json

VERSION = 4
PLAFONDS = {"campagnes": 30, "groupes": 60, "mots": 400, "annonces": 60, "assets": 80, "modifs": 150,
            "serie_jours": 92, "serie_mots": 40, "serie_mots_jours": 30,
            # (2.13.0) série des campagnes : depuis le lancement, 800 jours au plus ; 400 si le bloc est trop gros
            "serie_camp_jours": 800, "serie_camp_rabot": 400, "taille": 600_000}
# une fenêtre où il ne s'est rien passé : Google ne renvoie aucune ligne, on écrit les zéros
ZERO_CAMP = {"impr": 0, "clics": 0, "cout": 0.0, "conv": 0.0, "cpc": None, "part_rr": None,
             "perdu_classement": None, "perdu_budget": None, "part_haut": None}

METRIQUES = ("metrics.impressions, metrics.clicks, metrics.cost_micros, metrics.average_cpc, "
             "metrics.conversions, metrics.search_impression_share, "
             "metrics.search_rank_lost_impression_share")
METRIQUES_CAMP = METRIQUES + ", metrics.search_budget_lost_impression_share, metrics.search_top_impression_share"


def _micros(v):
    try:
        return round((float(v) if v not in (None, "") else 0.0) / 1_000_000, 4)
    except (TypeError, ValueError):
        return 0.0


def _part(v):
    """Part d'impressions : 0-1, ou None. Google rend 0.0999 pour « < 10 % »."""
    if v in (None, ""):
        return None
    try:
        return round(float(v), 4)
    except (TypeError, ValueError):
        return None


def _metrics(met):
    cout = _micros(met.get("costMicros"))
    clics = int(met.get("clicks", 0) or 0)
    impr = int(met.get("impressions", 0) or 0)
    conv = float(met.get("conversions", 0) or 0)
    m = {"impr": impr, "clics": clics, "cout": round(cout, 2), "conv": round(conv, 2),
         "cpc": round(_micros(met.get("averageCpc")), 2) if clics else None,
         "part_rr": _part(met.get("searchImpressionShare")),
         "perdu_classement": _part(met.get("searchRankLostImpressionShare"))}
    if "searchBudgetLostImpressionShare" in met:
        m["perdu_budget"] = _part(met.get("searchBudgetLostImpressionShare"))
    if "searchTopImpressionShare" in met:
        m["part_haut"] = _part(met.get("searchTopImpressionShare"))
    return m


def _fenetres():
    auj = datetime.date.today()
    hier = auj - datetime.timedelta(days=1)
    return {
        "7j": ((auj - datetime.timedelta(days=7)).isoformat(), hier.isoformat()),
        "30j": ((auj - datetime.timedelta(days=30)).isoformat(), hier.isoformat()),
        "tout": ("2018-01-01", auj.isoformat()),
    }


def _plage(f):
    return f"segments.date BETWEEN '{f[0]}' AND '{f[1]}'"


def _nom_res(res):
    return str(res or "").split("/")[-1]


def collecter(client, cid):
    """Le bloc `ads` du rapport. Ne lève jamais : les erreurs partielles sont dans `erreurs`."""
    erreurs = []
    fen = _fenetres()
    out = {"version": VERSION, "date": datetime.date.today().isoformat(),
           "fenetres": {k: list(v) for k, v in fen.items()},
           "campagnes": [], "groupes": [], "mots_cles": [], "annonces": [], "assets": [], "modifs": [], "erreurs": erreurs,
           "rabote": []}

    def q(sql, quoi):
        try:
            return client.search(cid, sql)
        except Exception as e:  # noqa: BLE001
            erreurs.append(f"{quoi}: {str(e)[:160]}")
            return []

    # ── campagnes (Search seulement : le reste n'a ni mots-clés ni RSA) ──
    camps = {}

    def fiche(r):
        c = r.get("campaign") or {}
        camps[str(c.get("id"))] = {
            "id": str(c.get("id")), "nom": str(c.get("name", ""))[:120], "statut": c.get("status", ""),
            "canal": c.get("advertisingChannelType", ""), "encheres": c.get("biddingStrategyType", ""),
            "budget_jour": round(_micros((r.get("campaignBudget") or {}).get("amountMicros")), 2),
            "lancement": "", "diffusion": "", "raisons": [], "zone": {"lieux": [], "rayons": [], "exclus": []},
            "metrics": {},
        }

    champs_camp = ("SELECT campaign.id, campaign.name, campaign.status, campaign.advertising_channel_type, "
                   "campaign.bidding_strategy_type, campaign_budget.amount_micros FROM campaign ")
    for r in q(champs_camp + "WHERE campaign.status != 'REMOVED'", "campagnes"):
        fiche(r)
    # (2.13.0) ce que chaque campagne a dépensé depuis toujours, supprimées comprises : le tri du plafond, et les
    # campagnes supprimées qui ont diffusé (les seules qu'on garde). Requête à part : refusée, on ne perd que ça.
    cout_tout, supprimees = {}, []
    for r in q("SELECT campaign.id, campaign.status, metrics.impressions, metrics.cost_micros "
               f"FROM campaign WHERE {_plage(fen['tout'])}", "activité des campagnes"):
        c, met = r.get("campaign") or {}, r.get("metrics") or {}
        k, cout, impr = str(c.get("id")), _micros(met.get("costMicros")), int(met.get("impressions", 0) or 0)
        cout_tout[k] = round(cout_tout.get(k, 0.0) + cout, 2)
        if c.get("status") == "REMOVED" and (cout > 0 or impr > 0) and k.isdigit() and k not in supprimees:
            supprimees.append(k)
    for i in range(0, len(supprimees), 200):
        for r in q(champs_camp + "WHERE campaign.status = 'REMOVED' AND campaign.id IN ("
                   + ", ".join(supprimees[i:i + 200]) + ")", "campagnes supprimées"):
            if str((r.get("campaign") or {}).get("id")) in supprimees:
                fiche(r)
    for r in q("SELECT campaign.id, campaign.primary_status, campaign.primary_status_reasons "
               "FROM campaign WHERE campaign.status != 'REMOVED'", "statut de diffusion"):
        c = r.get("campaign") or {}
        k = str(c.get("id"))
        if k in camps:
            camps[k]["diffusion"] = c.get("primaryStatus", "")
            camps[k]["raisons"] = [str(x) for x in (c.get("primaryStatusReasons") or [])][:6]
    # le plafond : celles qui tournent d'abord, puis les plus dépensières depuis le lancement (une campagne arrêtée
    # qui a beaucoup dépensé passe avant une campagne en veille jamais lancée)
    ids = sorted(camps, key=lambda k: (camps[k]["statut"] != "ENABLED", -cout_tout.get(k, 0.0),
                                       camps[k]["nom"]))[:PLAFONDS["campagnes"]]
    camps = {k: camps[k] for k in ids}
    if not camps:
        return out
    dans = "campaign.id IN (" + ", ".join(ids) + ")"

    # métriques des campagnes par fenêtre + date de lancement (1er jour avec impression)
    fen_lues = set()
    for nom_f, f in fen.items():
        avant = len(erreurs)
        for r in q(f"SELECT campaign.id, {METRIQUES_CAMP} FROM campaign WHERE {dans} AND {_plage(f)}", f"campagnes {nom_f}"):
            k = str((r.get("campaign") or {}).get("id"))
            if k in camps:
                camps[k]["metrics"][nom_f] = _metrics(r.get("metrics") or {})
        if len(erreurs) == avant:
            fen_lues.add(nom_f)
    # (2.13.0) une campagne arrêtée n'a aucune ligne sur 7 j / 30 j : des zéros explicites, pas un trou
    # (seulement si la requête de la fenêtre est passée — sinon le trou dit vrai : on ne sait pas)
    for c in camps.values():
        if "tout" in c["metrics"]:
            for nom_f in ("7j", "30j"):
                if nom_f in fen_lues and nom_f not in c["metrics"]:
                    c["metrics"][nom_f] = dict(ZERO_CAMP)
    for r in q("SELECT campaign.id, segments.date, metrics.impressions FROM campaign "
               f"WHERE {dans} AND metrics.impressions > 0 AND {_plage(fen['tout'])} ORDER BY segments.date", "lancement"):
        k = str((r.get("campaign") or {}).get("id"))
        d = (r.get("segments") or {}).get("date", "")
        if k in camps and d and not camps[k]["lancement"]:
            camps[k]["lancement"] = d

    # ── ciblage géographique ──
    geos = []
    for r in q("SELECT campaign.id, campaign_criterion.type, campaign_criterion.negative, "
               "campaign_criterion.location.geo_target_constant, "
               "campaign_criterion.proximity.radius, campaign_criterion.proximity.radius_units, "
               "campaign_criterion.proximity.address.city_name, campaign_criterion.proximity.address.postal_code, "
               "campaign_criterion.proximity.geo_point.latitude_in_micro_degrees, "
               "campaign_criterion.proximity.geo_point.longitude_in_micro_degrees "
               f"FROM campaign_criterion WHERE {dans} AND campaign_criterion.type IN ('LOCATION', 'PROXIMITY')", "ciblage géo"):
        k = str((r.get("campaign") or {}).get("id"))
        cc = r.get("campaignCriterion") or {}
        if k not in camps:
            continue
        if cc.get("type") == "PROXIMITY":
            p = cc.get("proximity") or {}
            adr, pt = p.get("address") or {}, p.get("geoPoint") or {}
            camps[k]["zone"]["rayons"].append({
                "km": round(float(p.get("radius", 0) or 0) * (1.609 if p.get("radiusUnits") == "MILES" else 1), 1),
                "centre": (adr.get("cityName") or adr.get("postalCode") or "")[:60],
                "lat": _micros(pt.get("latitudeInMicroDegrees")) if pt else None,
                "lon": _micros(pt.get("longitudeInMicroDegrees")) if pt else None,
            })
        else:
            res = (cc.get("location") or {}).get("geoTargetConstant")
            if res:
                geos.append((k, res, bool(cc.get("negative"))))
    if geos:
        noms = {}
        uniq = sorted({g[1] for g in geos})
        for i in range(0, len(uniq), 200):
            lot = ", ".join(f"'{x}'" for x in uniq[i:i + 200])
            for r in q("SELECT geo_target_constant.resource_name, geo_target_constant.name, geo_target_constant.canonical_name, "
                       f"geo_target_constant.target_type FROM geo_target_constant WHERE geo_target_constant.resource_name IN ({lot})",
                       "noms des lieux"):
                g = r.get("geoTargetConstant") or {}
                noms[g.get("resourceName")] = {"nom": str(g.get("name", ""))[:60], "type": g.get("targetType", ""),
                                               "canon": str(g.get("canonicalName", ""))[:120]}
        for k, res, neg in geos:
            lieu = dict(noms.get(res) or {"nom": _nom_res(res), "type": "", "canon": ""})
            lieu["id"] = _nom_res(res)
            camps[k]["zone"]["exclus" if neg else "lieux"].append(lieu)
        for c in camps.values():
            c["zone"]["lieux"] = c["zone"]["lieux"][:300]
            c["zone"]["exclus"] = c["zone"]["exclus"][:50]

    # ── groupes d'annonces ──
    groupes = {}
    for r in q("SELECT campaign.id, ad_group.id, ad_group.name, ad_group.status, ad_group.cpc_bid_micros "
               f"FROM ad_group WHERE {dans} AND ad_group.status != 'REMOVED'", "groupes"):
        g = r.get("adGroup") or {}
        groupes[str(g.get("id"))] = {"id": str(g.get("id")), "campagne_id": str((r.get("campaign") or {}).get("id")),
                                     "nom": str(g.get("name", ""))[:120], "statut": g.get("status", ""),
                                     "cpc_defaut": round(_micros(g.get("cpcBidMicros")), 2), "metrics": {}}
    for nom_f, f in fen.items():
        for r in q(f"SELECT ad_group.id, {METRIQUES} FROM ad_group WHERE {dans} AND ad_group.status != 'REMOVED' AND {_plage(f)}",
                   f"groupes {nom_f}"):
            k = str((r.get("adGroup") or {}).get("id"))
            if k in groupes:
                groupes[k]["metrics"][nom_f] = _metrics(r.get("metrics") or {})
    gl = sorted(groupes.values(), key=lambda g: -(g["metrics"].get("tout") or {}).get("cout", 0))[:PLAFONDS["groupes"]]
    groupes = {g["id"]: g for g in gl}

    # ── mots-clés : réglages (sans période) puis métriques par fenêtre ──
    mots = {}
    base = ("SELECT ad_group.id, ad_group_criterion.criterion_id, ad_group_criterion.keyword.text, "
            "ad_group_criterion.keyword.match_type, ad_group_criterion.status, ad_group_criterion.system_serving_status, "
            "ad_group_criterion.approval_status, ad_group_criterion.cpc_bid_micros, ad_group_criterion.effective_cpc_bid_micros, "
            "ad_group_criterion.quality_info.quality_score{extra} "
            f"FROM keyword_view WHERE {dans} AND ad_group_criterion.status != 'REMOVED'")
    rows = q(base.format(extra=", ad_group_criterion.position_estimates.first_page_cpc_micros, "
                               "ad_group_criterion.position_estimates.top_of_page_cpc_micros"), "mots-clés (avec estimations)")
    if not rows:
        rows = q(base.format(extra=""), "mots-clés")
    for r in rows:
        c = r.get("adGroupCriterion") or {}
        kw, est = c.get("keyword") or {}, c.get("positionEstimates") or {}
        gid = str((r.get("adGroup") or {}).get("id"))
        cle = gid + ":" + str(c.get("criterionId"))
        mots[cle] = {"id": str(c.get("criterionId")), "groupe_id": gid, "mot": str(kw.get("text", ""))[:80],
                     "corresp": kw.get("matchType", ""), "statut": c.get("status", ""),
                     "diffusion": c.get("systemServingStatus", ""), "approbation": c.get("approvalStatus", ""),
                     "cpc_max": round(_micros(c.get("cpcBidMicros")), 2) or None,
                     "cpc_effectif": round(_micros(c.get("effectiveCpcBidMicros")), 2) or None,
                     "qs": (c.get("qualityInfo") or {}).get("qualityScore"),
                     "premiere_page": round(_micros(est.get("firstPageCpcMicros")), 2) or None,
                     "haut_page": round(_micros(est.get("topOfPageCpcMicros")), 2) or None, "metrics": {}}
    for nom_f, f in fen.items():
        for r in q(f"SELECT ad_group.id, ad_group_criterion.criterion_id, {METRIQUES} FROM keyword_view "
                   f"WHERE {dans} AND ad_group_criterion.status != 'REMOVED' AND {_plage(f)}", f"mots-clés {nom_f}"):
            c = r.get("adGroupCriterion") or {}
            cle = str((r.get("adGroup") or {}).get("id")) + ":" + str(c.get("criterionId"))
            if cle in mots:
                mots[cle]["metrics"][nom_f] = _metrics(r.get("metrics") or {})
    ml = sorted(mots.values(), key=lambda m: (-(m["metrics"].get("tout") or {}).get("cout", 0),
                                              -(m["metrics"].get("tout") or {}).get("impr", 0)))[:PLAFONDS["mots"]]

    # ── annonces RSA complètes ──
    annonces = {}
    for r in q("SELECT ad_group.id, ad_group_ad.ad.id, ad_group_ad.ad.type, ad_group_ad.status, ad_group_ad.ad_strength, "
               "ad_group_ad.policy_summary.approval_status, ad_group_ad.policy_summary.review_status, "
               "ad_group_ad.ad.final_urls, ad_group_ad.ad.responsive_search_ad.headlines, "
               "ad_group_ad.ad.responsive_search_ad.descriptions, ad_group_ad.ad.responsive_search_ad.path1, "
               "ad_group_ad.ad.responsive_search_ad.path2 "
               f"FROM ad_group_ad WHERE {dans} AND ad_group_ad.status != 'REMOVED'", "annonces"):
        aga = r.get("adGroupAd") or {}
        ad = aga.get("ad") or {}
        rsa = ad.get("responsiveSearchAd") or {}
        pol = aga.get("policySummary") or {}
        aid = str(ad.get("id"))
        if ad.get("type") and ad.get("type") != "RESPONSIVE_SEARCH_AD":
            continue  # Shopping, Display… : pas de titres à lire, hors sujet pour la fiche
        annonces[aid] = {
            "id": aid, "groupe_id": str((r.get("adGroup") or {}).get("id")), "statut": aga.get("status", ""),
            "force": aga.get("adStrength", ""), "approbation": pol.get("approvalStatus", ""), "examen": pol.get("reviewStatus", ""),
            "url": str((ad.get("finalUrls") or [""])[0])[:200],
            "chemins": [str(rsa.get("path1", ""))[:15], str(rsa.get("path2", ""))[:15]],
            "titres": [[str(h.get("text", ""))[:60], str(h.get("pinnedField", "") or "").replace("HEADLINE_", "")]
                       for h in (rsa.get("headlines") or [])][:15],
            "descriptions": [[str(d.get("text", ""))[:100], str(d.get("pinnedField", "") or "").replace("DESCRIPTION_", "")]
                             for d in (rsa.get("descriptions") or [])][:4],
            "metrics": {},
        }
    for nom_f, f in fen.items():
        for r in q(f"SELECT ad_group_ad.ad.id, metrics.impressions, metrics.clicks, metrics.cost_micros, metrics.average_cpc, "
                   f"metrics.conversions FROM ad_group_ad WHERE {dans} AND ad_group_ad.status != 'REMOVED' AND {_plage(f)}",
                   f"annonces {nom_f}"):
            aid = str(((r.get("adGroupAd") or {}).get("ad") or {}).get("id"))
            if aid in annonces:
                annonces[aid]["metrics"][nom_f] = _metrics(r.get("metrics") or {})
    al = sorted(annonces.values(), key=lambda a: -(a["metrics"].get("tout") or {}).get("impr", 0))[:PLAFONDS["annonces"]]

    # ── assets : images et extensions, au niveau campagne et groupe ──
    assets = []
    for table, niveau in (("campaign_asset", "campagne"), ("ad_group_asset", "groupe")):
        porteur = "campaign.id" if niveau == "campagne" else "campaign.id, ad_group.id"  # campaign.id obligatoire (filtre)
        for r in q(f"SELECT {porteur}, {table}.field_type, {table}.status, asset.id, asset.type, asset.name, "
                   "asset.image_asset.full_size.url, asset.image_asset.full_size.width_pixels, "
                   "asset.image_asset.full_size.height_pixels, asset.sitelink_asset.link_text, asset.callout_asset.callout_text "
                   f"FROM {table} WHERE {dans} AND {table}.status != 'REMOVED'", f"assets {niveau}"):
            a = r.get("asset") or {}
            lien = (r.get("campaignAsset") if niveau == "campagne" else r.get("adGroupAsset")) or {}
            img = ((a.get("imageAsset") or {}).get("fullSize") or {})
            texte = (a.get("sitelinkAsset") or {}).get("linkText") or (a.get("calloutAsset") or {}).get("calloutText") or a.get("name", "")
            assets.append({
                "niveau": niveau,
                "porteur_id": str(((r.get("campaign") if niveau == "campagne" else r.get("adGroup")) or {}).get("id")),
                "champ": lien.get("fieldType", ""), "statut": lien.get("status", ""), "type": a.get("type", ""),
                "texte": str(texte or "")[:80], "url": str(img.get("url", ""))[:300] if img else "",
                "taille": f"{img.get('widthPixels', '')}×{img.get('heightPixels', '')}" if img and img.get("widthPixels") else "",
            })
    assets.sort(key=lambda x: (x["champ"] != "AD_IMAGE", x["niveau"], x["champ"]))
    assets = assets[:PLAFONDS["assets"]]

    # ── historique détaillé des modifications (Google garde 30 jours) ──
    modifs = []
    d28 = (datetime.date.today() - datetime.timedelta(days=28)).isoformat()
    demain = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    # Google exige une plage bornée des deux côtés (≤ 30 jours), sinon : « infinite range »
    for r in q("SELECT change_event.change_date_time, change_event.change_resource_type, change_event.client_type, "
               "change_event.changed_fields, change_event.resource_change_operation, change_event.campaign, "
               "change_event.ad_group, change_event.old_resource, change_event.new_resource "
               f"FROM change_event WHERE change_event.change_date_time >= '{d28} 00:00:00' "
               f"AND change_event.change_date_time <= '{demain} 00:00:00' "
               f"ORDER BY change_event.change_date_time DESC LIMIT {PLAFONDS['modifs']}", "historique"):
        e = r.get("changeEvent") or {}
        champs = e.get("changedFields", "")
        if isinstance(champs, dict):
            champs = champs.get("paths", [])
        elif isinstance(champs, str):
            champs = [x for x in champs.split(",") if x]
        details = []
        for chemin in list(champs)[:8]:
            if chemin.split(".")[-1] in ("id", "resource_name", "resourceName"):
                continue  # toujours présents sur une création : aucun intérêt pour Léo
            av, ap = _val(e.get("oldResource"), chemin), _val(e.get("newResource"), chemin)
            if av != ap:
                details.append([chemin[-60:], av, ap])
            if len(details) >= 6:
                break
        cible, valeurs = _cible(e)
        modifs.append({
            "quand": str(e.get("changeDateTime", ""))[:19], "type": e.get("changeResourceType", ""),
            "outil": e.get("clientType", ""), "operation": e.get("resourceChangeOperation", ""),
            "campagne_id": _nom_res(e.get("campaign")), "groupe_id": _nom_res(e.get("adGroup")),
            "champs": ",".join(list(champs)[:12])[:300], "details": details, "cible": cible, "valeurs": valeurs,
        })

    # ── les séries jour par jour : campagnes (depuis le lancement, 800 j au plus), groupes (92 j),
    #    les 40 mots-clés les plus chers (30 j) ──
    # format compact : [date, impressions, clics, coût, conversions] — les courbes de la fiche admin
    series = {"campagnes": {}, "groupes": {}, "mots_cles": {}}
    auj = datetime.date.today()
    j92 = _plage(((auj - datetime.timedelta(days=PLAFONDS["serie_jours"])).isoformat(), fen["tout"][1]))
    # (2.13.0) la série des campagnes part du 1er jour d'impression de la plus ancienne campagne retenue
    # (lancement inconnu : on reste sur 92 jours)
    lancements = [c["lancement"] for c in camps.values() if c["lancement"]]
    plancher = (auj - datetime.timedelta(days=PLAFONDS["serie_camp_jours"])).isoformat()
    debut = max(min(lancements), plancher) if lancements else (auj - datetime.timedelta(days=PLAFONDS["serie_jours"])).isoformat()
    j_camp = _plage((debut, fen["tout"][1]))
    for r in q("SELECT campaign.id, segments.date, metrics.impressions, metrics.clicks, metrics.cost_micros, metrics.conversions "
               f"FROM campaign WHERE {dans} AND {j_camp} ORDER BY segments.date", "série campagnes"):
        k = str((r.get("campaign") or {}).get("id"))
        if k in camps:
            series["campagnes"].setdefault(k, []).append(_ligne_jour(r))
    if groupes:
        for r in q("SELECT ad_group.id, segments.date, metrics.impressions, metrics.clicks, metrics.cost_micros, metrics.conversions "
                   f"FROM ad_group WHERE {dans} AND ad_group.status != 'REMOVED' AND {j92} ORDER BY segments.date", "série groupes"):
            k = str((r.get("adGroup") or {}).get("id"))
            if k in groupes:
                series["groupes"].setdefault(k, []).append(_ligne_jour(r))
    tops = sorted(ml, key=lambda m: -(m["metrics"].get("30j") or {}).get("cout", 0))[:PLAFONDS["serie_mots"]]
    tops = [m for m in tops if (m["metrics"].get("30j") or {}).get("impr", 0) > 0]
    if tops:
        ids_k = ", ".join(m["id"] for m in tops)
        j30 = _plage(((datetime.date.today() - datetime.timedelta(days=PLAFONDS["serie_mots_jours"])).isoformat(), fen["tout"][1]))
        for r in q("SELECT ad_group.id, ad_group_criterion.criterion_id, segments.date, metrics.impressions, metrics.clicks, "
                   f"metrics.cost_micros, metrics.conversions FROM keyword_view WHERE {dans} AND ad_group_criterion.criterion_id IN ({ids_k}) "
                   f"AND {j30} ORDER BY segments.date", "série mots-clés"):
            cle = str((r.get("adGroup") or {}).get("id")) + ":" + str((r.get("adGroupCriterion") or {}).get("criterionId"))
            series["mots_cles"].setdefault(cle, []).append(_ligne_jour(r))

    out.update({"campagnes": list(camps.values()), "groupes": list(groupes.values()), "mots_cles": ml,
                "annonces": al, "assets": assets, "modifs": modifs, "series": series})
    _raboter(out)
    return out


def _taille(out):
    """La taille du bloc comme le serveur la mesure (JSON serré, accents tels quels)."""
    return len(json.dumps(out, ensure_ascii=False, separators=(",", ":")))


def _raboter(out, limite=None, aujourd_hui=None):
    """Garde-fou de taille : un rapport refusé par l'espace empêcherait le pack de se mettre à jour.
    Au-delà de la limite on enlève, dans l'ordre : les séries des mots-clés, celles des groupes, puis les jours
    les plus anciens des séries de campagnes (400 derniers jours, puis 200, puis 92). Noté dans `rabote`."""
    limite = limite or PLAFONDS["taille"]
    series = out.get("series")
    if not isinstance(series, dict) or _taille(out) <= limite:
        return out
    notes = out.setdefault("rabote", [])
    for cle, nom in (("mots_cles", "mots-clés"), ("groupes", "groupes")):
        if series.get(cle):
            series[cle] = {}
            notes.append(f"séries des {nom} retirées (rapport trop gros)")
            if _taille(out) <= limite:
                return out
    auj = aujourd_hui or datetime.date.today()
    for jours in (PLAFONDS["serie_camp_rabot"], 200, PLAFONDS["serie_jours"]):
        depuis = (auj - datetime.timedelta(days=jours)).isoformat()
        avant = sum(len(s) for s in series.get("campagnes", {}).values())
        series["campagnes"] = {k: [j for j in s if str(j[0]) >= depuis] for k, s in series.get("campagnes", {}).items()}
        if sum(len(s) for s in series["campagnes"].values()) < avant:
            notes.append(f"séries des campagnes ramenées aux {jours} derniers jours (rapport trop gros)")
        if _taille(out) <= limite:
            break
    return out


def _ligne_jour(r):
    met = r.get("metrics") or {}
    return [(r.get("segments") or {}).get("date", ""), int(met.get("impressions", 0) or 0), int(met.get("clicks", 0) or 0),
            round(_micros(met.get("costMicros")), 2), round(float(met.get("conversions", 0) or 0), 2)]


def _cible(e):
    """Ce qui a été touché, en clair : le mot-clé, le lieu, le 1er titre de l'annonce, l'asset… + ses valeurs clés."""
    res = e.get("newResource") if isinstance(e.get("newResource"), dict) and e.get("newResource") else e.get("oldResource")
    if not isinstance(res, dict) or not res:
        return "", {}
    typ, corps = next(iter(res.items()))
    corps = corps if isinstance(corps, dict) else {}
    val = {}
    def eur(k):
        v = corps.get(k)
        return f"{int(v) / 1_000_000:.2f} €" if v not in (None, "") and str(v).lstrip("-").isdigit() else None
    if typ == "adGroupCriterion":
        kw = corps.get("keyword") or {}
        if kw:
            cible = f"mot-clé « {kw.get('text', '')} » ({str(kw.get('matchType', '')).lower()})"
        else:
            cible = "critère de groupe (" + ", ".join(k for k in corps if k not in ("resourceName", "criterionId", "adGroup", "status")) [:60] + ")"
        for k in ("cpcBidMicros", "status", "negative"):
            if k in corps:
                val[k] = eur(k) if k.endswith("Micros") else corps[k]
    elif typ == "campaignCriterion":
        if corps.get("location"):
            cible = "lieu ciblé " + str((corps.get("location") or {}).get("geoTargetConstant", "")).split("/")[-1]
        elif corps.get("proximity"):
            p = corps["proximity"]
            cible = f"rayon de {p.get('radius', '?')} {str(p.get('radiusUnits', '')).lower()}"
        elif corps.get("keyword"):
            cible = f"mot-clé négatif de campagne « {(corps.get('keyword') or {}).get('text', '')} »"
        else:
            cible = "critère de campagne (" + ", ".join(k for k in corps if k not in ("resourceName", "criterionId", "campaign", "negative", "type"))[:60] + ")"
        for k in ("bidModifier", "negative", "status"):
            if k in corps:
                val[k] = corps[k]
    elif typ == "adGroupAd":
        rsa = ((corps.get("ad") or {}).get("responsiveSearchAd") or {})
        t = (rsa.get("headlines") or [{}])[0].get("text", "")
        cible = f"annonce « {t} »" if t else "annonce"
        if "status" in corps:
            val["status"] = corps["status"]
    elif typ == "adGroup":
        cible = f"groupe « {corps.get('name', '')} »" if corps.get("name") else "groupe d'annonces"
        for k in ("cpcBidMicros", "status", "name"):
            if k in corps:
                val[k] = eur(k) if k.endswith("Micros") else corps[k]
    elif typ == "campaign":
        cible = f"campagne « {corps.get('name', '')} »" if corps.get("name") else "campagne"
        for k in ("status", "name"):
            if k in corps:
                val[k] = corps[k]
        if (corps.get("networkSettings") or {}):
            val["reseaux"] = ",".join(k for k, v in corps["networkSettings"].items() if v)
    elif typ == "campaignBudget":
        cible = "budget quotidien"
        if "amountMicros" in corps:
            val["amountMicros"] = eur("amountMicros")
    elif typ == "asset":
        t = corps.get("type", "")
        texte = ((corps.get("calloutAsset") or {}).get("calloutText") or (corps.get("sitelinkAsset") or {}).get("linkText")
                 or (corps.get("textAsset") or {}).get("text") or corps.get("name") or "")
        cible = f"asset {str(t).lower().replace('_', ' ')}" + (f" « {texte} »" if texte else "")
    elif typ in ("campaignAsset", "adGroupAsset"):
        cible = f"extension {str(corps.get('fieldType', '')).lower().replace('_', ' ')}"
        if "status" in corps:
            val["status"] = corps["status"]
    elif typ == "adGroupBidModifier":
        dev = (corps.get("device") or {}).get("type", "")
        cible = "ajustement d'enchère " + (str(dev).lower() if dev else "")
        if "bidModifier" in corps:
            val["bidModifier"] = corps["bidModifier"]
    else:
        cible = str(typ)
    return str(cible)[:120], {k: (str(v)[:60] if v is not None else "") for k, v in val.items()}


def _val(ressource, chemin):
    """La valeur d'un champ dans old_resource / new_resource (ex. 'ad_group_criterion.cpc_bid_micros'), lisible."""
    if not isinstance(ressource, dict):
        return ""
    # old_resource = {"adGroupCriterion": {...}} : on saute le 1er niveau (le type), puis camelCase
    parties = chemin.split(".")
    noeud = ressource
    if len(ressource) == 1:
        noeud = list(ressource.values())[0]
        parties = parties[1:] if len(parties) > 1 else parties
    for p in parties:
        if not isinstance(noeud, dict):
            return ""
        camel = "".join(w.capitalize() if i else w for i, w in enumerate(p.split("_")))
        noeud = noeud.get(camel, noeud.get(p))
        if noeud is None:
            return ""
    if isinstance(noeud, (dict, list)):
        s = json.dumps(noeud, ensure_ascii=False)
    else:
        s = str(noeud)
    if chemin.endswith("_micros") and s.lstrip("-").isdigit():
        s = f"{int(s) / 1_000_000:.2f} €"
    return s[:80]
