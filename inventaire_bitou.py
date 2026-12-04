# inventaire_bitou.py — Gestion des stocks, usure (10 usages), caries et consommables

USAGES_MAX = {
    "serviettes": 10,
    "dentifrice": 10,
    "savon": 10,
    "lessive": 10,
}

# Produits stockés à l'achat pour être consommés au bon moment (match, révisions, salle de bain)
STOCKABLES = {
    "serviettes", "dentifrice", "savon", "lessive",
    "boisson_energisante", "chips", "cacahuetes", "pistaches", "noix_cajou",
    "soda", "jus_fruits", "fruits", "legumes", "pizza", "viandes", "poulet", "pain", "gateaux", "bonbons", "cereales"
}


def init_inventaire(p):
    if not hasattr(p, "inventaire"):
        # Bitou démarre avec un fond de trousse de toilette (5 usages restants)
        p.inventaire = {"dentifrice": 5, "serviettes": 5, "savon": 5}
    if not hasattr(p, "caries"):
        p.caries = 0
    if not hasattr(p, "brosse_aujourd_hui"):
        p.brosse_aujourd_hui = False
    if not hasattr(p, "crash_cafeine"):
        p.crash_cafeine = 0


def ajouter_au_stock(p, pid):
    init_inventaire(p)
    ajout = USAGES_MAX.get(pid, 1)
    p.inventaire[pid] = p.inventaire.get(pid, 0) + ajout
    return p.inventaire[pid]


def utiliser_hygiene(bitou, type_soin):
    """type_soin: 'dents' ou 'douche'."""
    p = bitou.vie.p
    init_inventaire(p)

    if type_soin == "dents":
        if p.inventaire.get("dentifrice", 0) <= 0:
            return {"erreur": "Plus de dentifrice ! Va en racheter au Petit Shop."}
        p.inventaire["dentifrice"] -= 1
        p.brosse_aujourd_hui = True
        p.caries = max(0, p.caries - 1)
        p.change("hygiene", 8, "Brossage de dents", brut=True)
        p.change("confiance", 2, "Haleine fraîche", brut=True)
        reste = p.inventaire["dentifrice"]
        bitou.vie.dernier_message = f"🦷 Dents brossées ! (Dentifrice restant : {reste}/10)"
        return {"ok": True}

    if type_soin == "douche":
        if p.inventaire.get("savon", 0) <= 0 or p.inventaire.get("serviettes", 0) <= 0:
            return {"erreur": "Il te faut du savon ET une serviette propre (achète-les au Shop) !"}
        p.inventaire["savon"] -= 1
        p.inventaire["serviettes"] -= 1
        p.change("hygiene", 25, "Douche complète", brut=True)
        p.change("mental", 3, "Douche", brut=True)
        bitou.vie.dernier_message = f"🚿 Douche prise ! (Savon : {p.inventaire['savon']}, Serviette : {p.inventaire['serviettes']})"
        return {"ok": True}

    return {"erreur": "Soin inconnu"}


def aller_dentiste(bitou):
    p = bitou.vie.p
    init_inventaire(p)
    gratuit = (getattr(bitou, "carriere", None) == "bitou_dentiste")
    cout = 0 if gratuit else 45
    if not gratuit and float(bitou.solde_usd) < cout:
        return {"erreur": "Consultation dentiste : 45 $ requis !"}

    if cout > 0:
        bitou.solde_usd = round(float(bitou.solde_usd) - cout, 2)
        p.s["argent"] = float(bitou.solde_usd)
    p.caries = 0
    if "rage_de_dents" in p.statuts:
        del p.statuts["rage_de_dents"]
    p.change("sante", 5, "Soins dentaires", brut=True)
    bitou.vie.dernier_message = "🦷 Caries soignées chez le dentiste !"
    return {"ok": True}


def consommer_produit(bitou, pid, contexte="maison"):
    """contexte: 'maison', 'revisions', 'match'."""
    p = bitou.vie.p
    init_inventaire(p)
    if p.inventaire.get(pid, 0) <= 0:
        return {"erreur": "Tu n'en as plus en stock ! Passe au Petit Shop."}

    p.inventaire[pid] -= 1
    if p.inventaire[pid] <= 0:
        del p.inventaire[pid]

    # Boisson énergisante : boost immédiat + dette de fatigue le lendemain
    if pid == "boisson_energisante":
        p.change("energie", 28, "Boisson énergisante", brut=True)
        p.change("stress", 6, "Caféine", brut=True)
        p.change("sante", -3, "Boisson énergisante", brut=True)
        p.crash_cafeine += 1
        bitou.vie.dernier_message = "⚡ Boisson énergisante bue (+28 Énergie, attention au contrecoup demain) !"
        return {"ok": True}

    # Apéritifs : bonus doublé si partagé pendant un match ou avec des amis
    aperos = {"chips": -2, "cacahuetes": 0, "pistaches": 2, "noix_cajou": 2}
    if pid in aperos:
        bonus_soc = 5 if contexte == "match" else 2
        p.change("faim", -10, f"Apéro ({pid})", brut=True)
        p.change("plaisir", 7, f"Apéro ({pid})", brut=True)
        p.change("sante", aperos[pid], f"Impact nutrition ({pid})", brut=True)
        p.change("popularite", bonus_soc, "Partage apéritif", brut=True)
        p.change("amis", bonus_soc, "Partage apéritif", brut=True)
        msg_ctx = " pendant le match !" if contexte == "match" else "."
        bitou.vie.dernier_message = f"🥜 Apéro dégusté (+{bonus_soc} Popularité/Amis){msg_ctx}"
        return {"ok": True}

    # Autres aliments du placard/frigo
    from boutique_bitou import PRODUITS_SHOP
    prod = PRODUITS_SHOP.get(pid)
    if prod:
        for stat, delta in prod["effets"].items():
            if stat in p.s:
                p.change(stat, delta, f"Consommé : {prod['nom']}", brut=True)
        bitou.vie.dernier_message = f"🍽️ Tu consommes : {prod['nom']}."
    return {"ok": True}


def cloture_jour_inventaire(p):
    """À appeler à chaque changement de jour."""
    init_inventaire(p)
    # 1. Vérification brossage des dents
    if not p.brosse_aujourd_hui:
        p.caries = min(10, p.caries + 1)
        if p.caries >= 10:
            p.ajouter_statut("rage_de_dents", 99)
            p.change("mental", -10, "Rage de dents !", brut=True)
    p.brosse_aujourd_hui = False

    # 2. Contrecoup des boissons énergisantes de la veille
    if p.crash_cafeine > 0:
        p.change("energie", -12 * p.crash_cafeine, "Contrecoup boisson énergisante", brut=True)
        p.change("sommeil", -8 * p.crash_cafeine, "Sommeil agité (caféine)", brut=True)
        p.crash_cafeine = 0
        
def cuisiner_plat_maison(bitou):
    p = bitou.vie.p
    init_inventaire(p)
    base_dispo = [k for k in ("legumes", "viandes", "poulet", "farine") if p.inventaire.get(k, 0) > 0]
    if not base_dispo:
        return {"erreur": "Il te faut au moins un ingrédient frais (Légumes, Viandes, Poulet ou Farine) du Petit Shop !"}

    ingr = base_dispo[0]
    p.inventaire[ingr] -= 1
    if p.inventaire[ingr] <= 0:
        del p.inventaire[ingr]

    bonus_saveur = 0
    for assais in ("epices", "sauces"):
        if p.inventaire.get(assais, 0) > 0:
            p.inventaire[assais] -= 1
            if p.inventaire[assais] <= 0:
                del p.inventaire[assais]
            bonus_saveur = 8
            break

    p.change("faim", -45, "Plat cuisiné maison", brut=True)
    p.change("energie", 22, "Plat cuisiné maison", brut=True)
    p.change("sante", 6, "Cuisine saine", brut=True)
    p.change("plaisir", 6 + bonus_saveur, "Bon repas", brut=True)
    p.change("manuel", 1.5, "Pratique cuisine", brut=True)
    bitou.vie.dernier_message = f"👨‍🍳 Plat maison préparé avec {ingr}{' + assaisonnement' if bonus_saveur else ''} !"
    return {"ok": True}
    
      
