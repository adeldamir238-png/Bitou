import datetime
import random

PROGRAMME_3EME = {
    "maths": [
        "1. Arithmétique & Nombres premiers",
        "2. Calcul littéral & Identités remarquables",
        "3. Puissances & Notation scientifique",
        "4. Fonctions linéaires & Affines",
        "5. Statistiques (médiane, quartiles)",
        "6. Probabilités & Loi des grands nombres",
        "7. Théorème de Pythagore",
        "8. Théorème de Thalès",
        "9. Trigonométrie (cos, sin, tan)",
        "10. Géométrie dans l'espace",
        "11. Algorithmique : Variables & Boucles",
        "12. Mini-algorithme de décision",
    ],
    "sciences": [
        "1. Atomes, Ions & Transformations chimiques",
        "2. Mouvement, Gravitation & Puissance (P=UI)",
        "3. Ondes, Signaux & Lumière",
        "4. Génétique & ADN (SVT)",
        "5. Corps humain, Cerveau & Immunité",
        "6. Planète Terre, Climat & Énergies",
    ],
    "techno": [
        "1. Chaîne d'information & d'énergie",
        "2. Modélisation 3D & CAO",
        "3. Architecture des réseaux informatiques",
        "4. Cybersécurité & Protection des données",
        "5. Objets connectés & Systèmes embarqués",
        "6. Projet Pluritechnologique Brevet",
    ],
    "histoire": [
        "1. La Première Guerre mondiale (1914-1918)",
        "2. Totalitarismes & Krach de 1929",
        "3. La Seconde Guerre mondiale (1939-1945)",
        "4. Guerre froide & Construction européenne",
        "5. Aires urbaines & Espaces productifs",
        "6. Union européenne & Territoires",
        "7. EMC : Démocratie, Citoyenneté & Justice",
        "8. Économie : Offre, demande & inflation",
    ],
    "francais": [
        "1. Se raconter, se représenter",
        "2. Dénoncer les travers de la société",
        "3. Visions poétiques du monde",
        "4. Agir dans la cité : discours & persuasion",
        "5. Progrès & rêves scientifiques",
        "6. Grammaire, Syntaxe & Orthographe",
        "7. Méthode de l'Argumentation Brevet",
    ],
    "anglais": [
        "1. Daily Life, School & Future Projects",
        "2. Media, News & Digital World",
        "3. Travel & English-Speaking Cultures",
        "4. History, Icons & Civil Rights",
        "5. Environment & Tech Innovation",
        "6. Grammar & Communication Brevet",
    ],
}

TACHES_QUOTIDIENNES = [
    ("douche", "🚿 Prendre une douche", 15, "matin"),
    ("dents_matin", "🪥 Se brosser les dents (matin)", 15, "matin"),
    ("lit", "🛏️ Faire son lit & aérer la chambre", 10, "matin"),
    ("cafe", "☕ Petit-déjeuner / café équilibré", 15, "matin"),
    ("sac", "🎒 Préparer son sac & vérifier l'agenda", 5, "matin"),
    ("mains", "👟 Se laver les mains & se changer", 10, "aprem"),
    ("gouter", "🍎 Prendre un goûter équilibré", 15, "aprem"),
    ("bureau", "🧹 Ranger son bureau & trier ses affaires", 20, "aprem"),
    ("poubelles", "🗑️ Sortir les poubelles / tâches maison", 15, "aprem"),
    ("plantes", "🌱 Nourrir l'animal / arroser les plantes", 15, "aprem"),
    ("diner", "🍽️ Dîner équilibré & débarrasser", 30, "soir"),
    ("vetements", "👕 Préparer ses vêtements du lendemain", 10, "soir"),
    ("dents_soir", "🪥 Se brosser les dents (soir)", 15, "soir"),
    ("ecrans_off", "📵 Couper les écrans 30 min avant dormir", 20, "soir"),
    ("planifier", "📓 Planifier ses objectifs du jour", 15, "matin"),
    ("etirements", "🧘 Étirements & respiration", 10, "matin"),
    ("lessive", "🧺 Faire sa lessive & plier le linge", 20, "aprem"),
    ("bilan_perso", "📑 Bilan & budget personnel", 20, "soir"),
]

CARRIERES_INFO = {
    "informaticien": {"nom": "💻 Informaticien / Architecte IA", "salaire": 180, "req": "Maths & Techno >= 14/20"},
    "comptable": {"nom": "📊 Comptable / Analyste Financier", "salaire": 160, "req": "Maths & Histoire-Éco >= 13/20"},
    "juridique": {"nom": "⚖️ Domaine Juridique (Juriste / Avocat)", "salaire": 200, "req": "Français & Histoire-EMC >= 14/20"},
    "mecanicien": {"nom": "🔧 Mécanicien Électronique & Auto", "salaire": 130, "req": "Techno & Sciences >= 12/20"},
    "secretaire": {"nom": "📋 Secrétaire / Assistant de Direction", "salaire": 110, "req": "Organisation >= 60% & Français >= 11/20"},
}

ARTICLES_SHOP = {
    "montre_connectee": {"nom": "⌚ Montre Connectée Sport", "cout": 90, "bonus": "+15% Ponctualité & +10% Santé", "cat": "Tech"},
    "costume_trader": {"nom": "👔 Costume Sur-Mesure", "cout": 180, "bonus": "+15 Réputation & +10 Sociabilité", "cat": "Mode"},
    "setup_pro": {"nom": "🖥️ Setup 3 Écrans OLED", "cout": 420, "bonus": "+10% Érudition & +15 Organisation", "cat": "Tech"},
    "guitare": {"nom": "🎸 Guitare Acoustique", "cout": 130, "bonus": "+20% Santé Mentale & +12 Culture", "cat": "Passion"},
    "velo_route": {"nom": "🚴 Vélo de Route Carbone", "cout": 290, "bonus": "+20% Santé Physique & Énergie", "cat": "Passion"},
}


class MoteurVie:
  def __init__(self):
    self.reinitialiser()

  def reinitialiser(self):
    self.date_debut = str(datetime.date.today())
    self.jours_experience = 0.0
    self.dernier_age_anniv = 14
    self.jour_courant = str(datetime.date.today())
    self.choix_faits_aujourdhui = 0
    self.max_choix_jour = 3
    self.reputation = 50
    self.culture = 15
    self.sante_mentale = 80
    self.sante_buccale = 85
    self.organisation = 50
    self.ponctualite = 50
    self.rigueur = 50
    self.hygiene_corporelle = 85
    self.stress = 20
    self.articles_achetes = []
    self.generation = 1
    self.heritage_cumule = 0.0
    self.ancetres = []
    self.taches_faites_jour = []
    self.minutes_routine_jour = 0
    self.bonus_ordre_jour = False
    self.auto_plan_fin = 0.0
    self.veillee_faite = False
    self.reveil_difficile = False
    self.edt_semaine = {}
    self.edt_semaine_num = -1
    self.edt_valide = False
    self.notes = {"maths": 11.0, "sciences": 11.5, "techno": 12.0, "histoire": 11.0, "francais": 11.5, "anglais": 11.0}
    self.chapitres_valides = {"maths": 0, "sciences": 0, "techno": 0, "histoire": 0, "francais": 0, "anglais": 0}
    self.lecon_en_cours = {"matiere": "maths", "lecture_faite": False}
    self.brevet_obtenu = None
    self.voie_18ans = None
    self.carriere = None
    self.echelon_carriere = 1
    self.attitudes = {
        "gourmandise": 35, "combattant": 40, "mefiance": 45, "tetu": 30,
        "orgueil": 25, "jalousie": 20, "hypocrisie": 15, "experience": 10,
    }
    self.club = None
    self.rdv_actif = None
    self.sante_rdv = None
    self.aac_statut = "non_elig"
    self.aac_km = 0
    self.en_couple = False
    self.nom_partenaire = "Léa"
    self.complicite = 0
    self.sms_lea = None
    self.peine_coeur = 0
    self.imprevu_actif = None
    self.dernier_message = "Bitou démarre sa 3ème (14 ans) : organise sa routine, ses leçons et ses objectifs."

  def exporter_dict(self):
    return self.__dict__.copy()

  def importer_dict(self, data):
    if not isinstance(data, dict):
      return
    for k, v in data.items():
      if hasattr(self, k):
        setattr(self, k, v)

  def calculer_age(self, bitou=None):
    try:
      d0 = datetime.date.fromisoformat(self.date_debut)
      jours_reels = max(0, (datetime.date.today() - d0).days)
    except Exception:
      jours_reels = 0
    return max(14, 14 + int((jours_reels + self.jours_experience) // 7))

  def info_calendrier(self):
    try:
      dt0 = datetime.datetime.fromisoformat(self.date_debut)
      sec = max(0.0, (datetime.datetime.now() - dt0).total_seconds())
    except Exception:
      sec = 0.0
    jours_eq = (sec / 86400.0) + self.jours_experience
    jours_f = jours_eq * (365.0 / 7.0)
    j_int = int(jours_f)
    frac = jours_f - j_int
    d_sim = datetime.date(2026, 9, 1) + datetime.timedelta(days=j_int)
    j_sem = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
    idx = d_sim.weekday()
    est_we = idx >= 5
    h_sim = int((10 + frac * 14) if est_we else (6 + frac * 16))
    mois = ["", "Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
    plan_ok = datetime.datetime.now().timestamp() < getattr(self, "auto_plan_fin", 0.0)
    return {
        "cle_jour": d_sim.isoformat(),
        "texte": f"📅 {j_sem[idx]} {d_sim.day} {mois[d_sim.month]} — {h_sim:02d}h00",
        "idx_sem": idx,
        "est_we": est_we,
        "heure": h_sim,
        "plan_actif": plan_ok,
    }

  def _get_energie(self, bitou):
    return int(getattr(bitou, "satiete", 80))

  def _set_energie(self, bitou, val):
    bitou.satiete = max(5, min(100, int(val)))

  def _get_soc(self, bitou):
    return int(getattr(bitou, "personnalite", 0))

  def _set_soc(self, bitou, val):
    bitou.personnalite = max(-100, min(100, int(val)))

  def _generer_sms_lea(self):
    self.sms_lea = random.choice([
        {
            "texte": "💬 SMS de Léa : « Tu viens me voir après les cours ou tu restes encore sur tes courbes ? »",
            "oui": "❤️ Aller la voir (+12 Complicité, -12 Énergie)",
            "non": "📈 Rester sur mes écrans (-12 Complicité, +2% Érudition)",
        },
        {
            "texte": "💬 SMS de Léa : « On révise ensemble ce soir ? Je peux t'aider en français et anglais ! »",
            "oui": "📚 Réviser à deux (+10 Complicité, +3% Érudition)",
            "non": "😴 Trop fatigué ce soir (-8 Complicité)",
        },
    ])

  def verifier_nouveau_jour(self, bitou):
    cal = self.info_calendrier()
    auj = cal["cle_jour"]
    age = self.calculer_age(bitou)

    if age > self.dernier_age_anniv:
      self.dernier_age_anniv = age
      bitou.solde_usd += 500
      self._set_soc(bitou, self._get_soc(bitou) + 8)
      self.dernier_message = f"🎂🎉 JOYEUX ANNIVERSAIRE ({age} ans) ! La famille t'offre +500$ !"

    if self.jour_courant != auj:
      nb_faites = len(self.taches_faites_jour)
      self.jour_courant = auj
      self.choix_faits_aujourdhui = 0
      self.taches_faites_jour = []
      self.minutes_routine_jour = 0
      self.reveil_difficile = getattr(self, "veillee_faite", False)
      self.veillee_faite = False
      if self.reveil_difficile:
        self._set_energie(bitou, self._get_energie(bitou) - 15)
        self.ponctualite = max(10, self.ponctualite - 5)
      if cal["plan_actif"]:
        self.taches_faites_jour = ["douche", "dents_matin", "lit", "cafe", "sac", "bureau", "diner", "dents_soir"]
        self.rigueur = min(100, self.rigueur + 3)
        self.organisation = min(100, self.organisation + 3)
        self.sante_buccale = min(100, self.sante_buccale + 10)
      elif nb_faites < 3:
        self.hygiene_corporelle = max(10, self.hygiene_corporelle - 10)
        self.rigueur = max(10, self.rigueur - 4)
        self.sante_mentale = max(10, self.sante_mentale - 6)
        bitou.sante = max(10, bitou.sante - 4)
        self.dernier_message = "⚠️ Journée négligée : -10% Hygiène, -4% Rigueur et moral en baisse !"
      self.sante_buccale = max(0, self.sante_buccale - 15)
      if self.sante_buccale < 55 and self.sante_rdv is None:
        self.sante_rdv = {"type": "dentiste", "boule_ventre": True}
      if self.peine_coeur > 0:
        self.peine_coeur = max(0, self.peine_coeur - 10)
      if self.en_couple:
        self.complicite = max(0, self.complicite - 5)
        if self.complicite == 0:
          self.en_couple = False
          self.sms_lea = None
          self.peine_coeur = 100
          self.sante_mentale = max(10, self.sante_mentale - 15)
          self.dernier_message = f"💔 {self.nom_partenaire} a rompu car tu la négligeais... Peine de cœur à 100%."
        elif self.sms_lea is None:
          self._generer_sms_lea()
      if self.imprevu_actif is None and random.random() < 0.25:
        self.generer_imprevu(bitou)

  def etat_agenda(self, bitou):
    cal = self.info_calendrier()
    age = self.calculer_age(bitou)
    if cal["est_we"]:
      phase = "🌞 Week-end libre (Compétitions, sorties & petits boulots)"
    elif age >= 18:
      phase = "💼 Journée active (Études supérieures chez les parents ou Carrière)"
    elif 8 <= cal["heure"] < 17:
      classe = {14: "3ème", 15: "Seconde", 16: "Première", 17: "Terminale"}.get(age, "Lycée")
      phase = f"🏫 Au collège/lycée ({classe}) — Cours en journée"
    elif 17 <= cal["heure"] < 20:
      phase = "🎒 Retour des cours (Routine, leçons & devoirs maison)"
    else:
      phase = "🌙 Soirée à la maison (Révisions, routine soir & écrans)"

    multi = 1.0 + (self.organisation - 50) * 0.004 + (self.culture * 0.003)
    if self.sante_mentale < 40:
      multi -= 0.25
    if self.sante_rdv and self.sante_rdv.get("boule_ventre"):
      multi -= 0.20
    return {
        "phase": phase,
        "est_weekend": cal["est_we"],
        "multi_apprentissage": round(max(0.4, multi), 2),
        "choix_restants": max(0, self.max_choix_jour - self.choix_faits_aujourdhui),
        "moyenne_generale": round(sum(self.notes.values()) / max(1, len(self.notes)), 2),
    }

  def generer_imprevu(self, bitou):
    self.imprevu_actif = random.choice([
        {
            "id": "bagarre",
            "titre": "🥊 Altercation à la sortie",
            "desc": "Un provocateur cherche les ennuis devant tout le monde.",
            "choix": [("🧠 Garder son sang-froid", "calme"), ("👊 Répondre aux poings", "poings")],
        },
        {
            "id": "engueulade",
            "titre": "🗣️ Engueulade à la maison",
            "desc": "On lui reproche d'avoir négligé sa chambre et ses tâches.",
            "choix": [("🤝 S'excuser et ranger", "excuse"), ("😤 Claquer la porte", "claque")],
        },
    ])

  def enregistrer_edt(self, bitou, form_data):
    self.edt_semaine = {}
    nrj = self._get_energie(bitou)
    soc = self._get_soc(bitou)
    g_rig, g_hyg, g_soc, g_erud, g_usd, malus_nuit = 0, 0, 0, 0, 0, 0
    for d in range(7):
      m = form_data.get(f"matin_{d}", "routine_full")
      s = form_data.get(f"soir_{d}", "devoirs")
      n = form_data.get(f"nuit_{d}", "dormir")
      self.edt_semaine[str(d)] = {"matin": m, "soir": s, "nuit": n}
      if m == "routine_full":
        g_rig += 2
        g_hyg += 2
      elif m == "boulot_matin":
        g_usd += 15
      elif m == "grasse_mat":
        g_rig -= 1
      if s == "devoirs":
        g_erud += 1
        for mat in self.notes:
          self.notes[mat] = min(20.0, round(self.notes[mat] + 0.15, 1))
      elif s == "sport":
        g_soc += 2
        self.sante_mentale = min(100, self.sante_mentale + 2)
      elif s == "trading":
        g_erud += 2
      elif s == "lea" and self.en_couple:
        self.complicite = min(100, self.complicite + 3)
      elif s == "boulot":
        g_usd += 18
      if n != "dormir":
        if n == "veillee_code":
          g_erud += 1
        elif n == "veillee_amis":
          g_soc += 2
        if d < 5:
          malus_nuit += 1
    self.rigueur = max(10, min(100, self.rigueur + g_rig))
    self.organisation = max(10, min(100, self.organisation + g_rig))
    self.hygiene_corporelle = max(10, min(100, self.hygiene_corporelle + g_hyg))
    self._set_soc(bitou, soc + g_soc)
    bitou.connaissances = min(100, bitou.connaissances + g_erud)
    bitou.solde_usd += g_usd
    self._set_energie(bitou, nrj - (malus_nuit * 5))
    self.edt_valide = True
    try:
      dt0_edt = datetime.datetime.fromisoformat(self.date_debut)
      sec_ec = max(0.0, (datetime.datetime.now() - dt0_edt).total_seconds())
    except Exception:
      sec_ec = 0.0
    self.edt_semaine_num = int((sec_ec + (self.jours_experience * 86400.0)) // (7.0 * (7.0 / 365.0) * 86400.0))
    self.dernier_message = f"📅✅ Emploi du temps validé ! (+{g_rig}% Rigueur, +{g_soc} Soc., +{g_erud}% Érud., +{g_usd}$)"

  def executer_action(self, bitou, action, param=""):
    self.verifier_nouveau_jour(bitou)
    nrj = self._get_energie(bitou)
    soc = self._get_soc(bitou)

    if action == "repos_3d":
      self._set_energie(bitou, nrj + 25)
      self.sante_mentale = min(100, self.sante_mentale + 10)
      self.stress = max(0, getattr(self, "stress", 20) - 12)
      self.dernier_message = "🛏️ Repos bien mérité : +25% Énergie, +10% Santé Mentale !"

    elif action == "tache_quotidienne":
      tache_info = next((t for t in TACHES_QUOTIDIENNES if t[0] == param), None)
      if not tache_info:
        return
      tid, nom, mins, _ = tache_info
      if tid in self.taches_faites_jour:
        self.dernier_message = f"✅ {nom} est déjà fait pour aujourd'hui !"
        return
      ids_ordre = [t[0] for t in TACHES_QUOTIDIENNES]
      idx_actuel = ids_ordre.index(tid)
      dans_ordre = all(ids_ordre[i] in self.taches_faites_jour for i in range(idx_actuel))
      self.taches_faites_jour.append(tid)
      self.minutes_routine_jour += mins
      if "dents" in tid:
        self.sante_buccale = min(100, self.sante_buccale + 12)
      if tid in ("lit", "bureau", "vetements", "sac"):
        self.organisation = min(100, self.organisation + 5)
        self.sante_mentale = min(100, self.sante_mentale + 4)
      if tid in ("douche", "mains", "ecrans_off"):
        bitou.sante = min(100, bitou.sante + 3)
        self.hygiene_corporelle = min(100, self.hygiene_corporelle + 5)
      if tid in ("cafe", "gouter", "diner"):
        self._set_energie(bitou, nrj + 10)
      if dans_ordre and len(self.taches_faites_jour) >= 3:
        self.ponctualite = min(100, self.ponctualite + 6)
        self.organisation = min(100, self.organisation + 5)
        self.dernier_message = f"⏰✨ {nom} fait DANS L'ORDRE ! +6 Ponctualité, +5 Organisation."
      else:
        self.dernier_message = f"✅ {nom} ({mins} min) accompli !"

    elif action == "etudier_lecon":
      mat = param if param in PROGRAMME_3EME else self.lecon_en_cours.get("matiere", "maths")
      idx = self.chapitres_valides.get(mat, 0)
      chaps = PROGRAMME_3EME[mat]
      if idx >= len(chaps):
        self.dernier_message = f"🎓 Tous les chapitres de {mat.upper()} sont validés !"
        return
      if nrj < 12:
        self.dernier_message = "🥱 Bitou est trop fatigué pour étudier ! Fais une pause."
        return
      chap_nom = chaps[idx]
      if self.lecon_en_cours.get("matiere") == mat and self.lecon_en_cours.get("lecture_faite"):
        self._set_energie(bitou, nrj - 15)
        self._set_soc(bitou, soc - 3)
        self.chapitres_valides[mat] = idx + 1
        self.lecon_en_cours = {"matiere": mat, "lecture_faite": False}
        bonus_org = 0.6 if self.organisation >= 65 else 0.0
        self.notes[mat] = min(20.0, round(self.notes[mat] + 1.2 + bonus_org, 1))
        bitou.connaissances = min(100, bitou.connaissances + 2)
        self.jours_experience += 0.25
        self.dernier_message = f"✍️✅ Exercices réussis sur « {chap_nom} » ! Note {mat.upper()} : {self.notes[mat]}/20."
      else:
        self._set_energie(bitou, nrj - 10)
        self.lecon_en_cours = {"matiere": mat, "lecture_faite": True}
        self.dernier_message = f"📖 Leçon lue : « {chap_nom} ». Clique encore pour faire les exercices !"

    elif action == "passer_brevet":
      moy = sum(self.notes.values()) / max(1, len(self.notes))
      if moy >= 10.0:
        mention = "Très Bien" if moy >= 16 else ("Bien" if moy >= 14 else ("Assez Bien" if moy >= 12 else "Passable"))
        self.brevet_obtenu = f"Brevet Mention {mention} ({moy:.1f}/20)"
        bitou.xp = min(100, bitou.xp + 30)
        bitou.solde_usd += 100
        self.reputation = min(100, self.reputation + 15)
        self.dernier_message = f"🎓🏆 BREVET OBTENU ({mention}, {moy:.1f}/20) ! +100$ de récompense familiale !"
      else:
        self.dernier_message = f"📉 Moyenne insuffisante ({moy:.1f}/20). Il faut au moins 10/20 pour le Brevet !"

    elif action == "choisir_voie_18":
      self.voie_18ans = param
      self.dernier_message = f"🎯 Voie choisie à 18 ans : {param.replace('_', ' ').title()}."

    elif action == "choisir_carriere":
      if param in CARRIERES_INFO:
        self.carriere = param
      
