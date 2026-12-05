def gain_etude(p, base):
    heures = getattr(p, "_etude_jour", 0)
    rend = max(0.3, 1 - 0.2 * heures)
    forme = (p.v("energie") + p.v("sommeil") + (100 - p.v("stress"))) / 300
    mult = 0.4 + 0.8 * forme
    p._etude_jour = heures + 1
    return round(base * rend * mult, 2)
