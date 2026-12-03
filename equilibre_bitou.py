# equilibre_bitou.py — Avantages & Inconvénients (équilibre en cloche) des caractères

def modificateurs_caracteres(p):
    """Calcule les multiplicateurs dynamiques selon les jauges actuelles."""
    pop = p.s.get("popularite", 40)
    crea = p.s.get("creativite", 10)
    intel = p.s.get("intellect", 10)

    return {
        # Popularité haute = moins de stress aux examens et +30% revenus petits boulots
        "stress_examen_mult": 0.80 if pop >= 60 else (1.15 if pop < 25 else 1.0),
        "gain_boulot_mult": 1.30 if pop >= 65 else 1.0,
        # Trop populaire (>80) = surmenage social (-15% concentration)
        # Trop créatif (>80) = tête dans les nuages (-10% rigueur scolaire)
        "etude_mult": (0.85 if pop > 80 else 1.0) * (0.90 if crea > 80 else 1.0),
        # Caries / rage de dents pénalise fortement la concentration
        "penalite_dents": 0.65 if p.statut("rage_de_dents") else (1.0 - 0.02 * getattr(p, "caries", 0)),
        "intellect_haut": intel > 80,
    }


def cloture_jour_caracteres(p):
    """Applique les avantages et revers quotidiens de chaque caractère."""
    pop = p.s.get("popularite", 40)
    crea = p.s.get("creativite", 10)
    intel = p.s.get("intellect", 10)
    forme = p.s.get("forme", 40)
    amis = p.s.get("amis", 50)

    # 1. POPULARITÉ : Isolement vs Sollicitations excessives
    if pop < 25:
        p.change("mental", -2.5, "Isolement social (popularité basse)", brut=True)
        p.change("stress", 2.0, "Sentiment d'exclusion", brut=True)
    elif 40 <= pop <= 75:
        p.change("mental", 1.5, "Équilibre social idéal", brut=True)
    elif pop > 80:
        p.change("energie", -5.0, "Sollicitations constantes (trop populaire)", brut=True)
        p.change("stress", 3.0, "Pression sociale", brut=True)

    # 2. ESPRIT CRÉATIF : Épanouissement vs Dispersion
    if crea >= 50:
        p.change("plaisir", 2.0, "Inspiration créative", brut=True)
    if crea > 80:
        p.change("sens", 1.5, "Foisonnement d'idées", brut=True)

    # 3. INTELLECT : Sur-analyse si > 80
    if intel > 80:
        p.change("stress", 2.5, "Sur-analyse mentale", brut=True)

    # 4. FORME PHYSIQUE : Métabolisme exigeant si > 80
    if forme > 80:
        p.change("faim", 4.0, "Métabolisme sportif exigeant", brut=True)
        p.change("immunite", 2.0, "Excellente condition physique", brut=True)

    # 5. SOCIABILITÉ (AMIS) : Besoin de contact si très sociable
    if amis > 80:
        p.change("mental", -1.5, "Manque de sorties entre amis", brut=True)
  
