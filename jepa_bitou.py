"""Cerveau JEPA léger pour Bitou (100% Python pur, ultra-léger pour Render).

Apprend à prédire l'évolution des vases communicants dans un espace abstrait
pour permettre à Bitou de simuler ses choix avant d'agir.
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
    def __init__(self, nb_stats=len(STATS_OBSERVEES), nb_actions=20, dim_latente=12, lr=0.02):
        self.nb_stats = nb_stats
        self.nb_actions = nb_actions
        self.dim_latente = dim_latente
        self.lr = lr
        rng = random.Random(42)

        # 1. Encodeur de contexte (compresse les 24 vases en 12 concepts abstraits)
        self.w_ctx = [[rng.uniform(-0.2, 0.2) for _ in range(nb_stats)] for _ in range(dim_latente)]
        self.b_ctx = [0.0] * dim_latente

        # 2. Encodeur cible (EMA - copie lente pour éviter l'effondrement)
        self.w_cib = [ligne[:] for ligne in self.w_ctx]
        self.b_cib = self.b_ctx[:]

        # 3. Prédicteur : imagine le futur état latent selon l'action choisie
        entree_pred = dim_latente + nb_actions
        self.w_pred = [[rng.uniform(-0.2, 0.2) for _ in range(entree_pred)] for _ in range(dim_latente)]
        self.b_pred = [0.0] * dim_latente

        # 4. Évaluateur d'harmonie (estime l'équilibre global depuis l'espace latent)
        self.w_val = [rng.uniform(-0.2, 0.2) for _ in range(dim_latente)]
        self.b_val = 0.0

    def _encoder(self, etat, w, b):
        return [_tanh(sum(w[i][j] * etat[j] for j in range(self.nb_stats)) + b[i]) for i in range(self.dim_latente)]

    def _predire(self, z, idx_action):
        entree = z + [1.0 if k == idx_action else 0.0 for k in range(self.nb_actions)]
        return [_tanh(sum(self.w_pred[i][j] * entree[j] for j in range(len(entree))) + self.b_pred[i]) for i in range(self.dim_latente)]

    def simuler_action(self, etat_actuel, idx_action):
        """Permet à Bitou d'imaginer les conséquences d'une action sans la faire."""
        z_t = self._encoder(etat_actuel, self.w_ctx, self.b_ctx)
        z_futur = self._predire(z_t, idx_action)
        score = _sigmoid(sum(self.w_val[i] * z_futur[i] for i in range(self.dim_latente)) + self.b_val)
        return z_futur, score

    def apprendre_transition(self, etat_t, idx_action, etat_t1, tau=0.98):
        """Entraîne JEPA après une journée réelle (avant/après circuler)."""
        z_t = self._encoder(etat_t, self.w_ctx, self.b_ctx)
        z_pred = self._predire(z_t, idx_action)
        z_cible = self._encoder(etat_t1, self.w_cib, self.b_cib)

        # Mise à jour du prédicteur et de l'encodeur de contexte
        entree = z_t + [1.0 if k == idx_action else 0.0 for k in range(self.nb_actions)]
        perte_totale = 0.0
        for i in range(self.dim_latente):
            err = z_cible[i] - z_pred[i]
            perte_totale += err * err
            grad = err * (1.0 - z_pred[i] ** 2) * self.lr
            self.b_pred[i] += grad
            for j in range(len(entree)):
                self.w_pred[i][j] += grad * entree[j]
            # Rétropropagation vers l'encodeur de contexte
            grad_ctx = grad * (1.0 - z_t[i] ** 2) * 0.5
            self.b_ctx[i] += grad_ctx
            for j in range(self.nb_stats):
                self.w_ctx[i][j] += grad_ctx * etat_t[j]

        # Mise à jour de l'évaluateur d'harmonie (anti-suicide inclus)
        moyenne = sum(etat_t1) / len(etat_t1)
        penalite_crise = sum(max(0.0, 0.15 - v) for v in etat_t1) * 0.5
        harmonie_reelle = max(0.0, min(1.0, moyenne - penalite_crise))

        val_pred = _sigmoid(sum(self.w_val[i] * z_t[i] for i in range(self.dim_latente)) + self.b_val)
        err_val = (harmonie_reelle - val_pred) * self.lr
        self.b_val += err_val
        for i in range(self.dim_latente):
            self.w_val[i] += err_val * z_t[i]

        # Mise à jour lente EMA de l'encodeur cible
        for i in range(self.dim_latente):
            self.b_cib[i] = tau * self.b_cib[i] + (1.0 - tau) * self.b_ctx[i]
            for j in range(self.nb_stats):
                self.w_cib[i][j] = tau * self.w_cib[i][j] + (1.0 - tau) * self.w_ctx[i][j]

        return perte_totale / self.dim_latente
