import random

# equilibre_bitou.py — Moteur systémique complet :
# 1. Équilibre en cloche des caractères (avantages vs revers)
# 2. Jauge bidirectionnelle Harmonie (0-49% Tension <-> 51-100% Flow)
# 3. 10 Combinaisons cachées symétriques (5 négatives vs 5 positives)


def init_harmonie(p):
    if "harmonie" not in p.s:
        p.s["harmonie"] = 50.0


def evaluer_croisements(p):
    """Calcule la variation mesurée d'Harmonie selon les croisements négatifs ET positifs."""
    en = p.s.get("energie", 70)
    faim = p.s.get("faim", 30)
    stress = p.s.get("stress", 25)
    pop = p.s.get("popularite", 40)
    hyg = p.s.get("hygiene", 70)
    som = p.s.get("sommeil", 70)
    intel = p.s.get("intellect", 10)
    crea = p.s.get("creativite", 10)
    forme = p.s.get("forme", 40)
    mental = p.s.get("mental", 70)
    caries = getattr(p, "caries", 0)
    cafeine = getattr(p, "crash_cafeine", 0)

    delta = 0.0
    raisons = []

    # === 1. CROISEMENTS NÉGATIFS (Tirent l'harmonie vers la Tension < 50%) ===
    if en < 38 and (faim > 62 or cafeine > 0):
        delta -= 5.0
        raisons.append("⚠️ dette énergétique")
    if stress > 62 and (pop > 80 or pop < 25):
        delta -= 5.0
        raisons.append("⚠️ pression sociale")
    if hyg < 38 and caries >= 4:
        delta -= 4.5
        raisons.append("⚠️ négligence corporelle")
    if som < 42 and (intel > 75 or crea > 75):
        delta -= 4.5
        raisons.append("⚠️ surcharge mentale")

    # === 2. CROISEMENTS POSITIFS (Poussent l'harmonie vers le Flow > 50%) ===
    if som >= 65 and forme >= 55 and faim <= 40:
        delta += 4.5
        raisons.append("✨ synergie corps-esprit")
    if 45 <= pop <= 78 and hyg >= 65 and stress <= 45:
        delta += 4.5
        raisons.append("✨ synergie sociale")
    if crea >= 45 and intel >= 30 and mental >= 60:
        delta += 4.5
        raisons.append("✨ synergie créative")
    if caries == 0 and cafeine == 0 and delta >= 0:
        delta += 2.5
        raisons.append("✨ discipline saine")

    # Retour lent vers l'équilibre (50%) si aucun croisement majeur n'est actif
    if delta == 0.0:
        h = p.s.get("harmonie", 50.0)
        delta = 1.5 if h < 50 else (-1.5 if h > 50 else 0.0)

    return round(delta, 1), raisons


def modificateurs_caracteres(p):
    """Multiplicateurs dynamiques selon le niveau d'Harmonie (Tension vs Flow)."""
    init_harmonie(p)
    pop = p.s.get("popularite", 40)
    crea = p.s.get("creativite", 10)
    h = p.s.get("harmonie", 50.0)

    if h >= 85:
        mult_h = 1.30   # Maîtrise Totale (+30%)
    elif h >= 70:
        mult_h = 1.20   # État de Flow (+20%)
    elif h >= 55:
        mult_h = 1.10   # Alignement (+10%)
    elif h >= 35:
        mult_h = 0.95   # Légère dispersion (-5%)
    elif h >= 20:
        mult_h = 0.85   # Surcharge (-15%)
    else:
        mult_h = 0.72   # Point de rupture (-28%)

    return {
        "stress_examen_mult": 0.80 if pop >= 60 else (1.15 if pop < 25 else 1.0),
        "gain_boulot_mult": (1.25 if pop >= 65 else 1.0) * mult_h,
        "etude_mult": (0.85 if pop > 80 else 1.0) * (0.90 if crea > 80 else 1.0) * mult_h,
        "penalite_dents": 0.65 if p.statut("rage_de_dents") else (1.0 - 0.02 * getattr(p, "caries", 0)),
        "harmonie": round(h, 1),
    }


def cloture_jour_caracteres(p):
    """Applique chaque soir l'équilibre des caractères et l'effet domino bidirectionnel."""
    init_harmonie(p)
    pop = p.s.get("popularite", 40)
    crea = p.s.get("creativite", 10)
    intel = p.s.get("intellect", 10)
    forme = p.s.get("forme", 40)
    amis = p.s.get("amis", 50)

    # --- A. ÉQUILIBRE EN CLOCHE DES CARACTÈRES ---
    if pop < 25:
        p.change("mental", -2.5, "Isolement social", brut=True)
        p.change("stress", 2.0, "Sentiment d'exclusion", brut=True)
    elif 45 <= pop <= 78:
        p.change("mental", 1.5, "Équilibre social", brut=True)
    elif pop > 80:
        p.change("energie", -4.5, "Sollicitations constantes", brut=True)
        p.change("stress", 3.0, "Pression sociale", brut=True)

    if crea >= 50:
        p.change("plaisir", 2.0, "Inspiration créative", brut=True)
    if crea > 80:
        p.change("sens", 1.5, "Foisonnement d'idées", brut=True)

    if intel > 80:
        p.change("stress", 2.5, "Sur-analyse mentale", brut=True)

    if forme > 80:
        p.change("faim", 4.0, "Métabolisme sportif exigeant", brut=True)
        p.change("immunite", 2.0, "Condition physique", brut=True)

    if amis > 80:
        p.change("mental", -1.5, "Besoin de sorties entre amis", brut=True)

    # --- B. EFFET DOMINO BIDIRECTIONNEL (TENSION <-> FLOW) ---
    delta_h, raisons = evaluer_croisements(p)
    motif = f"Équilibre ({', '.join(raisons[:2])})" if raisons else "Équilibre stable"
    p.s["harmonie"] = round(max(0.0, min(100.0, p.s.get("harmonie", 50.0) + delta_h)), 1)

    h = p.s.get("harmonie", 50.0)

    # Conséquences négatives si Harmonie < 45%
    if h < 45:
        p.change("popularite", -1.5, "Irritabilité (tension)", brut=True)
    if h < 30:
        p.change("immunite", -4.0, "Baisse immunitaire", brut=True)
        p.change("sommeil", -4.0, "Sommeil agité", brut=True)
    if h < 15:
        p.change("sante", -5.0, "Épuisement systémique", brut=True)
        p.change("mental", -5.0, "Saturation nerveuse", brut=True)

    # Récompenses positives si Harmonie > 55%
    if h > 55:
        p.change("stress", -2.0, "Sérénité (alignement)", brut=True)
    if h > 70:
        p.change("popularite", 1.5, "Rayonnement (Flow)", brut=True)
        p.change("creativite", 1.5, "Inspiration (Flow)", brut=True)
    if h > 85:
        p.change("energie", 5.0, "Vitalité (Maîtrise totale)", brut=True)
        p.change("immunite", 3.0, "Système immunitaire au top", brut=True)


def verifier_combinaisons_cachees(bitou, action=None):
    """Détecte en silence 10 combinaisons précises (5 négatives, 5 positives) invisibles sur les jauges."""
    p = bitou.vie.p
    en = p.s.get("energie", 70)
    stress = p.s.get("stress", 25)
    pop = p.s.get("popularite", 40)
    hyg = p.s.get("hygiene", 70)
    faim = p.s.get("faim", 30)
    som = p.s.get("sommeil", 70)
    crea = p.s.get("creativite", 10)
    intel = p.s.get("intellect", 10)
    forme = p.s.get("forme", 40)
    mental = p.s.get("mental", 70)
    harm = p.s.get("harmonie", 50)
    place = getattr(p, "place_classe", "milieu")
    caries = getattr(p, "caries", 0)
    cafeine = getattr(p, "crash_cafeine", 0)

    if getattr(p, "_cd_event_cache", 0) > 0:
        p._cd_event_cache -= 1
        return None

    # ==================== 5 COMBINAISONS NÉGATIVES CACHÉES ====================

    # 1. ACCIDENT DOMESTIQUE (Cuisine + Énergie moyenne + Stress + Surmenage + Concentration moyenne)
    if action in ("cuisiner", "cuisiniere") and (45 <= en <= 68) and stress >= 38 and pop > 72 and (45 <= mental <= 68):
        if random.random() < 0.55:
            p._cd_event_cache = 2
            p.change("sante", -6, "Brûlure / coupure légère en cuisinant", brut=True)
            p.change("mental", -4, "Maladresse (esprit dispersé)", brut=True)
            return "🔥 Aïe ! L'esprit ailleurs à cause du stress et des sollicitations, tu t'es légèrement brûlé en cuisinant (-6 Santé)."

    # 2. BROUILLARD DE CAFÉINE (Études + Caféine + Stress + Ventre vide)
    if action in ("etudier", "veille") and cafeine >= 1 and stress >= 48 and faim >= 58:
        if random.random() < 0.55:
            p._cd_event_cache = 2
            p.change("stress", 4, "Palpitations caféine à jeun", brut=True)
            p.change("mental", -4, "Attention dispersée", brut=True)
            return "😵 Trop de caféine le ventre vide : tes mains tremblent et tu relis la même ligne en boucle (+4 Stress)."

    # 3. MALAISE SOCIAL (Sortie + Populaire mais hygiène négligée + caries)
    if action in ("sortir", "socialiser") and pop > 72 and hyg < 42 and caries >= 3:
        if random.random() < 0.60:
            p._cd_event_cache = 2
            p.change("popularite", -5, "Gêne en public", brut=True)
            p.change("stress", 5, "Remarque embarrassante", brut=True)
            return "😬 Un camarade te fait une remarque discrète sur ton haleine et ta tenue... Malaise (-5 Popularité)."

    # 4. CONTRACTURE MUSCULAIRE (Sport + Forme haute mais manque sommeil + faim)
    if action == "sport" and forme > 68 and som < 45 and faim > 55:
        if random.random() < 0.55:
            p._cd_event_cache = 2
            p.change("sante", -5, "Contracture musculaire", brut=True)
            p.change("energie", -8, "Effort à jeun sans récupération", brut=True)
            return "🦵 Crampe soudaine pendant l'effort ! Ton corps manquait de sommeil et de carburant (-5 Santé, -8 Énergie)."

    # 5. ÉTOURDERIE EN CLASSE (Place au fond + Stress + Intellect élevé)
    if action == "etudier" and place == "fond" and stress >= 45 and intel > 65:
        if random.random() < 0.50:
            p._cd_event_cache = 2
            p.brevet_bonus = getattr(p, "brevet_bonus", 0.0) - 1.0
            p.change("stress", 4, "Rappel à l'ordre", brut=True)
            return "🤫 Surpris en train de chuchoter au fond de la classe malgré ton niveau (-1 pt Brevet, +4 Stress)."

    # ==================== 5 COMBINAISONS POSITIVES CACHÉES ====================

    # 6. ALCHIMIE CULINAIRE (Cuisine + Créativité + Harmonie + Calme)
    if action in ("cuisiner", "cuisiniere") and crea >= 48 and harm >= 58 and stress <= 35:
        if random.random() < 0.55:
            p._cd_event_cache = 2
            p.change("mental", 8, "Fierté culinaire", brut=True)
            p.change("energie", 10, "Repas revitalisant", brut=True)
            p.change("popularite", 3, "Plat partagé", brut=True)
            return "👨‍🍳✨ Coup de génie aux fourneaux ! Ton plat improvisé est un chef-d'œuvre (+10 Énergie, +8 Mental, +3 Popularité)."

    # 7. SÉRENDIPITÉ (Études/Veille + Harmonie haute + Intellect + Stress bas)
    if action in ("etudier", "veille") and harm >= 68 and intel >= 40 and stress <= 30:
        if random.random() < 0.50:
            p._cd_event_cache = 2
            p.brevet_bonus = getattr(p, "brevet_bonus", 0.0) + 1.5
            return "⚡ Sérendipité ! Ton esprit clair repère exactement le sujet qui tombera au contrôle (+1.5 pt Brevet)."

    # 8. RENCONTRE DÉCISIVE (Sortie + Popularité équilibrée + Soigné + Créatif)
    if action in ("sortir", "socialiser") and (55 <= pop <= 78) and hyg >= 68 and crea >= 42:
        if random.random() < 0.50:
            p._cd_event_cache = 2
            bitou.solde_usd = round(float(bitou.solde_usd) + 25.0, 2)
            p.s["argent"] = float(bitou.solde_usd)
            p.change("popularite", 3, "Réseau", brut=True)
            return "🤝✨ Rencontre décisive ! Ton charisme et ta présentation te décrochent une mission rémunérée (+25 $, +3 Popularité)."

    # 9. SECOND SOUFFLE / ENDORPHINES (Sport + Bonne forme + Bon sommeil + Stress élevé évacué)
    if action == "sport" and forme >= 55 and som >= 65 and stress >= 45:
        if random.random() < 0.55:
            p._cd_event_cache = 2
            p.change("stress", -15, "Libération d'endorphines", brut=True)
            p.change("mental", 10, "Esprit libéré", brut=True)
            p.change("forme", 3, "Performance", brut=True)
            return "🏃‍♂️✨ Second souffle ! Le sport évacue toute ta pression d'un coup (-15 Stress, +10 Mental, +3 Forme)."

    # 10. RECONNAISSANCE EN CLASSE (Place devant + Popularité + Harmonie)
    if action == "etudier" and place == "devant" and pop >= 55 and harm >= 62:
        if random.random() < 0.50:
            p._cd_event_cache = 2
            p.brevet_bonus = getattr(p, "brevet_bonus", 0.0) + 1.0
            p.change("popularite", 3, "Respect des camarades", brut=True)
            return "🎓✨ Intervention brillante au premier rang ! Le prof te félicite devant toute la classe (+1 pt Brevet, +3 Popularité)."

    return None
            
