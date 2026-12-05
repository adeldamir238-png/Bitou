"""Réseau de vases communicants pour Bitou.

Chaque stat est un vase. Chaque jour, les vases reliés par un tuyau
s'équilibrent : le plus "bon" donne au moins "bon". Les traits, statuts
et objets agissent comme des vannes qui ouvrent ou ferment les tuyaux.
Les stats négatives (stress, faim, écrans) sont inversées : un stress
élevé = un vase "bien-être" presque vide, qui se fait remplir aux
dépens des vases voisins.

Utilisation (dans vie_bitou.py) :
    from vases import circuler
    ...
    circuler(self.p)   # une fois par jour, à côté de appliquer_differes()
"""

COEF_GLOBAL = 1.0      # 0.5 = réseau plus lent, 2.0 = plus nerveux
SEUIL_LOG = 0.5        # un flux plus fort que ça est écrit dans le journal

# Stats où une valeur haute est mauvaise
INVERSES = {"stress", "faim", "ecrans"}

# Vannes : modifient la conductance d'un tuyau
#   ("trait", nom, effet)    : k *= 1 + effet * intensité_du_trait
#   ("statut", nom, facteur) : k *= facteur si le statut est actif
#   ("stat", nom)            : k *= 0.5 + valeur/100
#   ("bonus", attribut, eff) : k *= 1 + eff * p.attribut (ex : bonus_etude)

# (vase A, vase B, conductance, [vannes])
TUYAUX = [
    # --- Corps ---
    ("sante", "energie", 0.05, [("statut", "malade", 1.5)]),
    ("sante", "immunite", 0.06, [("statut", "malade", 1.5)]),
    ("sante", "forme", 0.04, [("trait", "paresseux", -0.3)]),
    ("sante", "hygiene", 0.02, []),
    ("sante", "stress", 0.03, [("trait", "peureux", 0.5), ("statut", "burnout", 1.5)]),
    ("energie", "sommeil", 0.07, []),
    ("energie", "faim", 0.04, []),
    ("energie", "forme", 0.02, []),
    ("immunite", "hygiene", 0.03, []),
    ("forme", "physique", 0.03, []),
    # --- Mental ---
    ("mental", "stress", 0.06, [("trait", "courageux", -0.3), ("trait", "peureux", 0.4)]),
    ("mental", "plaisir", 0.05, [("trait", "joyeux", 0.4), ("trait", "triste", -0.4)]),
    ("mental", "confiance", 0.04, []),
    ("mental", "motivation", 0.05, [("statut", "deprime", 0.4), ("statut", "burnout", 0.3)]),
    ("mental", "sens", 0.03, [("statut", "deprime", 0.4)]),
    ("stress", "sommeil", 0.05, [("statut", "harcele", 1.5)]),
    ("stress", "ecrans", 0.03, []),
    ("confiance", "reputation", 0.03, [("trait", "hypocrite", -0.3)]),
    ("confiance", "social", 0.02, []),
    ("motivation", "plaisir", 0.03, [("trait", "paresseux", -0.4)]),
    ("motivation", "niveau", 0.03, [("bonus", "bonus_etude", 5.0), ("trait", "paresseux", -0.4)]),
    ("motivation", "ecrans", 0.03, []),
    ("sens", "motivation", 0.03, []),
    # --- Social ---
    ("amis", "mental", 0.04, [("trait", "fidele", 0.3)]),
    ("amis", "plaisir", 0.03, []),
    ("amis", "confiance", 0.02, []),
    ("amis", "popularite", 0.04, [("trait", "humoriste", 0.4), ("trait", "antipathique", -0.4)]),
    ("amis", "social", 0.03, []),
    ("famille", "mental", 0.03, [("trait", "fidele", 0.3)]),
    ("famille", "stress", 0.03, []),
    ("famille", "confort", 0.02, []),
    ("profs", "niveau", 0.03, [("trait", "antipathique", -0.3)]),
    ("profs", "motivation", 0.02, []),
    ("reputation", "amis", 0.03, []),
    ("reputation", "profs", 0.02, []),
    ("popularite", "reputation", 0.03, []),
    # --- Études et talents ---
    ("niveau", "intellect", 0.02, []),
    ("intellect", "creativite", 0.02, []),
    ("creativite", "sens", 0.03, []),
    ("creativite", "plaisir", 0.02, []),
    ("manuel", "physique", 0.02, []),
    ("manuel", "confiance", 0.01, []),
    # --- Cadre de vie ---
    ("confort", "mental", 0.03, []),
    ("confort", "hygiene", 0.02, []),
    ("confort", "stress", 0.02, []),
]

# Trop-plein : un vase presque plein (> 90) déborde dans un autre
# stat : (cible, coefficient)
TROP_PLEIN = {
    "mental": ("confiance", 0.15),
    "forme": ("sante", 0.10),
    "sante": ("energie", 0.10),
    "amis": ("mental", 0.10),
    "famille": ("mental", 0.10),
    "plaisir": ("motivation", 0.10),
    "confiance": ("reputation", 0.08),
    "niveau": ("confiance", 0.10),
    "stress": ("sommeil", 0.10),   # stress < 10 = bien-être > 90
}


def bon(p, stat):
    """Niveau de bien-être du vase (0 = vide, 100 = plein)."""
    v = p.s[stat]
    return 100.0 - v if stat in INVERSES else v


def _delta_stat(stat, delta_bon):
    return -delta_bon if stat in INVERSES else delta_bon


def ouverture(p, vannes):
    """Multiplicateur de conductance donné par les vannes."""
    k = 1.0
    for v in vannes:
        genre = v[0]
        if genre == "trait":
            k *= max(0.0, 1.0 + v[2] * p.t(v[1]))
        elif genre == "statut":
            if p.statut(v[1]):
                k *= v[2]
        elif genre == "stat":
            k *= 0.5 + p.s[v[1]] / 100.0
        elif genre == "bonus":
            k *= 1.0 + v[2] * getattr(p, v[1], 0.0)
    return k


def _appliquer(p, deltas):
    for stat, d in deltas.items():
        nouveau = p.s[stat] + _delta_stat(stat, d)
        p.s[stat] = max(0.0, min(p.maximum(stat), nouveau))
    p._recaler()


def circuler(p, pas=1.0):
    """Fait couler tous les vases. Renvoie la liste des flux (A, B, quantité)."""
    deltas = {}
    flux = []
    for a, b, k, vannes in TUYAUX:
        if a not in p.s or b not in p.s:
            continue
        k = k * COEF_GLOBAL * pas * ouverture(p, vannes)
        f = k * (bon(p, a) - bon(p, b))
        if f == 0:
            continue
        deltas[a] = deltas.get(a, 0.0) - f
        deltas[b] = deltas.get(b, 0.0) + f
        flux.append((a, b, f))

    for stat, (cible, coef) in TROP_PLEIN.items():
        if stat not in p.s or cible not in p.s:
            continue
        g = bon(p, stat)
        if g > 90:
            gain = (g - 90) * coef * pas
            deltas[cible] = deltas.get(cible, 0.0) + gain
            flux.append((stat, cible, gain))

    _appliquer(p, deltas)

    for a, b, f in flux:
        if abs(f) >= SEUIL_LOG:
            p.journal.append((a, _delta_stat(a, -f), f"Vases : {a} → {b}"))
            p.journal.append((b, _delta_stat(b, f), f"Vases : {a} → {b}"))

    flux.sort(key=lambda x: abs(x[2]), reverse=True)
    p.dernier_flux = flux[:8]
    return flux


def pompe(p, source, cible, quantite, cause="Pompe"):
    """Force un transfert (objet, action) de la source vers la cible."""
    _appliquer(p, {source: -quantite, cible: quantite})
    p.journal.append((source, _delta_stat(source, -quantite), cause))
    p.journal.append((cible, _delta_stat(cible, quantite), cause))


def explications(p, n=5):
    """Phrases lisibles des plus gros flux du dernier tour (causes → conséquences)."""
    out = []
    for a, b, f in getattr(p, "dernier_flux", [])[:n]:
        if f >= 0:
            out.append(f"{a} → {b} ({abs(f):.1f})")
        else:
            out.append(f"{b} → {a} ({abs(f):.1f})")
    return out
