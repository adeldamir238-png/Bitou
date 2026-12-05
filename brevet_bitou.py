def gain_etude(p, base):
    heures = getattr(p, "_etude_jour", 0)
    rend = max(0.3, 1 - 0.2 * heures)
    p._etude_jour = heures + 1
    return round(base * rend, 2)
