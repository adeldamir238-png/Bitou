"""agenda.py – Agenda en blocs de Bitou.

Module autonome : aucune dépendance au reste du jeu. Il décide ce qui se passe
dans une journée ; il n’applique pas les jauges. `Jour.effets()` renvoie un
dict (énergie, xp, argent…) que ado_moteur.py n’a plus qu’à ajouter à Bitou.

Lancer `python agenda.py` exécute les tests intégrés.
Les valeurs d’effets ci-dessous sont des points de départ à équilibrer.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field, replace

# ------------------------------------------------------------------ réglages
MIN_PAR_SEMAINE = 195          # 3 h 15 réelles = 7 jours de jeu
JOURS = 7
HEURES_SEMAINE = 14.0          # heures à remplir du lundi au vendredi
HEURES_WEEKEND = 18.0          # heures à remplir le samedi et le dimanche
PAS = 0.5                      # durée minimale d’un bloc (en heures)

USURE = 0.85                   # rendement du même bloc répété dans la journée
FATIGUE = 3.0                  # énergie perdue par heure après 3 blocs lourds de suite
COMBOS = {                     # (bloc avant, bloc après) -> bonus d’XP
    ("sport", "etudier"): 0.10,
    ("repos", "etudier"): 0.05,
    ("lire", "etudier"): 0.05,
}
OFFRES = {
    "1_mois": {"semaines": 4, "prix": 100},
    "2_mois": {"semaines": 8, "prix": 200},
}

# Pilote automatique : ce que Bitou fait seul dans une case vide.
POIDS_AUTO = {"amis": 1, "jeux_video": 1, "repos": 1, "lire": 1, "sport": 1}
POIDS_TRAITS = {               # un trait (0 à 1) renforce certains blocs
    "Joyeux": {"amis": 1},
    "Courageux": {"sport": 1},
    "Antipathique": {"jeux_video": 1, "repos": 1},
}


# -------------------------------------------------------------------- blocs
@dataclass
class Bloc:
    cle: str
    nom: str
    duree: float                         # en heures
    lourd: bool = False                  # fatigue si trop enchaînés
    obligatoire: bool = False            # préremplis, non supprimables
    auto: bool = False                   # posé par le pilote automatique
    effets: dict = field(default_factory=dict)   # valeurs par heure


def _bloc(cle, nom, duree, lourd=False, obligatoire=False, **effets):
    return Bloc(cle, nom, duree, lourd, obligatoire, False, effets)


CATALOGUE = {b.cle: b for b in [
    _bloc("ecole", "École", 6, lourd=True, obligatoire=True, xp=4, energie=-3),
    _bloc("douche", "Douche", 0.5, obligatoire=True, bien_etre=6),
    _bloc("repas", "Repas", 1, obligatoire=True, energie=6),
    _bloc("etudier", "Étudier", 2, lourd=True, xp=5, energie=-4),
    _bloc("sport", "Sport", 1, lourd=True, energie=-6, sante=3, bien_etre=2),
    _bloc("amis", "Amis", 1, bien_etre=6, energie=-1),
    _bloc("lire", "Lire", 1, xp=2, bien_etre=2),
    _bloc("repos", "Repos", 1, energie=5),
    _bloc("jeux_video", "Jeux vidéo", 1, bien_etre=4, energie=-1),
    _bloc("sortir", "Sortir", 2, bien_etre=5, argent=-4),               # -8 $
    _bloc("baby_sitting", "Baby-sitting", 2, energie=-3, argent=6),     # +12 $
    _bloc("jardinage", "Jardinage voisin", 2, lourd=True,
          energie=-4, argent=7.5),                                      # +15 $
]}


def _copie(cle, nom=None):
    bloc = replace(CATALOGUE[cle])
    if nom:
        bloc.nom = nom
    return bloc


# --------------------------------------------------------------------- jour
@dataclass
class Jour:
    type: str                            # "semaine" ou "weekend"
    cible: float                         # heures à remplir
    blocs: list = field(default_factory=list)

    def total(self):
        return sum(b.duree for b in self.blocs)

    def vides(self):
        return round(self.cible - self.total(), 6)

    def _pos_defaut(self):
        # Les blocs se posent avant le dernier bloc obligatoire (le dîner).
        if self.blocs and self.blocs[-1].obligatoire:
            return len(self.blocs) - 1
        return len(self.blocs)

    def ajouter(self, cle, position=None):
        bloc = _copie(cle)
        if bloc.duree > self.vides() + 1e-9:
            raise ValueError(
                f"{bloc.nom} dure {bloc.duree} h, il reste {self.vides()} h")
        pos = self._pos_defaut() if position is None else position
        self.blocs.insert(pos, bloc)

    def retirer(self, index):
        if self.blocs[index].obligatoire:
            raise ValueError("Un bloc obligatoire ne peut pas être retiré")
        del self.blocs[index]

    def completer_auto(self, traits=None, rng=None):
        """Bitou remplit seul les cases vides, selon ses traits."""
        rng = rng or random
        traits = traits or {}
        cles = list(POIDS_AUTO)
        poids = [POIDS_AUTO[c] + 2 * sum(traits.get(t, 0) * w.get(c, 0)
                                         for t, w in POIDS_TRAITS.items())
                 for c in cles]
        while self.vides() >= PAS - 1e-9:
            bloc = _copie(rng.choices(cles, poids)[0])
            bloc.auto = True
            bloc.duree = min(bloc.duree, self.vides())   # dernier bloc raccourci
            self.blocs.insert(self._pos_defaut(), bloc)

    def effets(self):
        """Total des effets de la journée : usure, combos et fatigue inclus."""
        total, vus, precedent, lourds = {}, {}, None, 0
        for b in self.blocs:
            rendement = 1.0
            if not b.obligatoire:
                rendement = USURE ** vus.get(b.cle, 0)
                vus[b.cle] = vus.get(b.cle, 0) + 1
            bonus_xp = 1 + COMBOS.get((precedent.cle, b.cle), 0) if precedent else 1
            lourds = lourds + 1 if b.lourd else 0
            for nom, par_heure in b.effets.items():
                valeur = par_heure * b.duree * rendement
                if nom == "xp":
                    valeur *= bonus_xp
                total[nom] = total.get(nom, 0) + valeur
            if lourds >= 3:
                total["energie"] = total.get("energie", 0) - FATIGUE * b.duree
            precedent = b
        return {nom: round(v, 2) for nom, v in total.items()}

    def xp_par_bloc(self):
        """XP de base de chaque bloc, combos inclus, sans usure.

        À passer à `ajouter_xp_regulee`, qui gère déjà le plafond journalier
        et la dégressivité des répétitions : on évite ainsi la double pénalité.
        """
        sortie, precedent = [], None
        for b in self.blocs:
            bonus = 1 + COMBOS.get((precedent.cle, b.cle), 0) if precedent else 1
            xp = b.effets.get("xp", 0) * b.duree * bonus
            if xp:
                sortie.append((b, xp))
            precedent = b
        return sortie


# ------------------------------------------------------------------ semaine
@dataclass
class Semaine:
    numero: int
    jours: list
    validee: bool = False
    auto: bool = False                   # jouée en pilote automatique


def nouvelle_semaine(numero):
    """Semaine avec les obligations préremplies (école, douche, repas)."""
    jours = []
    for i in range(JOURS):
        if i < 5:
            jour = Jour("semaine", HEURES_SEMAINE)
            jour.blocs = [_copie("ecole"), _copie("douche"),
                          _copie("repas", "Déjeuner"), _copie("repas", "Dîner")]
        else:
            jour = Jour("weekend", HEURES_WEEKEND)
            jour.blocs = [_copie("douche"), _copie("repas", "Déjeuner"),
                          _copie("repas", "Dîner")]
        jours.append(jour)
    return Semaine(numero, jours)


def appliquer_routine(semaine, routine, traits=None, rng=None):
    """Remplit une semaine avec la « journée type » du joueur.

    routine = {"semaine": ["etudier", "sport"], "weekend": ["amis", "lire"]}
    Les blocs qui ne rentrent plus sont ignorés ; le reste est laissé à Bitou.
    """
    for jour in semaine.jours:
        for cle in routine.get(jour.type, []):
            if CATALOGUE[cle].duree <= jour.vides() + 1e-9:
                jour.ajouter(cle)
        jour.completer_auto(traits, rng)
    return semaine


def semaine_pilote_auto(numero, traits=None, rng=None):
    """Semaine que le joueur n’a pas planifiée : Bitou décide de tout."""
    semaine = nouvelle_semaine(numero)
    for jour in semaine.jours:
        jour.completer_auto(traits, rng)
    semaine.auto = True
    return semaine


# --------------------------------------------------- options 1 mois / 2 mois
@dataclass
class PlanLong:
    """Le joueur valide les semaines une par une ; chaque validation prépare
    le brouillon de la suivante à partir de sa routine."""
    offre: str
    numero_depart: int
    routine: dict
    traits: dict = field(default_factory=dict)
    semaines: list = field(default_factory=list)

    @property
    def total(self):
        return OFFRES[self.offre]["semaines"]

    def courante(self):
        """La semaine à relire puis valider (le dernier brouillon)."""
        return self.semaines[-1]

    def est_termine(self):
        return len(self.semaines) == self.total and self.semaines[-1].validee

    def valider(self, rng=None):
        self.semaines[-1].validee = True
        if len(self.semaines) >= self.total:
            return None
        suivante = nouvelle_semaine(self.numero_depart + len(self.semaines))
        appliquer_routine(suivante, self.routine, self.traits, rng)
        self.semaines.append(suivante)
        return suivante

    def fin_couverture_ts(self, debut_jeu_ts):
        semaines = self.numero_depart + self.total
        return debut_jeu_ts + semaines * MIN_PAR_SEMAINE * 60


def creer_plan_long(offre, numero_depart, routine, traits=None, rng=None):
    """Crée le plan et le premier brouillon. Le paiement (prix) reste au moteur."""
    plan = PlanLong(offre, numero_depart, routine, traits or {})
    premiere = nouvelle_semaine(numero_depart)
    appliquer_routine(premiere, routine, plan.traits, rng)
    plan.semaines.append(premiere)
    return plan


def compte_a_rebours(plan, debut_jeu_ts, now_ts):
    """Secondes avant la prochaine validation. None sans option mois."""
    if plan is None or not plan.est_termine():
        return None
    return max(0.0, plan.fin_couverture_ts(debut_jeu_ts) - now_ts)


def notification_due(restant_s, seuil_s=3600, deja_envoyee=False):
    return restant_s is not None and restant_s <= seuil_s and not deja_envoyee


# -------------------------------------------- rattrapage quand le joueur revient
def enregistrer(plans, plan):
    """Range les semaines d’un plan dans le dict {numero: Semaine}."""
    plans.update({s.numero: s for s in plan.semaines})


def jours_a_rejouer(debut_jeu_ts, prochain_jour, now_ts):
    """Jours terminés depuis la dernière simulation.

    prochain_jour = index global du premier jour pas encore simulé.
    Renvoie ([(semaine, jour), ...], nouveau_prochain_jour).
    """
    minutes = max(0.0, now_ts - debut_jeu_ts) / 60
    fini = int(minutes * JOURS / MIN_PAR_SEMAINE + 1e-9)
    return [(i // JOURS, i % JOURS) for i in range(prochain_jour, fini)], fini


def rejouer(plans, debut_jeu_ts, prochain_jour, now_ts, traits=None, rng=None):
    """Simule d’un coup tout ce qui s’est passé pendant l’absence du joueur.

    Une semaine validée suit le plan du joueur ; sinon Bitou passe en pilote
    automatique. Renvoie ([(semaine, jour, Jour), ...], nouveau_prochain_jour).
    Le moteur joue ensuite chaque Jour dans l’ordre : ses blocs, puis le tick
    de fin de journée (`appliquer_tick_ado`).
    """
    jours, nouveau = jours_a_rejouer(debut_jeu_ts, prochain_jour, now_ts)
    resultats = []
    for numero, index in jours:
        semaine = plans.get(numero)
        if semaine is None or not semaine.validee:
            semaine = plans[numero] = semaine_pilote_auto(numero, traits, rng)
        resultats.append((numero, index, semaine.jours[index]))
    return resultats, nouveau


# -------------------------------------------------------------------- tests
def _tests():
    rng = random.Random(42)

    # Une semaine : 14 h / 18 h à remplir, obligations préremplies.
    semaine = nouvelle_semaine(1)
    lundi, samedi = semaine.jours[0], semaine.jours[5]
    assert (lundi.cible, lundi.total()) == (14, 8.5)
    assert (samedi.cible, samedi.total()) == (18, 2.5)

    # On ne peut pas dépasser la barre ni retirer une obligation.
    for cle in ("etudier", "sport", "jeux_video"):
        lundi.ajouter(cle)
    assert lundi.vides() == 1.5
    try:
        lundi.ajouter("baby_sitting")
        raise AssertionError("aurait dû être refusé (2 h > 1,5 h)")
    except ValueError:
        pass
    try:
        lundi.retirer(0)
        raise AssertionError("école est obligatoire")
    except ValueError:
        pass

    # Le pilote automatique remplit exactement les cases vides.
    lundi.completer_auto({"Joyeux": 0.9}, rng)
    assert lundi.vides() == 0 and lundi.blocs[-1].nom == "Dîner"

    # Combo : sport avant étudier rapporte plus d’XP que l’inverse.
    a, b = Jour("semaine", 14), Jour("semaine", 14)
    a.ajouter("sport"), a.ajouter("etudier")
    b.ajouter("etudier"), b.ajouter("sport")
    assert a.effets()["xp"] == 11.0 and b.effets()["xp"] == 10.0
    assert [(x.cle, xp) for x, xp in a.xp_par_bloc()] == [("etudier", 11.0)]

    # Usure : le même bloc répété rapporte moins (4 + 4 × 0,85).
    c = Jour("semaine", 14)
    c.ajouter("jeux_video"), c.ajouter("jeux_video")
    assert c.effets()["bien_etre"] == 7.4

    # 4 semaines validées d’avance = 13 h sans validation.
    routine = {"semaine": ["etudier", "sport"], "weekend": ["amis", "lire"]}
    plan = creer_plan_long("1_mois", 0, routine, rng=rng)
    for _ in range(4):
        plan.valider(rng)
    assert plan.est_termine() and plan.fin_couverture_ts(0) == 13 * 3600
    assert compte_a_rebours(plan, 0, 3600) == 12 * 3600
    assert compte_a_rebours(None, 0, 0) is None
    assert notification_due(1800) and not notification_due(1800, deja_envoyee=True)
    assert 4 * MIN_PAR_SEMAINE == 13 * 60 and OFFRES["2_mois"]["prix"] == 200

    # Rattrapage : 5 semaines d’absence (4 planifiées + 1 en pilote auto).
    plans = {}
    enregistrer(plans, plan)
    resultats, prochain = rejouer(plans, 0, 0, 5 * MIN_PAR_SEMAINE * 60, rng=rng)
    assert len(resultats) == 35 and prochain == 35
    assert plans[4].auto and not plans[0].auto
    assert rejouer(plans, 0, prochain, 5 * MIN_PAR_SEMAINE * 60, rng=rng)[0] == []


if __name__ == "__main__":
    _tests()
    print("agenda.py : tous les tests passent")
  
