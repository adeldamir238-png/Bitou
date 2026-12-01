import datetime
import random
from collections import namedtuple

JOURS = 84

STATS = {
    "sante": (0, 100, 80, "Corps"), "energie": (0, 100, 80, "Corps"),
    "hygiene": (0, 100, 70, "Corps"), "faim": (0, 100, 20, "Corps"),
    "immunite": (0, 100, 60, "Corps"), "forme": (0, 100, 40, "Corps"),
    "sommeil": (0, 100, 70, "Corps"),
    "mental": (0, 100, 70, "Mental"), "stress": (0, 100, 20, "Mental"),
    "confiance": (0, 100, 50, "Mental"), "motivation": (0, 100, 60, "Mental"),
    "plaisir": (0, 100, 50, "Mental"), "sens": (0, 100, 40, "Mental"),
    "amis": (0, 100, 50, "Social"), "famille": (0, 100, 60, "Social"),
    "profs": (0, 100, 50, "Social"), "reputation": (0, 100, 50, "Social"),
    "niveau": (0, 100, 45, "Etudes"), "intellect": (0, 100, 10, "Etudes"),
    "social": (0, 100, 10, "Etudes"), "physique": (0, 100, 10, "Etudes"),
    "manuel": (0, 100, 10, "Etudes"), "creativite": (0, 100, 10, "Etudes"),
    "argent": (0, 9999, 10, "Argent"), "dettes": (0, 9999, 0, "Argent"),
    "confort": (0, 100, 50, "Cadre de vie"), "ecrans": (0, 100, 30, "Cadre de vie"),
}

STATUTS = ["malade", "blesse", "burnout", "deprime", "harcele"]

TRAITS = [
    "paresseux", "courageux", "combattant", "humoriste", "joyeux",
    "fidele", "hypocrite", "peureux", "triste", "antipathique"
]

TRAIT_MODS = {
    "paresseux": [("motivation", "gain", -0.4), ("forme", "gain", -0.4), ("niveau", "gain", -0.4)],
    "courageux": [("stress", "gain", -0.3), ("confiance", "gain", 0.3)],
    "combattant": [("confiance", "perte", -0.3), ("stress", "gain", -0.2)],
    "humoriste": [("amis", "gain", 0.4), ("mental", "perte", -0.2)],
    "joyeux": [("mental", "perte", -0.3), ("plaisir", "gain", 0.2)],
    "fidele": [("amis", "perte", -0.4), ("famille", "perte", -0.4)],
    "hypocrite": [("amis", "gain", -0.3), ("reputation", "perte", 0.4)],
    "peureux": [("stress", "gain", 0.5), ("confiance", "gain", -0.3)],
    "triste": [("mental", "gain", -0.3), ("plaisir", "gain", -0.3)],
    "antipathique": [("amis", "gain", -0.4), ("profs", "gain", -0.3)],
}

JOURS_NOMS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]

ACTIONS_META = {
    "etudier": ("📚 Étudier", "Etudes"),
    "sport": ("🏃 Sport", "Corps"),
    "socialiser": ("🗣️ Amis", "Social"),
    "se_reposer": ("🛌 Repos", "Corps"),
    "se_laver": ("🚿 Douche", "Corps"),
    "manger_sain": ("🥗 Repas sain (3$)", "Corps"),
    "fast_food": ("🍔 Fast-food (2$)", "Corps"),
    "travailler": ("💼 Petit boulot", "Argent"),
    "aider_famille": ("🏠 Aider famille", "Social"),
    "jouer": ("🎮 Jeux vidéo", "Mental"),
    "sortir": ("🎉 Sortir (8$)", "Social"),
    "lire": ("📖 Lire", "Etudes"),
    "medecin": ("🩺 Médecin (15$)", "Corps"),
    "creer": ("🎨 Créer / Musique", "Mental"),
    "rembourser": ("💸 Rembourser dette", "Argent"),
}

ARTICLES_SHOP = {
    "montre_connectee": {"nom": "⌚ Montre Connectée Sport", "cout": 90, "bonus": "+15 Forme & +10 Santé", "cat": "Tech"},
    "costume_trader": {"nom": "👔 Costume Sur-Mesure", "cout": 180, "bonus": "+15 Réputation & +15 Confiance", "cat": "Mode"},
    "setup_pro": {"nom": "🖥️ Setup 3 Écrans OLED", "cout": 420, "bonus": "+15 Confort & +15 Intellect", "cat": "Tech"},
    "guitare": {"nom": "🎸 Guitare Acoustique", "cout": 130, "bonus": "+20 Créativité & +15 Mental", "cat": "Passion"},
    "velo_route": {"nom": "🚴 Vélo de Route Carbone", "cout": 290, "bonus": "+20 Forme & +15 Santé", "cat": "Passion"},
}


def clamp(x, lo=0.0, hi=100.0):
  return max(lo, min(hi, x))


def bas(v, seuil):
  return clamp((seuil - v) / seuil, 0.0, 1.0)


def haut(v, seuil):
  return clamp((v - seuil) / (100 - seuil), 0.0, 1.0)


def jour_semaine(jour):
  return (jour - 1) % 7


def saison(jour):
  return "hiver" if jour <= 28 else ("printemps" if jour <= 56 else "ete")


class Perso:
  def __init__(self, nom="Bitou", seed=None):
    self.nom, self.age, self.jour = nom, 14, 1
    self.rng = random.Random(seed)
    self.s = {k: float(v[2]) for k, v in STATS.items()}
    self.traits = {t: self.rng.randint(40, 90) for t in self.rng.sample(TRAITS, 3)}
    self.statuts = {}
    self.differes = []
    self.journal = []

  def v(self, stat):
    return self.s[stat]

  def t(self, trait):
    return self.traits.get(trait, 0) / 100

  def statut(self, nom):
    return self.statuts.get(nom, 0) > 0

  def maximum(self, stat):
    if stat == "energie":
      return 50 + self.s["sante"] / 2
    return STATS[stat][1]

  def efficacite(self):
    v = self.v
    e = (
        (v("energie") / 100) * (0.5 + v("sante") / 200) * (0.5 + v("mental") / 200)
        * (0.6 + 0.4 * v("motivation") / 100) * (1 - v("stress") / 300)
        * (0.7 + 0.3 * v("sommeil") / 100) * (1 - 0.3 * v("ecrans") / 100)
    )
    for nom, m in (("malade", 0.7), ("burnout", 0.5), ("deprime", 0.6), ("harcele", 0.85)):
      if self.statut(nom):
        e *= m
    return e

  def _mult(self, stat, delta):
    sens, m = ("gain" if delta > 0 else "perte"), 1.0
    for trait, mods in TRAIT_MODS.items():
      tv = self.t(trait)
      if tv:
        for st, sg, coef in mods:
          if st == stat and sg == sens:
            m += coef * tv
    return max(0.0, m)

  def change(self, stat, delta, cause="", brut=False):
    if delta == 0:
      return 0.0
    if not brut:
      delta *= self._mult(stat, delta)
    avant = self.s[stat]
    self.s[stat] = clamp(avant + delta, STATS[stat][0], self.maximum(stat))
    self._recaler()
    eff = self.s[stat] - avant
    if abs(eff) >= 0.05:
      self.journal.append((stat, eff, cause))
    return eff

  def _recaler(self):
    self.s["energie"] = min(self.s["energie"], self.maximum("energie"))

  def fixe(self, stat, valeur, cause=""):
    return self.change(stat, valeur - self.s[stat], cause, brut=True)

  def change_lot(self, lot):
    totaux, causes = {}, []
    for stat, delta, cause in lot:
      d = delta * self._mult(stat, delta)
      totaux[stat] = totaux.get(stat, 0.0) + d
      causes.append((stat, d, cause))
    for stat in STATS:
      if stat in totaux:
        avant = self.s[stat]
        self.s[stat] = clamp(avant + totaux[stat], STATS[stat][0], self.maximum(stat))
    self._recaler()
    self.journal.extend((s, d, c) for s, d, c in causes if abs(d) >= 0.05)

  def depenser(self, montant, cause):
    pris = min(self.s["argent"], montant)
    self.change("argent", -pris, cause, brut=True)
    manque = montant - pris
    if manque > 0:
      self.change("dettes", manque, "Dette : " + cause, brut=True)
      self.change("stress", 2, "Tu t'endettes", brut=False)

  def differe(self, jours, stat, delta, cause):
    self.differes.append((self.jour + jours, stat, delta, cause))

  def appliquer_differes(self):
    restants = []
    for j, stat, delta, cause in self.differes:
      if j <= self.jour:
        self.change(stat, delta, cause)
      else:
        restants.append((j, stat, delta, cause))
    self.differes = restants

  def ajouter_statut(self, nom, jours):
    self.statuts[nom] = max(self.statuts.get(nom, 0), jours)


# --- ACTIONS ---
def act_etudier(p):
  e = p.efficacite()
  p.change("niveau", 2.6 * e * (1 + p.v("intellect") / 100), "Etude")
  p.differe(2, "niveau", 0.5 * e, "Consolidation revision")
  p.change("intellect", 0.5, "Etude")
  p.change("energie", -14, "Etude"); p.change("stress", 3, "Etude")
  p.change("mental", -1.5, "Etude"); p.change("plaisir", -2, "Etude")
  p.change("profs", 0.8, "Travail serieux")
  return "Tu etudies."

def act_sport(p):
  if p.statut("blesse"):
    return "Blesse : impossible de faire du sport."
  p.change("physique", 0.8, "Sport"); p.change("forme", 4, "Sport")
  p.change("sante", 1.5, "Sport"); p.change("energie", -18, "Sport")
  p.change("stress", -7, "Sport"); p.change("mental", 3, "Sport")
  p.change("plaisir", 2, "Sport"); p.change("hygiene", -8, "Sport")
  p.change("faim", 10, "Sport"); p.change("confiance", 1, "Sport")
  if p.rng.random() < 0.04 + max(0, 60 - p.v("forme")) / 1000:
    p.ajouter_statut("blesse", 5)
    p.change("sante", -4, "Blessure")
    return "Tu fais du sport... et tu te blesses (5 jours)."
  return "Tu fais du sport."

def act_socialiser(p):
  p.change("amis", 5, "Amis"); p.change("social", 0.7, "Amis")
  p.change("mental", 4, "Amis"); p.change("stress", -4, "Amis")
  p.change("plaisir", 4, "Amis"); p.change("energie", -9, "Amis")
  p.change("reputation", 0.5, "Sociable"); p.change("confiance", 0.5, "Sociable")
  p.change("sens", 0.3, "Amis"); p.depenser(3, "sortie entre amis")
  return "Tu retrouves tes amis."

def act_se_reposer(p):
  p.change("energie", 18, "Repos"); p.change("stress", -6, "Repos")
  p.change("mental", 2, "Repos"); p.change("motivation", 1, "Repos")
  return "Tu te reposes."

def act_se_laver(p):
  p.change("hygiene", 45, "Douche"); p.change("mental", 1, "Douche")
  p.change("confiance", 0.5, "Douche"); p.change("immunite", 0.5, "Douche")
  return "Tu prends une douche."

def act_manger_sain(p):
  p.depenser(3, "repas equilibre")
  p.change("faim", -55, "Repas"); p.change("sante", 1.5, "Repas equilibre")
  p.change("immunite", 1.5, "Repas equilibre"); p.change("energie", 6, "Repas")
  p.change("forme", 0.3, "Repas equilibre")
  return "Tu manges equilibre."

def act_fast_food(p):
  p.depenser(2, "fast-food")
  p.change("faim", -60, "Repas"); p.change("plaisir", 3, "Fast-food")
  p.change("sante", -1, "Fast-food"); p.change("immunite", -0.5, "Fast-food")
  p.change("forme", -0.4, "Fast-food")
  return "Tu manges un fast-food."

def act_travailler(p):
  if p.v("energie") < 20:
    return "Trop fatigue pour travailler."
  p.change("argent", 9 * (0.5 + p.efficacite()), "Petit boulot", brut=True)
  p.change("manuel", 0.7, "Petit boulot"); p.change("social", 0.3, "Petit boulot")
  p.change("energie", -18, "Petit boulot"); p.change("stress", 3, "Petit boulot")
  p.change("hygiene", -4, "Petit boulot"); p.change("confiance", 0.7, "Petit boulot")
  p.change("sens", 0.5, "Petit boulot"); p.change("plaisir", -1, "Petit boulot")
# --- MOTEUR DE REGLES (38 cercles vicieux / vertueux) ---
BONUS = 0.5
Regle = namedtuple("Regle", "id force cause effets")


def R(rid, force, cause, **effets):
  return Regle(rid, force, cause, effets)


def act(nom):
  return lambda p: 1.0 if p.statut(nom) else 0.0


REGLES = [
    R("faim", lambda p: haut(p.v("faim"), 70), "Tu as tres faim", sante=-3, energie=-8, mental=-2),
    R("hygiene", lambda p: bas(p.v("hygiene"), 35), "Mauvaise hygiene", sante=-1.5, amis=-2, reputation=-1.5, confiance=-1.5, immunite=-1),
    R("immunite", lambda p: bas(p.v("immunite"), 35), "Defenses affaiblies", sante=-1),
    R("sommeil", lambda p: bas(p.v("sommeil"), 50), "Mauvaise nuit", energie=-6, mental=-2, immunite=-1, stress=2),
    R("sante_faible", lambda p: bas(p.v("sante"), 40), "Sante fragile", energie=-6, forme=-0.5, motivation=-2, mental=-1.5),
    R("forme_bonne", lambda p: haut(p.v("forme"), 60), "Bonne condition physique", sante=0.8, energie=3, confiance=0.8, stress=-1),
    R("forme_basse", lambda p: bas(p.v("forme"), 25), "Pas en forme", energie=-3, confiance=-1),
    R("stress", lambda p: haut(p.v("stress"), 60), "Stress eleve", mental=-3, immunite=-1.5, energie=-3, plaisir=-1),
    R("mental_bas", lambda p: bas(p.v("mental"), 30), "Moral au plus bas", sante=-1.5, motivation=-3, stress=2, confiance=-1.5, amis=-1, plaisir=-2),
    R("mental_haut", lambda p: haut(p.v("mental"), 70), "Bon moral", motivation=1.5, confiance=1, stress=-1.5, immunite=0.5),
    R("confiance_basse", lambda p: bas(p.v("confiance"), 30), "Manque de confiance", amis=-1, motivation=-1.5, stress=1),
    R("confiance_haute", lambda p: haut(p.v("confiance"), 65), "Confiance en soi", amis=1, reputation=0.5, stress=-1),
    R("motivation_basse", lambda p: bas(p.v("motivation"), 30), "Peu motive", niveau=-0.6, plaisir=-1, sens=-1),
    R("sens_bas", lambda p: bas(p.v("sens"), 25), "Pas de projet", mental=-1.5, motivation=-1.5),
    R("sens_haut", lambda p: haut(p.v("sens"), 60), "Un but qui te porte", mental=1, motivation=1.5),
    R("plaisir_bas", lambda p: bas(p.v("plaisir"), 25), "Aucun plaisir", mental=-2, motivation=-1.5, stress=1.5),
    R("plaisir_haut", lambda p: haut(p.v("plaisir"), 65), "Vie agreable", mental=1.5, stress=-1.5),
    R("ecrans", lambda p: haut(p.v("ecrans"), 50), "Trop d'ecrans", motivation=-1.5, niveau=-0.5, amis=-0.5, forme=-0.5),
    R("isolement", lambda p: bas(p.v("amis"), 30), "Isolement", mental=-2.5, confiance=-1, plaisir=-2, stress=1.5),
    R("amis_forts", lambda p: haut(p.v("amis"), 65), "Bons amis", mental=1.5, plaisir=1.5, stress=-1.5, sens=0.5),
    R("famille_faible", lambda p: bas(p.v("famille"), 30), "Tensions maison", mental=-2, stress=2, confort=-0.5, sens=-1),
    R("famille_forte", lambda p: haut(p.v("famille"), 65), "Famille soudee", mental=1.5, stress=-1.5, confiance=0.5),
    R("reputation_basse", lambda p: bas(p.v("reputation"), 30), "Mauvaise reputation", amis=-1, confiance=-1.5, stress=1.5),
    R("reputation_haute", lambda p: haut(p.v("reputation"), 65), "Bonne reputation", amis=1, confiance=1, profs=0.5),
    R("profs_mauvais", lambda p: bas(p.v("profs"), 30), "Profs hostiles", stress=2, niveau=-0.3, motivation=-1),
    R("profs_bons", lambda p: haut(p.v("profs"), 65), "Profs bienveillants", motivation=1, stress=-1, niveau=0.3),
    R("dettes", lambda p: min(1.0, p.v("dettes") / 100), "Dettes", stress=3, mental=-1.5, sens=-0.5, confort=-0.3),
    R("sans_argent", lambda p: 1.0 if p.v("argent") < 3 else 0.0, "Plus d'argent", stress=1.5, plaisir=-1, amis=-0.5),
    R("aisance", lambda p: haut(p.v("argent"), 60), "Aisance financiere", stress=-1.5, plaisir=1, confort=0.3),
    R("confort_bas", lambda p: bas(p.v("confort"), 30), "Logement inconfortable", mental=-1.5, stress=1.5, hygiene=-1, immunite=-0.8),
    R("confort_haut", lambda p: haut(p.v("confort"), 65), "Logement agreable", mental=1, stress=-1, immunite=0.5),
    R("malade", act("malade"), "Malade", sante=-2, energie=-12, motivation=-1, immunite=-0.5, mental=-1),
    R("blesse", act("blesse"), "Blesse", forme=-1.5, energie=-5, mental=-1, plaisir=-1),
    R("burnout", act("burnout"), "Burn-out", energie=-10, motivation=-5, mental=-3, niveau=-0.5, sens=-1),
    R("deprime", act("deprime"), "Depression", mental=-3, motivation=-3, plaisir=-3, amis=-1, sante=-0.5),
    R("harcele", act("harcele"), "Harcelement", stress=4, confiance=-2, mental=-2, reputation=-1, niveau=-0.5),
    R("intellect", lambda p: haut(p.v("intellect"), 20), "Esprit vif", niveau=0.3, confiance=0.3),
    R("creativite", lambda p: haut(p.v("creativite"), 20), "Creativite", plaisir=0.8, sens=0.5),
    R("social_comp", lambda p: haut(p.v("social"), 20), "Aisance sociale", amis=0.5, reputation=0.3),
    R("physique_comp", lambda p: haut(p.v("physique"), 20), "Physique solide", forme=0.4, confiance=0.3),
    R("manuel_comp", lambda p: haut(p.v("manuel"), 20), "Habile de tes mains", argent=0.5),
]


def appliquer_regles(p):
  lot, actives = [], []
  for r in REGLES:
    f = r.force(p)
    if f > 0:
      actives.append((r.id, f))
      lot.extend((stat, d * f * (BONUS if d > 0 else 1.0), r.cause) for stat, d in r.effets.items())
  p.change_lot(lot)
  return actives


# --- EVENEMENTS ALEATOIRES ---
Evt = namedtuple("Evt", "id proba action")


def evt_rhume(p):
  if p.statut("malade"):
    return ""
  p.ajouter_statut("malade", p.rng.randint(3, 5))
  return "🤧 Tu attrapes un virus (3-5 jours)."


def evt_harcelement(p):
  if p.statut("harcele"):
    return ""
  score = 40 * p.t("courageux") + 30 * p.t("combattant") - 40 * p.t("peureux") + p.v("physique") / 2 + p.rng.randint(-20, 20)
  if score > 15:
    p.change("confiance", 5, "Tu tiens tete"); p.change("reputation", 3, "Tu tiens tete")
    return "🛡️ Un gars te cherche : tu tiens tete !"
  p.ajouter_statut("harcele", 6)
  p.change("confiance", -4, "Tu te laisses faire")
  return "😨 Un gars te harcele et tu n'oses pas repondre (6j)."


def evt_controle(p):
  if jour_semaine(p.jour) >= 5:
    return ""
  if p.v("niveau") + 20 * p.efficacite() + p.rng.randint(-15, 15) > 55:
    p.change("niveau", 2, "Controle reussi"); p.change("profs", 3, "Controle reussi"); p.change("confiance", 2, "Controle reussi")
    return "📝 Controle surprise : reussi !"
  p.change("stress", 8, "Controle rate"); p.change("profs", -2, "Controle rate"); p.change("confiance", -2, "Controle rate")
  return "📉 Controle surprise : rate."


def evt_cadeau(p):
  p.change("argent", 12, "Cadeau", brut=True); p.change("famille", 1, "Cadeau"); p.change("mental", 3, "Cadeau")
  return "🎁 Un cadeau de ta famille : +12$."


def evt_blessure(p):
  if p.statut("blesse"):
    return ""
  p.ajouter_statut("blesse", 5); p.change("sante", -4, "Accident")
  return "🩹 Accident : tu te blesses (5 jours)."


def evt_dispute(p):
  p.change("famille", -4, "Dispute"); p.change("mental", -3, "Dispute"); p.change("stress", 3, "Dispute")
  return "🗣️ Dispute a la maison."


def evt_rumeur(p):
  p.change("reputation", -6, "Hypocrisie"); p.change("amis", -4, "Hypocrisie")
  return "🤫 Ton hypocrisie est decouverte."


def evt_remarque(p):
  if p.v("profs") < 40:
    return ""
  p.change("profs", 5, "Prof te remarque"); p.change("motivation", 5, "Prof te remarque"); p.change("sens", 3, "Prof te remarque")
  return "🌟 Un prof croit en toi."


def evt_imprevu(p):
  p.depenser(10, "telephone en panne"); p.change("stress", 2, "Imprevu")
  return "📱 Ton telephone tombe en panne (-10$)."


def evt_voisins(p):
  p.change("confort", -3, "Voisins bruyants"); p.change("stress", 2, "Voisins bruyants")
  return "🔊 Voisins bruyants."


EVENEMENTS = [
    Evt("rhume", lambda p: 0.01 + (100 - p.v("immunite")) / 900 + (0.03 if saison(p.jour) == "hiver" else 0) + (100 - p.v("hygiene")) / 2000, evt_rhume),
    Evt("harcelement", lambda p: 0.015 + max(0, 50 - p.v("reputation")) / 1500 + max(0, 40 - p.v("confiance")) / 1500, evt_harcelement),
    Evt("controle", lambda p: 0.08, evt_controle),
    Evt("cadeau", lambda p: 0.03 + p.v("famille") / 3000, evt_cadeau),
    Evt("blessure", lambda p: 0.01 + max(0, 50 - p.v("forme")) / 3000, evt_blessure),
    Evt("dispute", lambda p: 0.02 + p.v("stress") / 3000, evt_dispute),
    Evt("rumeur", lambda p: 0.06 * p.t("hypocrite"), evt_rumeur),
    Evt("remarque", lambda p: 0.02 + p.v("social") / 3000, evt_remarque),
    Evt("imprevu", lambda p: 0.02, evt_imprevu),
    Evt("voisins", lambda p: 0.03 + max(0, 50 - p.v("confort")) / 2000, evt_voisins),
]


def choix_auto(p):
  v, r = p.s, p.rng
  if (p.statuts.get("malade", 0) or v["sante"] < 40) and v["argent"] >= 15:
    return "medecin"
  if v["faim"] > 60:
    return "manger_sain" if v["argent"] >= 3 else "fast_food"
  if v["hygiene"] < 35:
    return "se_laver"
  if v["energie"] < 30:
    return "se_reposer"
  if v["dettes"] > 0 and v["argent"] > 20:
    return "rembourser"
  if v["argent"] < 8:
    return "travailler"
  if v["stress"] > 60:
    return r.choice(["sport", "se_reposer", "lire", "creer"])
  if v["plaisir"] < 30:
    return r.choice(["sortir", "jouer", "creer"])
  if v["amis"] < 40:
    return "socialiser"
  poids = {"etudier": 5, "sport": 2, "socialiser": 2, "lire": 1.5, "creer": 1, "aider_famille": 1, "travailler": 1, "jouer": 0.5}
  return r.choices(list(poids), weights=list(poids.values()))


class MoteurVie:
  def __init__(self):
    self.reinitialiser()

  def reinitialiser(self):
    self.p = Perso("Bitou")
    self.actions_faites_jour = 0
    self.dernier_message = "Jour 1 (Lundi, Hiver) : Bitou démarre ses 84 jours jusqu'au Brevet !"
    self.derniers_evenements = []
    self.dilemme_actif = False
    self.en_couple = False
    self.nom_partenaire = "Léa"
    self.complicite = 0
    self.peine_coeur = 0
    self.articles_achetes = []
    self.generation = 1
    self.heritage_cumule = 0.0
    self.ancetres = []

  def exporter_dict(self):
    return {
        "jour": self.p.jour,
        "s": self.p.s,
        "traits": self.p.traits,
        "statuts": self.p.statuts,
    
