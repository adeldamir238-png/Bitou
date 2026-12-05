# vetements_bitou.py — Garde-Robe 4 Saisons, Planning 4 Semaines, Machine 7kg (7 jours) & Algorithme Brevet

COULEURS = {
    "rouge": "🔴 Rouge",
    "noir": "⚫ Noir",
    "bleu": "🔵 Bleu",
    "jaune": "🟡 Jaune",
    "vert": "🟢 Vert",
}

CATEGORIES = {
    "C": {"nom": "Cat. C (Standard)", "mult_prix": 1.0, "pop_jour": 0.0, "etude_jour": 0.0, "brevet_max": 0.0,  "opp_bonus": 0.0},
    "B": {"nom": "Cat. B (Marque)",   "mult_prix": 2.8, "pop_jour": 1.5, "etude_jour": 0.5, "brevet_max": 5.0,  "opp_bonus": 0.15},
    "A": {"nom": "Cat. A (Luxe)",     "mult_prix": 6.5, "pop_jour": 3.5, "etude_jour": 1.5, "brevet_max": 12.0, "opp_bonus": 0.30},
}

# Poids exacts (kg) classés du plus lourd au plus léger pour le tambour de 7.0 kg
TYPES_VETEMENTS = {
    "parka":      {"nom": "Parka",          "slot": "manteau",    "poids": 1.80, "saisons": ("Automne", "Hiver"),                     "prix_base": 65.0},
    "costard":    {"nom": "Costard",        "slot": "bas",        "poids": 1.40, "saisons": ("Printemps", "Été", "Automne", "Hiver"), "prix_base": 85.0},
    "survet":     {"nom": "Survêtement",    "slot": "bas",        "poids": 0.95, "saisons": ("Printemps", "Automne", "Hiver"),        "prix_base": 38.0},
    "pull_roule": {"nom": "Pull col roulé", "slot": "haut",       "poids": 0.75, "saisons": ("Automne", "Hiver"),                     "prix_base": 35.0},
    "pull_rond":  {"nom": "Pull col rond",  "slot": "haut",       "poids": 0.65, "saisons": ("Automne", "Hiver", "Printemps"),        "prix_base": 30.0},
    "baskets":    {"nom": "Baskets",        "slot": "chaussures", "poids": 0.60, "saisons": ("Printemps", "Été", "Automne", "Hiver"), "prix_base": 45.0},
    "mocassins":  {"nom": "Mocassins",      "slot": "chaussures", "poids": 0.55, "saisons": ("Printemps", "Été", "Automne"),          "prix_base": 55.0},
    "pantalon":   {"nom": "Pantalon",       "slot": "bas",        "poids": 0.55, "saisons": ("Printemps", "Été", "Automne", "Hiver"), "prix_base": 32.0},
    "chemise":    {"nom": "Chemise",        "slot": "haut",       "poids": 0.30, "saisons": ("Printemps", "Été", "Automne"),          "prix_base": 28.0},
    "tshirt":     {"nom": "T-shirt",        "slot": "haut",       "poids": 0.20, "saisons": ("Printemps", "Été"),                     "prix_base": 15.0},
    "gants":      {"nom": "Gants",          "slot": "mains",      "poids": 0.18, "saisons": ("Hiver",),                               "prix_base": 16.0},
    "bonnet":     {"nom": "Bonnet",         "slot": "tete",       "poids": 0.15, "saisons": ("Automne", "Hiver"),                     "prix_base": 14.0},
    "chaussette": {"nom": "Chaussettes",    "slot": "chaussette", "poids": 0.10, "saisons": ("Printemps", "Été", "Automne", "Hiver"), "prix_base": 6.0},
    "slip":       {"nom": "Slip",           "slot": "slip",       "poids": 0.08, "saisons": ("Printemps", "Été", "Automne", "Hiver"), "prix_base": 8.0},
}

CIBLE_PIECES_SAISON = {"Hiver": 7, "Automne": 6, "Printemps": 5, "Été": 4}
SLOTS = ("slip", "chaussette", "haut", "bas", "chaussures", "manteau", "tete", "mains")
BASES_OBLIGATOIRES = ("slip", "chaussette", "haut", "bas", "chaussures")
CAPACITE_TAMBOUR_KG = 7.0
DUREE_LAVAGE_JOURS = 7

CATALOGUE_VETEMENTS = {}
for cat_id, cat_info in CATEGORIES.items():
    for t_id, t_info in TYPES_VETEMENTS.items():
        for c_id, c_nom in COULEURS.items():
            vid = f"{t_id}_{c_id}_{cat_id}"
            CATALOGUE_VETEMENTS[vid] = {
                "id": vid,
                "type": t_id,
                "couleur": c_id,
                "categorie": cat_id,
                "nom": f"{t_info['nom']} {c_nom} [{cat_id}]",
                "slot": t_info["slot"],
                "poids": t_info["poids"],
                "saisons": t_info["saisons"],
                "prix": round(t_info["prix_base"] * cat_info["mult_prix"], 0),
            }


def init_vetements(p):
    if not hasattr(p, "garde_robe"):
        p.garde_robe = {
            "slip_bleu_C": {"ports": 0, "sale": False, "en_lavage": 0},
            "chaussette_noir_C": {"ports": 0, "sale": False, "en_lavage": 0},
            "tshirt_bleu_C": {"ports": 0, "sale": False, "en_lavage": 0},
            "pull_rond_noir_C": {"ports": 0, "sale": False, "en_lavage": 0},
            "pantalon_noir_C": {"ports": 0, "sale": False, "en_lavage": 0},
            "baskets_bleu_C": {"ports": 0, "sale": False, "en_lavage": 0},
            "parka_noir_C": {"ports": 0, "sale": False, "en_lavage": 0},
        }
    for st in p.garde_robe.values():
        st.setdefault("en_lavage", 0)

    if not hasattr(p, "tenue_portee"):
        p.tenue_portee = {s: None for s in SLOTS}
        p.tenue_portee["slip"] = "slip_bleu_C"
        p.tenue_portee["chaussette"] = "chaussette_noir_C"
        p.tenue_portee["haut"] = "pull_rond_noir_C"
        p.tenue_portee["bas"] = "pantalon_noir_C"
        p.tenue_portee["chaussures"] = "baskets_bleu_C"

    # Planning 4 semaines d'avance (index 0 = semaine en cours, 1..3 = semaines suivantes)
    if not hasattr(p, "planning_tenues"):
        p.planning_tenues = [
            {"tenue": dict(p.tenue_portee), "valide": True},
            {"tenue": {s: None for s in SLOTS}, "valide": False},
            {"tenue": {s: None for s in SLOTS}, "valide": False},
            {"tenue": {s: None for s in SLOTS}, "valide": False},
        ]

    # Tambour de la machine à laver (liste d'IDs sélectionnés avant lancement)
    if not hasattr(p, "tambour_selection"):
        p.tambour_selection = []

    # Historique annuel pour le calcul du Brevet (54 semaines)
    if not hasattr(p, "histo_vetements"):
        p.histo_vetements = {"propres_C": 0, "propres_B": 0, "propres_A": 0, "sales": 0, "manquants": 0}
    if not hasattr(p, "_derniere_tenue_sig"):
        p._derniere_tenue_sig = ""


def poids_tambour(p):
    init_vetements(p)
    return round(sum(CATALOGUE_VETEMENTS[vid]["poids"] for vid in p.tambour_selection if vid in CATALOGUE_VETEMENTS), 2)


def toggle_tambour(bitou, vid):
    """Ajoute ou retire un vêtement sale dans le tambour (max 7.0 kg)."""
    p = bitou.vie.p
    init_vetements(p)
    if vid in p.tambour_selection:
        p.tambour_selection.remove(vid)
        return {"ok": True}
    if vid not in p.garde_robe:
        return {"erreur": "Vêtement inconnu !"}
    st = p.garde_robe[vid]
    if st.get("en_lavage", 0) > 0:
        return {"erreur": f"Déjà en cours de lavage (prêt dans {st['en_lavage']}j) !"}
    if not st["sale"] and st["ports"] == 0:
        return {"erreur": "Ce vêtement est déjà propre (0/7 ports) !"}

    nouveau_poids = poids_tambour(p) + CATALOGUE_VETEMENTS[vid]["poids"]
    if nouveau_poids > CAPACITE_TAMBOUR_KG:
        return {"erreur": f"Surcharge tambour ({nouveau_poids:.2f} kg > 7.00 kg max) ! Lance cette machine et lave le reste la semaine prochaine."}

    p.tambour_selection.append(vid)
    return {"ok": True}


def lancer_machine_laver(bitou):
    """Démarre un cycle de 7 jours (1 semaine) pour les vêtements chargés dans le tambour."""
    p = bitou.vie.p
    init_vetements(p)
    if not p.tambour_selection:
        return {"erreur": "Le tambour est vide ! Sélectionne d'abord tes vêtements sales (max 7 kg)."}
    if any(st.get("en_lavage", 0) > 0 for st in p.garde_robe.values()):
        return {"erreur": "Une machine est déjà en cours cette semaine ! Attends la fin du cycle de 7 jours."}
    if p.inventaire.get("lessive", 0) <= 0:
        return {"erreur": "Plus de lessive ! Achète un bidon au Petit Shop."}

    p.inventaire["lessive"] -= 1
    if p.inventaire["lessive"] <= 0:
        del p.inventaire["lessive"]

    nb = len(p.tambour_selection)
    kg = poids_tambour(p)
    for vid in p.tambour_selection:
        if vid in p.garde_robe:
            p.garde_robe[vid]["en_lavage"] = DUREE_LAVAGE_JOURS
            # Si le joueur portait ce vêtement, il est retiré pendant le lavage
            for s, cur in p.tenue_portee.items():
                if cur == vid:
                    p.tenue_portee[s] = None
    p.tambour_selection = []
    bitou.vie.dernier_message = f"🫧 Machine lancée ({nb} pièces · {kg:.2f}/7 kg) ! Prête dans 7 jours (1 semaine)."
    return {"ok": True}


def planifier_semaine_tenue(bitou, sem_idx, vid=None, slot_retirer=None, valider=False):
    """Permet de préparer l'agenda vestimentaire 4 semaines à l'avance et valider semaine par semaine."""
    p = bitou.vie.p
    init_vetements(p)
    if not (0 <= sem_idx < 4):
        return {"erreur": "Semaine invalide (0 à 3)."}
    plan = p.planning_tenues[sem_idx]

    if vid:
        if vid not in p.garde_robe:
            return {"erreur": "Vêtement non possédé !"}
        item = CATALOGUE_VETEMENTS[vid]
        plan["tenue"][item["slot"]] = vid
        if sem_idx == 0:
            return equiper_vetement(bitou, vid)
    if slot_retirer and slot_retirer in plan["tenue"]:
        plan["tenue"][slot_retirer] = None
        if sem_idx == 0:
            p.tenue_portee[slot_retirer] = None
    if valider:
        plan["valide"] = True
        if sem_idx == 0:
            for s, v in plan["tenue"].items():
                if v and v in p.garde_robe and p.garde_robe[v].get("en_lavage", 0) == 0:
                    p.tenue_portee[s] = v
        bitou.vie.dernier_message = f"📅 Tenue de la Semaine +{sem_idx + 1} validée dans l'agenda du dressing !"
    return {"ok": True}


def acheter_vetement(bitou, vid):
    p = bitou.vie.p
    init_vetements(p)
    item = CATALOGUE_VETEMENTS.get(vid)
    if not item:
        return {"erreur": "Vêtement introuvable !"}
    if vid in p.garde_robe:
        return {"erreur": "Tu possèdes déjà ce vêtement dans ton meuble !"}
    prix = float(item["prix"])
    if float(bitou.solde_usd) < prix:
        return {"erreur": f"Solde insuffisant ({prix:.0f} $ requis) !"}

    bitou.solde_usd = round(float(bitou.solde_usd) - prix, 2)
    p.s["argent"] = float(bitou.solde_usd)
    p.garde_robe[vid] = {"ports": 0, "sale": False, "en_lavage": 0}
    bitou.vie.dernier_message = f"🛍️ Acheté : {item['nom']} ({prix:.0f} $)"
    return {"ok": True}

def calcul_bonus_brevet_annuel(p):
    init_vetements(p)
    h = getattr(p, "histo_vetements", {"propres_C": 0, "propres_B": 0, "propres_A": 0, "sales": 0, "manquants": 0})
    propres = h["propres_C"] + h["propres_B"] + h["propres_A"]
    total = propres + h["sales"] + h["manquants"]
    if total == 0:
        return {"delta": 0.0, "taux_propre": 100, "verdict": "Neutre (début d'année)"}
    ratio = propres / total
    taux_pct = round(ratio * 100)
    if ratio < 0.50:
        part_absent = h["manquants"] / max(1, h["sales"] + h["manquants"])
        malus = round(-5.0 - 15.0 * part_absent * (1.0 - ratio * 2), 1)
        return {"delta": max(-20.0, malus), "taux_propre": taux_pct, "verdict": f"Malus tenue ({malus:+.1f} pts Brevet)"}
    score_cat = (h["propres_B"] * 5.0 + h["propres_A"] * 12.0) / max(1, propres)
    bonus = round(score_cat * min(1.0, (ratio - 0.50) * 2.0), 1)
    verdict = "Neutre Cat. C (0 pt)" if bonus == 0 else f"Bonus Prestige ({bonus:+.1f} pts Brevet)"
    return {"delta": bonus, "taux_propre": taux_pct, "verdict": verdict}
def cloture_jour_vetements(p, saison, jour):
    """Avance le lavage (7j), applique la rotation hebdo du planning 4 sem., et enregistre les scores."""
    init_vetements(p)
    notes = []

    prets = []
    for vid, st in p.garde_robe.items():
        if st.get("en_lavage", 0) > 0:
            st["en_lavage"] -= 1
            if st["en_lavage"] == 0:
                st["ports"] = 0
                st["sale"] = False
                prets.append(CATALOGUE_VETEMENTS[vid]["nom"])
    if prets:
        notes.append(f"🧺 Lessive terminée : {', '.join(prets)}")

    if jour % 7 == 1 and jour > 1 and hasattr(p, "planning_tenues") and len(p.planning_tenues) > 1:
        p.planning_tenues.pop(0)
        p.planning_tenues.append({"tenue": {s: None for s in SLOTS}, "valide": False})
        if p.planning_tenues[0]["valide"]:
            for s, vid in p.planning_tenues[0]["tenue"].items():
                if vid and vid in p.garde_robe and p.garde_robe[vid].get("en_lavage", 0) == 0 and not p.garde_robe[vid]["sale"]:
                    p.tenue_portee[s] = vid

    cible = CIBLE_PIECES_SAISON.get(saison, 5)
    portees = [vid for vid in p.tenue_portee.values() if vid and vid in p.garde_robe]
    for vid in portees:
        st = p.garde_robe[vid]
        cat = CATALOGUE_VETEMENTS[vid]["categorie"]
        if st["sale"] or st["ports"] >= 7:
            p.histo_vetements["sales"] += 1
        else:
            p.histo_vetements[f"propres_{cat}"] += 1
    if len(portees) < cible:
        p.histo_vetements["manquants"] += (cible - len(portees))

    manquants_base = [b for b in BASES_OBLIGATOIRES if not p.tenue_portee.get(b)]
    sales_jour = [vid for vid in portees if p.garde_robe[vid]["sale"] or p.garde_robe[vid]["ports"] >= 7]
    if manquants_base:
        p.change("mental", -6, "Tenue incomplète", brut=True)
        p.change("popularite", -5, "Tenue incomplète", brut=True)
    elif sales_jour:
        p.change("mental", -4, "Vêtements sales", brut=True)
        p.change("popularite", -4, "Vêtements sales", brut=True)
        p.change("hygiene", -4, "Linge sale", brut=True)
    else:
        cats = [CATALOGUE_VETEMENTS[p.tenue_portee[b]]["categorie"] for b in BASES_OBLIGATOIRES]
        cat_dom = "A" if all(c == "A" for c in cats) else ("B" if all(c in ("A", "B") for c in cats) else "C")
        if CATEGORIES[cat_dom]["pop_jour"] > 0:
            p.change("popularite", CATEGORIES[cat_dom]["pop_jour"], f"Style {cat_dom}", brut=True)
        if CATEGORIES[cat_dom]["etude_jour"] > 0:
            p.change("intellect", CATEGORIES[cat_dom]["etude_jour"], f"Prestige {cat_dom}", brut=True)

    for vid in portees:
        st = p.garde_robe[vid]
        st["ports"] += 1
        if st["ports"] >= 7 and not st["sale"]:
            st["sale"] = True

    return " · ".join(notes)
        
    
