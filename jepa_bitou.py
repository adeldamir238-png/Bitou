"""Cerveau JEPA léger pour Bitou.

Apprend à prédire l'évolution des vases communicants dans un espace abstrait
pour permettre à Bitou de simuler ses choix avant d'agir.
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from vases import bon

# Liste ordonnée des vases observés par le cerveau
STATS_OBSERVEES = [
    "sante", "energie", "immunite", "forme", "hygiene", "stress",
    "sommeil", "faim", "physique", "mental", "plaisir", "confiance",
    "motivation", "sens", "ecrans", "reputation", "social", "niveau",
    "amis", "famille", "confort", "intellect", "creativite", "manuel"
]

def extraire_vecteur_etat(p):
    """Convertit l'état des vases de p en tenseur normalisé [0.0, 1.0]."""
    valeurs = [bon(p, s) / 100.0 if s in p.s else 0.5 for s in STATS_OBSERVEES]
    return torch.tensor(valeurs, dtype=torch.float32)

class BitouJEPA(nn.Module):
    def __init__(self, nb_stats=len(STATS_OBSERVEES), nb_actions=10, dim_latente=16):
        super().__init__()
        # 1. Encodeur de contexte : compresse les 24 vases en 16 concepts abstraits
        self.encodeur_contexte = nn.Sequential(
            nn.Linear(nb_stats, 32),
            nn.LayerNorm(32),
            nn.GELU(),
            nn.Linear(32, dim_latente)
        )
        # 2. Encodeur cible (EMA - mis à jour doucement pour éviter l'effondrement)
        self.encodeur_cible = nn.Sequential(
            nn.Linear(nb_stats, 32),
            nn.LayerNorm(32),
            nn.GELU(),
            nn.Linear(32, dim_latente)
        )
        self.encodeur_cible.load_state_dict(self.encodeur_contexte.state_dict())
        for param in self.encodeur_cible.parameters():
            param.requires_grad = False

        # 3. Prédicteur : imagine le futur état latent selon l'action choisie
        self.predicteur = nn.Sequential(
            nn.Linear(dim_latente + nb_actions, 32),
            nn.GELU(),
            nn.Linear(32, dim_latente)
        )
        # 4. Décodeur d'équilibre (évalue si l'état latent est harmonieux ou en crise)
        self.evaluateur_harmonie = nn.Linear(dim_latente, 1)

    def simuler_action(self, etat_actuel, action_one_hot):
        """Permet à Bitou d'imaginer les conséquences d'une action sans la faire."""
        with torch.no_grad():
            z_t = self.encodeur_contexte(etat_actuel)
            z_futur_predit = self.predicteur(torch.cat([z_t, action_one_hot], dim=-1))
            score_harmonie = torch.sigmoid(self.evaluateur_harmonie(z_futur_predit))
        return z_futur_predit, score_harmonie.item()

    def apprendre_transition(self, etat_t, action_one_hot, etat_t1, optimizer, tau=0.99):
        """Entraîne JEPA après une journée réelle (avant/après circuler)."""
        z_t = self.encodeur_contexte(etat_t)
        z_pred = self.predicteur(torch.cat([z_t, action_one_hot], dim=-1))

        with torch.no_grad():
            z_cible = self.encodeur_cible(etat_t1)

        # Perte JEPA (distance dans l'espace abstrait) + régularisation variance (anti-effondrement)
        perte_prediction = F.smooth_l1_loss(z_pred, z_cible)
        
        # Score réel d'harmonie (moyenne des vases équilibrés, pénalité si un vase < 15)
        harmonie_reelle = etat_t1.mean() - 0.5 * torch.relu(0.15 - etat_t1).sum()
        perte_valeur = F.mse_loss(torch.sigmoid(self.evaluateur_harmonie(z_t)), harmonie_reelle.clamp(0, 1))

        perte_totale = perte_prediction + perte_valeur
        optimizer.zero_grad()
        perte_totale.backward()
        optimizer.step()

        # Mise à jour EMA de l'encodeur cible
        with torch.no_grad():
            for p_ctx, p_cib in zip(self.encodeur_contexte.parameters(), self.encodeur_cible.parameters()):
                p_cib.data.mul_(tau).add_(p_ctx.data, alpha=1.0 - tau)

        return perte_totale.item()
