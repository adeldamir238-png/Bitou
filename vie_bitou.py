import datetime
import random


class MoteurVie:
  """Gère toute la simulation de vie réaliste de Bitou :

  - Agenda Semaine (école + fatigue à 17h) / Week-end
  - Quota de 3 choix de vie par jour (évolutifs Chambre -> Studio -> Penthouse)
  - Petits boulots & RDV (voisine, journaux, ménage) avec risque de lapin posé
  - Clubs (Échecs / Sport), Culture (Cinéma, Livres, Musique)
  - Santé mentale (RDV Dentiste/Docteur avec boule au ventre)
  - 16 ans : Conduite accompagnée (Solo vs Pacte services parents)
  - Vie amoureuse, Rupture progressive (Peine de cœur -> refuge sport -> retards
  corvées)
  - Imprévus (Panne auto, Bagarre, Engueulade)
  """

  def __init__(self):
    self.reinitialiser()

  def reinitialiser(self):
    self.jour_courant = str(datetime.date.today())
    self.choix_faits_aujourdhui = 0
    self.max_choix_jour = 3
    self.reputation = 50  # 0 a 100 (fiabilite quartier & famille)
    self.culture = 15  # 0 a 100 (films, livres, musique)
    self.club = None  # None, "echecs", "sport"
    self.rdv_actif = None  # dict: {"titre", "gain", "energie", "soc", "deadline_ts", "type"}
    self.sante_rdv = None  # dict: {"type": "dentiste"|"docteur", "boule_ventre": True}
    self.aac_statut = "non_elig"  # non_elig, choix_requis, solo, pacte_parents, permis_ok
    self.aac_km = 0
    self.aac_services_faits = 0
    self.aac_services_requis = 8
    self.en_couple = False
    self.nom_partenaire = "Léa"
    self.complicite = 0
    self.peine_coeur = 0  # 0 a 100% (diminue lentement via sport/temps)
    self.imprevu_actif = None  # dict d'un imprevu en cours
    self.dernier_message = "Bitou organise sa journée entre lycée, petits boulots et graphiques."

  def exporter_dict(self):
    return self.__dict__.copy()

  def importer_dict(self, data):
    if not isinstance(data, dict):
      return
    for k, v in data.items():
      if hasattr(self, k):
        setattr(self, k, v)

  def verifier_nouveau_jour(self, bitou):
    auj = str(datetime.date.today())
    if self.jour_courant != auj:
      self.jour_courant = auj
      self.choix_faits_aujourdhui = 0
      # Convalescence naturelle lente de la peine de coeur
      if self.peine_coeur > 0:
        self.peine_coeur = max(0, self.peine_coeur - 10)
      # Declenchement automatique des 16 ans (Conduite Accompagnee)
      age = getattr(bitou, "age", 15)
      if age >= 16 and self.aac_statut == "non_elig":
        self.aac_statut = "choix_requis"
      # Apparition aleatoire d'un RDV medical ou d'un imprevu
      if self.sante_rdv is None and random.random() < 0.25:
        self.sante_rdv = {
            "type": random.choice(["dentiste", "docteur"]),
            "boule_ventre": True,
        }
      if self.imprevu_actif is None and random.random() < 0.30:
        self.generer_imprevu(bitou)

  def etat_agenda(self, bitou):
    maintenant = datetime.datetime.now()
    jour_semaine = maintenant.weekday()  # 0=Lundi .. 6=Dimanche
    heure = maintenant.hour
    est_weekend = jour_semaine >= 5

    if est_weekend:
      phase = "🌞 Week-end libre (Compétitions, sorties & petits boulots)"
      fatigue_ecole = False
    elif 8 <= heure < 17:
      phase = "🏫 Au lycée (Cours en journée — apprentissage passif)"
      fatigue_ecole = False
    elif 17 <= heure < 20:
      phase = "🎒 Retour de l'école (Épuisé — besoin de souffler ou d'un snack)"
      fatigue_ecole = True
    else:
      phase = "🌙 Soirée à la maison (Révisions, détente ou temps libre)"
      fatigue_ecole = False

    # Calcul du multiplicateur d'apprentissage selon etat psychologique
    multi_apprentissage = 1.0
    if self.sante_rdv and self.sante_rdv.get("boule_ventre"):
      multi_apprentissage -= 0.30  # Boule au ventre dentiste = moins concentre
    if self.peine_coeur > 0:
      multi_apprentissage -= 0.25  # Chagrin d'amour = tete ailleurs
    if self.en_couple:
      multi_apprentissage -= 0.15  # Moins de temps pour etudier quand en couple
    if self.club == "echecs":
      multi_apprentissage += 0.20  # Bonus logique & concentration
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
            "titre": "🥊 Altercation devant le lycée",
            "desc": (
                "Un élève provoque Bitou devant ses camarades. Comment"
                " réagit-il ?"
            ),
            "choix": [
                (
                    "🧠 Garder son sang-froid et désamorcer",
                    "calme",
                ),
                (
                    "👊 Répondre aux poings",
                    "poings",
                ),
            ],
        },
        {
            "id": "engueulade",
            "titre": "🗣️ Engueulade à la maison",
            "desc": (
                "Ses parents lui reprochent d'avoir négligé ses corvées pour"
                " ses graphiques."
            ),
            "choix": [
                (
                    "🤝 S'excuser et ranger immédiatement",
                    "excuse",
                ),
                (
                    "😤 S'entêter et claquer la porte",
                    "claque",
                ),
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

  def executer_action(self, bitou, action, param=""):
    self.verifier_nouveau_jour(bitou)
    maintenant_ts = datetime.datetime.now().timestamp()

    # 1. Verification expiration RDV petit boulot (Lapin pose !)
    if self.rdv_actif and maintenant_ts > self.rdv_actif["deadline_ts"]:
      titre_rate = self.rdv_actif["titre"]
      self.rdv_actif = None
      bitou.sociabilite = max(-100, bitou.sociabilite - 12)
      self.reputation = max(0, self.reputation - 15)
      self.dernier_message = (
          f"😬 Lapin posé sur « {titre_rate} » ! -12 Sociabilité & -15"
          " Réputation."
      )
      return

    # 2. Actions de petits boulots & RDV
    if action == "prendre_rdv":
      if self.rdv_actif:
        self.dernier_message = (
            "⚠️ Bitou a déjà un engagement en cours dans son agenda !"
        )
        return
      if self.peine_coeur >= 60:
        self.dernier_message = (
            "💔 Bitou a le cœur brisé et n'a pas la tête à prendre de nouveaux"
            " engagements..."
        )
        return
      offres = {
          "voisine": {
              "titre": "👵 Service à Mme Moreau (courses & jardin)",
              "gain": 22,
              "satiete": 18,
              "soc": 7,
              "type": "service",
          },
          "journaux": {
              "titre": "📰 Tournée des journaux du quartier",
              "gain": 28,
              "satiete": 25,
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
        o["deadline_ts"] = maintenant_ts + 7200  # 2 heures pour honorer
        self.rdv_actif = o
        self.dernier_message = (
            f"📅 RDV fixé : {o['titre']} (à honorer dans les 2h !)."
        )

    elif action == "honorer_rdv":
      if not self.rdv_actif:
        self.dernier_message = "Aucun rendez-vous actif à honorer."
        return
      if bitou.satiete < self.rdv_actif["satiete"]:
        self.dernier_message = (
            "🥱 Bitou est trop épuisé pour honorer ce service maintenant !"
        )
        return
      r = self.rdv_actif
      self.rdv_actif = None
      bitou.satiete = max(5, bitou.satiete - r["satiete"])
      bitou.solde_usd += r["gain"]
      bitou.sociabilite = max(-100, min(100, bitou.sociabilite + r["soc"]))
      self.reputation = min(100, self.reputation + 8)
      if r["type"] == "domestique" and self.aac_statut == "pacte_parents":
        self.aac_services_faits += 1
      self.dernier_message = (
          f"✅ Service honoré : {r['titre']} (+{r['gain']}$, +8 Réputation)."
      )

    # 3. Clubs, Culture & Sport (Refuge en cas de peine de coeur)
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
      if bitou.satiete < 20:
        self.dernier_message = "🥱 Bitou est trop fatigué pour s'entraîner."
        return
      bitou.satiete = max(5, bitou.satiete - 25)
      bitou.sociabilite = min(100, bitou.sociabilite + 5)
      bitou.xp += 15
      # Mecanisme realiste : s'il a une peine de coeur, il se refugie dans le sport
      # ce qui guerit lentement (-15%) mais lui fait rater ses engagements !
      if self.peine_coeur > 0:
        self.peine_coeur = max(0, self.peine_coeur - 15)
        msg_extra = (
            f"💔 Il évacue sa peine de cœur par le sport (Peine :"
            f" {self.peine_coeur}%)."
        )
        if self.rdv_actif:
          rate = self.rdv_actif["titre"]
          self.rdv_actif = None
    
