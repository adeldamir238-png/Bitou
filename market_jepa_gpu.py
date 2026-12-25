"""Architecture Deep TS-JEPA (PyTorch + RevIN + VICReg + EMA).

Réservé à l'exécution locale sur GPU NVIDIA (PC fixe).
Ne pas importer sur Render gratuit (512 Mo RAM).
"""
import copy
import torch
import torch.nn as nn
import torch.nn.functional as F


class RevIN(nn.Module):
    def __init__(self, num_features: int, eps: float = 1e-5):
        super().__init__()
        self.eps = eps
        self.affine_weight = nn.Parameter(torch.ones(num_features))
        self.affine_bias = nn.Parameter(torch.zeros(num_features))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        mean = x.mean(dim=1, keepdim=True).detach()
        stdev = torch.sqrt(x.var(dim=1, keepdim=True, unbiased=False) + self.eps).detach()
        x_norm = (x - mean) / stdev
        return x_norm * self.affine_weight + self.affine_bias


class JEPA_VICRegLoss(nn.Module):
    def __init__(self, sim_coeff: float = 25.0, std_coeff: float = 25.0, cov_coeff: float = 1.0, gamma: float = 1.0):
        super().__init__()
        self.sim_coeff = sim_coeff
        self.std_coeff = std_coeff
        self.cov_coeff = cov_coeff
        self.gamma = gamma

    def forward(self, z_pred: torch.Tensor, z_target: torch.Tensor) -> tuple[torch.Tensor, dict]:
        z_pred_flat = z_pred.reshape(-1, z_pred.shape[-1])
        z_target_flat = z_target.reshape(-1, z_target.shape[-1])
        N, D = z_pred_flat.shape

        sim_loss = F.mse_loss(z_pred_flat, z_target_flat)
        std_pred = torch.sqrt(z_pred_flat.var(dim=0) + 1e-4)
        std_loss = torch.mean(F.relu(self.gamma - std_pred))

        z_pred_centered = z_pred_flat - z_pred_flat.mean(dim=0)
        cov_matrix = (z_pred_centered.T @ z_pred_centered) / max(1, N - 1)
        off_diag = cov_matrix.flatten()[:-1].view(D - 1, D + 1)[:, 1:].flatten()
        cov_loss = off_diag.pow(2).sum() / D

        total_loss = (self.sim_coeff * sim_loss) + (self.std_coeff * std_loss) + (self.cov_coeff * cov_loss)
        metrics = {
            "loss_total": total_loss.item(),
            "loss_pred": sim_loss.item(),
            "loss_var": std_loss.item(),
            "loss_cov": cov_loss.item(),
            "mean_std": std_pred.mean().item(),
        }
        return total_loss, metrics


class MarketJEPA(nn.Module):
    def __init__(self, num_features: int, embed_dim: int = 128, predictor_dim: int = 64):
        super().__init__()
        self.revin = RevIN(num_features)

        self.context_encoder = nn.Sequential(
            nn.Linear(num_features, embed_dim),
            nn.GELU(),
            nn.LayerNorm(embed_dim),
            nn.Linear(embed_dim, embed_dim),
            nn.GELU(),
            nn.LayerNorm(embed_dim),
        )

        self.target_encoder = copy.deepcopy(self.context_encoder)
        for param in self.target_encoder.parameters():
            param.requires_grad = False

        self.predictor = nn.Sequential(
            nn.Linear(embed_dim, predictor_dim),
            nn.GELU(),
            nn.Linear(predictor_dim, embed_dim),
        )

    @torch.no_grad()
    def update_target_encoder(self, momentum: float = 0.996):
        for param_q, param_k in zip(self.context_encoder.parameters(), self.target_encoder.parameters()):
            param_k.data.mul_(momentum).add_((1.0 - momentum) * param_q.data)

    def forward(self, x_context: torch.Tensor, x_target: torch.Tensor):
        full_seq = torch.cat([x_context, x_target], dim=1)
        full_norm = self.revin(full_seq)

        ctx_len = x_context.shape[1]
        x_ctx_norm = full_norm[:, :ctx_len, :]
        x_tgt_norm = full_norm[:, ctx_len:, :]

        z_ctx = self.context_encoder(x_ctx_norm).mean(dim=1)
        z_pred = self.predictor(z_ctx)

        with torch.no_grad():
            z_tgt = self.target_encoder(x_tgt_norm).mean(dim=1)

        return z_pred, z_tgt


if __name__ == "__main__":
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Exécution MarketJEPA sur : {device}")
    B, T_ctx, T_tgt, F_dim = 64, 50, 10, 5
    x_ctx = torch.randn(B, T_ctx, F_dim, device=device)
    x_tgt = torch.randn(B, T_tgt, F_dim, device=device)

    model = MarketJEPA(num_features=F_dim, embed_dim=128, predictor_dim=64).to(device)
    criterion = JEPA_VICRegLoss(sim_coeff=25.0, std_coeff=25.0, cov_coeff=1.0)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)

    optimizer.zero_grad()
    z_pred, z_tgt = model(x_ctx, x_tgt)
    loss, logs = criterion(z_pred, z_tgt)
    loss.backward()
    optimizer.step()
    model.update_target_encoder(momentum=0.996)

    print("Logs d'entraînement :", logs)
