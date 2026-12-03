import datetime, random, re, unicodedata

QUOTA_RECHERCHE_JOUR = 5.0

THEMES = {
    "brevet": {
        "titre": "📚 Collège — Préparation du Brevet (3ème)",
        "niveau": 1,
        "suggestion": "cours revisions brevet 3eme maths histoire francais svt",
        "mots": ["brevet", "3eme", "pythagore", "thales", "triangle", "rectangle", "hypotenuse", "fraction", "equation", "fonction", "grammaire", "conjugaison", "guerre", "mondiale", "republique", "constitution", "atome", "molecule", "cellule", "energie"],
    },
    "bitou_mecanicien": {
        "titre": "🔧 CAP / Bac Pro Mécanique Auto",
        "niveau": 1,
        "suggestion": "mecanique automobile moteur freinage diagnostic",
        "mots": ["moteur", "piston", "soupape", "bougie", "injection", "embrayage", "boite", "vitesse", "frein", "disque", "plaquette", "courroie", "distribution", "alternateur", "batterie", "vidange", "huile", "diagnostic"],
    },
    "bitou_cuisinier": {
        "titre": "👨‍🍳 CAP / Bac Pro Cuisine",
        "niveau": 1,
        "suggestion": "techniques culinaires cuisson sauces hygiene haccp",
        "mots": ["cuisson", "emulsion", "liaison", "fond", "sauce", "blanchir", "braiser", "saisir", "temperature", "hygiene", "haccp", "chaine", "froid", "assaisonnement", "brigade"],
    },
    "bitou_macon": {
        "titre": "🧱 CAP / BP Maçonnerie",
        "niveau": 1,
        "suggestion": "maconnerie beton fondations coffrage ferraillage",
        "mots": ["beton", "ciment", "mortier", "sable", "gravier", "fondation", "coffrage", "ferraillage", "parpaing", "dalle", "niveau", "aplomb", "enduit", "isolation"],
    },
    "bitou_boulanger": {
        "titre": "🥖 CAP / BP Boulangerie",
        "niveau": 1,
        "suggestion": "boulangerie panification fermentation levain petrissage",
        "mots": ["levure", "levain", "fermentation", "petrissage", "gluten", "farine", "pointage", "appret", "faconnage", "four", "buee", "mie", "croute"],
    },
    "bitou_styliste": {
        "titre": "👗 Bac STD2A + École de Mode",
        "niveau": 2,
        "suggestion": "stylisme mode patronage textile collection design",
        "mots": ["patron", "patronage", "coupe", "textile", "tissu", "fibre", "silhouette", "collection", "croquis", "moulage", "mannequin", "teinture", "couture", "tendance"],
    },
    "bitou_commercial": {
        "titre": "🤝 BTS Négociation & Relation Client",
        "niveau": 2,
        "suggestion": "negociation commerciale vente soncas prospection bts ndrc",
        "mots": ["prospect", "client", "besoin", "soncas", "objection", "argumentaire", "closing", "negociation", "fidelisation", "marge", "devis", "crm", "prospection"],
    },
    "bitou_logisticien": {
        "titre": "📦 BTS Gestion des Transports & Logistique",
        "niveau": 2,
        "suggestion": "logistique supply chain gestion stocks incoterms transport",
        "mots": ["stock", "flux", "tendu", "entrepot", "approvisionnement", "transport", "incoterms", "palette", "tracabilite", "inventaire", "rupture", "supply", "chain"],
    },
    "bitou_comptable": {
        "titre": "📊 Bac STMG + DCG Comptabilité",
        "niveau": 2,
        "suggestion": "comptabilite bilan compte resultat amortissement tva",
        "mots": ["bilan", "actif", "passif", "resultat", "charge", "produit", "amortissement", "tva", "creance", "dette", "tresorerie", "capitaux", "propres", "ecriture"],
    },
    "bitou_banquier": {
        "titre": "🏦 Master Banque & Finance",
        "niveau": 3,
        "suggestion": "banque finance taux directeur solvabilite credit bale",
        "mots": ["taux", "interet", "credit", "solvabilite", "risque", "liquidite", "banque", "centrale", "inflation", "epargne", "garantie", "hypotheque", "ratio", "bale"],
    },
    "bitou_professeur": {
        "titre": "🎓 Licence + Master MEEF (Enseignement)",
        "niveau": 3,
        "suggestion": "pedagogie didactique evaluation formative master meef",
        "mots": ["pedagogie", "didactique", "evaluation", "formative", "sommative", "programme", "competence", "eleve", "apprentissage", "differenciation", "sequencement"],
    },
    "bitou_programmeur": {
        "titre": "💻 École d'Ingénieur Informatique",
        "niveau": 3,
        "suggestion": "architecture logicielle api rest algorithmique securite web",
        "mots": ["algorithme", "complexite", "variable", "fonction", "objet", "api", "serveur", "requete", "base", "donnees", "sql", "git", "securite", "reseau", "memoire"],
    },
    "bitou_chimiste": {
        "titre": "🧪 Licence / Master Chimie des Matériaux",
        "niveau": 3,
        "suggestion": "chimie materiaux polymeres catalyse liaison chimique",
        "mots": ["molecule", "liaison", "covalente", "ionique", "polymere", "alliage", "catalyseur", "reaction", "oxydation", "reduction", "ph", "solution", "synthese"],
    },
    "bitou_analyste_financier": {
        "titre": "📈 Prépa + Master Finance de Marché",
        "niveau": 3,
        "suggestion": "finance marche valorisation dcf ebitda volatilite",
        "mots": ["valorisation", "ebitda", "action", "obligation", "volatilite", "rendement", "dividende", "diversification", "liquidite", "bilan", "flux", "actualisation"],
    },
    "bitou_avocat": {
        "titre": "⚖️ Fac de Droit + École du Barreau",
        "niveau": 3,
        "suggestion": "droit civil penal contrat jurisprudence procedure",
        "mots": ["contrat", "loi", "jurisprudence", "responsabilite", "civile", "penale", "preuve", "prejudice", "tribunal", "appel", "constitution", "delit", "procedure"],
    },
    "bitou_architecte": {
        "titre": "📐 École Nationale d'Architecture (DE)",
        "niveau": 3,
        "suggestion": "architecture bioclimatique structure urbanisme permis construire",
        "mots": ["plan", "facade", "structure", "porteur", "bioclimatique", "isolation", "lumiere", "volume", "urbanisme", "permis", "materiau", "echelle", "esquisse"],
    },
    "bitou_dentiste": {
        "titre": "🦷 PASS + Fac d'Odontologie",
        "niveau": 3,
        "suggestion": "odontologie anatomie dent email pulpe parodonte",
        "mots": ["email", "dentine", "pulpe", "gencive", "parodonte", "carie", "plaque", "fluor", "occlusion", "racine", "couronne", "nerf", "sterilisation"],
    },
    "bitou_medecin": {
        "titre": "🩺 PASS + Internat de Médecine",
        "niveau": 3,
        "suggestion": "medecine physiologie diagnostic immunologie cardiologie",
        "mots": ["diagnostic", "symptome", "pathologie", "inflammation", "anticorps", "infection", "artere", "veine", "organe", "prevention", "traitement", "clinique"],
    },
}

# Banque d'épreuves officielles du Brevet (5 questions tirées au sort le Jour 7 = +5 pts max)
EPREUVE_BREVET_POOL = [
    ("Maths : Dans un triangle ABC rectangle en A, quelle égalité donne le théorème de Pythagore ?", ["AB² + AC² = BC²", "AB² + BC² = AC²", "AB + AC = BC"], 0),
    ("Histoire : En quelle année la Seconde Guerre mondiale s'est-elle achevée en Europe ?", ["1918", "1945", "1939"], 1),
    ("Français : Quelle figure de style consiste à rapprocher deux éléments SANS outil de comparaison ?", ["La métaphore", "L'hyperbole", "L'oxymore"], 0),
    ("SVT : Où se situe l'information génétique (les chromosomes) dans une cellule eucaryote ?", ["Dans la membrane", "Dans le cytoplasme", "Dans le noyau"], 2),
    ("Physique-Chimie : Quelle est la formule chimique de l'ion hydrogène responsable de l'acidité ?", ["OH⁻", "H⁺", "Na⁺"], 1),
    ("EMC : À quel âge obtient-on la majorité civique (droit de vote) en France ?", ["16 ans", "18 ans", "21 ans"], 1),
    ("Géographie : Quelle est la principale métropole mondiale et capitale économique de la France ?", ["Lyon", "Marseille", "Paris"], 2),
    ("Maths : Que vaut 20 % de 150 € ?", ["20 €", "30 €", "45 €"], 1),
]


def _norm(txt):
    txt = unicodedata.normalize("NFD", txt.lower())
    txt = "".join(c for c in txt if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9\s]", " ", txt)


def _theme_actuel(bitou):
    cid = getattr(bitou, "carriere", None) or getattr(bitou.vie, "carriere", None)
    if cid in THEMES:
        return cid, THEMES[cid]
    return "brevet", THEMES["brevet"]


def _etat_veille(p):
    aujourd_hui = datetime.date.today().isoformat()
    v = getattr(p, "_veille", None)
    if not v or v.get("date") != aujourd_hui:
        v = {"date": aujourd_hui, "pts_recherche": 0.0, "historique": [], "deja_dit": []}
        p._veille = v
    return v


def _appliquer_points(bitou, delta, motif):
    p = bitou.vie.p
    p.brevet_bonus = getattr(p, "brevet_bonus", 0.0) + delta
    p.change("niveau", delta * 0.8, motif, brut=True)
    bitou.vie.dernier_message = f"{motif} (+{delta:.1f} pt)"


def soumettre_recherche(bitou, texte):
    p = bitou.vie.p
    v = _etat_veille(p)
    if v["pts_recherche"] >= QUOTA_RECHERCHE_JOUR:
        return {"erreur": "Quota de 5.0 pts atteint aujourd'hui pour tes recherches !"}

    clean = _norm(texte).strip()
    if len(clean) < 18 or len(set(clean.split())) < 4:
        return {"erreur": "Résumé trop court : écris au moins une ou deux vraies phrases."}
    if clean in v["deja_dit"]:
        return {"erreur": "Tu as déjà envoyé cette notion aujourd'hui !"}

    _, theme = _theme_actuel(bitou)
    mots_txt = set(clean.split())
    hits = sum(1 for m in theme["mots"] if m in clean)
    connecteurs = sum(1 for c in ("car", "parce", "permet", "sert", "donc", "entraine", "grace", "difference") if c in mots_txt)

    seuil_pertinent = 2 + theme["niveau"]
    if hits >= seuil_pertinent and (len(clean) >= 110 or connecteurs >= 1):
        cat, pts = "Pertinent", 1.0
    elif hits >= 2 and len(clean) >= 55:
        cat, pts = "Commun", 0.5
    elif hits >= 1:
        cat, pts = "Banal", 0.1
    else:
        return {"erreur": "Hors-sujet par rapport au thème actuel de Bitou."}

    gain = round(min(pts, QUOTA_RECHERCHE_JOUR - v["pts_recherche"]), 2)
    v["pts_recherche"] = round(v["pts_recherche"] + gain, 2)
    v["deja_dit"].append(clean)
    v["historique"].append({"cat": cat, "pts": gain})
    _appliquer_points(bitou, gain, f"Recherche {cat}")
    return {"ok": True, "categorie": cat, "points": gain}


def _epreuve_du_jour(p):
    """Tire 5 questions, une seule fois par partie (stable entre les appels)."""
    ep = getattr(p, "_epreuve_brevet", None)
    if not ep:
        idx = random.sample(range(len(EPREUVE_BREVET_POOL)), 5)
        ep = {"idx": idx, "pos": 0, "bonnes": 0, "finie": False}
        p._epreuve_brevet = ep
    return ep


def repondre_epreuve_brevet(bitou, choix):
    p = bitou.vie.p
    if getattr(p, "jour", 1) < 7:
        return {"erreur": "L'épreuve n'est disponible qu'à partir du Jour 7."}
    ep = _epreuve_du_jour(p)
    if ep["finie"]:
        return {"erreur": "Épreuve déjà passée."}
    try:
        choix = int(choix)
    except (TypeError, ValueError):
        return {"erreur": "Choix invalide."}

    _, _, bonne = EPREUVE_BREVET_POOL[ep["idx"][ep["pos"]]]
    if choix == bonne:
        ep["bonnes"] += 1
    ep["pos"] += 1

    if ep["pos"] >= len(ep["idx"]):
        ep["finie"] = True
        _appliquer_points(bitou, float(ep["bonnes"]), "Épreuve du Brevet")
    return {"ok": True}


def infos_veille(bitou):
    p = bitou.vie.p
    v = _etat_veille(p)
    _, theme = _theme_actuel(bitou)

    epreuve = None
    if getattr(p, "jour", 1) >= 7:
        ep = _epreuve_du_jour(p)
        if not ep["finie"]:
            q, choix, _ = EPREUVE_BREVET_POOL[ep["idx"][ep["pos"]]]
            epreuve = {"question": q, "choix": choix,
                       "num": ep["pos"] + 1, "total": len(ep["idx"])}
        else:
            epreuve = {"finie": True, "score": ep["bonnes"], "total": len(ep["idx"])}

    return {
        "titre": theme["titre"],
        "suggestion": theme["suggestion"],
        "pts_recherche": v["pts_recherche"],
        "quota": QUOTA_RECHERCHE_JOUR,
        "historique": v["historique"][-5:],
        "epreuve": epreuve,
    }
