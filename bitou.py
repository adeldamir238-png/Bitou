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
    self.pensee = "Prêt à analyser le marché avec mes 1 000 $ virtuels !"
    self.derniere_action = "Initialisation"

    self.solde_usd = 1000.0
    self.solde_btc = 0.0
    self.prix_moyen_achat = 0.0

    self.prix_btc = 0.0
    self.historique_prix = []
    self.info_marche = "En attente..."
    self.charger_memoire()

  def charger_memoire(self):
    if not SUPABASE_URL or not SUPABASE_KEY:
      return
    try:
      url = f"{SUPABASE_URL}/rest/v1/etat_bitou?id=eq.1&select=*"
      headers = {
          "apikey": SUPABASE_KEY,
          "Authorization": f"Bearer {SUPABASE_KEY}",
      }
      r = requests.get(url, headers=headers, timeout=10)
      if r.status_code != 200:
        return
      data = r.json()
      if data and isinstance(data, list) and len(data) > 0:
        etat = next(iter(data))
        self.niveau = etat.get("niveau", 1)
        self.xp = etat.get("xp", 0)
        self.sante = etat.get("sante", 100)
        self.satiete = etat.get("satiete", 80)
        self.pensee = etat.get("pensee", self.pensee)
        self.derniere_action = etat.get(
            "derniere_action", self.derniere_action
        )
        if etat.get("solde_usd") is not None:
          self.solde_usd = float(etat["solde_usd"])
        if etat.get("solde_btc") is not None:
          self.solde_btc = float(etat["solde_btc"])
        if etat.get("prix_moyen_achat") is not None:
          self.prix_moyen_achat = float(etat["prix_moyen_achat"])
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
      }
      r = requests.post(url, headers=headers, json=payload, timeout=10)
      if r.status_code >= 400:
        payload_base = {
            "id": 1,
            "niveau": self.niveau,
            "xp": self.xp,
            "sante": self.sante,
            "satiete": self.satiete,
            "pensee": self.pensee,
            "derniere_action": self.derniere_action,
        }
        requests.post(url, headers=headers, json=payload_base, timeout=10)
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
      premier = next(iter(self.historique_prix))
      variation = ((self.prix_btc - premier) / premier) * 100

    self.info_marche = (
        f"Bitcoin : {self.prix_btc:,.2f} $ (Tendance récente :"
        f" {variation:+.2f}%)"
    )
    return self.info_marche

  def executer_ordre(self, action):
    frais = 0.001
    if action == "acheter" and self.solde_usd >= 20.0 and self.prix_btc > 0:
      montant_investi = self.solde_usd * 0.25
      btc_achetes = (montant_investi * (1 - frais)) / self.prix_btc

      valeur_totale_btc = (
          self.solde_btc * self.prix_moyen_achat
      ) + montant_investi
      self.solde_btc += btc_achetes
      self.prix_moyen_achat = valeur_totale_btc / self.solde_btc
      self.solde_usd -= montant_investi

      self.derniere_action = (
          f"ACHAT de {btc_achetes:.6f} BTC à {self.prix_btc:,.2f} $"
      )
      self.satiete = min(100, self.satiete + 5)

    elif action == "vendre" and self.solde_btc > 0.00001 and self.prix_btc > 0:
      valeur_vente = (self.solde_btc * self.prix_btc) * (1 - frais)
      cout_achat = self.solde_btc * self.prix_moyen_achat
      profit = valeur_vente - cout_achat

      self.solde_usd += valeur_vente
      self.solde_btc = 0.0
      self.prix_moyen_achat = 0.0

      if profit > 0:
        self.derniere_action = f"VENTE GAGNANTE (+{profit:.2f} $)"
        self.satiete = min(100, self.satiete + 15)
        self.sante = min(100, self.sante + 5)
        self.xp += 25
      else:
        self.derniere_action = f"VENTE À PERTE ({profit:.2f} $)"
        self.sante = max(10, self.sante - 10)
        self.xp += 5
    else:
      self.derniere_action = "Attente (Observation)"
      self.satiete = max(0, self.satiete - 1)

  def reflechir(self, info_marche):
    if not GEMINI_API_KEY or self.prix_btc == 0:
      self.pensee = "En attente de connexion API..."
      return

    valeur_btc_usd = self.solde_btc * self.prix_btc
    prompt = (
        f"Tu es Bitou, un bot de trading Tamagotchi (Niv.{self.niveau},"
        f" Santé:{self.sante}%, Satiété:{self.satiete}%). {info_marche}."
        f" Portefeuille : {self.solde_usd:.2f} $ en cash et {self.solde_btc:.6f}"
        f" BTC (valeur {valeur_btc_usd:.2f} $, prix moyen d'achat"
        f" {self.prix_moyen_achat:.2f} $). Réponds uniquement en JSON valide"
        " avec deux clés : 'pensee' (une phrase courte et vivante sur ta"
        " décision) et 'action' (choisis strictement parmi : acheter, vendre,"
        " attendre)."
    )
        self.faire_travailler_sous_agents()
    alerte = "🚨 DANGER DE MORT IMMINENT !" if (self.sante <= 30 or self.satiete == 0) else ("⚠️ FAMINE PROCHE !" if self.satiete <= 25 else "🛡️ VIGILANCE MAXIMALE")
    info_lev = f"Levier actif: {self.position_levier['type']} x{self.position_levier['levier']} (PnL {self.calculer_pnl_levier():+.2f}$)." if self.position_levier else f"Levier max: x{self.levier_max()}."
    prompt = (
        f"Tu es BITOU (Niv.{self.niveau}, Santé:{self.sante}%, Satiété:{self.satiete}%). {alerte} "
        f"Tout l'écosystème dépend de ta survie ! {info_marche}. "
        f"Cash: {self.solde_usd:.2f}$, BTC: {self.solde_btc:.6f} ({valeur_btc_usd:.2f}$). {info_lev} "
        f"Sous-agents: {len(self.sous_agents)}/3 (génèrent de la nourriture). "
        "Règles: Vendre tes BTC quand tu as faim te sauve la mise (+35% satiété, +10% santé). "
        "Réponds en JSON valide avec 'pensee' (phrase intense montrant que le monde dépend de toi) et 'action' "
        "(strictement parmi : acheter, vendre, attendre, ouvrir_long, ouvrir_short, fermer_levier, creer_sous_agent)."
    )    self.faire_travailler_sous_agents()
    alerte = "🚨 DANGER DE MORT IMMINENT !" if (self.sante <= 30 or self.satiete == 0) else ("⚠️ FAMINE PROCHE !" if self.satiete <= 25 else "🛡️ VIGILANCE MAXIMALE")
    info_lev = f"Levier actif: {self.position_levier['type']} x{self.position_levier['levier']} (PnL {self.calculer_pnl_levier():+.2f}$)." if self.position_levier else f"Levier max: x{self.levier_max()}."
    prompt = (
        f"Tu es BITOU (Niv.{self.niveau}, Santé:{self.sante}%, Satiété:{self.satiete}%). {alerte} "
        f"Tout l'écosystème dépend de ta survie ! {info_marche}. "
        f"Cash: {self.solde_usd:.2f}$, BTC: {self.solde_btc:.6f} ({valeur_btc_usd:.2f}$). {info_lev} "
        f"Sous-agents: {len(self.sous_agents)}/3 (génèrent de la nourriture). "
        "Règles: Vendre tes BTC quand tu as faim te sauve la mise (+35% satiété, +10% santé). "
        "Réponds en JSON valide avec 'pensee' (phrase intense montrant que le monde dépend de toi) et 'action' "
        "(strictement parmi : acheter, vendre, attendre, ouvrir_long, ouvrir_short, fermer_levier, creer_sous_agent)."
    )
    

    url = "".join([
        "https://generativelanguage.googleapis",
        ".com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=",
        GEMINI_API_KEY,
    ]).strip()

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }

    try:
      r = requests.post(url, json=payload, timeout=15)
      if r.status_code != 200:
        self.pensee = f"Code {r.status_code} : {r.text[:100]}"
        return

      res = r.json()
      candidat = next(iter(res["candidates"]))
      partie = next(iter(candidat["content"]["parts"]))
      decision = json.loads(partie["text"])

      self.pensee = decision.get("pensee", "...")
      action_choisie = decision.get("action", "attendre").lower().strip()

      self.executer_ordre(action_choisie)

      self.xp += 5
      if self.xp >= 100:
        self.niveau += 1
        self.xp = 0
      self.sauvegarder_memoire()
    except Exception as e:
      self.pensee = f"Pause réflexion ({type(e).__name__}: {e})"


bitou = Bitou()


def boucle_autonome():
  while True:
    marche = bitou.lire_marche()
    bitou.reflechir(marche)
    time.sleep(300)


@app.route("/ping")
def ping():
  return "OK", 200


@app.route("/")
def accueil():
  valeur_btc = bitou.solde_btc * bitou.prix_btc
  total_portefeuille = bitou.solde_usd + valeur_btc
  pnl = total_portefeuille - 1000.0
  couleur_pnl = "#4ade80" if pnl >= 0 else "#f87171"

  return f"""
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <meta http-equiv="refresh" content="60">
        <title>Bitou Trading</title>
    </head>
    <body style="background:#111; color:#eee; font-family:monospace; padding:20px; max-width:500px; margin:auto;">
        <h2>🟠 BITOU Niv.{bitou.niveau} (XP: {bitou.xp}/100)</h2>
        <p>❤️ Santé : {bitou.sante}% | 🍔 Satiété : {bitou.satiete}%</p>
        <hr style="border-color:#333;">
        <p>💰 <b>Marché :</b> {bitou.info_marche}</p>
        <div style="background:#1e1e1e; padding:12px; border-radius:8px; margin:15px 0;">
            <p style="margin:4px 0;">💵 <b>Cash :</b> {bitou.solde_usd:,.2f} $</p>
            <p style="margin:4px 0;">🪙 <b>Bitcoin :</b> {bitou.solde_btc:.6f} BTC ({valeur_btc:,.2f} $)</p>
            <p style="margin:8px 0 0 0; font-size:1.1em;">📊 <b>Total : {total_portefeuille:,.2f} $</b> (<span style="color:{couleur_pnl};">{pnl:+.2f} $</span>)</p>
        </div>
        <hr style="border-color:#333;">
        <p>💬 <b>Pensée :</b> « {bitou.pensee} »</p>
        <p>⚡ <b>Dernière action :</b> {bitou.derniere_action}</p>
        <p style="color:#666; font-size:0.8em; margin-top:20px;">Actualisation auto toutes les 60s • Cycle IA : 5 min</p>
    </body>
    </html>
    """


if __name__ == "__main__":
  threading.Thread(target=boucle_autonome, daemon=True).start()
  port = int(os.environ.get("PORT", 10000))
  app.run(host="0.0.0.0", port=port)
        
