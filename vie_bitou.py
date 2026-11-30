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
    "informaticien": {
        "nom": "💻 Informaticien / Architecte IA",
        "salaire": 180,
        "req": "Maths & Techno >= 14/20",
    },
    "comptable": {
        "nom": "📊 Comptable / Analyste Financier",
        "salaire": 160,
        "req": "Maths & Histoire-Éco >= 13/20",
    },
    "juridique": {
        "nom": "⚖️ Domaine Juridique (Juriste / Avocat)",
        "salaire": 200,
        "req": "Français & Histoire-EMC >= 14/20",
    },
    "mecanicien": {
        "nom": "🔧 Mécanicien Électronique & Auto",
        "salaire": 130,
        "req": "Techno & Sciences >= 12/20",
    },
    "secretaire": {
        "nom": "📋 Secrétaire / Assistant de Direction",
        "salaire": 110,
        "req": "Organisation >= 60% & Français >= 11/20",
    },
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
      
    self.taches_faites_jour = []
    self.minutes_routine_jour = 0
    self.bonus_ordre_jour = False
    self.auto_plan_fin = 0.0
    self.veillee_faite = False
    self.reveil_difficile = False
    self.edt_semaine = {}
    self.edt_semaine_num = -1
    self.edt_valide = False
      
      
    self.notes = {
        "maths": 11.0,
        "sciences": 11.5,
        "techno": 12.0,
        "histoire": 11.0,
        "francais": 11.5,
        "anglais": 11.0,
    }
    self.chapitres_valides = {
        "maths": 0,
        "sciences": 0,
        "techno": 0,
        "histoire": 0,
        "francais": 0,
        "anglais": 0,
    }
    self.lecon_en_cours = {"matiere": "maths", "lecture_faite": False}
    self.brevet_obtenu = None
    self.voie_18ans = None
    self.carriere = None
    self.echelon_carriere = 1
    self.attitudes = {
        "gourmandise": 35,
        "combattant": 40,
        "mefiance": 45,
        "tetu": 30,
        "orgueil": 25,
        "jalousie": 20,
        "hypocrisie": 15,
        "experience": 10,
    }
    self.club = None
    self.rdv_actif = None
    self.sante_rdv = None
    self.aac_statut = "non_elig"
    self.aac_km = 0
    self.aac_services_faits = 0
    self.aac_services_requis = 8
    self.en_couple = False
    self.nom_partenaire = "Léa"
    self.complicite = 0
    self.sms_lea = None
    self.peine_coeur = 0
    self.imprevu_actif = None
    self.dernier_message = (
        "Bitou démarre sa 3ème (14 ans) : organise sa routine, ses leçons et"
        " ses objectifs."
    )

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
    age = 14 + int((jours_reels + self.jours_experience) // 7)
    return max(14, age)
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
    mois = [
        "", "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
        "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
    ]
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
    return int(getattr(bitou, "satiete", getattr(bitou, "energie", 80)))

  def _set_energie(self, bitou, val):
    v = max(5, min(100, int(val)))
    if hasattr(bitou, "satiete"):
      bitou.satiete = v
    if hasattr(bitou, "energie"):
      bitou.energie = v

  def _get_soc(self, bitou):
    return int(getattr(bitou, "personnalite", getattr(bitou, "sociabilite", 0)))

  def _set_soc(self, bitou, val):
    v = max(-100, min(100, int(val)))
    if hasattr(bitou, "personnalite"):
      bitou.personnalite = v
    if hasattr(bitou, "sociabilite"):
      bitou.sociabilite = v

  def _generer_sms_lea(self):
    scenarios = [
        {
            "texte": (
                "💬 SMS de Léa : « Tu viens me voir après les cours ou tu restes"
                " encore sur tes courbes ? »"
            ),
            "oui": "❤️ Aller la voir (+12 Complicité, -12 Énergie)",
            "non": "📈 Rester sur mes écrans (-12 Complicité, +2% Érudition)",
        },
        {
            "texte": (
                "💬 SMS de Léa : « On révise ensemble ce soir ? Je peux"
                " t'aider en français et anglais ! »"
            ),
            "oui": "📚 Réviser à deux (+10 Complicité, +3% Érudition)",
            "non": "😴 Trop fatigué ce soir (-8 Complicité)",
        },
    ]
    self.sms_lea = random.choice(scenarios)

  def verifier_nouveau_jour(self, bitou):
    cal = self.info_calendrier()
    auj = cal["cle_jour"]
    age = self.calculer_age(bitou)

    if age > self.dernier_age_anniv:
      self.dernier_age_anniv = age
      bitou.solde_usd += 500
      self._set_soc(bitou, self._get_soc(bitou) + 8)
      self.dernier_message = (
          f"🎂🎉 JOYEUX ANNIVERSAIRE ({age} ans) ! La famille t'offre +500$ !"
      )

    if age >= 16 and self.aac_statut == "non_elig":
      self.aac_statut = "choix_requis"

    if self.jour_courant != auj:
      nb_faites = len(self.taches_faites_jour)
      self.jour_courant = auj
      self.choix_faits_aujourdhui = 0
      self.taches_faites_jour = []
      self.minutes_routine_jour = 0
      self.bonus_ordre_jour = False
      self.reveil_difficile = getattr(self, "veillee_faite", False)
      self.veillee_faite = False
      if self.reveil_difficile:
        self._set_energie(bitou, self._get_energie(bitou) - 15)
        self.ponctualite = max(10, self.ponctualite - 5)
      if cal["plan_actif"]:
        self.taches_faites_jour = [
            "douche", "dents_matin", "lit", "cafe",
            "sac", "bureau", "diner", "dents_soir"
        ]
        self.rigueur = min(100, getattr(self, "rigueur", 50) + 3)
        self.organisation = min(100, self.organisation + 3)
        self.sante_buccale = min(100, self.sante_buccale + 10)
      elif nb_faites < 3:
        self.hygiene_corporelle = max(
            10, getattr(self, "hygiene_corporelle", 85) - 10
        )
        self.rigueur = max(10, getattr(self, "rigueur", 50) - 4)
        self.sante_mentale = max(10, self.sante_mentale - 6)
        bitou.sante = max(10, getattr(bitou, "sante", 90) - 4)
        self.dernier_message = (
            "⚠️ Semaine négligée : -10% Hygiène, -4% Rigueur et moral en baisse !"
            )
          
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
          self.dernier_message = (
              f"💔 {self.nom_partenaire} a rompu car tu la négligeais..."
              " Peine de cœur à 100%."
          )
        elif self.sms_lea is None:
          self._generer_sms_lea()
      if self.imprevu_actif is None and random.random() < 0.25:
        self.generer_imprevu(bitou)

  def etat_agenda(self, bitou):
    maintenant = datetime.datetime.now()
    est_weekend = maintenant.weekday() >= 5
    heure = maintenant.hour
    age = self.calculer_age(bitou)
    if est_weekend:
      phase = "🌞 Week-end libre (Compétitions, sorties & petits boulots)"
    elif age >= 18:
      phase = (
          "💼 Journée active (Études supérieures chez les parents ou Carrière)"
      )
    elif 8 <= heure < 17:
      classe = {14: "3ème", 15: "Seconde", 16: "Première", 17: "Terminale"}.get(
          age, "Lycée"
      )
      phase = f"🏫 Au collège/lycée ({classe}) — Cours en journée"
    elif 17 <= heure < 20:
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
        "est_weekend": est_weekend,
        "multi_apprentissage": round(max(0.4, multi), 2),
        "choix_restants": max(
            0, self.max_choix_jour - self.choix_faits_aujourdhui
        ),
        "moyenne_generale": round(
            sum(self.notes.values()) / max(1, len(self.notes)), 2
        ),
    }

  def generer_imprevu(self, bitou):
    self.imprevu_actif = random.choice([
        {
            "id": "bagarre",
            "titre": "🥊 Altercation à la sortie",
            "desc": "Un provocateur cherche les ennuis devant tout le monde.",
            "choix": [
                ("🧠 Garder son sang-froid", "calme"),
                ("👊 Répondre aux poings", "poings"),
            ],
        },
        {
            "id": "engueulade",
            "titre": "🗣️ Engueulade à la maison",
            "desc": "On lui reproche d'avoir négligé sa chambre et ses tâches.",
            "choix": [
                ("🤝 S'excuser et ranger", "excuse"),
                ("😤 Claquer la porte", "claque"),
            ],
        },
    ])
  def enregistrer_edt(self, bitou, form_data):
    cal = self.info_calendrier()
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
    self.rigueur = max(10, min(100, getattr(self, "rigueur", 50) + g_rig))
    self.organisation = max(10, min(100, self.organisation + g_rig))
    self.hygiene_corporelle = max(
        10, min(100, getattr(self, "hygiene_corporelle", 85) + g_hyg)
    )
    self._set_soc(bitou, soc + g_soc)
    bitou.connaissances = min(
        100, getattr(bitou, "connaissances", 0) + g_erud
    )
    bitou.solde_usd += g_usd
    self._set_energie(bitou, nrj - (malus_nuit * 5))
    self.edt_valide = True
    try:
      dt0_edt = datetime.datetime.fromisoformat(self.date_debut)
      sec_ec = max(0.0, (datetime.datetime.now() - dt0_edt).total_seconds())
    except Exception:
      sec_ec = 0.0
    self.edt_semaine_num = int((sec_ec + (self.jours_experience * 86400.0)) // (7.0 * (7.0 / 365.0) * 86400.0))
      
    self.dernier_message = (
        f"📅✅ Emploi du temps validé ! (+{g_rig}% Rigueur, +{g_soc} Soc.,"
        f" +{g_erud}% Érud., +{g_usd}$, malus réveil : {malus_nuit}x)"
        )
      
  def executer_action(self, bitou, action, param=""):
    try:
      self.verifier_nouveau_jour(bitou)
      nrj = self._get_energie(bitou)
      soc = self._get_soc(bitou)

      if action == "tache_quotidienne":
        tache_info = next((t for t in TACHES_QUOTIDIENNES if t[0] == param), None)
        if not tache_info:
          return
        tid, nom, mins, moment = tache_info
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
          bitou.sante = min(100, getattr(bitou, "sante", 90) + 3)
          self.sante_mentale = min(100, self.sante_mentale + 4)
        if tid in ("cafe", "gouter", "diner"):
          self._set_energie(bitou, nrj + 10)
        if dans_ordre and len(self.taches_faites_jour) >= 3:
          self.ponctualite = min(100, self.ponctualite + 6)
          self.organisation = min(100, self.organisation + 5)
          self.sante_mentale = min(100, self.sante_mentale + 3)
          self.dernier_message = (
              f"⏰✨ {nom} ({mins} min) fait DANS L'ORDRE ! +6 Ponctualité,"
              " +5 Organisation, +3 Santé Mentale."
          )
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
          self.dernier_message = "🥱 Bitou est trop fatigué pour étudier ! Fais une pause ou goûter."
          return
        chap_nom = chaps[idx]
        if self.lecon_en_cours.get("matiere") == mat and self.lecon_en_cours.get("lecture_faite"):
          self._set_energie(bitou, nrj - 15)
          self._set_soc(bitou, soc - 3)
          self.chapitres_valides[mat] = idx + 1
          self.lecon_en_cours = {"matiere": mat, "lecture_faite": False}
          bonus_org = 0.6 if self.organisation >= 65 else 0.0
          self.notes[mat] = min(20.0, round(self.notes[mat] + 1.2 + bonus_org, 1))
          bitou.connaissances = min(100, getattr(bitou, "connaissances", 0) + 2)
          self.jours_experience += 0.25
          self.dernier_message = (
              f"✍️✅ Exercices réussis sur « {chap_nom} » ! Note {mat.upper()} :"
              f" {self.notes[mat]}/20 (+2% Érudition, -3 Sociabilité)."
          )
        else:
          self._set_energie(bitou, nrj - 10)
          self.lecon_en_cours = {"matiere": mat, "lecture_faite": True}
          self.dernier_message = (
              f"📖 Leçon lue : « {chap_nom} » (50% assimilée). Clique encore"
              " pour faire les exercices d'application !"
          )

      elif action == "passer_brevet":
        moy = sum(self.notes.values()) / max(1, len(self.notes))
        if moy >= 16:
          self.brevet_obtenu = "Mention Très Bien"
          bitou.solde_usd += 250
          self.reputation = min(100, self.reputation + 15)
        elif moy >= 14:
          self.brevet_obtenu = "Mention Bien"
          bitou.solde_usd += 150
        elif moy >= 10:
          self.brevet_obtenu = "Admis"
          bitou.solde_usd += 80
        else:
          self.brevet_obtenu = "Rattrapage requis"
          self.sante_mentale = max(10, self.sante_mentale - 10)
        self.dernier_message = f"🎓 Résultat Brevet (Moyenne {moy:.1f}/20) : {self.brevet_obtenu} !"

      elif action == "choisir_voie_18":
        if param == "etudes_parents":
          self.voie_18ans = "etudes_parents"
          self.dernier_message = (
              "🎓 Bitou choisit les Études Supérieures chez ses parents (logé"
              " gratuitement pendant ses diplômes) !"
          )
        elif param == "vie_active":
          self.voie_18ans = "vie_active"
          self.dernier_message = (
              "💼 Bitou entre directement dans la vie active et peut prendre son"
                          " indépendance !"
          )

      elif action == "choisir_carriere":
        if param in CARRIERES_INFO:
          self.carriere = param
          self.echelon_carriere = (
              2 if self.voie_18ans == "etudes_parents" else 1
          )
          info = CARRIERES_INFO[param]
          self.dernier_message = f"🚀 Carrière lancée : {info['nom']} !"

      elif action == "travailler_carriere":
        if not self.carriere or self.carriere not in CARRIERES_INFO:
          self.dernier_message = "Choisis d'abord une carrière !"
          return
        if nrj < 20:
          self.dernier_message = "🥱 Trop fatigué pour travailler."
          return
        info = CARRIERES_INFO[self.carriere]
        mult = 1.4 if self.echelon_carriere >= 2 else 1.0
        gain = int(info["salaire"] * mult)
        self._set_energie(bitou, nrj - 20)
        bitou.solde_usd += gain
        self.attitudes["experience"] = min(
            100, self.attitudes["experience"] + 3
        )
        self.jours_experience += 0.25
        self.dernier_message = f"💼 Travail ({info['nom']}) : +{gain}$ !"

      elif action == "prendre_rdv":
        if self.rdv_actif:
          self.dernier_message = "⚠️ Bitou a déjà un service en cours !"
          return
        offres = {
            "voisine": {
                "titre": "👵 Service à Mme Moreau",
                "gain": 22,
                "energie": 18,
                "soc": 7,
                "type": "service",
            },
            "journaux": {
                "titre": "📰 Tournée des journaux",
                "gain": 28,
                "energie": 25,
                "soc": -2,
                "type": "travail",
            },
            "menage": {
                "titre": "🧹 Travaux maison",
                "gain": 15,
                "energie": 15,
                "soc": 3,
                "type": "domestique",
            },
        }
        if param in offres:
          self.rdv_actif = offres[param].copy()
          self.dernier_message = (
              f"📅 Service accepté : {self.rdv_actif['titre']}."
          )

      elif action == "honorer_rdv":
        r = self.rdv_actif
        if not isinstance(r, dict):
          self.dernier_message = "Aucun service actif à honorer."
          return
        if nrj < r.get("energie", 15):
          self.dernier_message = f"🥱 Trop épuisé ({nrj}%) pour ce service !"
          return
        self.rdv_actif = None
        self._set_energie(bitou, nrj - r.get("energie", 15))
        bitou.solde_usd += r.get("gain", 15)
        self._set_soc(bitou, soc + r.get("soc", 0))
        self.reputation = min(100, self.reputation + 8)
        self.jours_experience += 0.15
        if r.get("type") == "domestique" and self.aac_statut == "pacte_parents":
          self.aac_services_faits += 1
        self.dernier_message = (
            f"✅ Service honoré (+{r.get('gain', 15)}$, +8 Réputation)."
        )

      elif action == "seance_sport":
        if nrj < 20:
          self.dernier_message = "🥱 Bitou est trop fatigué pour le sport."
          return
        self._set_energie(bitou, nrj - 25)
        self._set_soc(bitou, soc + 5)
        self.sante_mentale = min(100, self.sante_mentale + 6)
        self.attitudes["combattant"] = min(
            100, self.attitudes["combattant"] + 3
        )
        bitou.xp = min(100, getattr(bitou, "xp", 0) + 15)
        if self.peine_coeur > 0:
          self.peine_coeur = max(0, self.peine_coeur - 15)
        self.dernier_message = (
            "⚽ Séance de sport accomplie (+6 Santé Mentale)."
        )

      elif action == "culture":
        if param == "cinema" and bitou.solde_usd >= 12:
          bitou.solde_usd -= 12
          self.culture = min(100, self.culture + 6)
          self.sante_mentale = min(100, self.sante_mentale + 6)
          self.dernier_message = (
              "🎬 Sortie cinéma (+6 Culture, +6 Santé Mentale)."
          )
        elif param == "livre":
          self.culture = min(100, self.culture + 5)
          bitou.connaissances = min(100, getattr(bitou, "connaissances", 0) + 2)
          self.dernier_message = (
              "📚 Lecture enrichissante (+5 Culture, +2% Érudition)."
          )
        elif param == "musique":
          self.culture = min(100, self.culture + 3)
          self.sante_mentale = min(100, self.sante_mentale + 5)
          self.dernier_message = (
              "🎧 Musique apaisante (+5 Santé Mentale, +3 Culture)."
          )

      elif action == "aller_rdv_sante":
        if not self.sante_rdv:
          return
        self.sante_rdv = None
        self.sante_buccale = 100
        self.sante_mentale = min(100, self.sante_mentale + 10)
        self.dernier_message = (
            "🦷✅ Dentiste/Docteur passé ! Santé buccale à 100%."
        )

      elif action == "choix_aac":
        if param == "solo" and bitou.solde_usd >= 400:
          bitou.solde_usd -= 400
          self.aac_statut = "solo"
          self.dernier_message = "🚗 Conduite accompagnée financée seul !"
        elif param == "pacte":
          self.aac_statut = "pacte_parents"
          self.dernier_message = (
              "🤝 Pacte signé avec les parents (8 tâches maison)."
          )

      elif action == "rouler_aac":
        if self.aac_statut in ("solo", "pacte_parents") and nrj >= 15:
          self._set_energie(bitou, nrj - 15)
          self.aac_km += 250
          if self.aac_km >= 3000:
            self.aac_statut = "permis_ok"
            self.dernier_message = "🎉🚗 PERMIS OBTENU !"
          else:
            self.dernier_message = f"🛣️ Conduite : {self.aac_km}/3 000 km."

      elif action == "amour":
        if param == "rencontre" and not self.en_couple:
          self.en_couple = True
          self.complicite = 50
          self._generer_sms_lea()
          self.dernier_message = (
              f"❤️ Bitou est en couple avec {self.nom_partenaire} !"
          )
        elif param == "repondre_oui" and self.en_couple:
          self.sms_lea = None
          self.complicite = min(100, self.complicite + 12)
          self.sante_mentale = min(100, self.sante_mentale + 5)
          self.dernier_message = (
              f"💕 Moment complice avec {self.nom_partenaire} (+12 Complicité)."
          )
        elif param == "repondre_non" and self.en_couple:
          self.sms_lea = None
          self.complicite = max(0, self.complicite - 12)
          self.dernier_message = "📱 Invitation déclinée (-12 Complicité)."
        elif (
            param == "sortie_couple"
            and self.en_couple
            and bitou.solde_usd >= 15
        ):
          bitou.solde_usd -= 15
          self.complicite = min(100, self.complicite + 15)
          self.dernier_message = (
              f"💑 Sortie réussie avec {self.nom_partenaire} (+15 Complicité)."
          )
        elif param == "rupture" and self.en_couple:
          self.en_couple = False
          self.complicite = 0
          self.peine_coeur = 100
          self.sante_mentale = max(10, self.sante_mentale - 15)
          self.dernier_message = (
              "💔 Rupture douloureuse... Peine de cœur à 100%."
          )

      elif action == "resoudre_imprevu" and self.imprevu_actif:
        self.imprevu_actif = None
        if param in ("calme", "excuse"):
          self.reputation = min(100, self.reputation + 5)
          self.sante_mentale = min(100, self.sante_mentale + 3)
          self.dernier_message = "🧠 Situation désamorcée avec maturité !"
        else:
          self.sante_mentale = max(10, self.sante_mentale - 10)
          self.reputation = max(0, self.reputation - 10)
          self.dernier_message = (
              "😤 Réaction impulsive (-10 Santé Mentale, -10 Réputation)."
          )

      elif action == "choix_vie":
        if param == "famille":
          self._set_soc(bitou, soc + 7)
          self.sante_mentale = min(100, self.sante_mentale + 5)
          self.dernier_message = "🍽️ Moment chaleureux en famille."
        elif param == "etude":
          bitou.connaissances = min(100, getattr(bitou, "connaissances", 0) + 3)
          self.dernier_message = "📈 Analyse graphique (+3% Érudition)."
        elif param == "negocier":
          bitou.solde_usd += 20
          self.dernier_message = "💰 Négociation réussie (+20$)."
        elif param == "repos":
          self._set_energie(bitou, nrj + 25)
          self.sante_mentale = min(100, self.sante_mentale + 5)
          self.dernier_message = (
              "😴 Bonne sieste réparatrice (+25 Énergie, +5 Santé Mentale)."
          )
    except Exception as err:
      self.dernier_message = f"⚠️ Info : {err}"
  def generer_html_vie(self, bitou):
    age = self.calculer_age(bitou)
    ag = self.etat_agenda(bitou)
    taches_html = ""
    for tid, nom, mins, moment in TACHES_QUOTIDIENNES:
      fait = tid in self.taches_faites_jour
      bg = "#14532d" if fait else "#1e293b"
      taches_html += (
          f"<form action='/vie/tache_quotidienne/{tid}' method='post'"
          " style='display:inline-block;margin:3px;'>"
          "<button type='submit' style='padding:6px 9px;border-radius:8px;"
          f"border:1px solid #334155;background:{bg};color:white;font-size:11px;'>"
          f"{'✅' if fait else '⏱️'} {nom} ({mins}m)</button></form>"
      )
    mat_html = ""
    for m, chaps in PROGRAMME_3EME.items():
      idx = self.chapitres_valides.get(m, 0)
      note = self.notes.get(m, 11.0)
      chap_txt = chaps[idx] if idx < len(chaps) else "Programme validé 🎓"
      etape = (
          "✍️ Exercices"
          if (
              self.lecon_en_cours.get("matiere") == m
              and self.lecon_en_cours.get("lecture_faite")
          )
          else "📖 Lire"
      )
      mat_html += (
          "<div style='padding:8px;margin-bottom:6px;background:#0f172a;"
          "border-radius:8px;border:1px solid #334155;'>"
          f"<div style='display:flex;justify-content:space-between;font-size:12px;'>"
          f"<b>{m.upper()}</b><span>Note : <b>{note}/20</b> ({idx}/{len(chaps)})</span></div>"
          f"<div style='font-size:11px;color:#94a3b8;margin:4px 0;'>{chap_txt}</div>"
          f"<form action='/vie/etudier_lecon/{m}' method='post'>"
          "<button type='submit' style='padding:5px 10px;border-radius:6px;"
          f"border:none;background:#0284c7;color:white;font-size:11px;'>{etape}</button></form></div>"
      )
    car_html = ""
    if age >= 18:
      car_html += "<div class='card'><h4>🎓 Orientation & Carrières (18+ ans)</h4>"
      if not self.voie_18ans:
        car_html += (
            "<form action='/vie/choisir_voie_18/etudes_parents' method='post'"
            " style='margin-bottom:6px;'><button type='submit' style='width:100%;"
            "padding:8px;border-radius:8px;background:#7c3aed;color:white;border:none;'>"
            "🎓 Études Supérieures chez les Parents</button></form>"
            "<form action='/vie/choisir_voie_18/vie_active' method='post'>"
            "<button type='submit' style='width:100%;padding:8px;border-radius:8px;"
            "background:#059669;color:white;border:none;'>"
            "💼 Entrer dans la Vie Active</button></form>"
        )
      for cid, info in CARRIERES_INFO.items():
        car_html += (
            f"<form action='/vie/choisir_carriere/{cid}' method='post' style='margin-top:6px;'>"
            "<button type='submit' style='width:100%;padding:7px;border-radius:8px;"
            "background:#1e293b;color:white;border:1px solid #475569;text-align:left;font-size:12px;'>"
            f"{info['nom']} — {info['salaire']}$/j ({info['req']})</button></form>"
        )
      if self.carriere:
        car_html += (
            "<form action='/vie/travailler_carriere' method='post' style='margin-top:8px;'>"
            "<button type='submit' style='width:100%;padding:9px;border-radius:8px;"
            "background:#d97706;color:white;border:none;font-weight:bold;'>"
            "💼 Aller travailler aujourd'hui</button></form>"
        )
      car_html += "</div>"
    cal = self.info_calendrier()
    jours_lbl = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
    sem_html = "<div style='display:flex;gap:4px;margin:8px 0;'>"
    for i, jl in enumerate(jours_lbl):
      actif = i == cal["idx_sem"]
      bg_j = "#0284c7" if actif else "#0f172a"
      sem_html += f"<span style='flex:1;text-align:center;padding:4px 0;border-radius:6px;background:{bg_j};font-size:11px;font-weight:bold;border:1px solid #334155;'>{jl}</span>"
    sem_html += "</div>"
    horaire_txt = (
        "🌞 Week-end : Réveil 10h00 (journée libre)"
        if cal["est_we"]
        else "⏰ Semaine : 06h00-07h30 (Matin) • 17h00-22h00 (Soir)"
    )
    alerte_reveil = (
        "<p style='font-size:11px;color:#f87171;'>🥱 Réveil difficile à 06h00 suite à la veillée de nuit !</p>"
        if getattr(self, "reveil_difficile", False)
        else ""
    )
    statut_plan = (
        "<span style='color:#4ade80;font-size:11px;'>✅ Auto-Planification ACTIVE</span>"
        if cal["plan_actif"]
        else "<span style='color:#94a3b8;font-size:11px;'>Mode manuel (connexion toutes les ~3h30)</span>"
      )
    jours_c = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
    cols_h = "".join(
        f"<th style='padding:4px;background:#1e293b;border:1px solid #334155;'>{j}</th>"
        for j in jours_c
    )
    row_m, row_s, row_n = "", "", ""
    for d in range(7):
      cur = self.edt_semaine.get(str(d), {})
      vm = cur.get("matin", "routine_full")
      vs = cur.get("soir", "devoirs")
      vn = cur.get("nuit", "dormir")
      opt_m = (
          f"<option value='routine_full' {'selected' if vm=='routine_full' else ''}>🚿 Routine</option>"
          f"<option value='grasse_mat' {'selected' if vm=='grasse_mat' else ''}>😴 Grasse mat</option>"
          f"<option value='boulot_matin' {'selected' if vm=='boulot_matin' else ''}>💵 Job (+15$)</option>"
      )
      opt_s = (
          f"<option value='devoirs' {'selected' if vs=='devoirs' else ''}>📚 Leçons</option>"
          f"<option value='sport' {'selected' if vs=='sport' else ''}>⚽ Sport</option>"
          f"<option value='trading' {'selected' if vs=='trading' else ''}>📈 Trading</option>"
          f"<option value='lea' {'selected' if vs=='lea' else ''}>❤️ Léa</option>"
          f"<option value='boulot' {'selected' if vs=='boulot' else ''}>💼 Job (+18$)</option>"
      )
      opt_n = (
          f"<option value='dormir' {'selected' if vn=='dormir' else ''}>🛌 Dormir</option>"
          f"<option value='veillee_code' {'selected' if vn=='veillee_code' else ''}>🌙 Code</option>"
          f"<option value='veillee_amis' {'selected' if vn=='veillee_amis' else ''}>🎉 Amis</option>"
      )
      st_sel = "background:#0f172a;color:white;border:1px solid #475569;font-size:10px;padding:3px;border-radius:4px;width:78px;"
      row_m += f"<td style='padding:3px;border:1px solid #334155;'><select name='matin_{d}' style='{st_sel}'>{opt_m}</select></td>"
      row_s += f"<td style='padding:3px;border:1px solid #334155;'><select name='soir_{d}' style='{st_sel}'>{opt_s}</select></td>"
      row_n += f"<td style='padding:3px;border:1px solid #334155;'><select name='nuit_{d}' style='{st_sel}'>{opt_n}</select></td>"

    cal_edt = self.info_calendrier()
    num_sem_actuelle = int(cal_edt.get("idx_sem", 0))
    # Calcul du temps réel restant avant la fin de la semaine simulée (1 semaine = ~3h13 réelles)
    try:
      dt0_edt = datetime.datetime.fromisoformat(self.date_debut)
      sec_ecoulees = max(0.0, (datetime.datetime.now() - dt0_edt).total_seconds())
    except Exception:
      sec_ecoulees = 0.0
    sec_par_semaine = 7.0 * (7.0 / 365.0) * 86400.0
    sem_courante_id = int((sec_ecoulees + (self.jours_experience * 86400.0)) // sec_par_semaine)
    sec_restantes = max(60, int(sec_par_semaine - ((sec_ecoulees + (self.jours_experience * 86400.0)) % sec_par_semaine)))
    h_rest = sec_restantes // 3600
    m_rest = (sec_restantes % 3600) // 60

    if getattr(self, "edt_valide", False) and getattr(self, "edt_semaine_num", -1) == sem_courante_id:
      bouton_edt_html = (
          f"<div style='margin-top:8px;padding:10px;background:rgba(16,185,129,0.18);border:1px solid #10b981;border-radius:8px;color:#6ee7b7;font-size:12px;text-align:center;'>"
          f"✅ <strong>Programme validé pour cette semaine !</strong><br>"
          f"⏳ Revenez dans <strong>{h_rest}h{m_rest:02d}</strong> pour l'actualisation de la prochaine semaine."
          f"</div>"
      )
    else:
      bouton_edt_html = (
          "<button type='button' onclick=\""
          "var fd=new URLSearchParams();"
          "document.querySelectorAll('#zone-edt select').forEach(function(s){fd.append(s.name,s.value);});"
          "this.textContent='⏳ Validation...';"
          "fetch('/vie/valider_edt',{method:'POST',body:fd}).then(function(){window.location.href='/?tab=vie';});"
          "\" style='width:100%;margin-top:8px;padding:10px;background:#10b981;color:#fff;border:none;border-radius:8px;font-weight:bold;cursor:pointer;'>"
          "✅ Valider mon Emploi du Temps de la Semaine</button>"
      )

    grille_edt_html = (
        "<div class='card' id='zone-edt'><h3>📊 Emploi du Temps Hebdomadaire (Lun → Dim)</h3>"
        "<div style='overflow-x:auto;'>"
        "<table style='width:100%;border-collapse:collapse;font-size:11px;text-align:center;'>"
        f"<tr><th style='padding:4px;background:#0f172a;border:1px solid #334155;'>Créneau</th>{cols_h}</tr>"
        f"<tr><td style='padding:4px;font-weight:bold;border:1px solid #334155;'>🌅 Matin</td>{row_m}</tr>"
        f"<tr><td style='padding:4px;font-weight:bold;border:1px solid #334155;'>🌆 Soir</td>{row_s}</tr>"
        f"<tr><td style='padding:4px;font-weight:bold;border:1px solid #334155;'>🌙 Nuit</td>{row_n}</tr>"
        "</table></div>"
        f"{bouton_edt_html}</div>"
)
      
        
      
      
    return (
                f"{grille_edt_html}"
        
        "<div class='card'><h3>🗓️ Semainier & Routine Quotidienne</h3>"
        f"<p style='font-size:12px;color:#a7f3d0;font-weight:bold;'>{cal['texte']}</p>"
        f"{sem_html}"
        f"<p style='font-size:11px;color:#38bdf8;'>{horaire_txt}</p>"
        f"{alerte_reveil}"
        f"<p style='font-size:12px;'>📏 Rigueur : <b>{getattr(self, 'rigueur', 50)}%</b> | "
        f"🧼 Hygiène : <b>{getattr(self, 'hygiene_corporelle', 85)}%</b> | "
        f"🦷 Dents : <b>{self.sante_buccale}%</b></p>"
        f"<p style='font-size:12px;'>⏰ Ponctualité : <b>{self.ponctualite}%</b> | "
        f"🗂️ Organisation : <b>{self.organisation}%</b></p>"
        f"<div style='margin:6px 0;'>{statut_plan}</div>"
        "<div style='display:flex;gap:6px;margin-bottom:8px;'>"
        "<form action='/vie/acheter_plan_auto/1' method='post' style='flex:1;'>"
        "<button type='submit' style='width:100%;padding:6px;border-radius:6px;background:#0369a1;color:white;border:none;font-size:11px;'>📅 Auto 1 mois (100$)</button></form>"
        "<form action='/vie/acheter_plan_auto/2' method='post' style='flex:1;'>"
        "<button type='submit' style='width:100%;padding:6px;border-radius:6px;background:#4338ca;color:white;border:none;font-size:11px;'>📅 Auto 2 mois max (200$)</button></form></div>"
        f"<div style='margin-top:6px;'>{taches_html}</div>"
        "<div style='margin-top:10px;padding-top:8px;border-top:1px solid #334155;'>"
        "<p style='font-size:11px;color:#c084fc;margin-bottom:5px;'>🌙 Extra Veillée de nuit (22h00-01h00 — réveil dur demain à 06h00) :</p>"
        "<div style='display:flex;gap:6px;'>"
        "<form action='/vie/veillee_nuit/coder' method='post' style='flex:1;'>"
        "<button type='submit' style='width:100%;padding:6px;border-radius:6px;background:#581c87;color:white;border:none;font-size:11px;'>💻 Veillée Code (+4% Érud.)</button></form>"
        "<form action='/vie/veillee_nuit/sortie' method='post' style='flex:1;'>"
        "<button type='submit' style='width:100%;padding:6px;border-radius:6px;background:#701a75;color:white;border:none;font-size:11px;'>🎉 Veillée Amis (+8 Soc.)</button></form></div></div></div>"
            
        f"<div class='card'><h3>📚 Programme Officiel 3ème (Moyenne : {ag['moyenne_generale']}/20)</h3>"
        f"{mat_html}"
        "<form action='/vie/passer_brevet' method='post' style='margin-top:8px;'>"
        "<button type='submit' style='width:100%;padding:9px;border-radius:8px;"
        "background:#16a34a;color:white;border:none;font-weight:bold;'>"
        "🎓 Passer l'Examen du Brevet</button></form></div>"
        f"{car_html}"
    )

  def generer_html_caractere(self, bitou):
    att_html = ""
    for k, v in self.attitudes.items():
      att_html += (
          "<div style='margin-bottom:6px;font-size:12px;'>"
          f"<div style='display:flex;justify-content:space-between;'><span>{k.capitalize()}</span><b>{v}%</b></div>"
          "<div style='background:#0f172a;height:7px;border-radius:4px;'>"
          f"<div style='background:#38bdf8;width:{v}%;height:7px;border-radius:4px;'></div></div></div>"
      )
    lea_html = "<div class='card'><h3>❤️ Vie Sentimentale & Léa</h3>"
    if self.en_couple:
      lea_html += (
          f"<p style='font-size:12px;'>En couple avec <b>{self.nom_partenaire}</b>"
          f" — Complicité : <b>{self.complicite}%</b></p>"
      )
      if self.sms_lea:
        lea_html += (
            "<div style='background:#1e1b4b;padding:10px;border-radius:8px;"
            "border:1px solid #6366f1;margin-bottom:8px;'>"
            f"<p style='font-size:12px;margin-bottom:8px;'>{self.sms_lea['texte']}</p>"
            "<form action='/vie/amour/repondre_oui' method='post' style='margin-bottom:5px;'>"
            "<button type='submit' style='width:100%;padding:7px;border-radius:6px;"
            f"background:#16a34a;color:white;border:none;font-size:11px;'>{self.sms_lea['oui']}</button></form>"
            "<form action='/vie/amour/repondre_non' method='post'>"
            "<button type='submit' style='width:100%;padding:7px;border-radius:6px;"
            f"background:#dc2626;color:white;border:none;font-size:11px;'>{self.sms_lea['non']}</button></form></div>"
        )
      lea_html += (
          "<form action='/vie/amour/sortie_couple' method='post' style='margin-bottom:6px;'>"
          "<button type='submit' style='width:100%;padding:8px;border-radius:8px;"
          "background:#db2777;color:white;border:none;'>💑 Sortie romantique (-15$, +15 Complicité)</button></form>"
          "<form action='/vie/amour/rupture' method='post'>"
          "<button type='submit' style='width:100%;padding:7px;border-radius:8px;"
          "background:#334155;color:#fca5a5;border:none;font-size:11px;'>💔 Rompre</button></form>"
      )
    else:
      lea_html += (
          f"<p style='font-size:12px;color:#94a3b8;'>Célibataire (Peine de cœur : {self.peine_coeur}%)</p>"
          "<form action='/vie/amour/rencontre' method='post'>"
          "<button type='submit' style='width:100%;padding:8px;border-radius:8px;"
          "background:#e11d48;color:white;border:none;'>❤️ Sortir avec Léa</button></form>"
      )
    lea_html += "</div>"
    return (
        f"<div class='card'><h3>💭 État d'Esprit & Humeur</h3><p style='font-size:12px;color:#fbbf24;'>« {self.dernier_message} »</p></div>"
        f"{lea_html}"
        f"<div class='card'><h3>🎭 Jauges de Caractère & Attitudes</h3>{att_html}</div>"
      )
      
    
    
