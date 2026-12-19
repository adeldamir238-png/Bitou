import datetime
import random
import brevet_bitou
from collections import namedtuple
from carrieres_bitou import CARRIERES, verifier_eligibilite, generer_html_carrieres
from vases import circuler
from boutique_bitou import PRODUITS_SHOP
from jepa_bitou import BitouJEPA, extraire_vecteur_etat


JOURS = 7

STATS = {
    "sante": (0, 100, 80, "Corps"), "energie": (0, 100, 80, "Corps"),
    "hygiene": (0, 100, 70, "Corps"), "faim": (0, 100, 20, "Corps"),
    "soif": (0, 100, 20, "Corps"),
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
    "amis": (0, 100, 50, "Social"), "famille": (0, 100, 60, "Social"),
    "profs": (0, 100, 50, "Social"), "reputation": (0, 100, 50, "Social"),
    "popularite": (0, 100, 40, "Social"),
    
    "argent": (0, 9999, 10, "Argent"), "dettes": (0, 9999, 0, "Argent"),
    "confort": (0, 100, 50, "Cadre de vie"), "ecrans": (0, 100, 30, "Cadre de vie"),
    "estomac": (0, 100, 30, "Corps"),
    "besoin_wc": (0, 100, 10, "Corps"),
    "equil_sucre_gras": (0, 100, 30, "Equilibre"),
    "equil_fruits_legumes": (0, 100, 60, "Equilibre"),
    "equil_proteines": (0, 100, 60, "Equilibre"),
    "equil_eau": (0, 100, 60, "Equilibre"),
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
    "boulot_voisine": ("👶 Baby-sitting voisine (+12$)", "Argent"),
    "boulot_jardin": ("🌱 Jardinage voisin (+15$)", "Argent"),
    "boulot_cours": ("📐 Soutien scolaire (+10$)", "Argent"),
    
    "aider_famille": ("🏠 Aider famille", "Social"),
    "jouer": ("🎮 Jeux vidéo", "Mental"),
    "sortir": ("🎉 Sortir (8$)", "Social"),
    "lire": ("📖 Lire", "Etudes"),
    "medecin": ("🩺 Médecin (15$)", "Corps"),
    "creer": ("🎨 Créer / Musique", "Mental"),
    "rembourser": ("💸 Rembourser dette", "Argent"),
}

ARTICLES_SHOP = {
    "montre_connectee": {"nom": "⌚ Montre Connectée Sport", "cout": 90, "bonus": "+15 Forme & +10 Santé", "cat": "Tech", "effets": {"forme": 15, "sante": 10}},
    "costume_trader": {"nom": "👔 Costume Sur-Mesure", "cout": 180, "bonus": "+15 Réputation & +15 Confiance", "cat": "Mode", "effets": {"reputation": 15, "confiance": 15}},
    "setup_pro": {"nom": "🖥 Setup 3 Écrans OLED", "cout": 420, "bonus": "+15 Confort & +15 Intellect", "cat": "Tech", "effets": {"confort": 15, "intellect": 15}},
    "guitare": {"nom": "🎸 Guitare Acoustique", "cout": 130, "bonus": "+20 Créativité & +15 Mental", "cat": "Passion", "effets": {"creativite": 20, "mental": 15}},
    "velo_route": {"nom": "🚴 Vélo de Route Carbone", "cout": 290, "bonus": "+20 Forme & +15 Santé", "cat": "Passion", "effets": {"forme": 20, "sante": 15}},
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

def stat_min(k):
  return float(list(STATS[k]).pop(0))

def stat_max(k):
  return float(list(STATS[k]).pop(1))

def stat_init(k):
  return float(list(STATS[k]).pop(2))
class Perso:
    def __init__(self, nom="Bitou", seed=None):
        self.nom, self.age, self.jour = nom, 14, 1
        self.rng = random.Random(seed)
        self.s = {k: float(v[2]) for k, v in STATS.items()}
        self.traits = {t: self.rng.randint(40, 90) for t in self.rng.sample(TRAITS, 3)}
        self.statuts = {}
        self.differes = []
        self.journal = []
        self.bonus_etude = 0.0        # Ex: +0.05 quand la lampe est allumée
        self.place_classe = "milieu"  # "devant", "milieu", ou "fond"
        self.cerveau = BitouJEPA(nb_actions=20)
        self.materiaux_bruts = 2
        self.blocs_abri = []  # Liste de dicts: {"x": x, "y": y, "z": z, "mat": "bois"}
        
        
        
        
        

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
        # Trop populaire (> 75%) = trop sollicité, perte de concentration (-15% max)
        pop = self.s.get("popularite", 40)
        if pop > 75:
            e *= 1.0 - 0.15 * ((pop - 75) / 25)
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
def act_recolter_bois(p):
    if p.v("energie") < 15:
        return "Trop fatigué pour chercher des matériaux."
    p.materiaux_bruts += 1
    p.change("energie", -10, "Récolte matériaux")
    p.change("manuel", 0.6, "Bricolage"); p.change("forme", 0.5, "Récolte")
    return f"🪵 Tu ramasses du bois et des pierres (Stock : {p.materiaux_bruts})."

def act_poser_bloc_abri(p):
    if getattr(p, "materiaux_bruts", 0) <= 0:
        return "Aucun matériau brut en stock pour construire."
    p.materiaux_bruts -= 1

    # Niveau de savoir technique acquis (via lecture de manuels + vases intellect/manuel)
    savoir_tech = (p.v("intellect") + p.v("manuel")) / 2.0

    occupes = {(b["x"], b["y"], b["z"]) for b in p.blocs_abri}
    candidats = [(x, 0.0, z) for x in (-1.6, -0.8, 0.0, 0.8, 1.6) for z in (-1.6, -0.8, 0.0, 0.8, 1.6) if (x, 0.0, z) not in occupes]

    if candidats:
        x, y, z = p.rng.choice(candidats)
        forme = "bloc"
    else:
        base = p.rng.choice(p.blocs_abri)
        x, y, z = base["x"], round(base["y"] + 0.8, 1), base["z"]
        # Si Bitou a lu de la mécanique/physique (savoir_tech >= 18), il sait poser des poutres et des toits !
        if savoir_tech >= 25 and y >= 1.6:
            forme = "toit"
        elif savoir_tech >= 18:
            forme = "pilier"
        else:
            forme = "bloc"

    mat = p.rng.choice(["bois", "pierre", "metal"]) if savoir_tech >= 30 else p.rng.choice(["bois", "pierre"])
    p.blocs_abri.append({"x": x, "y": y, "z": z, "mat": mat, "forme": forme})

    # Bonus de confort et économie d'énergie grâce à la maîtrise mécanique
    bonus_ing = 1.5 if forme in ("pilier", "toit") else 1.0
    gain_confort = min(8.0, (2.0 + len(p.blocs_abri) * 0.2) * bonus_ing)
    cout_energie = 8 if savoir_tech >= 20 else 12

    p.change("confort", gain_confort, f"Construction ({forme})")
    p.change("stress", -2.5 * bonus_ing, "Abri solide")
    p.change("manuel", 0.9, "Ingénierie"); p.change("sens", 1.2, "Bâtisseur")
    p.change("energie", -cout_energie, "Construction")
    return f"🏗 Bitou assemble un(e) {forme} en {mat} en ({x}, {y}, {z}) !"

   

# --- ACTIONS ---
def act_etudier(p):
  e = p.efficacite()
  bonus_lampe = 1.0 + getattr(p, "bonus_etude", 0.0)
  place = getattr(p, "place_classe", "milieu")
  mult_place = 1.10 if place == "devant" else (0.90 if place == "fond" else 1.0)
  rend = brevet_bitou.gain_etude(p, 1.0)   # 1.0, 0.8, 0.6... selon les heures déjà étudiées aujourd'hui

  p.change("niveau", 2.6 * e * bonus_lampe * mult_place * rend * (1 + p.v("intellect") / 100), "Etude")
  p.differe(2, "niveau", 0.5 * e * bonus_lampe * rend, "Consolidation revision")
  p.change("intellect", 0.5 * bonus_lampe, "Etude")
  p.change("energie", -14, "Etude"); p.change("stress", 3, "Etude")
  p.change("mental", -1.5, "Etude"); p.change("plaisir", -2, "Etude")
  p.change("profs", 0.8, "Travail serieux")

  if place == "devant":
    p.change("popularite", -1.0, "Premier rang (intello)")
  elif place == "fond":
    p.change("popularite", 1.5, "Fond de classe")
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
  p.change("estomac", 25, "Repas"); p.change("equil_fruits_legumes", 25, "Repas équilibré")
  p.change("equil_proteines", 20, "Repas équilibré"); p.change("equil_sucre_gras", -5, "Repas équilibré")   
  p.change("immunite", 1.5, "Repas equilibre"); p.change("energie", 6, "Repas")
  p.change("forme", 0.3, "Repas equilibre")
  return "Tu manges equilibre."
    
def act_consommer(p, item_id):
    prod = PRODUITS_SHOP.get(item_id)
    if not prod:
        return "Produit inconnu."
    if p.inv.get(item_id, 0) <= 0:
        return "Tu n'en as plus."
    effets = prod.get("effets", {})
    if not effets:
        return "Ce produit ne se consomme pas directement."
    p.inv[item_id] -= 1
    for stat, val in effets.items():
        p.change(stat, val, prod["nom"])
    return "Tu consommes : " + prod["nom"]

def act_fast_food(p):
  p.depenser(2, "fast-food")
  p.change("faim", -60, "Repas"); p.change("plaisir", 3, "Fast-food")
  p.change("estomac", 40, "Fast-food"); p.change("equil_sucre_gras", 25, "Fast-food")
  p.change("equil_fruits_legumes", -10, "Fast-food")   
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
  p.change("plaisir", -1, "Petit boulot")
  return "Tu fais du baby-sitting."
def act_boulot_voisine(p):
  if p.v("energie") < 20:
    return "Trop fatigué pour garder les enfants de la voisine."
  p.change("argent", 12 * (0.6 + 0.4 * p.efficacite()), "Baby-sitting voisine", brut=True)
  p.change("social", 0.5, "Baby-sitting"); p.change("energie", -14, "Baby-sitting")
  p.change("confiance", 0.8, "Voisine satisfaite"); p.change("sens", 0.6, "Responsabilité")
  return "👶 Tu gardes les enfants de Mme Martin (+12$)."


def act_boulot_jardin(p):
  if p.v("energie") < 25:
    return "Trop fatigué pour le jardinage."
  p.change("argent", 15, "Jardinage voisin", brut=True)
  p.change("forme", 1.5, "Jardinage"); p.change("physique", 0.5, "Jardinage")
  p.change("energie", -20, "Jardinage"); p.change("hygiene", -10, "Jardinage")
  return "🌱 Tu tonds la pelouse du voisin (+15$)."


def act_boulot_cours(p):
  if p.v("niveau") < 50:
    return "Niveau scolaire insuffisant (50 requis) pour donner des cours."
  p.change("argent", 10, "Soutien scolaire", brut=True)
  p.change("intellect", 0.6, "Soutien scolaire"); p.change("profs", 0.5, "Soutien scolaire")
  p.change("energie", -10, "Soutien scolaire")
  return "📐 Tu donnes un cours de soutien (+10$)."



def act_aider_famille(p):
  p.change("famille", 5, "Coup de main"); p.change("mental", 2, "Coup de main")
  p.change("energie", -7, "Coup de main"); p.change("sens", 1, "Coup de main")
  p.change("reputation", 0.3, "Coup de main"); p.change("confort", 1, "Maison tenue")
  return "Tu aides ta famille."


def act_jouer(p):
  p.change("plaisir", 7, "Jeux video"); p.change("ecrans", 5, "Jeux video")
  p.change("stress", -4, "Jeux video"); p.change("mental", 2, "Jeux video")
  p.change("energie", -4, "Jeux video"); p.change("motivation", -0.5, "Jeux video")
  p.change("amis", 0.5, "Partie en ligne")
  return "Tu joues aux jeux video."


def act_sortir(p):
  p.depenser(8, "soiree")
  p.change("plaisir", 6, "Soiree"); p.change("amis", 4, "Soiree")
  p.change("social", 0.5, "Soiree"); p.change("mental", 3, "Soiree")
  p.change("stress", -3, "Soiree"); p.change("energie", -15, "Soiree")
  p.change("reputation", 0.5, "Soiree"); p.change("hygiene", -3, "Soiree")
  p.differe(1, "energie", -10, "Lendemain de soiree")
  return "Tu sors."


def act_lire(p):
  p.change("intellect", 0.5, "Lecture"); p.change("creativite", 0.4, "Lecture")
  p.change("niveau", 0.8 * p.efficacite() * 2, "Lecture"); p.change("stress", -3, "Lecture")
  p.change("mental", 2, "Lecture"); p.change("plaisir", 1.5, "Lecture")
  p.change("sens", 0.5, "Lecture"); p.change("energie", -4, "Lecture")
  p.change("ecrans", -3, "Lecture")
  return "Tu lis."


def act_medecin(p):
  p.depenser(15, "consultation")
  p.change("sante", 4, "Soins"); p.change("immunite", 4, "Soins")
  p.change("stress", -1, "Rassure medecin")
  for nom in ("malade", "blesse", "burnout", "deprime"):
    if p.statuts.get(nom, 0) > 0:
      p.statuts[nom] = 0 if nom == "malade" else max(0, p.statuts[nom] - 3)
  return "Tu consultes un medecin."


def act_creer(p):
  p.change("creativite", 1.2, "Creation"); p.change("sens", 1.2, "Creation")
  p.change("plaisir", 4, "Creation"); p.change("stress", -3, "Creation")
  p.change("mental", 2.5, "Creation"); p.change("energie", -8, "Creation")
  p.change("confiance", 0.7, "Creation")
  return "Tu dessines, ecris ou joues de la musique."


def act_rembourser(p):
  m = min(p.v("argent"), p.v("dettes"), 20)
  if m <= 0:
    return "Rien a rembourser."
  p.change("argent", -m, "Remboursement", brut=True)
  p.change("dettes", -m, "Remboursement", brut=True)
  p.change("stress", -1.5, "Dette allegee"); p.change("sens", 0.5, "Tu assumes tes dettes")
  return f"Tu rembourses {m:.0f}$."


ACTIONS = {
    "etudier": act_etudier, "sport": act_sport, "socialiser": act_socialiser,
    "se_reposer": act_se_reposer, "se_laver": act_se_laver, "manger_sain": act_manger_sain,
    "fast_food": act_fast_food, "travailler": act_travailler, "aider_famille": act_aider_famille,
    "jouer": act_jouer, "sortir": act_sortir, "lire": act_lire,
    "medecin": act_medecin, "creer": act_creer, "rembourser": act_rembourser,
    "boulot_voisine": act_boulot_voisine,
    "boulot_jardin": act_boulot_jardin,
    "boulot_cours": act_boulot_cours,
    "recolter_bois": act_recolter_bois,
    "poser_bloc_abri": act_poser_bloc_abri,
    

}

# --- MOTEUR DE REGLES (38 cercles vicieux / vertueux) ---
BONUS = 0.5
Regle = namedtuple("Regle", "id force cause effets")


def R(rid, force, cause, **effets):
  return Regle(rid, force, cause, effets)


def act(nom):
  return lambda p: 1.0 if p.statut(nom) else 0.0


REGLES = [
    R("faim", lambda p: haut(p.v("faim"), 70), "Tu as tres faim", sante=-3, energie=-8, mental=-2),
    R("soif", lambda p: haut(p.v("soif"), 70), "Tu as tres soif", energie=-6, mental=-2, sante=-1.5),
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
    R("estomac_plein", lambda p: haut(p.v("estomac"), 75), "Estomac trop plein", sante=-2, energie=-4, mental=-1, plaisir=-1),
    R("besoin_wc", lambda p: haut(p.v("besoin_wc"), 70), "Envie pressante", stress=2, mental=-1.5, motivation=-1),
    R("carence_sucre_gras", lambda p: haut(p.v("equil_sucre_gras"), 75), "Trop de sucre et de gras", immunite=-1, forme=-0.5, energie=-2),
    R("carence_fruits", lambda p: bas(p.v("equil_fruits_legumes"), 30), "Carence en fruits et légumes", immunite=-2, energie=-2, sante=-0.8),
    R("carence_proteines", lambda p: bas(p.v("equil_proteines"), 30), "Manque de protéines", forme=-1, energie=-3),
    R("carence_eau", lambda p: bas(p.v("equil_eau"), 30), "Manque d'eau", energie=-3, mental=-1, sante=-0.8),
]


def appliquer_regles(p):
  lot, actives = [], []
  for r in REGLES:
    f = r.force(p)
    if f > 0:
      actives.append((r.id, f))
      lot.extend((stat, d * f * (BONUS if d > 0 else 1.0), r.cause) for stat, d in r.effets.items())
  p.change_lot(lot)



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
  return r.choices(list(poids), weights=list(poids.values())).pop(0)


class MoteurVie:
  def __init__(self):
    self.reinitialiser()

  def reinitialiser(self):
    self.p = Perso("Bitou")
    self.actions_faites_jour = 0
    self.dernier_message = "Jour 1 (Lundi, Hiver) : Bitou démarre ses 7 jours jusqu'au Brevet !"
      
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
    self.carriere = None
    self.semaine_plan = {}
      

  def exporter_dict(self):
    return {
        "jour": self.p.jour,
        "s": self.p.s,
        "traits": self.p.traits,
        "statuts": self.p.statuts,
            "differes": self.p.differes,
        "actions_faites_jour": self.actions_faites_jour,
        "dernier_message": self.dernier_message,
        "en_couple": self.en_couple,
        "complicite": self.complicite,
        "peine_coeur": self.peine_coeur,
        "articles_achetes": self.articles_achetes,
        "generation": self.generation,
        "heritage_cumule": self.heritage_cumule,
        "ancetres": self.ancetres,
    }

  def importer_dict(self, data):
    if not isinstance(data, dict):
      return
    if "s" in data and isinstance(data["s"], dict):
      for k, v in data["s"].items():
        if k in self.p.s:
          self.p.s[k] = float(v)
    if "jour" in data:
      self.p.jour = int(data["jour"])
    if "traits" in data and isinstance(data["traits"], dict):
      self.p.traits = data["traits"]
    if "statuts" in data and isinstance(data["statuts"], dict):
      self.p.statuts = data["statuts"]
    if "differes" in data and isinstance(data["differes"], list):
      self.p.differes = [tuple(x) for x in data["differes"]]
    for k in ("actions_faites_jour", "dernier_message", "en_couple", "complicite", "peine_coeur", "articles_achetes", "generation", "heritage_cumule", "ancetres"):
      if k in data:
        setattr(self, k, data[k])

  def calculer_age(self, bitou=None):
    return 14 + ((self.p.jour - 1) // 7)

  def _sync_vers_bitou(self, bitou):
    bitou.sante = int(round(self.p.s["sante"]))
    bitou.satiete = int(round(self.p.s["energie"]))
    bitou.solde_usd = round(self.p.s["argent"], 2)

  def _sync_depuis_bitou(self, bitou):
    self.p.s["sante"] = clamp(float(bitou.sante), 0, 100)
    self.p.s["energie"] = clamp(float(bitou.satiete), 0, self.p.maximum("energie"))
    self.p.s["argent"] = max(0.0, float(bitou.solde_usd))

  def verifier_nouveau_jour(self, bitou):
    self._sync_depuis_bitou(bitou)

  def nb_actions_jour(self):
    return 4 if jour_semaine(self.p.jour) >= 5 else 3

  def _cloturer_journee(self):
    p = self.p
    v = p.v
    circuler(p)
    sommeil = (85 - 0.35 * v("stress") - 0.3 * v("ecrans") + 0.2 * (v("confort") - 50)
               - (15 if p.statut("malade") else 0) - (10 if v("faim") > 80 else 0))
    p.fixe("sommeil", clamp(sommeil), "Qualite de la nuit")
    p.change("energie", 0.55 * p.s["sommeil"] * (0.4 + 0.6 * v("sante") / 100), "Nuit de sommeil", brut=True)
    p.change("faim", 20, "Appetit", brut=True)
    p.change("estomac", -12, "Digestion", brut=True)
    p.change("besoin_wc", 6, "Digestion", brut=True)
    for k in ("equil_sucre_gras", "equil_fruits_legumes", "equil_proteines", "equil_eau"):
        p.change(k, -8, "Équilibre", brut=True)
    p.change("soif", 30, "Chaleur et activite", brut=True)
    p.change("hygiene", -10, "Journee", brut=True)
    p.change("forme", -0.4, "Deconditionnement", brut=True)
    p.change("ecrans", -0.6, "Recul ecrans", brut=True)
    p.change("plaisir", -2.5, "Usure plaisir", brut=True)
    p.change("stress", -3 + 3 * p.jour / JOURS, "Pression brevet", brut=True)
    p.change("niveau", -1.2, "Oubli sans revision", brut=True)
    for k in ("amis", "famille", "profs"):
      p.change(k, -0.4, "Entretien relations")
    p.change("reputation", (50 - v("reputation")) * 0.03, "Reputation", brut=True)
    p.change("confiance", (50 - v("confiance")) * 0.02, "Confiance", brut=True)
    p.change("immunite", 0.3, "Immunite", brut=True)
    s = saison(p.jour)
    if s == "hiver":
      p.change("immunite", -0.7, "Froid hiver", brut=True)
    elif s == "ete":
      p.change("plaisir", 1.5, "Beaux jours"); p.change("energie", 2, "Beaux jours")
    p.change("dettes", p.v("dettes") * 0.004, "Interets", brut=True)

    appliquer_regles(p)

    for nom in STATUTS:
      if p.statuts.get(nom, 0) > 0:
        p.statuts[nom] -= 1
    if p.v("stress") > 85 and p.v("energie") < 20 and not p.statut("burnout"):
      p.ajouter_statut("burnout", 7)
    if p.v("mental") < 20 and not p.statut("deprime"):
      p.ajouter_statut("deprime", 10)

    self.derniers_evenements = []
    for e in EVENEMENTS:
      if p.rng.random() < clamp(e.proba(p), 0, 1):
        m = e.action(p)
        if m:
          self.derniers_evenements.append(m)
          break
    else:
      if p.rng.random() < 0.06:
        self.dilemme_actif = True

    if jour_semaine(p.jour) == 6:
      p.change("argent", 10, "Argent de poche dimanche", brut=True)
    p.jour += 1
    self.actions_faites_jour = 0
    p.journal = []
    p.appliquer_differes()
    if jour_semaine(p.jour) < 5:
      eff = p.efficacite()
      p.change("niveau", 1.2 * eff * (1 + p.v("intellect") / 100), "Cours au college")
      p.change("energie", -9, "Journee de cours"); p.change("stress", 1.5, "Pression scolaire")
      p.change("profs", 0.3, "Presence en cours"); p.change("amis", 0.8, "Amis au college")
    else:
      p.change("famille", 1.2, "Temps en famille"); p.change("stress", -1, "Week-end")

  def causes_top(self, n=5):
    agreg = {}
    for stat, d, cause in self.p.journal:
      agreg[(stat, cause)] = agreg.get((stat, cause), 0) + d
    top = sorted(agreg.items(), key=lambda x: -abs(x[1]))[:n]
    return [f"{s} {d:+.1f} ({c})" for (s, c), d in top]

  def score_brevet(self):
    v = self.p.v
    return (0.7 * v("niveau") + 0.3 * v("intellect")) * (0.8 + 0.2 * clamp(self.p.efficacite() * 2, 0, 1))

  def score_vie(self):
    v = self.p.v
    return (v("mental") + v("sante") + v("amis") + v("famille") + v("sens") + v("plaisir")
            + v("confiance") + v("reputation") + (100 - v("stress")) + 20 * v("creativite") / 100
            + v("social") + v("physique") + v("manuel") + v("profs")) / 14.2

  def executer_action(self, bitou, action, param=""):
    self._sync_depuis_bitou(bitou)

    if action == "action_rpg" and param in ACTIONS:
      msg = ACTIONS[param](self.p)
      self.actions_faites_jour += 1
      self.dernier_message = f"{msg} ({self.actions_faites_jour}/{self.nb_actions_jour()} actions)"
      if self.actions_faites_jour >= self.nb_actions_jour():
        self._cloturer_journee()
        self.dernier_message = f"🌙 Fin de journée ! Passage au Jour {self.p.jour} ({JOURS_NOMS[jour_semaine(self.p.jour)]})."

    elif action == "simuler_jour":
      while self.actions_faites_jour < self.nb_actions_jour():
        a = choix_auto(self.p)
        ACTIONS[a](self.p)
        self.actions_faites_jour += 1
      self._cloturer_journee()
      self.dernier_message = f"🤖 Journée simulée par l'IA Auto ! Passage au Jour {self.p.jour}."

    elif action == "dilemme":
      self.dilemme_actif = False
      if param == "1":
        self.p.change("amis", 8 + 5 * self.p.t("fidele"), "Tu l'aides a copier")
        self.p.change("profs", -5, "Triche"); self.p.change("niveau", -1, "Triche")
        self.dernier_message = "🤝 Tu le laisses copier (+Amis, -Profs/Niveau)."
      else:
        self.p.change("amis", -4, "Tu refuses"); self.p.change("mental", 2, "Conscience tranquille")
        self.p.change("niveau", 1, "Tu refuses de tricher")
        self.dernier_message = "📖 Tu refuses de tricher (+Mental/Niveau)."

    elif action == "repos_3d":
      msg = act_se_reposer(self.p)
      self.dernier_message = f"🛏️ {msg}"

    elif action == "etudier_lecon":
      msg = act_etudier(self.p)
      self.dernier_message = f"📚 {msg}"

    elif action == "amour":
      if param == "rencontre":
        self.en_couple = True
        self.complicite = 40
        self.p.change("amis", 4, "Couple"); self.p.change("plaisir", 6, "Couple")
        self.dernier_message = f"❤️ En couple avec {self.nom_partenaire} !"
      elif param == "sortie_couple" and self.p.v("argent") >= 15:
        self.p.depenser(15, "Sortie avec Lea")
        self.complicite = min(100, self.complicite + 15)
        self.p.change("mental", 6, "Moment romantique"); self.p.change("plaisir", 8, "Moment romantique")
        self.dernier_message = "💑 Sortie romantique (-15$, +15 Complicité) !"
      elif param == "rupture":
        self.en_couple = False
        self.complicite = 0
        self.peine_coeur = 60
        self.p.change("mental", -10, "Rupture")
        self.dernier_message = "💔 Rupture actée."

    elif action == "acheter_shop" and param in ARTICLES_SHOP:
      art = ARTICLES_SHOP[param]
      if param not in self.articles_achetes and self.p.v("argent") >= art["cout"]:
        self.p.depenser(art["cout"], art["nom"])
        self.articles_achetes.append(param)
        for stat, val in art.get("effets", {}).items():
            self.p.change(stat, val, art["nom"])
        self.dernier_message = f"🛍 Achat effectué : {art['nom']} !"
    elif action == "transmettre_dynastie":
      if self.p.jour >= 84 or bitou.niveau >= 10:
        cap = round(bitou.solde_usd + (bitou.solde_btc * bitou.prix_btc) + bitou.epargne_usd, 2)
        n_b = self.score_brevet()
        self.ancetres.insert(0, f"Gén.{self.generation} — Bitou (Brevet {n_b:.1f}/100, {cap:,.0f}$)")
        self.generation += 1
        self.heritage_cumule += cap
        self.p = Perso("Bitou")
        self.p.s["argent"] = max(1000.0, round(cap * 0.6, 2))
        bitou.niveau = 1
        bitou.xp = 0
        self.dernier_message = f"🌳 Héritage transmis à la Génération {self.generation} ({self.p.s['argent']:,.0f}$) !"

    self._sync_vers_bitou(bitou)

  def generer_html_vie(self, bitou):
    self._sync_depuis_bitou(bitou)
    p = self.p
    j_nom = JOURS_NOMS[jour_semaine(p.jour)]
    sais = saison(p.jour).capitalize()
    eff = round(p.efficacite() * 100)
    nb_max = self.nb_actions_jour()
    rest = max(0, nb_max - self.actions_faites_jour)
    n_brevet = self.score_brevet()
    mention = "Raté" if n_brevet < 50 else ("Admis" if n_brevet < 65 else ("Mention Bien" if n_brevet < 80 else "Mention Très Bien"))

    traits_str = " • ".join(f"<b>{k.capitalize()}</b> {v}%" for k, v in p.traits.items())
    statuts_actifs = [f"<span class='hud-pill' style='color:#f87171;border-color:#ef4444;'>⚠️ {k} ({j}j)</span>" for k, j in p.statuts.items() if j > 0]
    statuts_html = " ".join(statuts_actifs) if statuts_actifs else "<span style='color:#4ade80;font-size:11px;'>✅ Aucun malus actif</span>"

    dilemme_html = ""
    if self.dilemme_actif:
      dilemme_html = (
                     "<div class='card' style='background:rgba(124,45,18,0.85);border-color:#f97316;'>"
          "<h3>⚖️ Dilemme au Collège</h3>"
          "<p style='font-size:12px;'>Un ami veut copier tes devoirs avant le cours.</p>"
          "<div class='grid2'>"
          "<form method='POST' action='/vie/dilemme/1'><button type='submit' style='width:100%;background:#0284c7;font-size:12px;'>🤝 Accepter (+Amis, -Profs)</button></form>"
          "<form method='POST' action='/vie/dilemme/2'><button type='submit' style='width:100%;background:#10b981;font-size:12px;'>📖 Refuser (+Mental/Niveau)</button></form>"
          "</div></div>"
      )

    evts_html = "".join(f"<div class='log-item' style='border-left-color:#f59e0b;'>{e}</div>" for e in self.derniers_evenements)

    btns_actions = ""
    for aid, (label, cat) in ACTIONS_META.items():
      btns_actions += (
          f"<form method='POST' action='/vie/action_rpg/{aid}' style='margin:0;'>"
          f"<button type='submit' style='width:100%;padding:8px 6px;font-size:11px;background:#1e293b;border:1px solid #334155;'>{label}</button></form>"
      )

    cats = {}
    for k, (lo, hi, _, c) in STATS.items():
      if k in ("argent", "dettes"):
        continue
      cats.setdefault(c, []).append((k, hi))

    stats_html = ""
    for c_nom, items in cats.items():
      bars = ""
      for k, hi in items:
        val = p.s[k]
        pct = int(min(val, 100))
        col = "#ef4444" if (k in ("faim", "stress", "ecrans") and val > 65) or (k not in ("faim", "stress", "ecrans") and val < 30) else "#38bdf8"
        bars += (
            f"<div style='margin-bottom:5px;'><div style='display:flex;justify-content:space-between;font-size:11px;'><span>{k.capitalize()}</span><b>{val:.1f}</b></div>"
            f"<div class='bar-bg'><div class='bar-fill' style='width:{pct}%;background:{col};'></div></div></div>"
        )
      stats_html += f"<div style='background:#0f172a;padding:10px;border-radius:10px;border:1px solid #334155;'><div class='label' style='color:#38bdf8;'>{c_nom}</div>{bars}</div>"

    causes_list = "".join(f"<div class='log-item'>{c}</div>" for c in self.causes_top()) or "<div style='font-size:11px;color:#94a3b8;'>Fais une action pour voir l'impact détaillé.</div>"
    
    jours_barre = " ".join(
        f"<span class='hud-pill' style='border-color:{'#38bdf8' if idx == jour_semaine(p.jour) else '#334155'};color:{'#38bdf8' if idx == jour_semaine(p.jour) else ('#4ade80' if idx < jour_semaine(p.jour) else '#94a3b8')};'>{'🔵' if idx == jour_semaine(p.jour) else ('✅' if idx < jour_semaine(p.jour) else '⬜')} {jn[:3]}</span>"
        for idx, jn in enumerate(JOURS_NOMS)
    )
      

    return (
            
        

                
        f"{dilemme_html}"
        "<div class='card'>"
        f"<h3>🗓️ Jour {p.jour}/{JOURS} • {j_nom} ({sais})</h3>"
        f"<div style='margin-bottom:8px;overflow-x:auto;white-space:nowrap;'>{jours_barre}</div>"
        f"<p style='font-size:12px;color:#cbd5e1;margin:4px 0;'>Traits : {traits_str}</p>"
        f"<div style='margin:6px 0;'>{statuts_html}</div>"
        f"<div style='font-size:12px;margin:8px 0;padding:8px;background:#0f172a;border-radius:8px;border:1px solid #334155;'>"
        f"⚡ Efficacité globale : <b>{eff}%</b> • 🎓 Projection Brevet : <b>{n_brevet:.1f}/100 ({mention})</b> • 💖 Bien-être : <b>{self.score_vie():.1f}/100</b>"
        "</div>"
        f"<div style='font-size:12px;color:#fbbf24;margin-bottom:8px;'>💬 {self.dernier_message}</div>"
        f"{evts_html}"
        f"<div class='label'>Choisir une action ({rest} restante{'s' if rest > 1 else ''} avant la nuit)</div>"
        f"<div class='grid3' style='margin-bottom:10px;'>{btns_actions}</div>"
        "<form method='POST' action='/vie/simuler_jour'><button type='submit' style='width:100%;background:linear-gradient(135deg,#7c3aed,#4f46e5);'>🤖 Simuler la journée complète (IA Auto)</button></form>"
        "</div>"
        f"<div class='card'><h3>📊 Journal des Causes (Aujourd'hui)</h3>{causes_list}</div>"
        f"<div class='card'><h3>🧬 Toutes les Jauges (25 Stats)</h3><div class='grid2'>{stats_html}</div></div>"
    )

  def generer_html_caractere(self, bitou):
    p = self.p
    lea_html = "<div class='card'><h3>❤️ Vie Sentimentale & Léa</h3>"
    if self.en_couple:
      lea_html += (
          f"<p style='font-size:12px;'>En couple avec <b>{self.nom_partenaire}</b> — Complicité : <b>{self.complicite}%</b></p>"
          "<form action='/vie/amour/sortie_couple' method='post' style='margin-bottom:6px;'><button type='submit' style='width:100%;background:#db2777;'>💑 Sortie romantique (-15$, +15 Complicité)</button></form>"
          "<form action='/vie/amour/rupture' method='post'><button type='submit' style='width:100%;background:#334155;color:#fca5a5;font-size:11px;'>💔 Rompre</button></form>"
      )
    else:
      lea_html += f"<p style='font-size:12px;color:#94a3b8;'>Célibataire (Peine de cœur : {self.peine_coeur}%)</p><form action='/vie/amour/rencontre' method='post'><button type='submit' style='width:100%;background:#e11d48;'>❤️ Sortir avec Léa</button></form>"
    lea_html += "</div>"

    traits_bars = "".join(
        f"<div style='margin-bottom:8px;'><div style='display:flex;justify-content:space-between;font-size:12px;'><span>{k.capitalize()}</span><b>{v}%</b></div>"
        f"<div class='bar-bg'><div class='bar-fill' style='width:{v}%;background:#a855f7;'></div></div></div>"
        for k, v in p.traits.items()
    )
    return f"{lea_html}<div class='card'><h3>🎭 Traits de Personnalité Innés</h3><p style='font-size:11px;color:#94a3b8;'>Ces traits multiplient automatiquement tes gains et pertes quotidiens.</p>{traits_bars}</div>"

  def generer_html_shopping(self, bitou):
    cartes = ""
    for aid, info in ARTICLES_SHOP.items():
      deja = aid in self.articles_achetes
      cartes += (
          "<div style='padding:10px;background:#0f172a;border-radius:10px;border:1px solid #334155;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;'>"
          f"<div><span class='hud-pill'>{info['cat']}</span> <b>{info['nom']}</b><div style='font-size:11px;color:#94a3b8;margin-top:4px;'>{info['bonus']}</div></div>"
          f"<form action='/vie/acheter_shop/{aid}' method='post' style='margin:0;'><button type='submit' {'disabled' if deja or bitou.solde_usd < info['cout'] else ''} style='padding:8px 12px;background:{'#10b981' if deja else '#0284c7'};font-size:12px;'>{'✅ Acquis' if deja else str(info['cout']) + '$'}</button></form></div>"
      )
    return f"<div class='card'><h3>🛍️ Boutique Tech, Mode & Passions</h3>{cartes}</div>"

  def generer_html_sante(self, bitou):
    p = self.p
    return (
        "<div class='card'><h3>🩺 Bilan Médical & Bien-être</h3>"
        f"<p style='font-size:12px;'>❤️ Santé : <b>{p.s['sante']:.1f}%</b> | 🛡️ Immunité : <b>{p.s['immunite']:.1f}%</b> | 💪 Forme : <b>{p.s['forme']:.1f}%</b></p>"
        f"<p style='font-size:12px;'>🧠 Mental : <b>{p.s['mental']:.1f}%</b> | 😰 Stress : <b>{p.s['stress']:.1f}%</b> | 😴 Sommeil : <b>{p.s['sommeil']:.1f}%</b></p>"
        "<div class='grid2'>"
        "<form action='/vie/action_rpg/medecin' method='post'><button type='submit' style='width:100%;background:#10b981;'>🩺 Médecin (15$, soigne statuts)</button></form>"
        "<form action='/vie/action_rpg/se_reposer' method='post'><button type='submit' style='width:100%;background:#7c3aed;'>🛌 Repos profond (+Énergie)</button></form>"
        "</div></div>"
    )

  def generer_html_dynastie(self, bitou):
    liste_anc = "".join(f"<div class='log-item'>{a}</div>" for a in self.ancetres) or "<p style='font-size:12px;color:#94a3b8;'>Aucun ancêtre enregistré.</p>"
    dis = "" if (self.p.jour >= 84 or bitou.niveau >= 10) else "disabled"
    return (
        "<div class='card'><h3>🌳 Dynastie & Héritage</h3>"
        f"<p style='font-size:12px;'>👑 Génération : <b>{self.generation}</b> (Jour {self.p.jour}/84) | 💰 Patrimoine transmis : <b>{self.heritage_cumule:,.2f} $</b></p>"
        "<p style='font-size:11px;color:#94a3b8;'>Débloqué au Jour 84 (Brevet) ou Niveau 10 : transmet 60% du capital à l'héritier.</p>"
        f"<form action='/vie/transmettre_dynastie' method='post' style='margin-bottom:10px;'><button type='submit' {dis} style='width:100%;background:#d97706;'>👑 Transmettre l'Héritage (Gén. {self.generation + 1})</button></form>"
        f"<h4>📜 Lignée</h4>{liste_anc}</div>"
    )
    
# --- CERVEAU JEPA ---
LISTE_ACTIONS = list(ACTIONS.keys())

def agir_avec_jepa(p, exploration=0.15):
    """Simule les actions dans l'espace latent JEPA et choisit la plus harmonieuse."""
    etat_t = extraire_vecteur_etat(p)
    nb_act = len(LISTE_ACTIONS)

    if p.rng.random() < exploration:
        idx_choisi = p.rng.randrange(nb_act)
    else:
        meilleur_score = -1.0
        idx_choisi = 0
        for i in range(nb_act):
            _, score = p.cerveau.simuler_action(etat_t, i)
            if score > meilleur_score:
                meilleur_score = score
                idx_choisi = i

    nom_action = LISTE_ACTIONS[idx_choisi]
    message = ACTIONS[nom_action](p)
    appliquer_regles(p)
    circuler(p)

    etat_t1 = extraire_vecteur_etat(p)
    p.cerveau.apprendre_transition(etat_t, idx_choisi, etat_t1)

    return nom_action, message

