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
        self.dernier_message = f"💼 Carrière choisie : {CARRIERES_INFO[param]['nom']}."

    elif action == "travailler_carriere":
      if self.carriere in CARRIERES_INFO and nrj >= 15:
        info = CARRIERES_INFO[self.carriere]
        gain = int(info["salaire"] * (1 + (self.echelon_carriere - 1) * 0.2))
        bitou.solde_usd += gain
        self._set_energie(bitou, nrj - 15)
        self.stress = min(100, getattr(self, "stress", 20) + 8)
        self.jours_experience += 0.5
        self.dernier_message = f"💼 Journée de travail accomplie ({info['nom']}) : +{gain}$ gagnés !"

    elif action == "acheter_plan_auto":
      mois = int(param) if param in ("1", "2") else 1
      cout = 100 * mois
      if bitou.solde_usd >= cout:
        bitou.solde_usd -= cout
        self.auto_plan_fin = datetime.datetime.now().timestamp() + (mois * 7 * 86400)
        self.dernier_message = f"📅 Auto-Planification activée pour {mois} mois !"

    elif action == "veillee_nuit":
      self.veillee_faite = True
      if param == "coder":
        bitou.connaissances = min(100, bitou.connaissances + 4)
        self.dernier_message = "💻 Veillée Code : +4% Érudition (attention au réveil à 06h00 !)."
      else:
        self._set_soc(bitou, soc + 8)
        self.dernier_message = "🎉 Veillée Amis : +8 Sociabilité (attention au réveil à 06h00 !)."

    elif action == "amour":
      if param == "rencontre":
        self.en_couple = True
        self.complicite = 40
        self._generer_sms_lea()
        self.dernier_message = f"❤️ Tu es désormais en couple avec {self.nom_partenaire} !"
      elif param == "repondre_oui" and self.sms_lea:
        self.complicite = min(100, self.complicite + 12)
        self._set_energie(bitou, nrj - 10)
        bitou.connaissances = min(100, bitou.connaissances + 2)
        self.sms_lea = None
        self.dernier_message = "❤️ Moment complice avec Léa (+12 Complicité) !"
      elif param == "repondre_non" and self.sms_lea:
        self.complicite = max(0, self.complicite - 10)
        bitou.connaissances = min(100, bitou.connaissances + 2)
        self.sms_lea = None
        self.dernier_message = "📈 Tu as privilégié tes écrans (-10 Complicité)."
      elif param == "sortie_couple" and bitou.solde_usd >= 15:
        bitou.solde_usd -= 15
        self.complicite = min(100, self.complicite + 15)
        self.sante_mentale = min(100, self.sante_mentale + 10)
        self.dernier_message = "💑 Sortie romantique réussie (-15$, +15 Complicité) !"
      elif param == "rupture":
        self.en_couple = False
        self.complicite = 0
        self.sms_lea = None
        self.peine_coeur = 60
        self.dernier_message = "💔 Rupture actée."

    elif action == "aller_rdv_sante":
      self.sante_rdv = None
      self.sante_buccale = 100
      self.sante_mentale = min(100, self.sante_mentale + 10)
      self.dernier_message = "🦷✅ Rendez-vous médical honoré : santé buccale à 100% !"

    elif action == "soin_sante":
      if param == "psy" and bitou.solde_usd >= 40:
        bitou.solde_usd -= 40
        self.sante_mentale = min(100, self.sante_mentale + 25)
        self.stress = max(0, getattr(self, "stress", 20) - 25)
        self.peine_coeur = max(0, self.peine_coeur - 30)
        self.dernier_message = "🧠 Séance bien-être : +25% Santé Mentale, -25% Stress !"
      elif param == "sport":
        self._set_energie(bitou, nrj - 10)
        bitou.sante = min(100, bitou.sante + 12)
        self.stress = max(0, getattr(self, "stress", 20) - 15)
        self.dernier_message = "🏃 Séance de sport : +12% Santé Physique, -15% Stress !"

    elif action == "resoudre_imprevu" and self.imprevu_actif:
      if param in ("calme", "excuse"):
        self.reputation = min(100, self.reputation + 8)
        self.sante_mentale = min(100, self.sante_mentale + 5)
        self.dernier_message = "🧠 Sang-froid exemplaire : +8 Réputation !"
      else:
        self.reputation = max(0, self.reputation - 10)
        bitou.sante = max(10, bitou.sante - 10)
        self.dernier_message = "💥 Réaction impulsive : -10 Réputation, -10 Santé."
      self.imprevu_actif = None

    elif action == "acheter_shop" and param in ARTICLES_SHOP:
      art = ARTICLES_SHOP[param]
      achetes = getattr(self, "articles_achetes", [])
      if param not in achetes and bitou.solde_usd >= art["cout"]:
        bitou.solde_usd -= art["cout"]
        achetes.append(param)
        self.articles_achetes = achetes
        self.reputation = min(100, self.reputation + 10)
        self.sante_mentale = min(100, self.sante_mentale + 10)
        self.dernier_message = f"🛍️ Achat effectué : {art['nom']} !"

    elif action == "transmettre_dynastie":
      age = self.calculer_age(bitou)
      if age >= 25 or bitou.niveau >= 10:
        cap = round(bitou.solde_usd + (bitou.solde_btc * bitou.prix_btc) + bitou.epargne_usd, 2)
        self.ancetres = getattr(self, "ancetres", [])
        self.ancetres.insert(0, f"Gén.{getattr(self, 'generation', 1)} — Bitou ({age} ans, Niv.{bitou.niveau}, {cap:,.0f}$)")
        self.generation = getattr(self, "generation", 1) + 1
        self.heritage_cumule = getattr(self, "heritage_cumule", 0.0) + cap
        bitou.solde_usd = max(1000.0, round(cap * 0.6, 2))
        bitou.solde_btc = 0.0
        bitou.niveau = 1
        bitou.xp = 0
        self.date_debut = str(datetime.date.today())
        self.jours_experience = 0.0
        self.dernier_age_anniv = 14
        self.dernier_message = f"🌳 Héritage transmis à la Génération {self.generation} avec {bitou.solde_usd:,.0f}$ !"

  def generer_html_vie(self, bitou):
    ag = self.etat_agenda(bitou)
    age = self.calculer_age(bitou)
    taches_html = ""
    for tid, nom, mins, _ in TACHES_QUOTIDIENNES:
      fait = tid in self.taches_faites_jour
      bg = "rgba(16,185,129,0.2)" if fait else "#0f172a"
      brd = "#10b981" if fait else "#334155"
      taches_html += (
          f"<form action='/vie/tache_quotidienne/{tid}' method='post' style='display:inline-block;margin:2px;'>"
          f"<button type='submit' {'disabled' if fait else ''} style='padding:5px 8px;border-radius:7px;"
          f"background:{bg};color:{'#6ee7b7' if fait else '#e2e8f0'};border:1px solid {brd};font-size:11px;cursor:pointer;'>"
          f"{'✅ ' if fait else ''}{nom} ({mins}m)</button></form>"
      )
    mat_html = ""
    for m, chaps in PROGRAMME_3EME.items():
      idx = self.chapitres_valides.get(m, 0)
      note = self.notes.get(m, 11.0)
      chap_txt = chaps[idx] if idx < len(chaps) else "🎉 Programme terminé !"
      etape = "✍️ Faire les exercices" if (self.lecon_en_cours.get("matiere") == m and self.lecon_en_cours.get("lecture_faite")) else "📖 Lire la leçon"
      mat_html += (
          "<div style='padding:8px;margin-bottom:6px;background:#0f172a;border-radius:8px;border:1px solid #334155;'>"
          f"<div style='display:flex;justify-content:space-between;font-size:12px;'><b>{m.upper()}</b><span>Note : <b>{note}/20</b> ({idx}/{len(chaps)})</span></div>"
          f"<div style='font-size:11px;color:#94a3b8;margin:4px 0;'>{chap_txt}</div>"
          f"<form action='/vie/etudier_lecon/{m}' method='post' style='margin:0;'>"
          f"<button type='submit' style='padding:5px 10px;border-radius:6px;border:none;background:#0284c7;color:white;font-size:11px;'>{etape}</button></form></div>"
      )
    car_html = ""
    if age >= 18:
      car_html += "<div class='card'><h3>🎓 Orientation & Carrières (18+ ans)</h3>"
      if not self.voie_18ans:
        car_html += (
            "<form action='/vie/choisir_voie_18/etudes_parents' method='post' style='margin-bottom:6px;'>"
            "<button type='submit' style='width:100%;padding:8px;border-radius:8px;background:#7c3aed;color:white;border:none;'>🎓 Études Supérieures chez les Parents</button></form>"
            "<form action='/vie/choisir_voie_18/vie_active' method='post'>"
            "<button type='submit' style='width:100%;padding:8px;border-radius:8px;background:#059669;color:white;border:none;'>💼 Entrer dans la Vie Active</button></form>"
        )
      for cid, info in CARRIERES_INFO.items():
        car_html += (
            f"<form action='/vie/choisir_carriere/{cid}' method='post' style='margin-top:6px;'>"
            "<button type='submit' style='width:100%;padding:7px;border-radius:8px;background:#1e293b;color:white;border:1px solid #475569;text-align:left;font-size:12px;'>"
            f"{info['nom']} — {info['salaire']}$/j ({info['req']})</button></form>"
        )
      if self.carriere:
        car_html += (
            "<form action='/vie/travailler_carriere' method='post' style='margin-top:8px;'>"
            "<button type='submit' style='width:100%;padding:9px;border-radius:8px;background:#d97706;color:white;border:none;font-weight:bold;'>💼 Aller travailler aujourd'hui</button></form>"
        )
      car_html += "</div>"

    cal = self.info_calendrier()
    jours_c = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
    cols_h = "".join(f"<th style='padding:4px;background:#1e293b;border:1px solid #334155;'>{j}</th>" for j in jours_c)
    row_m, row_s, row_n = "", "", ""
    for d in range(7):
      cur = self.edt_semaine.get(str(d), {})
      vm, vs, vn = cur.get("matin", "routine_full"), cur.get("soir", "devoirs"), cur.get("nuit", "dormir")
      st_sel = "background:#0f172a;color:white;border:1px solid #475569;font-size:10px;padding:3px;border-radius:4px;width:74px;"
      row_m += f"<td style='padding:3px;border:1px solid #334155;'><select name='matin_{d}' style='{st_sel}'><option value='routine_full' {'selected' if vm=='routine_full' else ''}>🚿 Routine</option><option value='grasse_mat' {'selected' if vm=='grasse_mat' else ''}>😴 Grasse mat</option><option value='boulot_matin' {'selected' if vm=='boulot_matin' else ''}>💵 Job (+15$)</option></select></td>"
      row_s += f"<td style='padding:3px;border:1px solid #334155;'><select name='soir_{d}' style='{st_sel}'><option value='devoirs' {'selected' if vs=='devoirs' else ''}>📚 Leçons</option><option value='sport' {'selected' if vs=='sport' else ''}>⚽ Sport</option><option value='trading' {'selected' if vs=='trading' else ''}>📈 Trading</option><option value='lea' {'selected' if vs=='lea' else ''}>❤️ Léa</option><option value='boulot' {'selected' if vs=='boulot' else ''}>💼 Job (+18$)</option></select></td>"
      row_n += f"<td style='padding:3px;border:1px solid #334155;'><select name='nuit_{d}' style='{st_sel}'><option value='dormir' {'selected' if vn=='dormir' else ''}>🛌 Dormir</option><option value='veillee_code' {'selected' if vn=='veillee_code' else ''}>🌙 Code</option><option value='veillee_amis' {'selected' if vn=='veillee_amis' else ''}>🎉 Amis</option></select></td>"

    brevet_badge = f"<div style='margin:6px 0;color:#4ade80;font-weight:bold;font-size:12px;'>🏅 {self.brevet_obtenu}</div>" if self.brevet_obtenu else ""
    return (
        "<div class='card' id='zone-edt'><h3>📊 Emploi du Temps Hebdomadaire (Lun → Dim)</h3>"
        "<div style='overflow-x:auto;'><table style='width:100%;border-collapse:collapse;font-size:11px;text-align:center;'>"
        f"<tr><th style='padding:4px;background:#0f172a;border:1px solid #334155;'>Créneau</th>{cols_h}</tr>"
        f"<tr><td style='padding:4px;font-weight:bold;border:1px solid #334155;'>🌅 Matin</td>{row_m}</tr>"
        f"<tr><td style='padding:4px;font-weight:bold;border:1px solid #334155;'>🌆 Soir</td>{row_s}</tr>"
        f"<tr><td style='padding:4px;font-weight:bold;border:1px solid #334155;'>🌙 Nuit</td>{row_n}</tr>"
        "</table></div>"
        "<button type='button' onclick=\"var fd=new URLSearchParams();document.querySelectorAll('#zone-edt select').forEach(function(s){fd.append(s.name,s.value);});fetch('/vie/valider_edt',{method:'POST',body:fd}).then(function(){window.location.href='/?tab=vie';});\" style='width:100%;margin-top:8px;padding:10px;background:#10b981;color:#fff;border:none;border-radius:8px;font-weight:bold;cursor:pointer;'>✅ Valider mon Emploi du Temps</button></div>"
        "<div class='card'><h3>🗓️ Semainier & Routine Quotidienne</h3>"
        f"<p style='font-size:12px;color:#a7f3d0;font-weight:bold;'>{cal['texte']} • {age} ans</p>"
        f"<p style='font-size:12px;'>📏 Rigueur : <b>{self.rigueur}%</b> | 🧼 Hygiène : <b>{self.hygiene_corporelle}%</b> | 🦷 Dents : <b>{self.sante_buccale}%</b> | ⏰ Ponctualité : <b>{self.ponctualite}%</b></p>"
        "<div style='display:flex;gap:6px;margin-bottom:8px;'>"
        "<form action='/vie/acheter_plan_auto/1' method='post' style='flex:1;margin:0;'><button type='submit' style='width:100%;padding:6px;border-radius:6px;background:#0369a1;color:white;border:none;font-size:11px;'>📅 Auto 1 mois (100$)</button></form>"
        "<form action='/vie/acheter_plan_auto/2' method='post' style='flex:1;margin:0;'><button type='submit' style='width:100%;padding:6px;border-radius:6px;background:#4338ca;color:white;border:none;font-size:11px;'>📅 Auto 2 mois (200$)</button></form></div>"
        f"<div>{taches_html}</div></div>"
        f"<div class='card'><h3>📚 Programme Officiel 3ème (Moyenne : {ag['moyenne_generale']}/20)</h3>{mat_html}{brevet_badge}"
        "<form action='/vie/passer_brevet' method='post' style='margin-top:8px;'><button type='submit' style='width:100%;padding:9px;border-radius:8px;background:#16a34a;color:white;border:none;font-weight:bold;'>🎓 Passer l'Examen du Brevet</button></form></div>"
        f"{car_html}"
    )

  def generer_html_caractere(self, bitou):
    att_html = "".join(
        f"<div style='margin-bottom:6px;font-size:12px;'><div style='display:flex;justify-content:space-between;'><span>{k.capitalize()}</span><b>{v}%</b></div>"
        f"<div style='background:#0f172a;height:7px;border-radius:4px;'><div style='background:#38bdf8;width:{v}%;height:7px;border-radius:4px;'></div></div></div>"
        for k, v in self.attitudes.items()
    )
    lea_html = "<div class='card'><h3>❤️ Vie Sentimentale & Léa</h3>"
    if self.en_couple:
      lea_html += f"<p style='font-size:12px;'>En couple avec <b>{self.nom_partenaire}</b> — Complicité : <b>{self.complicite}%</b></p>"
      if self.sms_lea:
        lea_html += (
            f"<div style='background:#1e1b4b;padding:10px;border-radius:8px;border:1px solid #6366f1;margin-bottom:8px;'><p style='font-size:12px;margin-bottom:8px;'>{self.sms_lea['texte']}</p>"
            f"<form action='/vie/amour/repondre_oui' method='post' style='margin-bottom:5px;'><button type='submit' style='width:100%;padding:7px;border-radius:6px;background:#16a34a;color:white;border:none;font-size:11px;'>{self.sms_lea['oui']}</button></form>"
            f"<form action='/vie/amour/repondre_non' method='post'><button type='submit' style='width:100%;padding:7px;border-radius:6px;background:#dc2626;color:white;border:none;font-size:11px;'>{self.sms_lea['non']}</button></form></div>"
        )
      lea_html += (
          "<form action='/vie/amour/sortie_couple' method='post' style='margin-bottom:6px;'><button type='submit' style='width:100%;padding:8px;border-radius:8px;background:#db2777;color:white;border:none;'>💑 Sortie romantique (-15$, +15 Complicité)</button></form>"
          "<form action='/vie/amour/rupture' method='post'><button type='submit' style='width:100%;padding:7px;border-radius:8px;background:#334155;color:#fca5a5;border:none;font-size:11px;'>💔 Rompre</button></form>"
      )
    else:
      lea_html += (
          f"<p style='font-size:12px;color:#94a3b8;'>Célibataire (Peine de cœur : {self.peine_coeur}%)</p>"
          "<form action='/vie/amour/rencontre' method='post'><button type='submit' style='width:100%;padding:8px;border-radius:8px;background:#e11d48;color:white;border:none;'>❤️ Sortir avec Léa</button></form>"
      )
    lea_html += "</div>"
    return f"<div class='card'><h3>💭 État d'Esprit & Humeur</h3><p style='font-size:12px;color:#fbbf24;'>« {self.dernier_message} »</p></div>{lea_html}<div class='card'><h3>🎭 Jauges de Caractère</h3>{att_html}</div>"

  def generer_html_shopping(self, bitou):
    achetes = getattr(self, "articles_achetes", [])
    cartes = ""
    for aid, info in ARTICLES_SHOP.items():
      deja = aid in achetes
      cartes += (
          "<div style='padding:10px;background:#0f172a;border-radius:10px;border:1px solid #334155;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;'>"
          f"<div><span style='font-size:10px;color:#38bdf8;font-weight:bold;'>{info['cat']}</span><br><b>{info['nom']}</b><br><small style='color:#94a3b8;'>{info['bonus']}</small></div>"
          f"<form action='/vie/acheter_shop/{aid}' method='post' style='margin:0;'>"
          f"<button type='submit' {'disabled' if deja or bitou.solde_usd < info['cout'] else ''} style='padding:8px 12px;border-radius:8px;background:{'#10b981' if deja else '#0284c7'};color:white;border:none;font-size:12px;font-weight:bold;'>{'✅ Acquis' if deja else str(info['cout']) + '$'}</button></form></div>"
      )
    return f"<div class='card'><h3>🛍️ Boutique Tech, Mode & Passions</h3><p style='font-size:12px;color:#94a3b8;'>Équipe Bitou pour améliorer sa réputation, son organisation et son équilibre mental.</p>{cartes}</div>"

  def generer_html_sante(self, bitou):
    stress = getattr(self, "stress", 20)
    rdv_bloc = "<form action='/vie/aller_rdv_sante' method='post' style='margin-bottom:8px;'><button type='submit' style='width:100%;padding:8px;border-radius:8px;background:#f59e0b;color:black;border:none;font-weight:bold;'>🦷 Honorer le RDV Dentiste</button></form>" if self.sante_rdv else ""
    return (
        "<div class='card'><h3>🩺 Bilan Santé Mentale & Physique</h3>"
        f"<p style='font-size:12px;'>❤️ Santé Physique : <b>{bitou.sante}%</b> | 🧠 Santé Mentale : <b>{self.sante_mentale}%</b></p>"
        f"<p style='font-size:12px;'>😰 Stress : <b>{stress}%</b> | 🦷 Hygiène Buccale : <b>{self.sante_buccale}%</b> | 💔 Peine de cœur : <b>{self.peine_coeur}%</b></p>"
        f"{rdv_bloc}"
        "<div style='display:flex;gap:8px;'>"
        "<form action='/vie/soin_sante/sport' method='post' style='flex:1;margin:0;'><button type='submit' style='width:100%;padding:9px;border-radius:8px;background:#10b981;color:white;border:none;font-size:12px;'>🏃 Sport (-10 Énergie, +12 Santé)</button></form>"
        "<form action='/vie/soin_sante/psy' method='post' style='flex:1;margin:0;'><button type='submit' style='width:100%;padding:9px;border-radius:8px;background:#7c3aed;color:white;border:none;font-size:12px;'>🧠 Thérapie (40$, +25 Mental)</button></form>"
        "</div></div>"
    )

  def generer_html_dynastie(self, bitou):
    age = self.calculer_age(bitou)
    gen = getattr(self, "generation", 1)
    herit = getattr(self, "heritage_cumule", 0.0)
    ancetres = getattr(self, "ancetres", [])
    liste_anc = "".join(f"<div style='padding:6px;background:#0f172a;border-radius:6px;margin-bottom:4px;font-size:12px;'>{a}</div>" for a in ancetres) or "<p style='font-size:12px;color:#94a3b8;'>Aucun ancêtre enregistré pour le moment.</p>"
    dis = "" if (age >= 25 or bitou.niveau >= 10) else "disabled"
    return (
        "<div class='card'><h3>🌳 Dynastie & Héritage Familial</h3>"
        f"<p style='font-size:12px;'>👑 Génération actuelle : <b>Génération {gen}</b> ({age} ans) | 💰 Patrimoine transmis cumulé : <b>{herit:,.2f} $</b></p>"
        "<p style='font-size:11px;color:#94a3b8;'>Disponible dès 25 ans ou Niveau 10 : transmet 60% de ton capital total à ton héritier qui redémarre à 14 ans.</p>"
        f"<form action='/vie/transmettre_dynastie' method='post' style='margin-bottom:12px;'><button type='submit' {dis} style='width:100%;padding:10px;border-radius:8px;background:#d97706;color:white;border:none;font-weight:bold;'>👑 Transmettre l'Héritage à la Génération {gen + 1}</button></form>"
        f"<h4 style='font-size:13px;margin:0 0 6px 0;'>📜 Lignée des Générations</h4>{liste_anc}</div>"
    )


      
