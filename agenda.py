"""agenda.py – Agenda en blocs de Bitou (v2, branché sur vie_bitou.py).

Principe : un bloc de l’agenda = une action existante de vie_bitou.py, jouée à
l’échelle de sa durée. Rien n’est recalculé ici : fatigue, humeur et synergies
viennent de `efficacite()` et des règles du moteur. L’école n’a pas d’action :
ses effets sont déjà appliqués chaque matin de semaine par le moteur.
Les heures non planifiées sont confiées à `choix_auto(p)` au moment de jouer.

Branchement dans la classe de vie_bitou.py (celle de _cloturer_journee) :

    def jouer_jour_agenda(self, bitou, jour):
        import agenda
        self._sync_depuis_bitou(bitou)
        msgs = agenda.jouer_jour(self.p, jour, ACTIONS, choix_auto)
        self._cloturer_journee()
        self.dilemme_actif = False
        self._sync_vers_bitou(bitou)
        return msgs, list(self.derniers_evenements)

Compatible avec l’ancienne API (traits, rng, effets, xp_par_bloc, completer_auto).
Lancer `python agenda.py` exécute les tests intégrés (aucune dépendance).
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

# ------------------------------------------------------------------ réglages
MIN_PAR_SEMAINE = 195          # 3 h 15 réelles = 7 jours de jeu
JOURS = 7
HEURES_SEMAINE = 14.0          # heures à remplir du lundi au vendredi
HEURES_WEEKEND = 18.0          # heures à remplir le samedi et le dimanche
PAS = 0.5                      # durée minimale d’un bloc (en heures)
UNITE_H = 2.0                  # une action de vie_bitou.py ≈ 2 h de la journée
OFFRES = {
    "1_mois": {"semaines": 4, "prix": 100},
    "2_mois": {"semaines": 8, "prix": 200},
}

# Ancienne API (v1) conservée pour ne rien casser : effets calculés par l’agenda.
USURE = 0.85                   # rendement du même bloc répété dans la journée
FATIGUE = 3.0                  # énergie perdue par heure après 3 blocs lourds de suite
COMBOS = {("sport", "etudier"): 0.10, ("repos", "etudier"): 0.05,
          ("lire", "etudier"): 0.05}
POIDS_AUTO = {"amis": 1, "jeux_video": 1, "repos": 1, "lire": 1, "sport": 1}
POIDS_TRAITS = {"Joyeux": {"amis": 1}, "Courageux": {"sport": 1},
                "Antipathique": {"jeux_video": 1, "repos": 1}}


# -------------------------------------------------------------------- blocs
@dataclass
class Bloc:
    cle: str
    nom: str
    duree: float                         # en heures
    action: str | None = None            # clé du dict ACTIONS de vie_bitou.py
    poids: float = 1.0                   # 1 = une action entière
    obligatoire: bool = False            # préremplis, non supprimables
    lourd: bool = False                  # ancienne API : fatigue si enchaînés
    auto: bool = False                   # ancienne API : posé au hasard
    effets: dict = field(default_factory=dict)   # ancienne API : effets par heure


def _b(cle, nom, duree, action=None, poids=None, obligatoire=False, lourd=False, **effets):
    return Bloc(cle=cle, nom=nom, duree=duree, action=action,
                poids=duree / UNITE_H if poids is None else poids,
                obligatoire=obligatoire, lourd=lourd, effets=effets)


CATALOGUE = {b.cle: b for b in [
    _b("ecole", "École", 6, None, 0, obligatoire=True, lourd=True, xp=4, energie=-3),
    _b("douche", "Douche", 0.5, "se_laver", 1.0, obligatoire=True, bien_etre=6),
    _b("repas", "Repas", 1, "manger_sain", 0.5, obligatoire=True, energie=6),
    _b("etudier", "Étudier", 2, "etudier", lourd=True, xp=5, energie=-4),
    _b("sport", "Sport (Parc)", 2, "sport_parc", lourd=True),
    _b("match_amis", "⚽ Match entre amis", 2, "match_amis", lourd=True),
    
    
    _b("amis", "Amis", 1, "socialiser", bien_etre=6, energie=-1),
    _b("lire", "Lire", 1, "lire", xp=2, bien_etre=2),
    _b("repos", "Repos", 1, "se_reposer", energie=5),
    _b("jeux_video", "Jeux vidéo", 1, "jouer", bien_etre=4, energie=-1),
    _b("creer", "Créer / Musique", 1, "creer", bien_etre=4, energie=-2),
    _b("aider_famille", "Aider la famille", 1, "aider_famille", bien_etre=2, energie=-2),
    _b("sortir", "Sortir", 2, "sortir", bien_etre=5, argent=-4),
    _b("baby_sitting", "Baby-sitting", 2, "boulot_voisine", energie=-3, argent=6),
    _b("jardinage", "Jardinage voisin", 2, "boulot_jardin", lourd=True,
       energie=-4, argent=7.5),
    _b("soutien", "Soutien scolaire", 2, "boulot_cours", energie=-2, argent=5, xp=1),
    _b("medecin", "Médecin", 1, "medecin", 1.0, sante=4),
    _b("rembourser", "Rembourser dette", 0.5, "rembourser", 1.0, bien_etre=2),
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
        """Heures non planifiées : Bitou décide seul au moment de jouer."""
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

    # --- ancienne API (v1), conservée pour compatibilité -------------------
    def completer_auto(self, traits=None, rng=None):
        """Remplit les heures libres au hasard selon les traits (ancienne API).
        Les blocs posés ont une action : jouer_jour les joue normalement."""
        import random
        rng = rng or random
        traits = traits or {}
        cles = [c for c in POIDS_AUTO if c in CATALOGUE]
        poids = [POIDS_AUTO[c] + 2 * sum(traits.get(t, 0) * w.get(c, 0)
                                         for t, w in POIDS_TRAITS.items())
                 for c in cles]
        while self.vides() >= PAS - 1e-9:
            bloc = _copie(rng.choices(cles, poids)[0])
            bloc.auto = True
            bloc.duree = min(bloc.duree, self.vides())
            bloc.poids = bloc.duree / UNITE_H
            self.blocs.insert(self._pos_defaut(), bloc)

    def effets(self):
        """Total des effets de la journée, usure, combos et fatigue inclus."""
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
        """XP de base de chaque bloc, combos inclus, sans usure."""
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
    auto: bool = False                   # jouée sans plan du joueur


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
    return semaine


def semaine_pilote_auto(numero, traits=None, rng=None):
    """Semaine non planifiée : toutes les heures libres iront à choix_auto."""
    semaine = nouvelle_semaine(numero)
    semaine.auto = True
    return semaine


# ------------------------------------------------- exécution (vie_bitou.py)
def _jouer(p, actions, nom, poids):
    """Joue une action de vie_bitou.py à l’échelle `poids` (1 = entière).

    Les effets sur p.s et sur les effets différés sont proportionnels. Si
    l’action est refusée (blessé, trop fatigué…) et ne change rien, Bitou se
    repose à la place.
    """
    if nom not in actions:
        nom = "se_reposer"
    avant = dict(p.s)
    nb_differes = len(p.differes)
    msg = actions[nom](p)
    if nom != "se_reposer" and all(abs(p.s[k] - avant[k]) < 1e-9 for k in avant):
        msg = f"{msg} → Bitou se repose."
        avant, nb_differes = dict(p.s), len(p.differes)
        actions["se_reposer"](p)
    if poids != 1.0:
        for stat, v0 in avant.items():
            p.s[stat] = v0 + (p.s[stat] - v0) * poids
        for i in range(nb_differes, len(p.differes)):
            j, stat, delta, cause = p.differes[i]
            p.differes[i] = (j, stat, delta * poids, cause)
    return msg


def jouer_jour(p, jour, actions, choix_auto):
    """Joue une journée : blocs planifiés, puis heures libres via choix_auto.

    Ne clôture pas la journée : le moteur appelle ensuite _cloturer_journee().
    Renvoie la liste des messages des actions jouées.
    """
    messages = []
    for bloc in jour.blocs:
        if bloc.action:
            messages.append(_jouer(p, actions, bloc.action, bloc.poids))
    libre = jour.vides()
    while libre >= PAS - 1e-9:
        morceau = min(UNITE_H, libre)
        messages.append(_jouer(p, actions, choix_auto(p), morceau / UNITE_H))
        libre = round(libre - morceau, 6)
    return messages


# --------------------------------------------------- options 1 mois / 2 mois
@dataclass
class PlanLong:
    """Le joueur valide les semaines une par une ; chaque validation prépare
    le brouillon de la suivante à partir de sa routine."""
    offre: str
    numero_depart: int
    routine: dict
    traits: dict = field(default_factory=dict)   # ancienne API, non utilisé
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
        appliquer_routine(suivante, self.routine)
        self.semaines.append(suivante)
        return suivante

    def fin_couverture_ts(self, debut_jeu_ts):
        semaines = self.numero_depart + self.total
        return debut_jeu_ts + semaines * MIN_PAR_SEMAINE * 60


def creer_plan_long(offre, numero_depart, routine, traits=None, rng=None):
    """Crée le plan et le premier brouillon. Le paiement reste au moteur."""
    plan = PlanLong(offre, numero_depart, routine)
    plan.semaines.append(appliquer_routine(nouvelle_semaine(numero_depart), routine))
    return plan


def compte_a_rebours(plan, debut_jeu_ts, now_ts):
    """Secondes avant la prochaine validation. None sans option mois."""
    if plan is None or not plan.est_termine():
        return None
    return max(0.0, plan.fin_couverture_ts(debut_jeu_ts) - now_ts)


def notification_due(restant_s, seuil_s=3600, deja_envoyee=False):
    return restant_s is not None and restant_s <= seuil_s and not deja_envoyee


# --------------------------------------------------- sauvegarde (JSON simple)
def semaine_vers_dict(s):
    """Seuls les blocs choisis par le joueur sont sauvegardés."""
    return {"numero": s.numero, "validee": s.validee, "auto": s.auto,
            "jours": [[b.cle for b in j.blocs if not b.obligatoire] for j in s.jours]}


def semaine_depuis_dict(d):
    s = nouvelle_semaine(d["numero"])
    s.validee, s.auto = d["validee"], d["auto"]
    for jour, cles in zip(s.jours, d["jours"]):
        for cle in cles:
            jour.ajouter(cle)
    return s


def plan_vers_dict(plan):
    return {"offre": plan.offre, "numero_depart": plan.numero_depart,
            "routine": plan.routine,
            "semaines": [semaine_vers_dict(s) for s in plan.semaines]}


def plan_depuis_dict(d):
    plan = PlanLong(d["offre"], d["numero_depart"], d["routine"])
    plan.semaines = [semaine_depuis_dict(s) for s in d["semaines"]]
    return plan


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
    """Liste les journées à jouer pendant l’absence du joueur.

    Une semaine validée suit le plan du joueur ; sinon elle est en pilote
    automatique. Renvoie ([(semaine, jour, Jour), ...], nouveau_prochain_jour).
    Le moteur appelle ensuite jouer_jour_agenda pour chaque Jour, dans l’ordre.
    """
    jours, nouveau = jours_a_rejouer(debut_jeu_ts, prochain_jour, now_ts)
    resultats = []
    for numero, index in jours:
        semaine = plans.get(numero)
        if semaine is None or not semaine.validee:
            semaine = plans[numero] = semaine_pilote_auto(numero)
        resultats.append((numero, index, semaine.jours[index]))
    return resultats, nouveau


# -------------------------------------------------------------------- tests
class _FauxPerso:
    """Imite juste ce qu’agenda.py touche : p.s et p.differes."""
    def __init__(self, **stats):
        self.s = {"energie": 50.0, "hygiene": 0.0, "faim": 0.0, "niveau": 0.0,
                  "forme": 0.0, "plaisir": 0.0}
        self.s.update(stats)
        self.differes = []


def _stub(stat, delta):
    def action(p):
        p.s[stat] += delta
        return stat
    return action


def _tests():
    # Une semaine : 14 h / 18 h à remplir, obligations préremplies.
    semaine = nouvelle_semaine(1)
    lundi, samedi = semaine.jours[0], semaine.jours[5]
    assert (lundi.cible, lundi.total()) == (14, 8.5)
    assert (samedi.cible, samedi.total()) == (18, 2.5)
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
    assert lundi.blocs[-1].nom == "Dîner"

    # Une action à moitié durée a la moitié des effets (immédiats et différés).
    p = _FauxPerso(niveau=45.0, energie=80.0)

    def etudier(p):
        p.s["niveau"] += 3
        p.s["energie"] -= 14
        p.differes.append((2, "niveau", 0.5, "revision"))
        return "ok"
    _jouer(p, {"etudier": etudier, "se_reposer": _stub("energie", 18)}, "etudier", 0.5)
    assert p.s["niveau"] == 46.5 and p.s["energie"] == 73.0
    assert p.differes[0][2] == 0.25

    # Une action refusée est remplacée par du repos.
    p = _FauxPerso(energie=80.0)
    msg = _jouer(p, {"sport": lambda p: "Blessé", "se_reposer": _stub("energie", 18)},
                 "sport", 0.5)
    assert p.s["energie"] == 89.0 and "se repose" in msg

    # Une journée complète : blocs planifiés, puis 1 h 30 libre via choix_auto.
    actions = {"se_laver": _stub("hygiene", 40), "manger_sain": _stub("faim", -50),
               "etudier": _stub("niveau", 3), "sport": _stub("forme", 4),
               "jouer": _stub("plaisir", 7), "se_reposer": _stub("energie", 18)}
    p = _FauxPerso()
    messages = jouer_jour(p, lundi, actions, lambda p: "se_reposer")
    assert len(messages) == 7                      # 6 blocs avec action + 1 libre
    assert p.s["hygiene"] == 40 and p.s["faim"] == -50 and p.s["niveau"] == 3
    assert p.s["forme"] == 2 and p.s["plaisir"] == 3.5
    assert p.s["energie"] == 63.5                  # 50 + 18 × 0,75

    # Sauvegarde : seuls les blocs du joueur sont stockés.
    copie = semaine_depuis_dict(semaine_vers_dict(semaine))
    assert [b.cle for b in copie.jours[0].blocs] == [b.cle for b in lundi.blocs]

    # 4 semaines validées d’avance = 13 h sans validation.
    routine = {"semaine": ["etudier", "sport"], "weekend": ["amis", "lire"]}
    plan = creer_plan_long("1_mois", 0, routine)
    for _ in range(4):
        plan.valider()
    assert plan.est_termine() and plan.fin_couverture_ts(0) == 13 * 3600
    assert compte_a_rebours(plan, 0, 3600) == 12 * 3600
    assert compte_a_rebours(None, 0, 0) is None
    assert notification_due(1800) and not notification_due(1800, deja_envoyee=True)
    assert 4 * MIN_PAR_SEMAINE == 13 * 60 and OFFRES["2_mois"]["prix"] == 200
    assert plan_depuis_dict(plan_vers_dict(plan)).est_termine()

    # Rattrapage : 5 semaines d’absence (4 planifiées + 1 en pilote auto).
    plans = {}
    enregistrer(plans, plan)
    resultats, prochain = rejouer(plans, 0, 0, 5 * MIN_PAR_SEMAINE * 60)
    assert len(resultats) == 35 and prochain == 35
    assert isinstance(resultats[0][2], Jour)
    assert plans[4].auto and not plans[0].auto
    assert rejouer(plans, 0, prochain, 5 * MIN_PAR_SEMAINE * 60)[0] == []

    # Compatibilité avec l’ancienne API (traits, effets, pilote automatique).
    import random
    a, b = Jour("semaine", 14), Jour("semaine", 14)
    a.ajouter("sport"), a.ajouter("etudier")
    b.ajouter("etudier"), b.ajouter("sport")
    assert a.effets()["xp"] == 11.0 and b.effets()["xp"] == 10.0
    assert [(x.cle, xp) for x, xp in a.xp_par_bloc()] == [("etudier", 11.0)]
    c = Jour("semaine", 14)
    c.ajouter("jeux_video"), c.ajouter("jeux_video")
    assert c.effets()["bien_etre"] == 7.4
    d = Jour("semaine", 14)
    d.completer_auto({"Joyeux": 0.9}, random.Random(1))
    assert d.vides() == 0 and all(x.action for x in d.blocs if x.auto)
    res, nxt = rejouer({}, 0, 0, MIN_PAR_SEMAINE * 60,
                       traits={"Joyeux": 0.9}, rng=random.Random(1))
    assert nxt == 7 and len(res) == 7
    assert plan_depuis_dict(plan_vers_dict(plan)).traits == {}


if __name__ == "__main__":
    _tests()
    print("agenda.py : tous les tests passent")
    
