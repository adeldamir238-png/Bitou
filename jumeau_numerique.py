"""Double Numérique Financier (5 000 $, Offensif Tech & Crypto, Drawdown Max -30%).

Agit comme un garde-fou rationnel sur les 100 marchés sans biais émotionnel.
"""
import random
from marches_100 import CATALOGUE_100


class JumeauNumerique:
    def __init__(self, capital_init=5000.0, apport_mensuel=0.0, drawdown_max=0.30):
        self.capital_init = capital_init
        self.cash = capital_init
        self.apport_mensuel = apport_mensuel
        self.drawdown_max = drawdown_max
        self.pic_historique = capital_init
        self.mode_defensif = False
        self.positions = {}  # {sym: {"qte": float, "pru": float, "cat": str}}
        self.historique_decisions = []
        self.dernier_jour_traite = -1
        self.rng = random.Random(2026)

        # Pondération Offensive Tech & Crypto
        self.poids_cat = {"tech": 4.0, "crypto": 3.5, "prive": 1.5, "matieres": 0.7, "prediction": 0.6, "macro": 0.3}

    def valeur_totale(self, marches):
        val_pos = sum(
            pos["qte"] * marches.get(sym, {}).get("prix", pos["pru"])
            for sym, pos in self.positions.items()
        )
        return round(self.cash + val_pos, 2)

    def cycle_decision(self, jour_int, marches):
        if jour_int == self.dernier_jour_traite or not marches:
            return
        self.dernier_jour_traite = jour_int

        # Apport mensuel éventuel tous les 30 jours
        if self.apport_mensuel > 0 and jour_int > 0 and jour_int % 30 == 0:
            self.cash += self.apport_mensuel
            self.pic_historique += self.apport_mensuel
            self.historique_decisions.insert(0, f"J{jour_int} : +${self.apport_mensuel:.0f} d'apport mensuel")

        val_actuelle = self.valeur_totale(marches)
        if val_actuelle > self.pic_historique:
            self.pic_historique = val_actuelle

        drawdown = (self.pic_historique - val_actuelle) / max(1.0, self.pic_historique)

        # 1. GARDE-FOU ANTI-PANIQUE : Coupe-circuit à -30% de drawdown
        if drawdown >= self.drawdown_max and not self.mode_defensif:
            self.mode_defensif = True
            for sym in list(self.positions.keys()):
                if self.positions[sym]["cat"] in ("crypto", "tech"):
                    px = marches.get(sym, {}).get("prix", self.positions[sym]["pru"])
                    gain = self.positions[sym]["qte"] * px
                    self.cash += gain
                    del self.positions[sym]
            self.historique_decisions.insert(0, f"🛡 J{jour_int} : Coupe-circuit -30% activé ! Allègement Tech/Crypto → Cash ${self.cash:.0f}")
            return

        # Sortie du mode défensif une fois que le drawdown repasse sous 18%
        if self.mode_defensif and drawdown < 0.18:
            self.mode_defensif = False
            self.historique_decisions.insert(0, f"✅ J{jour_int} : Stabilisation du marché, reprise du mode Offensif")

        # 2. PRISE DE PROFITS (+18%) ET STOP DISCIPLINÉ (-12%) PAR LIGNE
        for sym in list(self.positions.keys()):
            pos = self.positions[sym]
            px = marches.get(sym, {}).get("prix", pos["pru"])
            perf = (px - pos["pru"]) / max(1e-6, pos["pru"])
            if perf >= 0.18 or perf <= -0.12:
                montant = pos["qte"] * px
                self.cash += montant
                del self.positions[sym]
                tag = "🎯 TP" if perf >= 0.18 else "✂️ SL"
                self.historique_decisions.insert(0, f"{tag} J{jour_int} : Vente {sym} ({perf*100:+.1f}%) → ${montant:.0f}")

        # 3. ALLOCATION OFFENSIVE (max 8 lignes, réserve cash min 15%, max 10% par ligne)
        reserve_min = val_actuelle * (0.40 if self.mode_defensif else 0.15)
        if len(self.positions) < 8 and self.cash > reserve_min + 100:
            candidats = [
                (sym, info) for sym, info in marches.items()
                if sym not in self.positions and (not self.mode_defensif or info["cat"] in ("matieres", "macro"))
            ]
            if candidats:
                poids = [self.poids_cat.get(info["cat"], 1.0) for _, info in candidats]
                sym_choisi, info_choisie = self.rng.choices(candidats, weights=poids, k=1)[0]
                mise = min(val_actuelle * 0.10, self.cash - reserve_min)
                if mise >= 50:
                    px = info_choisie["prix"]
                    self.cash -= mise
                    self.positions[sym_choisi] = {"qte": mise / px, "pru": px, "cat": info_choisie["cat"]}
                    self.historique_decisions.insert(0, f"⚡ J{jour_int} : Achat {sym_choisi} (${mise:.0f} à {px}$)")

        self.historique_decisions = self.historique_decisions[:15]

    def resume_dict(self, marches):
        val = self.valeur_totale(marches)
        perf_pct = ((val - self.capital_init) / self.capital_init) * 100.0
        dd_pct = ((self.pic_historique - val) / max(1.0, self.pic_historique)) * 100.0
        lignes = [
            f"{sym} ({((marches.get(sym, {}).get('prix', p['pru']) - p['pru']) / p['pru']) * 100:+.1f}%)"
            for sym, p in self.positions.items()
        ]
        return {
            "valeur": val,
            "cash": round(self.cash, 2),
            "perf_pct": round(perf_pct, 2),
            "drawdown_pct": round(dd_pct, 1),
            "mode": "🛡 Défensif" if self.mode_defensif else "🚀 Offensif Tech/Crypto",
            "positions": lignes,
            "journal": self.historique_decisions[:5],
        }
