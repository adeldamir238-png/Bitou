import time
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Position:
    type: str          # "LONG" ou "SHORT"
    entry_price: float
    amount_usd: float  # Marge engagée
    leverage: int = 1

@dataclass
class BitouAgent:
    name: str
    role: str = "ALPHA"          # ALPHA, SCALPER, SHORTER, HODLER
    level: int = 1
    xp: int = 0
    health: float = 100.0
    satiety: float = 100.0
    cash: float = 1000.0
    btc_balance: float = 0.0
    avg_buy_price: float = 0.0
    position: Optional[Position] = None
    sub_agents: List['BitouAgent'] = field(default_factory=list)
    is_alive: bool = True

    def max_leverage(self) -> int:
        """Débloque le levier selon le niveau."""
        if self.level >= 15: return 10
        if self.level >= 7: return 5
        if self.level >= 3: return 2
        return 1

    def add_xp(self, amount: int):
        """Gère la montée de niveau."""
        if self.satiety <= 0:
            return  # Pas d'XP si affamé
        self.xp += amount
        while self.xp >= 100:
            self.xp -= 100
            self.level += 1
            self.health = min(100.0, self.health + 20.0) # Soin au passage de niveau

    # --- 1. CYCLE DE SURVIE (Toutes les 5 min) ---
    def run_survival_cycle(self, btc_price: float) -> str:
        if not self.is_alive:
            return f"{self.name} est mort."

        # Coût métabolique (x2 si une position à levier est ouverte)
        drain = 2.0 if (self.position and self.position.leverage > 1) else 1.0
        self.satiety = max(0.0, self.satiety - drain)

        status_msg = "Cycle normal."

        # Conséquences si satiété à 0
        if self.satiety == 0:
            self.health = max(0.0, self.health - 5.0)
            status_msg = "ALERTE FAMINE : Perte de 5% de santé !"

            # Mode Panique sous 20% de santé : vente forcée de BTC pour survivre
            if self.health <= 20.0 and self.btc_balance > 0:
                self.sell_spot(btc_price, fraction=0.5, panic=True)
                status_msg = "PANIQUE : Vente forcée de 50% des BTC pour acheter de la nourriture !"

        if self.health <= 0:
            self.is_alive = False
            status_msg = f"GAME OVER : {self.name} a succombé."

        # Faire tourner les sous-agents
        for sub in self.sub_agents:
            if sub.is_alive:
                sub.run_survival_cycle(btc_price)

        return status_msg

    # --- 2. TRADING SPOT (Achat / Revente classique) ---
    def buy_spot(self, btc_price: float, usd_amount: float) -> str:
        if usd_amount > self.cash or usd_amount <= 0:
            return "Fonds insuffisants."
        
        btc_bought = usd_amount / btc_price
        total_cost = (self.btc_balance * self.avg_buy_price) + usd_amount
        self.btc_balance += btc_bought
        self.avg_buy_price = total_cost / self.btc_balance
        self.cash -= usd_amount
        
        self.satiety = max(0.0, self.satiety - 1.0) # Chasser demande un peu d'énergie
        self.add_xp(10)
        return f"Achat Spot de {btc_bought:.6f} BTC à {btc_price}$."

    def sell_spot(self, btc_price: float, fraction: float = 1.0, panic: bool = False) -> str:
        if self.btc_balance <= 0:
            return "Aucun BTC à vendre."
        
        btc_to_sell = self.btc_balance * fraction
        usd_received = btc_to_sell * btc_price
        profit = (btc_price - self.avg_buy_price) * btc_to_sell

        self.btc_balance -= btc_to_sell
        self.cash += usd_received

        if panic:
            # Nourriture d'urgence achetée avec le cash récupéré
            self.satiety = min(100.0, self.satiety + 25.0)
            return f"Vente panique : +{usd_received:.2f}$ récupérés, satiété remontée à {self.satiety}%."

        if profit > 0:
            # Le profit nourrit Bitou (ex: +10% satiété par dollar gagné)
            food = min(100.0, profit * 10.0)
            self.satiety = min(100.0, self.satiety + food)
            self.add_xp(int(profit * 5) + 15)
            self._pay_tribute_to_alpha(profit)
            return f"Vente gagnante (+{profit:.2f}$) ! Satiété +{food:.1f}%."
        else:
            # Vendre à perte stresse Bitou
            self.health = max(0.0, self.health - 5.0)
            return f"Vente à perte ({profit:.2f}$). Stress : -5% santé."

    # --- 3. TRADING À LEVIER (Long / Short) ---
    def open_leverage(self, pos_type: str, btc_price: float, usd_margin: float, leverage: int) -> str:
        if self.position is not None:
            return "Une position est déjà ouverte."
        if leverage > self.max_leverage():
            return f"Niveau insuffisant pour le levier x{leverage} (Max: x{self.max_leverage()})."
        if usd_margin > self.cash:
            return "Cash insuffisant pour la marge."

        self.cash -= usd_margin
        self.position = Position(type=pos_type.upper(), entry_price=btc_price, amount_usd=usd_margin, leverage=leverage)
        return f"Ouverture {pos_type} x{leverage} avec {usd_margin}$ à {btc_price}$."

    def close_leverage(self, btc_price: float) -> str:
        if not self.position:
            return "Aucune position ouverte."

        pos = self.position
        price_diff_pct = (btc_price - pos.entry_price) / pos.entry_price
        if pos.type == "SHORT":
            price_diff_pct = -price_diff_pct

        pnl = pos.amount_usd * price_diff_pct * pos.leverage
        returned_cash = max(0.0, pos.amount_usd + pnl)
        self.cash += returned_cash
        self.position = None

        if pnl > 0:
            food = min(100.0, pnl * 12.0) # Le levier nourrit encore mieux
            self.satiety = min(100.0, self.satiety + food)
            self.add_xp(int(pnl * 10 * pos.leverage)) # Bonus d'XP adrénaline
            self._pay_tribute_to_alpha(pnl)
            return f"Fermeture {pos.type} gagnante (+{pnl:.2f}$) ! Satiété +{food:.1f}%."
        else:
            # Dégâts proportionnels à la perte
            damage = min(40.0, abs(pnl / pos.amount_usd) * 30.0)
            self.health = max(0.0, self.health - damage)
            return f"Fermeture {pos.type} en perte ({pnl:.2f}$). Dégâts : -{damage:.1f}% santé !"

    # --- 4. SOUS-AGENTS (Création & Synergie) ---
    def spawn_sub_agent(self, name: str, role: str, seed_cash: float = 200.0) -> str:
        if self.role != "ALPHA":
            return "Seul le Bitou principal peut créer des sous-agents."
        if self.level < 10 or self.health < 80 or self.satiety < 50:
            return "Conditions non remplies (Requis : Niv.10, Santé > 80%, Satiété > 50%)."
        if self.cash < seed_cash:
            return "Cash insuffisant pour financer le sous-agent."

        # Coût de création (Mitose)
        self.cash -= seed_cash
        self.satiety -= 40.0
        
        child = BitouAgent(name=name, role=role, cash=seed_cash)
        # On lie une référence vers le père pour les taxes (simplifié ici)
        child._alpha_ref = self 
        self.sub_agents.append(child)
        return f"Sous-agent {name} ({role}) créé avec {seed_cash}$ ! Satiété père -40%."

    def _pay_tribute_to_alpha(self, profit: float):
        """Les sous-agents reversent 10% de leurs profits en nourriture au père."""
        if hasattr(self, '_alpha_ref') and self._alpha_ref.is_alive:
            tribute_food = profit * 2.0
            self._alpha_ref.satiety = min(100.0, self._alpha_ref.satiety + tribute_food)

    # --- 5. GÉNÉRATEUR DE CONTEXTE POUR TON IA ---
    def get_ai_prompt_context(self, btc_price: float, trend_pct: float) -> str:
        total_val = self.cash + (self.btc_balance * btc_price)
        pos_info = f"{self.position.type} x{self.position.leverage}" if self.position else "Aucune"
        
        return f"""
        Tu es {self.name} (Rôle: {self.role}, Niveau {self.level}, XP {self.xp}/100).
        État vital : Santé {self.health:.0f}% | Satiété {self.satiety:.0f}%.
        Portefeuille : Cash {self.cash:.2f}$ | BTC {self.btc_balance:.6f} | Total {total_val:.2f}$.
        Position levier active : {pos_info} (Levier max autorisé : x{self.max_leverage()}).
        Marché actuel : Bitcoin à {btc_price}$ (Tendance récente : {trend_pct}%).
        
        Règles de survie : Si ta satiété tombe à 0%, tu perds de la santé. Faire du profit te nourrit.
        Choisis ton action parmi : [ATTENDRE, ACHETER_SPOT, VENDRE_SPOT, OUVRIR_LONG, OUVRIR_SHORT, FERMER_POSITION, CREER_SOUS_AGENT] et exprime ta pensée en une phrase courte et vivante.
        """
      
