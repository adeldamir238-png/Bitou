"""Double Numérique Financier Hybride (JEPA Apprenant + Garde-Fous -30%).

100% compatible avec BitouJEPA (24 dimensions) et les 100 marchés.
"""
import random
from jepa_bitou import BitouJEPA, STATS_OBSERVEES

STRATEGIES_JUMEAU = [
    "momentum_tech_crypto",  # 0 : Acheter les leaders en tendance haussière
    "achat_sur_repli",       # 1 : Acheter les actifs solides en baisse récente
    "rotation_defensive",    # 2 : Sécuriser sur Or / Cuivre / Matières premières
    "attente_cash",          # 3 : Préserver les liquidités et observer
]

class JumeauNumerique:
    def __init__(self, capital_init=5000.0, apport_mensuel=0.0, drawdown_max=0.30):
        self.capital_init = capital_init
        self.cash = capital_init
        self.apport_mensuel = apport_mensuel
        self.drawdown_max = drawdown_max
        self.pic_historique = capital_init
        self.mode_defensif = False
        self.positions = {}
        self.prix_precedents = {}
        self.historique_decisions = []
        self.dernier_jour_traite = -1
        self.strategie_actuelle = "momentum_tech_crypto"
        self.rng = random.Random(2026)

        # Cerveau JEPA compatible nativement avec STATS_OBSERVEES (24 dimensions)
        self.cerveau = BitouJEPA(nb_stats=len(STATS_OBSERVEES), nb_actions=4, dim_latente=8, lr=0.04)
        self.dernier_etat = None
        self.derniere_action = 0

    def valeur_totale(self, marches):
        val_pos = sum(
            pos["qte"] * marches.get(sym, {}).get("prix", pos["pru"])
            for sym, pos in self.positions.items()
        )
        return round(self.cash + val_pos, 2)

    def _observer_etat_24(self, marches, val_actuelle, drawdown):
        """Construit un vecteur 24D compatible avec BitouJEPA._calculer_score_ambition."""
        vars_tech, vars_crypto, vars_mat = [], [], []
        for sym, info in marches.items():
            p_prec = self.prix_precedents.get(sym, info["prix"])
            v = (info["prix"] - p_prec) / max(1e-6, p_prec)
            if info["cat"] == "tech": vars_tech.append(v)
            elif info["cat"] == "crypto": vars_crypto.append(v)
            elif info["cat"] == "matieres": vars_mat.append(v)

        moy_tech = max(0.0, min(1.0, 0.5 + (sum(vars_tech) / max(1, len(vars_tech))) * 5.0))
        moy_crypto = max(0.0, min(1.0, 0.5 + (sum(vars_crypto) / max(1, len(vars_crypto))) * 4.0))
        moy_mat = max(0.0, min(1.0, 0.5 + (sum(vars_mat) / max(1, len(vars_mat))) * 6.0))
        ratio_cash = max(0.0, min(1.0, self.cash / max(1.0, val_actuelle)))
        securite = max(0.0, min(1.0, 1.0 - (drawdown / max(0.01, self.drawdown_max))))
        perf = max(0.0, min(1.0, 0.5 + ((val_actuelle - self.capital_init) / self.capital_init)))

        vec = [0.65] * len(STATS_OBSERVEES)
        mapping = {
            "intellect": perf,
            "social": moy_tech,
            "manuel": moy_crypto,
            "sens": securite,
            "ecrans": 0.80,
            "mental": securite,
            "confiance": perf,
            "energie": ratio_cash,
            "stress": securite,
            "confort": moy_mat,
        }
        for k, val in mapping.items():
            if k in STATS_OBSERVEES:
                vec[STATS_OBSERVEES.index(k)] = val
        return vec

    def cycle_decision(self, jour_int, marches):
        if jour_int == self.dernier_jour_traite or not marches:
            return
        self.dernier_jour_traite = jour_int

        val_actuelle = self.valeur_totale(marches)
        if val_actuelle > self.pic_historique:
            self.pic_historique = val_actuelle
        drawdown = (self.pic_historique - val_actuelle) / max(1.0, self.pic_historique)

        # 1. APPRENTISSAGE JEPA
        etat_t = self._observer_etat_24(marches, val_actuelle, drawdown)
        if self.dernier_etat is not None:
            self.cerveau.apprendre_transition(self.dernier_etat, self.derniere_action, etat_t)

        # 2. GARDE-FOU INVIOLABLE : Coupe-circuit à -30% de drawdown
        if drawdown >= self.drawdown_max and not self.mode_defensif:
            self.mode_defensif = True
            for sym in list(self.positions.keys()):
                if self.positions[sym]["cat"] in ("crypto", "tech"):
                    px = marches.get(sym, {}).get("prix", self.positions[sym]["pru"])
                    self.cash += self.positions[sym]["qte"] * px
                    del self.positions[sym]
            self.historique_decisions.insert(0, f"🛡 J{jour_int} : Coupe-circuit -30% activé → Cash ${self.cash:.0f}")
            self.prix_precedents = {s: i["prix"] for s, i in marches.items()}
            return

        if self.mode_defensif and drawdown < 0.18:
            self.mode_defensif = False
            self.historique_decisions.insert(0, f"✅ J{jour_int} : Fin alerte, retour mode Offensif")

        # 3. PRISE DE PROFITS (+18%) ET STOP DISCIPLINÉ (-12%)
        for sym in list(self.positions.keys()):
            pos = self.positions[sym]
            px = marches.get(sym, {}).get("prix", pos["pru"])
            perf = (px - pos["pru"]) / max(1e-6, pos["pru"])
            if perf >= 0.18 or perf <= -0.12:
                montant = pos["qte"] * px
                self.cash += montant
                del self.positions[sym]
                tag = "🎯 TP" if perf >= 0.18 else "✂️ SL"
                self.historique_decisions.insert(0, f"{tag} J{jour_int} : Vente {sym} ({perf*100:+.1f}%)")

        # 4. CHOIX DE STRATÉGIE VIA simuler_action() DE BitouJEPA
        if self.mode_defensif:
            idx_strat = 2
        elif self.rng.random() < 0.20:
            idx_strat = self.rng.randint(0, 3)
        else:
            scores = [self.cerveau.simuler_action(etat_t, a)[1] for a in range(4)]
            idx_strat = scores.index(max(scores))

        self.strategie_actuelle = STRATEGIES_JUMEAU[idx_strat]
        self.dernier_etat = etat_t
        self.derniere_action = idx_strat

        # 5. EXÉCUTION DE LA TECHNIQUE CHOISIE
        reserve_min = val_actuelle * (0.40 if self.mode_defensif else 0.15)
        if (idx_strat != 3 or len(self.positions) == 0) and len(self.positions) < 8 and self.cash > reserve_min + 100:
            candidats = []
            for sym, info in marches.items():
                if sym in self.positions:
                    continue
                p_prec = self.prix_precedents.get(sym, info["prix"])
                var_j = (info["prix"] - p_prec) / max(1e-6, p_prec)
                if idx_strat == 0 and info["cat"] in ("tech", "crypto", "prive") and var_j >= 0:
                    candidats.append((sym, info, 1.0 + var_j * 10))
                elif idx_strat == 1 and info["cat"] in ("tech", "crypto") and var_j < 0:
                    candidats.append((sym, info, 1.0 + abs(var_j) * 10))
                elif idx_strat == 2 and info["cat"] in ("matieres", "macro"):
                    candidats.append((sym, info, 1.0))

            if candidats:
                poids = [max(0.1, c[2]) for c in candidats]
                sym_c, info_c, _ = self.rng.choices(candidats, weights=poids, k=1)[0]
                mise = min(val_actuelle * 0.10, self.cash - reserve_min)
                if mise >= 50:
                    px = info_c["prix"]
                    self.cash -= mise
                    self.positions[sym_c] = {"qte": mise / px, "pru": px, "cat": info_c["cat"]}
                    self.historique_decisions.insert(0, f"🧠 J{jour_int} [{self.strategie_actuelle}] : Achat {sym_c} (${mise:.0f})")

        self.prix_precedents = {s: i["prix"] for s, i in marches.items()}
        self.historique_decisions = self.historique_decisions[:15]

    def exporter_dict(self):
        return {
            "cash": self.cash, "pic": self.pic_historique, "defensif": self.mode_defensif,
            "positions": self.positions, "jour": self.dernier_jour_traite,
            "w_ctx": self.cerveau.w_ctx, "w_pred": self.cerveau.w_pred, "w_val": self.cerveau.w_val,
            "memoire": self.cerveau.memoire[-600:]
            
        }

    def importer_dict(self, d):
        if not d: return
        self.cash = d.get("cash", self.cash)
        self.pic_historique = d.get("pic", self.pic_historique)
        self.mode_defensif = d.get("defensif", False)
        self.positions = d.get("positions", {})
        self.dernier_jour_traite = d.get("jour", -1)
        if "w_ctx" in d:
            self.cerveau.w_ctx = d["w_ctx"]
            self.cerveau.w_pred = d["w_pred"]
            self.cerveau.w_val = d["w_val"]
            self.cerveau.memoire = d.get("memoire", [])

    def resume_dict(self, marches):
        val = self.valeur_totale(marches)
        perf_pct = ((val - self.capital_init) / self.capital_init) * 100.0
        dd_pct = ((self.pic_historique - val) / max(1.0, self.pic_historique)) * 100.0
        lignes = [
            f"{sym} ({((marches.get(sym, {}).get('prix', p['pru']) - p['pru']) / p['pru']) * 100:+.1f}%)"
            for sym, p in self.positions.items()
        ]
        nb_souv = len(self.cerveau.memoire)
        return {
            "valeur": val,
            "cash": round(self.cash, 2),
            "perf_pct": round(perf_pct, 2),
            "drawdown_pct": round(dd_pct, 1),
            "mode": f"🛡 Défensif" if self.mode_defensif else f"🧠 {self.strategie_actuelle} ({nb_souv} leçons)",
            "positions": lignes,
            "journal": self.historique_decisions[:5],
        }
