import datetime
import random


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
        "Bitou démarre sa 3ème (14 ans) entre collège, petits boulots et"
        " graphiques."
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
    total_jours_equivalents = jours_reels + self.jours_experience
    age = 14 + int(total_jours_equivalents // 7)
    return max(14, age)

  def _generer_sms_lea(self):
    scenarios = [
        {
            "texte": (
                "💬 SMS de Léa : « Tu viens me voir après les cours ou tu restes"
                " encore collé à tes courbes Bitcoin ? »"
            ),
            "oui": "❤️ Aller la voir (+12 Complicité, -15 Énergie)",
            "non": "📈 Rester sur mes écrans (-12 Complicité, +2% Érudition)",
        },
        {
            "texte": (
                "💬 SMS de Léa : « On révise l'anglais et les maths ensemble ce"
                " soir ? Je peux t'aider ! »"
            ),
            "oui": "📚 Réviser à deux (+10 Complicité, +3% Érudition)",
            "non": "😴 Trop fatigué ce soir (-8 Complicité)",
        },
        {
            "texte": (
                "💬 SMS de Léa : « J'ai un petit coup de mou aujourd'hui, tu"
                " m'appelles 20 min ? »"
            ),
            "oui": "📞 L'écouter et la rassurer (+15 Complicité, +5 Sociabilité)",
            "non": "⏳ Pas le temps, j'ai mes tâches (-15 Complicité)",
        },
    ]
    self.sms_lea = random.choice(scenarios)

  def verifier_nouveau_jour(self, bitou):
    auj = str(datetime.date.today())
    age = self.calculer_age(bitou)

    # Cadeau d'anniversaire automatique (+500$) a chaque nouvelle annee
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
      self.jour_courant = auj
      self.choix_faits_aujourdhui = 0
      if self.peine_coeur > 0:
        self.peine_coeur = max(0, self.peine_coeur - 10)
      if self.en_couple:
        self.complicite = max(0, self.complicite - 5)
        if self.complicite == 0:
          self.en_couple = False
          self.sms_lea = None
          self.peine_coeur = 100
          self.dernier_message = (
              f"💔 {self.nom_partenaire} a rompu car tu la négligeais trop..."
              " Peine de cœur à 100%."
          )
        elif self.sms_lea is None:
          self._generer_sms_lea()
      if self.sante_rdv is None and random.random() < 0.25:
        self.sante_rdv = {
            "type": random.choice(["dentiste", "docteur"]),
            "boule_ventre": True,
        }
      if self.imprevu_actif is None and random.random() < 0.30:
        self.generer_imprevu(bitou)

  def etat_agenda(self, bitou):
    maintenant = datetime.datetime.now()
    jour_semaine = maintenant.weekday()
    heure = maintenant.hour
    est_weekend = jour_semaine >= 5
    age = self.calculer_age(bitou)

    if est_weekend:
      phase = "🌞 Week-end libre (Compétitions, sorties & petits boulots)"
      fatigue_ecole = False
    elif age >= 18:
      phase = (
          "💼 Journée active (Études supérieures, projets & marchés financiers)"
      )
      fatigue_ecole = False
    elif 8 <= heure < 17:
      classe = {14: "3ème", 15: "Seconde", 16: "Première", 17: "Terminale"}.get(
          age, "Lycée"
      )
      phase = f"🏫 Au collège/lycée ({classe}) — Cours en journée"
      fatigue_ecole = False
    elif 17 <= heure < 20:
      phase = "🎒 Retour des cours (Épuisé — besoin de souffler ou réviser)"
      fatigue_ecole = True
    else:
      phase = "🌙 Soirée à la maison (Devoirs, détente ou graphiques)"
      fatigue_ecole = False

    multi_apprentissage = 1.0
    if self.sante_rdv and self.sante_rdv.get("boule_ventre"):
      multi_apprentissage -= 0.30
    if self.peine_coeur > 0:
      multi_apprentissage -= 0.25
    if self.en_couple:
      multi_apprentissage -= 0.10 if self.complicite >= 70 else 0.20
    if self.club == "echecs":
      multi_apprentissage += 0.20
    if self.culture >= 40:
      multi_apprentissage += 0.15

    return {
        "phase": phase,
        "est_weekend": est_weekend,
        "fatigue_ecole": fatigue_ecole,
        "multi_apprentissage": round(max(0.3, multi_apprentissage), 2),
        "choix_restants": max(
            0, self.max_choix_jour - self.choix_faits_aujourdhui
        ),
    }

  def generer_imprevu(self, bitou):
    pool = [
        {
            "id": "bagarre",
            "titre": "🥊 Altercation à la sortie",
            "desc": (
                "Un provocateur cherche les ennuis devant tout le monde."
                " Comment réagit Bitou ?"
            ),
            "choix": [
                ("🧠 Garder son sang-froid et désamorcer", "calme"),
                ("👊 Répondre aux poings", "poings"),
            ],
        },
        {
            "id": "engueulade",
            "titre": "🗣️ Engueulade à la maison",
            "desc": (
                "On lui reproche d'avoir négligé ses corvées pour ses"
                " graphiques."
            ),
            "choix": [
                ("🤝 S'excuser et ranger immédiatement", "excuse"),
                ("😤 S'entêter et claquer la porte", "claque"),
            ],
        },
    ]
    if self.aac_statut in ("solo", "pacte_parents", "permis_ok"):
      pool.append({
          "id": "panne_auto",
          "titre": "🚗 Voyant moteur & panne auto",
          "desc": "La voiture broute juste avant ses déplacements !",
          "choix": [
              ("🔧 Payer le garagiste (-120$)", "garage"),
              ("🛠️ Réparer soi-même avec un tuto (-35$, -30 Énergie)", "tuto"),
          ],
      })
    self.imprevu_actif = random.choice(pool)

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

  def executer_action(self, bitou, action, param=""):
    try:
      nrj = self._get_energie(bitou)
      
      self.verifier_nouveau_jour(bitou)
      maintenant_ts = datetime.datetime.now().timestamp()

      if self.rdv_actif and maintenant_ts > self.rdv_actif["deadline_ts"]:
        titre_rate = self.rdv_actif["titre"]
        self.rdv_actif = None
        self._set_soc(bitou, self._get_soc(bitou) - 12)
        self.reputation = max(0, self.reputation - 15)
        self.dernier_message = (
            f"😬 Lapin posé sur « {titre_rate} » ! -12 Sociabilité & -15"
            " Réputation."
        )
        return

      if action == "prendre_rdv":
        if self.rdv_actif:
          self.dernier_message = (
              "⚠️ Bitou a déjà un engagement en cours dans son agenda !"
          )
          return
        if self.peine_coeur >= 60:
          self.dernier_message = (
              "💔 Bitou a le cœur brisé et n'a pas la tête à prendre de"
              " nouveaux engagements..."
          )
          return
        offres = {
            "voisine": {
                "titre": "👵 Service à Mme Moreau (courses & jardin)",
                "gain": 22,
                "energie": 18,
                "soc": 7,
                "type": "service",
            },
            "journaux": {
                "titre": "📰 Tournée des journaux du quartier",
                "gain": 28,
                "energie": 25,
                "soc": -2,
                "type": "travail",
            },
            "menage": {
                "titre": "🧹 Travaux domestiques à la maison",
                "gain": 15,
                "energie": 15,
                "soc": 3,
                "type": "domestique",
            },
        }
        if param in offres:
          o = offres[param].copy()
          o["deadline_ts"] = maintenant_ts + 7200
          self.rdv_actif = o
          self.dernier_message = (
              f"📅 RDV fixé : {o['titre']} (à honorer dans les 2h !)."
          )

      elif action == "honorer_rdv":
        if not self.rdv_actif:
          self.dernier_message = "Aucun rendez-vous actif à honorer."
          return
        nrj = self._get_energie(bitou)
        if nrj < self.rdv_actif["energie"]:
            self.dernier_message = (
              f"🥱 Bitou est trop épuisé ({nrj}%) pour honorer ce service !"
            )
            return
      r = self.rdv_actif
      self.rdv_actif = None
      
      self._set_energie(bitou, nrj - r["energie"])
      bitou.solde_usd += r["gain"]
      self._set_soc(bitou, self._get_soc(bitou) + r["soc"])
      self.reputation = min(100, self.reputation + 8)
      self.jours_experience += 0.15
      if r["type"] == "domestique" and self.aac_statut == "pacte_parents":
        self.aac_services_faits += 1
        self.dernier_message = f"✅ Service honoré (+{r['gain']}$, +8 Réputation)."
        

      elif action == "rejoindre_club":
        if bitou.solde_usd < 20:
          self.dernier_message = "💸 Il faut 20$ pour l'inscription au club."
          return
        bitou.solde_usd -= 20
        self.club = param
        self.dernier_message = (
            f"🏅 Bitou est désormais inscrit au club : {param.upper()} !"
        )

      elif action == "seance_sport":
        nrj = self._get_energie(bitou)
        if nrj < 20:
          self.dernier_message = "🥱 Bitou est trop fatigué pour s'entraîner."
          return
        self._set_energie(bitou, nrj - 25)
        self._set_soc(bitou, self._get_soc(bitou) + 5)
        bitou.xp = min(100, getattr(bitou, "xp", 0) + 15)
        self.jours_experience += 0.10
        if self.peine_coeur > 0:
          self.peine_coeur = max(0, self.peine_coeur - 15)
          msg_extra = (
              f"💔 Il évacue sa peine de cœur par le sport (Peine :"
              f" {self.peine_coeur}%)."
          )
          if self.rdv_actif:
            rate = self.rdv_actif["titre"]
            self.rdv_actif = None
            self.reputation = max(0, self.reputation - 10)
            msg_extra += f" ⚠️ Absorbé par le sport, il a raté « {rate} » !"
          self.dernier_message = "🏃 Séance intensive ! " + msg_extra
        else:
          self.dernier_message = (
              "⚽ Bon entraînement sportif ! +5 Sociabilité, +15 XP."
          )

      elif action == "culture":
        nrj = self._get_energie(bitou)
        if param == "cinema":
          if bitou.solde_usd < 12:
            self.dernier_message = "💸 Le billet de cinéma coûte 12$."
            return
          bitou.solde_usd -= 12
          self.culture = min(100, self.culture + 6)
          self._set_soc(bitou, self._get_soc(bitou) + 6)
          self._set_energie(bitou, nrj + 15)
          if self.peine_coeur > 0:
            self.peine_coeur = max(0, self.peine_coeur - 10)
          self.dernier_message = (
              "🎬 Sortie cinéma ! +6 Culture, +6 Sociabilité, moral reboosté."
          )
        elif param == "livre":
          self.culture = min(100, self.culture + 5)
          bitou.connaissances = min(100, getattr(bitou, "connaissances", 0) + 2)
          self._set_energie(bitou, nrj - 5)
          self.jours_experience += 0.10
          self.dernier_message = (
              "📚 Lecture enrichissante ! +5 Culture, +2% Érudition."
          )
        elif param == "musique":
          self.culture = min(100, self.culture + 3)
          self._set_energie(bitou, nrj + 12)
          if self.peine_coeur > 0:
            self.peine_coeur = max(0, self.peine_coeur - 5)
          self.dernier_message = (
              "🎧 Session musique au casque : esprit apaisé (+12 Énergie, +3"
              " Culture)."
          )

      elif action == "aller_rdv_sante":
        if not self.sante_rdv:
          return
        nom = (
            "Dentiste" if self.sante_rdv["type"] == "dentiste" else "Docteur"
        )
        self.sante_rdv = None
        self._set_energie(bitou, self._get_energie(bitou) + 20)
        bitou.xp = min(100, getattr(bitou, "xp", 0) + 20)
        self.dernier_message = (
            f"🦷✅ RDV chez le {nom} passé avec succès ! Plus de boule au"
            " ventre (+20 XP)."
        )

      elif action == "choix_aac":
        if param == "solo":
          if bitou.solde_usd < 400:
            self.dernier_message = (
                "💸 Il faut au moins 400$ d'acompte pour démarrer l'auto-école"
                " seul."
            )
            return
          bitou.solde_usd -= 400
          self.aac_statut = "solo"
          self._set_soc(bitou, self._get_soc(bitou) + 10)
          self.dernier_message = (
              "🚗 Bitou finance sa conduite accompagnée 100% seul ! (+10"
              " Sociabilité)."
          )
        elif param == "pacte":
          self.aac_statut = "pacte_parents"
          self.dernier_message = (
              "🤝 Pacte signé avec les parents : ils financent le permis"
              " contre 8 services domestiques !"
          )

      elif action == "rouler_aac":
        if self.aac_statut not in ("solo", "pacte_parents"):
          return
        nrj = self._get_energie(bitou)
        if nrj < 15:
          self.dernier_message = "🥱 Trop fatigué pour prendre le volant."
          return
        self._set_energie(bitou, nrj - 15)
        self.aac_km += 250
        if self.aac_km >= 3000 and (
            self.aac_statut == "solo"
            or self.aac_services_faits >= self.aac_services_requis
        ):
          self.aac_statut = "permis_ok"
          self.dernier_message = (
              "🎉🚗 3 000 km atteints et conditions remplies : Bitou a son"
              " PERMIS !"
          )
        else:
          self.dernier_message = (
              f"🛣️ Session conduite accompagnée : {self.aac_km}/3 000 km"
              " parcourus !"
          )

      elif action == "amour":
        nrj = self._get_energie(bitou)
        if (
            param == "rencontre"
            and not self.en_couple
            and self.peine_coeur == 0
        ):
          self.en_couple = True
          self.complicite = 50
          self._generer_sms_lea()
          self._set_soc(bitou, self._get_soc(bitou) + 15)
          self.dernier_message = (
              f"❤️ Bitou s'est mis en couple avec {self.nom_partenaire} ! (+15"
              " Sociabilité, mais elle attend des attentions régulières)."
          )
        elif param == "repondre_oui" and self.en_couple:
          self.sms_lea = None
          self.complicite = min(100, self.complicite + 12)
          self._set_soc(bitou, self._get_soc(bitou) + 6)
          self._set_energie(bitou, nrj - 12)
          self.dernier_message = (
              f"💕 Moment complice avec {self.nom_partenaire} (+12 Complicité,"
              " mais moins de temps pour tes courbes ce soir)."
          )
        elif param == "repondre_non" and self.en_couple:
          self.sms_lea = None
          self.complicite = max(0, self.complicite - 12)
          bitou.connaissances = min(100, getattr(bitou, "connaissances", 0) + 2)
          if self.complicite == 0:
            self.en_couple = False
            self.peine_coeur = 100
            self.dernier_message = (
                f"💔 {self.nom_partenaire} en a eu marre de passer après tes"
                " écrans... Rupture ! Peine de cœur à 100%."
            )
          else:
            self.dernier_message = (
                f"📱 Tu as décliné l'invitation de {self.nom_partenaire} (-12"
                " Complicité, +2% Érudition)."
            )
        elif param == "sortie_couple" and self.en_couple:
          if bitou.solde_usd < 15:
            self.dernier_message = "💸 Il faut 15$ pour inviter sa copine."
            return
          bitou.solde_usd -= 15
          self.complicite = min(100, self.complicite + 15)
          self._set_soc(bitou, self._get_soc(bitou) + 8)
          self._set_energie(bitou, nrj - 15)
          if self.sms_lea is None:
            self._generer_sms_lea()
          self.dernier_message = (
              f"💑 Belle soirée avec {self.nom_partenaire} (+15 Complicité, +8"
              " Sociabilité)."
          )
        elif param == "rupture" and self.en_couple:
          self.en_couple = False
          self.sms_lea = None
          self.complicite = 0
          self.peine_coeur = 100
          self._set_soc(bitou, self._get_soc(bitou) - 15)
          self._set_energie(bitou, nrj - 25)
          self.dernier_message = (
              "💔 Rupture douloureuse... Peine de cœur à 100%. Il faudra du"
              " temps et du sport pour s'en remettre."
          )

      elif action == "resoudre_imprevu" and self.imprevu_actif:
        imp = self.imprevu_actif
        self.imprevu_actif = None
        nrj = self._get_energie(bitou)
        if imp["id"] == "bagarre":
          if param == "calme":
            self._set_soc(bitou, self._get_soc(bitou) + 8)
            bitou.xp = min(100, getattr(bitou, "xp", 0) + 15)
            self.dernier_message = (
                "🧠 Bitou a désamorcé l'altercation avec calme ! (+8"
                " Sociabilité)."
            )
          else:
            bitou.sante = max(10, getattr(bitou, "sante", 100) - 25)
            self._set_energie(bitou, nrj - 25)
            self.dernier_message = (
                "🤕 Bagarre évitable : -25 Santé, -25 Énergie et convocation."
            )
        elif imp["id"] == "engueulade":
          if param == "excuse":
            self.reputation = min(100, self.reputation + 5)
            self._set_energie(bitou, nrj - 15)
            self.dernier_message = (
                "🤝 Excuses acceptées et corvées rattrapées (+5 Réputation)."
            )
          else:
            self.reputation = max(0, self.reputation - 15)
            self._set_soc(bitou, self._get_soc(bitou) - 8)
            self.dernier_message = (
                "😤 Porte claquée : ambiance glaciale à la maison (-15"
                " Réputation)."
            )
        elif imp["id"] == "panne_auto":
          if param == "garage":
            bitou.solde_usd = max(0, bitou.solde_usd - 120)
            self.dernier_message = (
                "🔧 Garagiste payé (-120$), voiture réparée."
            )
          else:
            bitou.solde_usd = max(0, bitou.solde_usd - 35)
            self._set_energie(bitou, nrj - 30)
            self.dernier_message = "🛠️ Réparation maison réussie (-35$, -30 Énergie) !"

      elif action == "choix_vie":
        if self.choix_faits_aujourdhui >= self.max_choix_jour:
          self.dernier_message = "⏳ Quota de 3 choix atteint pour aujourd'hui !"
          return
        self.choix_faits_aujourdhui += 1
        nrj = self._get_energie(bitou)
        soc = self._get_soc(bitou)
        if param == "famille":
          self._set_soc(bitou, soc + 7)
          self._set_energie(bitou, nrj + 10)
          self.dernier_message = "🍽️ Moment en famille (+7 Sociabilité, +10 Énergie)."
        elif param == "etude":
          self._set_soc(bitou, soc - 4)
          bitou.connaissances = min(100, getattr(bitou, "connaissances", 0) + 3)
          self.jours_experience += 0.15
          self.dernier_message = "📈 Analyse graphique (+3% Érudition, -4 Sociabilité)."
        elif param == "negocier":
          gain = 25 if soc > 15 else 10
          bitou.solde_usd += gain
          self.dernier_message = f"💰 Négociation réussie : +{gain}$ !"
        elif param == "repos":
          self._set_energie(bitou, nrj + 25)
          self.dernier_message = "😴 Bonne sieste (+25 Énergie)."
    except Exception as err:
      self.dernier_message = f"⚠️ Info : {err}"

