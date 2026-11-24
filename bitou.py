import json
import os
import threading
import time
from flask import Flask
import requests
import yfinance as yf

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "").strip()


class Bitou:

    def __init__(self):
        self.niveau = 1
        self.xp = 0
        self.sante = 100
        self.satiete = 80
        self.pensee = "Je m'éveille. La survie de tout ce système repose sur mes décisions."
        self.derniere_action = "Initialisation du protocole de survie"

        self.solde_usd = 1000.0
        self.solde_btc = 0.0
        self.prix_moyen_achat = 0.0

        self.position_levier = None
        self.sous_agents = []

        self.prix_btc = 0.0
        self.historique_prix = []
        self.info_marche = "En attente..."
        self.charger_memoire()

    def levier_max(self):
        if self.niveau >= 15:
            return 10
        if self.niveau >= 7:
            return 5
        if self.niveau >= 3:
            return 2
        return 1

    def gagner_xp(self, points):
        if self.satiete <= 0:
            return
        self.xp += points
        while self.xp >= 100:
            self.xp -= 100
            self.niveau += 1
            self.sante = min(100, self.sante + 15)

    def charger_memoire(self):
        if not SUPABASE_URL or not SUPABASE_KEY:
            return
        try:
            url = f"{SUPABASE_URL}/rest/v1/etat_bitou?id=eq.1&select=*"
            headers = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
            r = requests.get(url, headers=headers, timeout=10)
            if r.status_code != 200:
                return
            data = r.json()
            if data and isinstance(data, list) and len(data) > 0:
                etat = data[0]
                self.niveau = etat.get("niveau", 1)
                self.xp = etat.get("xp", 0)
                self.sante = etat.get("sante", 100)
                self.satiete = etat.get("satiete", 80)
                self.pensee = etat.get("pensee", self.pensee)
                self.derniere_action = etat.get("derniere_action", self.derniere_action)
                if etat.get("solde_usd") is not None:
                    self.solde_usd = float(etat["solde_usd"])
                if etat.get("solde_btc") is not None:
                    self.solde_btc = float(etat["solde_btc"])
                if etat.get("prix_moyen_achat") is not None:
                    self.prix_moyen_achat = float(etat["prix_moyen_achat"])
                if etat.get("position_levier"):
                    self.position_levier = etat["position_levier"]
                if etat.get("sous_agents"):
                    self.sous_agents = etat["sous_agents"]
        except Exception:
            pass

    def sauvegarder_memoire(self):
        if not SUPABASE_URL or not SUPABASE_KEY:
            return
        try:
            url = f"{SUPABASE_URL}/rest/v1/etat_bitou"
            headers = {
                "apikey": SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}",
                "Content-Type": "application/json",
                "Prefer": "resolution=merge-duplicates",
            }
            payload = {
                "id": 1,
                "niveau": self.niveau,
                "xp": self.xp,
                "sante": self.sante,
                "satiete": self.satiete,
                "pensee": self.pensee,
                "derniere_action": self.derniere_action,
                "solde_usd": round(self.solde_usd, 2),
                "solde_btc": round(self.solde_btc, 8),
                "prix_moyen_achat": round(self.prix_moyen_achat, 2),
                "position_levier": self.position_levier,
                "sous_agents": self.sous_agents,
            }
            r = requests.post(url, headers=headers, json=payload, timeout=10)
            if r.status_code >= 400:
                payload.pop("position_levier", None)
                payload.pop("sous_agents", None)
                requests.post(url, headers=headers, json=payload, timeout=10)
        except Exception:
            pass

    def lire_marche(self):
        try:
            ticker = yf.Ticker("BTC-USD")
            prix = ticker.fast_info.get("lastPrice")
            if not prix:
                hist = ticker.history(period="1d", interval="1m")
                prix = float(hist["Close"].iloc[-1])
            self.prix_btc = float(prix)
        except Exception as e:
            self.info_marche = f"Erreur Yahoo Finance : {type(e).__name__}"
            return self.info_marche

        self.historique_prix.append(self.prix_btc)
        if len(self.historique_prix) > 10:
            self.historique_prix.pop(0)

        variation = 0.0
        if len(self.historique_prix) > 1:
            premier = self.historique_prix[0]
            variation = ((self.prix_btc - premier) / premier) * 100

        self.info_marche = f"Bitcoin : {self.prix_btc:,.2f} $ (Tendance récente : {variation:+.2f}%)"
        return self.info_marche

    def calculer_pnl_levier(self):
        if not self.position_levier or self.prix_btc <= 0:
            return 0.0
        pos = self.position_levier
        diff = (self.prix_btc - pos["entree"]) / pos["entree"]
        if pos["type"] == "SHORT":
            diff = -diff
        return pos["marge"] * diff * pos["levier"]

    def faire_travailler_sous_agents(self):
        if not self.sous_agents or self.prix_btc <= 0:
            return
        for sub in self.sous_agents:
            if sub["role"] in ["SCALPER", "HODLER"] and sub["cash"] > 15 and len(self.historique_prix) >= 2:
                if self.prix_btc <= self.historique_prix[-2]:
                    mise = sub["cash"] * 0.6
                    sub["btc"] += mise / self.prix_btc
                    sub["prix_achat"] = self.prix_btc
                    sub["cash"] -= mise
            elif sub["btc"] > 0 and self.prix_btc > sub["prix_achat"] * 1.002:
                vente = sub["btc"] * self.prix_btc
                profit = vente - (sub["btc"] * sub["prix_achat"])
                sub["cash"] += vente
                sub["btc"] = 0.0
                sub["profit_total"] += profit
                bonus_food = max(3, int(profit * 8))
                self.satiete = min(100, self.satiete + bonus_food)

    def verifier_survie(self):
        if self.position_levier:
            pnl_lev = self.calculer_pnl_levier()
            if pnl_lev <= -(self.position_levier["marge"] * 0.85):
                perte = self.position_levier["marge"]
                type_p = self.position_levier["type"]
                self.position_levier = None
                self.sante = max(0, self.sante - 25)
                self.derniere_action = f"💥 LIQUIDATION {type_p} (-{perte:.2f} $) | -25% Santé"

        conso = 2 if self.position_levier else 1
        self.satiete = max(0, self.satiete - conso)

        if self.satiete == 0:
            self.sante = max(0, self.sante - 5)
            if "VENTE DE SURVIE" not in self.derniere_action:
                self.derniere_action = "🚨 ALERTE FAMINE : Satiété à 0% ! Perte de 5% de Santé !"

            if self.sante <= 15 and self.solde_btc > 0.00001 and self.prix_btc > 0:
                btc_vendus = self.solde_btc * 0.5
                cash_recup = btc_vendus * self.prix_btc
                self.solde_btc -= btc_vendus
                self.solde_usd += cash_recup
                self.satiete = 35
                self.sante = min(100, self.sante + 10)
                self.derniere_action = f"🆘 SURVIE ULTIME : Vente forcée de {btc_vendus:.5f} BTC pour éviter la mort !"

        if self.sante <= 0:
            self.niveau = 1
            self.xp = 0
            self.sante = 100
            self.satiete = 80
            self.solde_usd = 1000.0
            self.solde_btc = 0.0
            self.prix_moyen_achat = 0.0
            self.position_levier = None
            self.sous_agents = []
            self.derniere_action = "💀 EXTINCTION : Bitou a succombé. Réinitialisation au Niv.1."

    def executer_ordre(self, action):
        frais = 0.001

        if action == "acheter" and self.solde_usd >= 20.0 and self.prix_btc > 0:
            montant_investi = self.solde_usd * 0.25
            btc_achetes = (montant_investi * (1 - frais)) / self.prix_btc
            valeur_totale_btc = (self.solde_btc * self.prix_moyen_achat) + montant_investi
            self.solde_btc += btc_achetes
            self.prix_moyen_achat = valeur_totale_btc / self.solde_btc
            self.solde_usd -= montant_investi
            self.derniere_action = f"ACHAT SPOT de {btc_achetes:.6f} BTC à {self.prix_btc:,.2f} $"
            self.satiete = min(100, self.satiete + 5)

        elif action == "vendre" and self.solde_btc > 0.00001 and self.prix_btc > 0:
            valeur_vente = (self.solde_btc * self.prix_btc) * (1 - frais)
            cout_achat = self.solde_btc * self.prix_moyen_achat
            profit = valeur_vente - cout_achat
            self.solde_usd += valeur_vente
            self.solde_btc = 0.0
            self.prix_moyen_achat = 0.0

            if self.satiete <= 25 or self.sante <= 50:
                self.satiete = min(100, self.satiete + 35)
                self.sante = min(100, self.sante + 10)
                self.gagner_xp(20)
                self.derniere_action = f"🛟 VENTE DE SURVIE ({profit:+.2f} $) : Cash libéré, +35% Satiété, +10% Santé !"
            elif profit > 0:
                nourriture = min(100, int(profit * 5) + 15)
                self.satiete = min(100, self.satiete + nourriture)
                self.sante = min(100, self.sante + 5)
                self.gagner_xp(25 + int(profit))
                self.derniere_action = f"VENTE GAGNANTE (+{profit:.2f} $) | +{nourriture}% Satiété"
            else:
                self.sante = max(5, self.sante - 10)
                self.gagner_xp(5)
          
