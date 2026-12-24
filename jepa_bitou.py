"""Cerveau JEPA v2 pour Bitou avec Mémoire Épisodique et Moteur d'Ambition.

100% Python pur (ultra-léger pour Render). Consolide ses souvenirs passés
pour orienter Bitou vers l'ingénierie, le commerce et la maîtrise de soi.
"""
import math
import random
from vases import bon

STATS_OBSERVEES = [
    "sante", "energie", "immunite", "forme", "hygiene", "stress",
    "sommeil", "faim", "physique", "mental", "plaisir", "confiance",
    "motivation", "sens", "ecrans", "reputation", "social", "niveau",
    "amis", "famille", "confort", "intellect", "creativite", "manuel"
]

def extraire_vecteur_etat(p):
    """Convertit l'état des vases de p en liste normalisée [0.0, 1.0]."""
    return [bon(p, s) / 100.0 if s in p.s else 0.5 for s in STATS_OBSERVEES]

def _tanh(x):
    return math.tanh(max(-20.0, min(20.0, x)))

def _sigmoid(x):
    return 1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, x))))

class BitouJEPA:
    def __init__(self, nb_stats=len(STATS_OBSERVEES), nb_actions=20, dim_latente=12, lr=0.015, capacite_memoire=250):
        self.nb_stats = nb_stats
        self.nb_actions = nb_actions
        self.dim_latente = dim_latente
        self.lr = lr
        self.capacite_memoire = capacite_memoire
        self.memoire = []  # Mémoire épisodique : liste de tuples (etat_t, idx_action, etat_t1)
        self.rng = random.Random(42)

        # 1. Encodeur de contexte
        self.w_ctx = [[self.rng.uniform(-0.2, 0.2) for _ in range(nb_stats)] for _ in range(dim_latente)]
        self.b_ctx = [0.0] * dim_latente

        # 2. Encodeur cible (EMA - copie lente pour la stabilité)
        self.w_cib = [ligne[:] for ligne in self.w_ctx]
        self.b_cib = self.b_ctx[:]

        # 3. Prédicteur : imagine le futur état latent selon l'action choisie
        entree_pred = dim_latente + nb_actions
        self.w_pred = [[self.rng.uniform(-0.2, 0.2) for _ in range(entree_pred)] for _ in range(dim_latente)]
        self.b_pred = [0.0] * dim_latente

        # 4. Évaluateur d'ambition et d'harmonie
        self.w_val = [self.rng.uniform(-0.2, 0.2) for _ in range(dim_latente)]
        self.b_val = 0.0

    def _encoder(self, etat, w, b):
        return [_tanh(sum(w[i][j] * etat[j] for j in range(self.nb_stats)) + b[i]) for i in range(self.dim_latente)]

    def _predire(self, z, idx_action):
        entree = z + [1.0 if k == idx_action else 0.0 for k in range(self.nb_actions)]
        return [_tanh(sum(self.w_pred[i][j] * entree[j] for j in range(len(entree))) + self.b_pred[i]) for i in range(self.dim_latente)]

    def simuler_action(self, etat_actuel, idx_action):
        """Permet à Bitou d'imaginer les conséquences d'une action avant d'agir."""
        z_t = self._encoder(etat_actuel, self.w_ctx, self.b_ctx)
        z_futur = self._predire(z_t, idx_action)
        score = _sigmoid(sum(self.w_val[i] * z_futur[i] for i in range(self.dim_latente)) + self.b_val)
        return z_futur, score

    def _calculer_score_ambition(self, etat_t1):
        """Évalue la qualité d'un état : équilibre vital + ambition (ingénierie/commerce)."""
        idx_intellect = STATS_OBSERVEES.index("intellect")
        idx_social = STATS_OBSERVEES.index("social")
        idx_manuel = STATS_OBSERVEES.index("manuel")
        idx_sens = STATS_OBSERVEES.index("sens")
        idx_ecrans = STATS_OBSERVEES.index("ecrans")

        progres_ambition = (etat_t1[idx_intellect] + etat_t1[idx_social] + etat_t1[idx_manuel] + etat_t1[idx_sens]) / 4.0
        moyenne = sum(etat_t1) / len(etat_t1)
        penalite_crise = sum(max(0.0, 0.15 - v) for v in etat_t1) * 0.5
        penalite_distraction = max(0.0, 0.45 - etat_t1[idx_ecrans]) * 0.4

        return max(0.0, min(1.0, 0.45 * moyenne + 0.55 * progres_ambition - penalite_crise - penalite_distraction))

    def _entrainer_sur_un_souvenir(self, etat_t, idx_action, etat_t1):
        """Met à jour les poids du cerveau à partir d'une transition (réelle ou remémorée)."""
        z_t = self._encoder(etat_t, self.w_ctx, self.b_ctx)
        z_pred = self._predire(z_t, idx_action)
        z_cible = self._encoder(etat_t1, self.w_cib, self.b_cib)

        entree = z_t + [1.0 if k == idx_action else 0.0 for k in range(self.nb_actions)]
        perte_totale = 0.0
        for i in range(self.dim_latente):
            err = z_cible[i] - z_pred[i]
            perte_totale += err * err
            grad = err * (1.0 - z_pred[i] ** 2) * self.lr
            self.b_pred[i] += grad
            for j in range(len(entree)):
                self.w_pred[i][j] += grad * entree[j]
            grad_ctx = grad * (1.0 - z_t[i] ** 2) * 0.5
            self.b_ctx[i] += grad_ctx
            for j in range(self.nb_stats):
                self.w_ctx[i][j] += grad_ctx * etat_t[j]

        harmonie_reelle = self._calculer_score_ambition(etat_t1)
        val_pred = _sigmoid(sum(self.w_val[i] * z_t[i] for i in range(self.dim_latente)) + self.b_val)
        err_val = (harmonie_reelle - val_pred) * self.lr
        self.b_val += err_val
        for i in range(self.dim_latente):
            self.w_val[i] += err_val * z_t[i]

        return perte_totale / self.dim_latente

    def apprendre_transition(self, etat_t, idx_action, etat_t1, tau=0.98, taille_lot=12):
        """Enregistre le souvenir dans la mémoire épisodique et révise un lot d'expériences."""
        # 1. Stockage du nouvel épisode
        if not hasattr(self, "memoire_crise"):
            self.memoire_crise = []
        if len(self.memoire) >= 600:
            ancien = self.memoire.pop(0)
            if self._calculer_score_ambition(ancien[2]) < 0.42 and len(self.memoire_crise) < 100:
                self.memoire_crise.append(ancien)
                
        self.memoire.append((etat_t[:], idx_action, etat_t1[:]))

        # 2. Apprentissage sur l'événement immédiat
        perte = self._entrainer_sur_un_souvenir(etat_t, idx_action, etat_t1)

        # 3. Rejeu épisodique : Bitou révise jusqu'à 12 souvenirs passés pour consolider sa maturité
        if len(self.memoire) > 4:
            echantillon = self.rng.sample(self.memoire, min(taille_lot, len(self.memoire)))
            for s_t, s_act, s_t1 in echantillon:
                self._entrainer_sur_un_souvenir(s_t, s_act, s_t1)

        # 4. Mise à jour lente EMA de l'encodeur cible
        for i in range(self.dim_latente):
            self.b_cib[i] = tau * self.b_cib[i] + (1.0 - tau) * self.b_ctx[i]
            for j in range(self.nb_stats):
                self.w_cib[i][j] = tau * self.w_cib[i][j] + (1.0 - tau) * self.w_ctx[i][j]

        return perte
