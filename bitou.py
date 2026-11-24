import json, os, threading, time
from flask import Flask
import requests
import yfinance as yf

app = Flask(__name__)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "").strip()

class Bitou:
  def __init__(self):
    self.niveau, self.xp, self.sante, self.satiete = 1, 0, 100, 80
    self.pensee = "Je m'éveille. La survie de tout ce système repose sur mes décisions."
    self.derniere_action = "Initialisation"
    self.solde_usd, self.solde_btc, self.prix_moyen_achat = 1000.0, 0.0, 0.0
    self.position_levier, self.sous_agents = None, []
    self.prix_btc, self.historique_prix, self.info_marche = 0.0, [], "En attente..."
    self.charger_memoire()

  def levier_max(self):
    return 10 if self.niveau >= 15 else (5 if self.niveau >= 7 else (2 if self.niveau >= 3 else 1))

  def charger_memoire(self):
    if not SUPABASE_URL or not SUPABASE_KEY: return
    try:
      r = requests.get(f"{SUPABASE_URL}/rest/v1/etat_bitou?id=eq.1&select=*", headers={"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}, timeout=10)
      if r.status_code == 200 and r.json():
        e = next(iter(r.json()))
        self.niveau, self.xp = e.get("niveau", 1), e.get("xp", 0)
        self.sante, self.satiete = e.get("sante", 100), e.get("satiete", 80)
        self.pensee, self.derniere_action = e.get("pensee", self.pensee), e.get("derniere_action", self.derniere_action)
        if e.get("solde_usd") is not None: self.solde_usd = float(e["solde_usd"])
        if e.get("solde_btc") is not None: self.solde_btc = float(e["solde_btc"])
        if e.get("prix_moyen_achat") is not None: self.prix_moyen_achat = float(e["prix_moyen_achat"])
        if e.get("position_levier"): self.position_levier = e["position_levier"]
        if e.get("sous_agents"): self.sous_agents = e["sous_agents"]
    except Exception: pass

  def sauvegarder_memoire(self):
    if not SUPABASE_URL or not SUPABASE_KEY: return
    try:
      url = f"{SUPABASE_URL}/rest/v1/etat_bitou"
      headers = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}", "Content-Type": "application/json", "Prefer": "resolution=merge-duplicates"}
      payload = {"id": 1, "niveau": self.niveau, "xp": self.xp, "sante": self.sante, "satiete": self.satiete, "pensee": self.pensee, "derniere_action": self.derniere_action, "solde_usd": round(self.solde_usd, 2), "solde_btc": round(self.solde_btc, 8), "prix_moyen_achat": round(self.prix_moyen_achat, 2), "position_levier": self.position_levier, "sous_agents": self.sous_agents}
      r = requests.post(url, headers=headers, json=payload, timeout=10)
      if r.status_code >= 400:
        payload.pop("position_levier", None)
        payload.pop("sous_agents", None)
        requests.post(url, headers=headers, json=payload, timeout=10)
    except Exception: pass

  def lire_marche(self):
    try:
      ticker = yf.Ticker("BTC-USD")
      prix = ticker.fast_info.get("lastPrice") or float(ticker.history(period="1d", interval="1m")["Close"].iloc[-1])
      self.prix_btc = float(prix)
    except Exception as e:
      self.info_marche = f"Erreur Yahoo Finance : {type(e).__name__}"
      return self.info_marche
    self.historique_prix.append(self.prix_btc)
    if len(self.historique_prix) > 10: self.historique_prix.pop(0)
    var = ((self.prix_btc - next(iter(self.historique_prix))) / next(iter(self.historique_prix))) * 100 if len(self.historique_prix) > 1 else 0.0
    self.info_marche = f"Bitcoin : {self.prix_btc:,.2f} $ (Tendance : {var:+.2f}%)"
    return self.info_marche

  def calculer_pnl_levier(self):
    if not self.position_levier or self.prix_btc <= 0: return 0.0
    pos = self.position_levier
    diff = (self.prix_btc - pos["entree"]) / pos["entree"]
    if pos["type"] == "SHORT": diff = -diff
    return pos["marge"] * diff * pos["levier"]

  def faire_travailler_sous_agents(self):
    if not self.sous_agents or self.prix_btc <= 0: return
    for sub in self.sous_agents:
      if sub["cash"] > 15 and len(self.historique_prix) >= 2 and self.prix_btc <= self.historique_prix[-2]:
        mise = sub["cash"] * 0.6
        sub["btc"], sub["prix_achat"], sub["cash"] = sub["btc"] + (mise / self.prix_btc), self.prix_btc, sub["cash"] - mise
      elif sub["btc"] > 0 and self.prix_btc > sub["prix_achat"] * 1.002:
        vente = sub["btc"] * self.prix_btc
        profit = vente - (sub["btc"] * sub["prix_achat"])
        sub["cash"], sub["btc"], sub["profit"] = sub["cash"] + vente, 0.0, sub["profit"] + profit
        self.satiete = min(100, self.satiete + max(3, int(profit * 8)))

  def executer_ordre(self, action):
    frais = 0.001
    if action == "acheter" and self.solde_usd >= 20.0 and self.prix_btc > 0:
      mise = self.solde_usd * 0.25
      btc = (mise * (1 - frais)) / self.prix_btc
      self.prix_moyen_achat = ((self.solde_btc * self.prix_moyen_achat) + mise) / (self.solde_btc + btc)
      self.solde_btc, self.solde_usd, self.satiete = self.solde_btc + btc, self.solde_usd - mise, min(100, self.satiete + 5)
      self.derniere_action = f"ACHAT de {btc:.6f} BTC à {self.prix_btc:,.2f} $"
    elif action == "vendre" and self.solde_btc > 0.00001 and self.prix_btc > 0:
      vente = (self.solde_btc * self.prix_btc) * (1 - frais)
      profit = vente - (self.solde_btc * self.prix_moyen_achat)
      self.solde_usd, self.solde_btc, self.prix_moyen_achat = self.solde_usd + vente, 0.0, 0.0
      if self.satiete <= 25 or self.sante <= 50:
        self.satiete, self.sante, self.xp = min(100, self.satiete + 35), min(100, self.sante + 10), self.xp + 20
        self.derniere_action = f"🛟 VENTE DE SURVIE ({profit:+.2f} $) : +35% Satiété, +10% Santé !"
      elif profit > 0:
        self.satiete, self.sante, self.xp = min(100, self.satiete + 20), min(100, self.sante + 5), self.xp + 25
        self.derniere_action = f"VENTE GAGNANTE (+{profit:.2f} $)"
      else:
        self.sante, self.xp = max(10, self.sante - 10), self.xp + 5
        self.derniere_action = f"VENTE À PERTE ({profit:.2f} $)"
    elif action in ["ouvrir_long", "ouvrir_short"] and not self.position_levier and self.solde_usd >= 30.0:
      lev = self.levier_max()
      if lev > 1:
        marge = self.solde_usd * 0.30
        self.solde_usd -= marge
        t = "LONG" if action == "ouvrir_long" else "SHORT"
        self.position_levier = {"type": t, "entree": self.prix_btc, "marge": marge, "levier": lev}
        self.derniere_action = f"⚡ OUVERTURE {t} x{lev} ({marge:.2f} $)"
      else: self.derniere_action = "Attente (Niv.3 requis pour levier)"
    elif action == "fermer_levier" and self.position_levier:
      pnl, pos = self.calculer_pnl_levier(), self.position_levier
      self.solde_usd += max(0.0, pos["marge"] + pnl)
      self.position_levier = None
      if pnl > 0:
        self.satiete, self.xp = min(100, self.satiete + 25), self.xp + (35 * pos["levier"])
        self.derniere_action = f"🔥 CLÔTURE {pos['type']} (+{pnl:.2f} $) | +25% Satiété"
      elif self.satiete <= 20:
        self.satiete = min(100, self.satiete + 25)
        self.derniere_action = f"🛟 REPLI {pos['type']} ({pnl:.2f} $) : +25% Satiété"
      else:
        self.sante = max(5, self.sante - 15)
        self.derniere_action = f"💥 CLÔTURE {pos['type']} EN PERTE ({pnl:.2f} $) | -15% Santé"
    elif action == "creer_sous_agent" and self.niveau >= 8 and self.solde_usd >= 120.0 and len(self.sous_agents) < 3:
      self.solde_usd, self.satiete = self.solde_usd - 100.0, max(5, self.satiete - 20)
      nom = f"Drone-{len(self.sous_agents)+1}"
      self.sous_agents.append({"nom": nom, "cash": 100.0, "btc": 0.0, "prix_achat": 0.0, "profit": 0.0})
      self.derniere_action = f"🧬 NAISSANCE : {nom} déployé pour ravitailler Bitou !"
    else:
      self.derniere_action = "Attente (Observation)"
      self.satiete = max(0, self.satiete - (2 if self.position_levier else 1))
    if self.satiete == 0:
      self.sante = max(0, self.sante - 5)
      self.derniere_action = "🚨 ALERTE FAMINE : Satiété 0% (-5% Santé) !"
    if self.sante <= 0:
      self.niveau, self.xp, self.sante, self.satiete, self.solde_usd, self.solde_btc, self.position_levier, self.sous_agents = 1, 0, 100, 80, 1000.0, 0.0, None, []
      self.derniere_action = "💀 EXTINCTION : Réinitialisation au Niv.1."

  def reflechir(self, info_marche):
    if not GEMINI_API_KEY or self.prix_btc == 0:
      self.pensee = "En attente de connexion API..."
      return
    self.faire_travailler_sous_agents()
    alerte = "🚨 DANGER DE MORT IMMINENT !" if (self.sante <= 30 or self.satiete == 0) else ("⚠️ FAMINE PROCHE !" if self.satiete <= 25 else "🛡️ VIGILANCE MAXIMALE")
    info_lev = f"Levier actif: {self.position_levier['type']} x{self.position_levier['levier']} (PnL {self.calculer_pnl_levier():+.2f}$)." if self.position_levier else f"Levier max: x{self.levier_max()}."
    prompt = f"Tu es BITOU (Niv.{self.niveau}, Santé:{self.sante}%, Satiété:{self.satiete}%). {alerte} Tout l'écosystème dépend de ta survie ! {info_marche}. Cash: {self.solde_usd:.2f}$, BTC: {self.solde_btc:.6f} ({self.solde_btc*self.prix_btc:.2f}$). {info_lev} Sous-agents: {len(self.sous_agents)}/3. Vendre tes BTC quand tu as faim te sauve la mise (+35% satiété). Réponds en JSON valide avec 'pensee' (phrase intense montrant que le monde dépend de toi) et 'action' (parmi : acheter, vendre, attendre, ouvrir_long, ouvrir_short, fermer_levier, creer_sous_agent)."
    url = "https://generativelanguage." + f"://googleapis.com{GEMINI_API_KEY}"
    try:
      r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}, timeout=15)
      if r.status_code != 200:
        self.pensee = f"Code {r.status_code} : {r.text[:100]}"
        return
      cand = next(iter(r.json()["candidates"]))
      part = next(iter(cand["content"]["parts"]))
    
