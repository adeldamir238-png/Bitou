# boutique_bitou.py — Catalogue du Petit Shop et de la Boulangerie
import inventaire_bitou

PRODUITS_SHOP = {
    # --- RAYON BOULANGERIE & SUCRÉ ---
    "pain": {"nom": "🥖 Pain frais", "rayon": "Boulangerie & Sucré", "prix": 1.5, "effets": {"faim": -12, "energie": 6}},
    "gateaux": {"nom": "🧁 Gâteaux", "rayon": "Boulangerie & Sucré", "prix": 4.0, "effets": {"faim": -10, "energie": 10, "plaisir": 8, "sante": -2}},
    "bonbons": {"nom": "🍬 Bonbons", "rayon": "Boulangerie & Sucré", "prix": 2.5, "effets": {"plaisir": 10, "energie": 5, "sante": -3}},
    "cereales": {"nom": "🥣 Céréales", "rayon": "Boulangerie & Sucré", "prix": 3.5, "effets": {"faim": -18, "energie": 12}},

    # --- RAYON BOISSONS & APÉRO ---
    "boisson_energisante": {"nom": "⚡ Boisson Énergisante", "rayon": "Boissons & Apéro", "prix": 3.5, "effets": {}},
    "soda": {"nom": "🥤 Boisson Soda", "rayon": "Boissons & Apéro", "prix": 2.0, "effets": {"soif": -20, "plaisir": 7, "energie": 5, "sante": -2}},
    "eau": {"nom": "💧 Eau", "rayon": "Boissons & Apéro", "prix": 0.5, "effets": {"soif": -35, "sante": 1}},
    "jus_fruits": {"nom": "🧃 Jus Orange / Pomme", "rayon": "Boissons & Apéro", "prix": 3.0, "effets": {"soif": -30, "energie": 8, "immunite": 4, "sante": 2}},
    "chips": {"nom": "🥔 Chips", "rayon": "Boissons & Apéro", "prix": 2.5, "effets": {"faim": -8, "plaisir": 7, "popularite": 1, "sante": -2}},
    "cacahuetes": {"nom": "🥜 Cacahuètes", "rayon": "Boissons & Apéro", "prix": 3.0, "effets": {"faim": -10, "energie": 6, "popularite": 1}},
    "pistaches": {"nom": "🟢 Pistaches", "rayon": "Boissons & Apéro", "prix": 4.5, "effets": {"faim": -10, "energie": 8, "plaisir": 6, "popularite": 2}},
    "noix_cajou": {"nom": "🌰 Noix de cajou", "rayon": "Boissons & Apéro", "prix": 4.5, "effets": {"faim": -10, "energie": 9, "sante": 2, "popularite": 2}},

    # --- RAYON FRAIS & CUISINE ---
    "fruits": {"nom": "🍎 Fruits frais", "rayon": "Frais & Cuisine", "prix": 3.0, "effets": {"faim": -10, "sante": 4, "immunite": 5, "energie": 7}},
    "legumes": {"nom": "🥦 Légumes", "rayon": "Frais & Cuisine", "prix": 3.5, "effets": {"faim": -14, "sante": 5, "immunite": 5}},
    "pizza": {"nom": "🍕 Pizza", "rayon": "Frais & Cuisine", "prix": 7.0, "effets": {"faim": -35, "plaisir": 12, "energie": 14, "sante": -2}},
    "viandes": {"nom": "🥩 Viandes", "rayon": "Frais & Cuisine", "prix": 8.0, "effets": {"faim": -30, "energie": 18, "forme": 4}},
    "poulet": {"nom": "🍗 Poulet", "rayon": "Frais & Cuisine", "prix": 6.5, "effets": {"faim": -28, "energie": 16, "sante": 3, "forme": 3}},
    "farine": {"nom": "🌾 Farine", "rayon": "Frais & Cuisine", "prix": 1.5, "effets": {"manuel": 1, "faim": -5}},
    "epices": {"nom": "🌶️ Épices", "rayon": "Frais & Cuisine", "prix": 3.0, "effets": {"plaisir": 5, "creativite": 2}},
    "sauces": {"nom": "🍅 Sauces", "rayon": "Frais & Cuisine", "prix": 2.5, "effets": {"plaisir": 5, "faim": -5}},

    # --- RAYON HYGIÈNE & MAISON ---
    "savon": {"nom": "🧼 Savons (10 usages)", "rayon": "Hygiène & Maison", "prix": 2.5, "effets": {}},
    "dentifrice": {"nom": "🪥 Dentifrice (10 usages)", "rayon": "Hygiène & Maison", "prix": 2.5, "effets": {}},
    "lessive": {"nom": "🧺 Lessive (10 usages)", "rayon": "Hygiène & Maison", "prix": 6.0, "effets": {"confort": 6, "popularite": 1}},
    "serviettes": {"nom": "🛁 Serviettes (10 usages)", "rayon": "Hygiène & Maison", "prix": 7.0, "effets": {"confort": 8}},
}


def acheter_produit(bitou, pid):
    prod = PRODUITS_SHOP.get(pid)
    if not prod:
        return {"erreur": "Produit inconnu"}
    prix = prod["prix"]
    if float(bitou.solde_usd) < prix:
        return {"erreur": f"Pas assez d'argent ({prix:.2f} $ requis) !"}

    bitou.solde_usd = round(float(bitou.solde_usd) - prix, 2)
    p = bitou.vie.p
    p.s["argent"] = float(bitou.solde_usd)

    # Stockage avec compteur d'usages si le produit est stockable
    if pid in inventaire_bitou.STOCKABLES:
        qte = inventaire_bitou.ajouter_au_stock(p, pid)
        # Bonus immédiat éventuel (ex: confort des serviettes neuves)
        for stat, delta in prod["effets"].items():
            if stat in p.s:
                p.change(stat, delta, f"Achat {prod['nom']}", brut=True)
        bitou.vie.dernier_message = f"🛒 Acheté : {prod['nom']} (-{prix:.2f} $) • En stock : {qte}"
    else:
        for stat, delta in prod["effets"].items():
            if stat in p.s:
                p.change(stat, delta, f"Achat {prod['nom']}", brut=True)
        bitou.vie.dernier_message = f"🛒 Acheté et utilisé : {prod['nom']} (-{prix:.2f} $)"

    return {"ok": True}
