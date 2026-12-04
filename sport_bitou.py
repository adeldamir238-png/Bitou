# sport_bitou.py — 9 Disciplines, Entraînement 4h/semaine sur 1 mois (4 sem.), Détection stricte & Carrière Pro

SPORTS = {
    "foot": {
        "nom": "⚽ Football",
        "criteres": ("forme", "popularite", "amis"),
        "exigences": {"sante": 90, "forme": 60},
        "brevet_min": 50,
        "abonnement": 35.0,
        "cout_seance": 0,
    },
    "athletisme": {
        "nom": "🏃 Athlétisme",
        "criteres": ("forme", "energie", "harmonie"),
        "exigences": {"sante": 88, "energie": 65, "harmonie": 55},
        "brevet_min": 50,
        "abonnement": 25.0,
        "cout_seance": 0,
    },
    "boxe": {
        "nom": "🥊 Boxe",
        "criteres": ("forme", "mental", "confiance"),
        "exigences": {"sante": 90, "mental": 65, "hygiene": 65},
        "brevet_min": 50,
        "abonnement": 40.0,
        "cout_seance": 0,
    },
    "rugby": {
        "nom": "🏉 Rugby",
        "criteres": ("forme", "sante", "amis"),
        "exigences": {"sante": 90, "forme": 65, "amis": 50},
        "brevet_min": 50,
        "abonnement": 35.0,
        "cout_seance": 0,
    },
    "natation": {
        "nom": "🏊 Natation",
        "criteres": ("forme", "sommeil", "hygiene"),
        "exigences": {"sante": 88, "hygiene": 75, "sommeil": 60},
        "brevet_min": 55,
        "abonnement": 45.0,
        "cout_seance": 4,
    },
    "tennis": {
        "nom": "🎾 Tennis",
        "criteres": ("forme", "intellect", "creativite"),
        "exigences": {"sante": 85, "intellect": 35, "harmonie": 60},
        "brevet_min": 60,
        "abonnement": 65.0,
        "cout_seance": 6,
    },
    "judo": {
        "nom": "🥋 Judo",
        "criteres": ("forme", "mental", "harmonie"),
        "exigences": {"sante": 88, "harmonie": 65, "mental": 65},
        "brevet_min": 55,
        "abonnement": 40.0,
        "cout_seance": 4,
    },
    "handball": {
        "nom": "🤾 Handball",
        "criteres": ("forme", "amis", "creativite"),
        "exigences": {"sante": 88, "forme": 60, "popularite": 50},
        "brevet_min": 50,
        "abonnement": 35.0,
        "cout_seance": 0,
    },
    "karting": {
        "nom": "🏎️ Karting",
        "criteres": ("creativite", "intellect", "energie"),
        "exigences": {"sante": 85, "creativite": 45, "harmonie": 60},
        "brevet_min": 60,
        "abonnement": 120.0,
        "cout_seance": 20,
    },
}

TITRES_NIVEAU = {
    0: "Hors club (Entraînement libre)",
    1: "Niv. 1 · Licencié Club",
    2: "Niv. 2 · Compétiteur régional",
    3: "Niv. 3 · Espoir national (Sportif Pro débloqué !)",
    4: "Niv. 4 · Champion national",
    5: "Niv. 5 · Légende mondiale",
}


def init_sport(p):
    if not hasattr(p, "sport_choisi"):
        p.sport_choisi = "foot"
    if not hasattr(p, "niveaux_sport"):
        p.niveaux_sport = {k: {"xp": 0, "niv": 0, "licencie": False, "semaines_4h": 0} for k in SPORTS}
    if not hasattr(p, "sport_objectif_h"):
        p.sport_objectif_h = 0
    if not hasattr(p, "sport_fait_h"):
        p.sport_fait_h = 0
    if not hasattr(p, "match_programme"):
        p.match_programme = False
    if not hasattr(p, "jv_objectif_h"):
        p.jv_objectif_h = 0
    if not hasattr(p, "jv_fait_h"):
        p.jv_fait_h = 0
        


def evaluer_aptitudes(bitou):
    """Calcule l'aptitude, les critères manquants (1 mois à 4h/sem + santé + Brevet) et le niveau."""
    p = bitou.vie.p
    init_sport(p)
    brevet = round(p.note_brevet() if hasattr(p, "note_brevet") else getattr(bitou.vie, "note_brevet", lambda: 50.0)(), 1)

    res = {}
    for k, info in SPORTS.items():
        vals = [p.s.get(c, 50) for c in info["criteres"]]
        score = round(sum(vals) / len(vals), 1)
        prog = p.niveaux_sport.setdefault(k, {"xp": 0, "niv": 0, "licencie": False, "semaines_4h": 0})
        manques = []
        for stat, min_v in info["exigences"].items():
            if p.s.get(stat, 0) < min_v:
                manques.append(f"{stat.capitalize()} {int(p.s.get(stat, 0))}/{min_v}")
        if brevet < info["brevet_min"]:
            manques.append(f"Brevet {brevet}/{info['brevet_min']}")
        sem_ok = prog.get("semaines_4h", 0)
        if sem_ok < 4:
            manques.append(f"Assiduité 4h/sem : {sem_ok}/4 sem.")
        if p.statut("rage_de_dents"):
            manques.append("Soigner rage de dents")

        res[k] = {
            "nom": info["nom"],
            "aptitude": score,
            "abonnement": info["abonnement"],
            "cout_seance": info["cout_seance"],
            "licencie": bool(prog.get("licencie", False)),
            "semaines_4h": sem_ok,
            "manques": manques,
            "niv": prog["niv"],
            "xp": prog["xp"],
            "titre": TITRES_NIVEAU.get(prog["niv"], ""),
            "pro_pret": prog["niv"] >= 3,
        }
    return res


def choisir_sport(bitou, sport_id):
    p = bitou.vie.p
    init_sport(p)
    if sport_id not in SPORTS:
        return {"erreur": "Sport inconnu"}
    p.sport_choisi = sport_id
    bitou.vie.dernier_message = f"Discipline sélectionnée : {SPORTS[sport_id]['nom']}."
    return {"ok": True}


def passer_detection_club(bitou):
    """Vérifie les prérequis (1 mois 4h/sem + Santé + Brevet) et encaisse l'abonnement annuel."""
    p = bitou.vie.p
    init_sport(p)
    sid = p.sport_choisi
    info = SPORTS[sid]
    eval_sp = evaluer_aptitudes(bitou)[sid]

    if eval_sp["licencie"]:
        return {"erreur": f"Tu es déjà licencié au club de {info['nom']} !"}
    if eval_sp["manques"]:
        return {"erreur": "Détection refusée ! Manque : " + " · ".join(eval_sp["manques"])}
    abo = info["abonnement"]
    if float(bitou.solde_usd) < abo:
        return {"erreur": f"Détection validée, mais il faut {abo:.0f} $ pour payer l'abonnement annuel !"}

    bitou.solde_usd = round(float(bitou.solde_usd) - abo, 2)
    p.s["argent"] = float(bitou.solde_usd)
    prog = p.niveaux_sport[sid]
    prog["licencie"] = True
    prog["niv"] = 1
    prog["xp"] = max(prog["xp"], 100)
    p.change("confiance", 8, f"Recruté en club ({info['nom']})", brut=True)
    p.change("popularite", 4, "Entrée en club sportif", brut=True)
    bitou.vie.dernier_message = f"🏅 RECRUTÉ ! Tu intègres officiellement le club de {info['nom']} (-{abo:.0f}$ licence) !"
    return {"ok": True}


def pratiquer_sport_parc(bitou):
    """Accomplit 2h de l'objectif hebdo au Parc."""
    p = bitou.vie.p
    init_sport(p)
    sid = p.sport_choisi
    sp = SPORTS[sid]
    prog = p.niveaux_sport[sid]

    if p.sport_objectif_h <= 0:
        return {"erreur": "Planifie d'abord des heures de Sport dans ton Agenda cette semaine (4h/sem requis) !"}
    if p.sport_fait_h >= p.sport_objectif_h:
        return {"erreur": f"Objectif hebdo déjà accompli ({p.sport_fait_h}h / {p.sport_objectif_h}h) !"}
    if p.s.get("energie", 0) < 15:
        return {"erreur": "Trop fatigué pour t'entraîner (15 Énergie requis) !"}
    if prog["licencie"] and sp["cout_seance"] > 0 and float(bitou.solde_usd) < sp["cout_seance"]:
        return {"erreur": f"Séance club {sp['nom']} : {sp['cout_seance']} $ requis !"}

    if prog["licencie"] and sp["cout_seance"] > 0:
        bitou.solde_usd = round(float(bitou.solde_usd) - sp["cout_seance"], 2)
        p.s["argent"] = float(bitou.solde_usd)

    p.sport_fait_h = min(p.sport_objectif_h, p.sport_fait_h + 2)
    p.change("energie", -14, f"Entraînement {sp['nom']}", brut=True)
    p.change("faim", 10, "Dépense sportive", brut=True)
    p.change("forme", 3, sp["nom"], brut=True)
    p.change("stress", -6, "Sport", brut=True)

    if prog["licencie"]:
        apt = evaluer_aptitudes(bitou)[sid]["aptitude"]
        gain_xp = int(20 + apt * 0.25)
        prog["xp"] += gain_xp
        nouveau_niv = min(5, prog["xp"] // 100)
        up = ""
        if nouveau_niv > prog["niv"]:
            prog["niv"] = nouveau_niv
            up = f" 🎉 {TITRES_NIVEAU[nouveau_niv]}"
        bitou.vie.dernier_message = f"{sp['nom']} (Club) : {p.sport_fait_h}h/{p.sport_objectif_h}h (+{gain_xp} XP){up}"
    else:
        bitou.vie.dernier_message = f"{sp['nom']} : {p.sport_fait_h}h/{p.sport_objectif_h}h cette semaine (objectif 4h/sem pendant 4 sem.)."

    return {"ok": True}


def jouer_match_programme(bitou):
    p = bitou.vie.p
    init_sport(p)
    if not p.match_programme:
        return {"erreur": "Programme d'abord un Match entre amis dans ton Agenda !"}
    if p.jour % 7 not in (6, 0):
        return {"erreur": "Les matchs programmés se jouent le week-end (Samedi ou Dimanche) !"}

    p.match_programme = False
    sid = p.sport_choisi
    sp = SPORTS[sid]
    prog = p.niveaux_sport[sid]
    p.change("energie", -15, "Match du week-end", brut=True)
    p.change("popularite", 5, "Match entre amis", brut=True)
    p.change("amis", 5, "Esprit d'équipe", brut=True)
    p.change("forme", 2, "Match", brut=True)
    if prog["licencie"]:
        prog["xp"] += 35
        prog["niv"] = min(5, prog["xp"] // 100)
    bitou.vie.dernier_message = f"🏆 Match de {sp['nom']} disputé avec les amis (+5 Popularité, +5 Amis) !"
    return {"ok": True}


def cloture_semaine_sport(p):
    """Chaque dimanche soir : valide la semaine si Bitou a accompli au moins 4h de sport au Parc."""
    init_sport(p)
    sid = p.sport_choisi
    prog = p.niveaux_sport[sid]
    if p.sport_fait_h >= 4:
        prog["semaines_4h"] = min(4, prog.get("semaines_4h", 0) + 1)
        p.change("forme", 3, "Semaine sportive (4h) validée", brut=True)
        p.s["harmonie"] = round(max(0.0, min(100.0, p.s.get("harmonie", 50.0) + 3.0)), 1)
        
    else:
        if p.sport_objectif_h > 0 or prog.get("semaines_4h", 0) > 0:
            prog["semaines_4h"] = max(0, prog.get("semaines_4h", 0) - 1)
            p.change("forme", -2, "Semaine sportive incomplète (<4h)", brut=True)
    p.sport_objectif_h = 0
    p.sport_fait_h = 0

def jouer_console_agenda(bitou):
    """Accomplit 1h de l'objectif Jeux Vidéo programmé dans l'Agenda."""
    p = bitou.vie.p
    init_sport(p)
    if p.jv_objectif_h <= 0:
        return {"erreur": "Planifie d'abord des heures de Jeux vidéo dans ton Agenda !"}
    if p.jv_fait_h >= p.jv_objectif_h:
        return {"erreur": f"Temps de jeu déjà accompli ({p.jv_fait_h}h / {p.jv_objectif_h}h) !"}
    if p.s.get("energie", 0) < 8:
        return {"erreur": "Trop fatigué pour jouer (8 Énergie requis) !"}

    p.jv_fait_h = min(p.jv_objectif_h, p.jv_fait_h + 1)
    p.change("creativite", 5, "Session gaming programmée", brut=True)
    p.change("stress", -7, "Détente console", brut=True)
    p.change("plaisir", 6, "Jeux vidéo", brut=True)
    p.change("energie", -5, "Concentration écran", brut=True)
    bitou.vie.dernier_message = f"🎮 Session Console : {p.jv_fait_h}h / {p.jv_objectif_h}h accomplies (+5 Créativité, -7 Stress) !"
    return {"ok": True}
    
    
