import random

FILIERES = {
    "lycee_general": {
        "nom": "Lycée Général (Bac Général — Sciences, Éco & Maths)",
        "type": "Général",
        "min_brevet": 58,
        "bonus_livre": ["physique", "brevet", "invest"],
        "debouches": ["Ingénieur IA / Data", "Trader Quantitatif", "Médecin", "Avocat", "Architecte", "Chercheur"],
    },
    "bac_pro_num": {
        "nom": "Lycée Pro — Bac Pro Cybersécurité, Informatique & Réseaux (CIEL)",
        "type": "Professionnel",
        "min_brevet": 45,
        "bonus_livre": ["python", "cyber"],
        "debouches": ["Développeur Web/IA", "Technicien Cybersécurité", "Admin Réseaux"],
    },
    "bac_pro_meca": {
        "nom": "Lycée Pro — Bac Pro Maintenance & Mécanique Industrielle",
        "type": "Professionnel",
        "min_brevet": 42,
        "bonus_livre": ["mecanique", "physique"],
        "debouches": ["Technicien Aéronautique", "Mécanicien Spécialisé", "Chef d'Atelier"],
    },
    "bac_pro_commerce": {
        "nom": "Lycée Pro — Bac Pro Métiers du Commerce & Gestion",
        "type": "Professionnel",
        "min_brevet": 44,
        "bonus_livre": ["finance", "invest"],
        "debouches": ["Gestionnaire Patrimoine", "Entrepreneur", "Conseiller Clientèle"],
    },
}

QUESTIONS_BREVET = [
    {"matiere": "Maths", "q": "Si un triangle a des côtés de 3 cm, 4 cm et 5 cm, est-il rectangle ?", "choix": ["Oui (3²+4²=5²)", "Non", "Impossible à savoir"], "rep": 0},
    {"matiere": "Français", "q": "Quel temps exprime une action passée soudaine dans un récit ?", "choix": ["Imparfait", "Passé simple", "Futur antérieur"], "rep": 1},
    {"matiere": "Histoire-Géo", "q": "En quelle année a été signée la Déclaration des droits de l'homme ?", "choix": ["1789", "1848", "1914"], "rep": 0},
    {"matiere": "Sciences", "q": "Quelle est l'unité légale de la puissance électrique ?", "choix": ["Le Volt (V)", "Le Watt (W)", "L'Ampère (A)"], "rep": 1},
    {"matiere": "EMC", "q": "À partir de quel âge a-t-on le droit de vote en France ?", "choix": ["16 ans", "18 ans", "21 ans"], "rep": 1},
]

QUESTIONS_BAC = [
    {"matiere": "Maths / Logique", "q": "Quelle est la dérivée de f(x) = x² ?", "choix": ["2x", "x", "x³"], "rep": 0},
    {"matiere": "Économie", "q": "Qu'est-ce que l'inflation ?", "choix": ["La hausse durable des prix", "La baisse du chômage", "Un taux d'intérêt nul"], "rep": 0},
    {"matiere": "Philosophie", "q": "Qui a écrit « Je pense, donc je suis » ?", "choix": ["Descartes", "Platon", "Kant"], "rep": 0},
    {"matiere": "Sciences / Numérique", "q": "En binaire, combien vaut 101 ?", "choix": ["3", "5", "7"], "rep": 1},
    {"matiere": "Culture Pro", "q": "Dans un bilan comptable, l'Actif doit toujours être égal au :", "choix": ["Chiffre d'affaires", "Passif", "Résultat net"], "rep": 1},
]


class ParcoursScolaire:
    def __init__(self):
        self.niveau_etude = "College"  # College -> Lycee -> Diplome_Bac
        self.filiere_id = None
        self.brevet_obtenu = False
        self.brevet_note = 0.0
        self.brevet_mention = ""
        self.bac_obtenu = False
        self.bac_note = 0.0
        self.bac_mention = ""
        self.examen_en_cours = None  # {"type": "brevet"|"bac", "idx": 0, "bonnes": 0}
        self.ceremonie_a_afficher = None
        self.lettres = []  # [{"titre": ..., "statut": "ADMIS"|"REFUSE", "texte": ...}]

    def demarrer_examen(self, type_ex="brevet"):
        if type_ex == "brevet" and self.brevet_obtenu:
            return False, "Tu as déjà obtenu ton Brevet !"
        if type_ex == "bac" and (not self.brevet_obtenu or self.bac_obtenu):
            return False, "Il faut d'abord valider le Brevet et être au Lycée."
        self.examen_en_cours = {"type": type_ex, "idx": 0, "bonnes": 0}
        return True, f"Épreuve officielle du {type_ex.upper()} lancée !"

    def repondre_examen(self, bitou, choix_idx):
        ex = self.examen_en_cours
        if not ex:
            return False, "Aucun examen en cours."
        banque = QUESTIONS_BREVET if ex["type"] == "brevet" else QUESTIONS_BAC
        q_act = banque[ex["idx"]]
        if int(choix_idx) == q_act["rep"]:
            ex["bonnes"] += 1
        ex["idx"] += 1
        if ex["idx"] < len(banque):
            return True, "Réponse enregistrée, question suivante !"

        # Fin de l'examen : calcul note finale (contrôle continu + épreuve)
        base = getattr(bitou, "brevet", 50)
        note = round(min(20.0, max(5.0, (base / 100.0) * 12.0 + ex["bonnes"] * 1.6)), 2)
        mention = "Très Bien" if note >= 16 else ("Bien" if note >= 14 else ("Assez Bien" if note >= 12 else ("Admis sans mention" if note >= 10 else "Recalé")))
        admis = note >= 10.0
        type_ex = ex["type"]
        self.examen_en_cours = None

        if not admis:
            self.lettres.insert(0, {
                "titre": f"Résultat Officiel — {type_ex.upper()}",
                "statut": "REFUSE",
                "texte": f"Note finale : {note}/20. Révise avec Soren et retente la session de rattrapage !",
            })
            return True, f"Échec ({note}/20). Retente après quelques révisions !"

        if type_ex == "brevet":
            self.brevet_obtenu = True
            self.brevet_note = note
            self.brevet_mention = mention
        else:
            self.bac_obtenu = True
            self.bac_note = note
            self.bac_mention = mention
            self.niveau_etude = "Diplome_Bac"

        bitou.xp += 50
        bitou.solde_usd = round(bitou.solde_usd + 100.0, 2)
        self.ceremonie_a_afficher = {
            "diplome": "Diplôme National du Brevet" if type_ex == "brevet" else f"Baccalauréat ({FILIERES.get(self.filiere_id, {}).get('type', 'Général')})",
            "note": note,
            "mention": mention,
            "prime": 100.0,
        }
        if hasattr(bitou, "soren"):
            bitou.soren.log_recit(f"🎓 CÉRÉMONIE : Bitou décroche son {type_ex.upper()} ({note}/20 — Mention {mention}) +100 $ !")
        return True, f"Félicitations ! {type_ex.upper()} obtenu avec {note}/20 ({mention}) !"

    def postuler_lycee(self, bitou, filiere_id):
        if not self.brevet_obtenu:
            return False, "Obtiens d'abord ton Brevet pour envoyer tes vœux !"
        if filiere_id not in FILIERES:
            return False, "Filière inconnue."
        f = FILIERES[filiere_id]
        livres_lus = getattr(bitou.soren, "livres_lus", []) if hasattr(bitou, "soren") else []
        bonus = sum(4 for b in f["bonus_livre"] if b in livres_lus)
        score_dossier = getattr(bitou, "brevet", 50) + bonus + (self.brevet_note - 10) * 2
        if score_dossier >= f["min_brevet"]:
            self.filiere_id = filiere_id
            self.niveau_etude = "Lycee"
            self.lettres.insert(0, {
                "titre": f"Admission Officielle — {f['nom']}",
                "statut": "ADMIS",
                "texte": f"La commission d'affectation a le plaisir de vous annoncer votre ADMISSION en {f['nom']} (Score dossier : {int(score_dossier)} pts). Préparez désormais votre Baccalauréat !",
            })
            if hasattr(bitou, "soren"):
                bitou.soren.log_recit(f"✉️ Lettre reçue : ADMIS en {f['nom']} !")
            return True, f"ADMIS en {f['nom']} !"
        else:
            self.lettres.insert(0, {
                "titre": f"Décision d'Affectation — {f['nom']}",
                "statut": "REFUSE",
                "texte": f"Votre dossier ({int(score_dossier)}/{f['min_brevet']} pts requis) est insuffisant pour cette filière. Lisez les livres spécialisés ou postulez en Lycée Professionnel.",
            })
            return True, f"Refusé en {f['nom']} ({int(score_dossier)}/{f['min_brevet']} pts)."

    def exporter_dict(self):
        q_courante = None
        if self.examen_en_cours:
            banque = QUESTIONS_BREVET if self.examen_en_cours["type"] == "brevet" else QUESTIONS_BAC
            q = banque[self.examen_en_cours["idx"]]
            q_courante = {"type": self.examen_en_cours["type"], "num": self.examen_en_cours["idx"] + 1, "total": len(banque), **q}
        return {
            "niveau_etude": self.niveau_etude,
            "filiere_id": self.filiere_id,
            "filiere_nom": FILIERES.get(self.filiere_id, {}).get("nom", "Collège (3e)"),
            "brevet_obtenu": self.brevet_obtenu,
            "brevet_note": self.brevet_note,
            "brevet_mention": self.brevet_mention,
            "bac_obtenu": self.bac_obtenu,
            "bac_note": self.bac_note,
            "bac_mention": self.bac_mention,
            "examen": q_courante,
            "ceremonie": self.ceremonie_a_afficher,
            "lettres": self.lettres[:6],
            "filieres": {k: {"nom": v["nom"], "type": v["type"], "min": v["min_brevet"], "debouches": v["debouches"]} for k, v in FILIERES.items()},
        }

    def importer_dict(self, d):
        if not isinstance(d, dict):
            return
        for k in ["niveau_etude", "filiere_id", "brevet_obtenu", "brevet_note", "brevet_mention",
                  "bac_obtenu", "bac_note", "bac_mention", "lettres"]:
            if k in d:
                setattr(self, k, d[k])
