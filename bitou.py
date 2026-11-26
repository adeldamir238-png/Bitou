import json, os, re, threading, time
from flask import Flask
import requests
import yfinance as yf

app = Flask(__name__)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "").strip()


def calculer_cursus(niveau, gagnes, totaux):
  taux = (gagnes / totaux * 100) if totaux > 0 else 50.0
  moyenne = round(min(20.0, max(5.0, (taux / 5.0) + (niveau * 0.4))), 1)
  if niveau >= 15 and moyenne >= 14:
    etape = "🎓 Master Finance & Algo"
    conseil = "Reste discipliné et optimise tes ratios risque/rendement."
  elif niveau >= 7:
    etape = "📘 Licence Marchés"
    conseil = "Analyse les tendances de fond avant d'utiliser du levier."
  elif niveau >= 3:
    etape = "📙 DEUG Trading"
    conseil = "Protège ton capital et coupe tes pertes rapidement."
  else:
    etape = "🎒 Première Année"
    conseil = "Observe le RSI et la SMA20 pour prendre tes premiers trades."
  return {"etape": etape, "moyenne": moyenne, "conseil": conseil}


class Bitou:

  def __init__(self):
    self.niveau, self.xp, self.sante, self.satiete = 1, 0, 100, 80
    self.pensee = (
        "Je m'éveille. La survie de tout ce système repose sur mes décisions."
    )
    self.derniere_action = "Initialisation"
    self.solde_usd, self.solde_btc, self.prix_moyen_achat = 1000.0, 0.0, 0.0
    self.position_levier, self.sous_agents = None, []
    self.prix_btc, self.historique_prix, self.info_marche = (
        0.0,
        [],
        "En attente...",
    )
    self.regles_apprises = (
        "Aucune règle apprise pour le moment. Observer avant d'agir."
    )
    self.trades_gagnes = 0
    self.trades_totaux = 0
    self.dernier_tick = 0.0
    self.verrou = threading.Lock()
    self.charger_memoire()

  def levier_max(self):
    return (
        10
        if self.niveau >= 15
        else (5 if self.niveau >= 7 else (2 if self.niveau >= 3 else 2))
    )

  def charger_memoire(self):
    if not SUPABASE_URL or not SUPABASE_KEY:
      return
    try:
      r = requests.get(
          f"{SUPABASE_URL}/rest/v1/etat_bitou?select=*&limit=1",
          headers={
              "apikey": SUPABASE_KEY,
              "Authorization": f"Bearer {SUPABASE_KEY}",
          },
          timeout=10,
      )
      if r.status_code == 200 and len(r.json()) > 0:
        e = next(iter(r.json()))
        self.niveau, self.xp, self.sante, self.satiete = (
            int(e.get("niveau", 1)),
            int(e.get("xp", 0)),
            int(e.get("sante", 100)),
            int(e.get("satiete", 80)),
        )
        self.solde_usd, self.solde_btc, self.prix_moyen_achat = (
            float(e.get("solde_usd", 1000.0)),
            float(e.get("solde_btc", 0.0)),
            float(e.get("prix_moyen_achat", 0.0)),
        )
        self.derniere_action = f"💾 Mémoire restaurée (Niv.{self.niveau})"
        if e.get("regles_apprises"):
          self.regles_apprises = e["regles_apprises"]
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
      payload_vital = {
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
          "regles_apprises": self.regles_apprises,
      }
      r = requests.post(url, headers=headers, json=payload_vital, timeout=10)
      if r.status_code >= 400:
        self.pensee += f" [Err DB {r.status_code}]"
    except Exception:
      pass

  def lire_marche(self):
    try:
      ticker = yf.Ticker("BTC-USD")
      hist = ticker.history(period="2d", interval="15m")
      closes = hist["Close"].dropna()
      self.prix_btc = float(closes.iloc[-1])

      delta = closes.diff()
      gain = delta.clip(lower=0).rolling(14).mean()
      perte = (-delta.clip(upper=0)).rolling(14).mean()
      rs = gain / perte
      rsi = float(100 - (100 / (1 + rs.iloc[-1])))

      sma20 = float(closes.rolling(20).mean().iloc[-1])
      prix_24h = (
          float(closes.iloc[-96]) if len(closes) >= 96 else float(closes.iloc[0])
      )
      var_24h = ((self.prix_btc - prix_24h) / prix_24h) * 100
      tendance_sma = (
          "HAUSSIÈRE (Prix > SMA20)"
          if self.prix_btc > sma20
          else "BAISSIÈRE (Prix < SMA20)"
      )

      self.historique_prix.append(self.prix_btc)
      if len(self.historique_prix) > 10:
        self.historique_prix.pop(0)

      self.info_marche = (
          f"BTC: {self.prix_btc:,.2f}$ | 24h: {var_24h:+.2f}% | RSI: {rsi:.1f}"
          f" | {tendance_sma}"
      )
      return self.info_marche
    except Exception as e:
      self.info_marche = f"Erreur marché : {type(e).__name__}"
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
      if (
          sub["cash"] > 15
          and len(self.historique_prix) >= 2
          and self.prix_btc <= self.historique_prix[-2]
      ):
        mise = sub["cash"] * 0.6
        sub["btc"], sub["prix_achat"], sub["cash"] = (
            sub["btc"] + (mise / self.prix_btc),
            self.prix_btc,
            sub["cash"] - mise,
        )
      elif sub["btc"] > 0 and self.prix_btc > sub["prix_achat"] * 1.002:
        vente = sub["btc"] * self.prix_btc
        profit = vente - (sub["btc"] * sub["prix_achat"])
        sub["cash"], sub["btc"], sub["profit"] = (
            sub["cash"] + vente,
            0.0,
            sub["profit"] + profit,
        )
        self.satiete = min(100, self.satiete + max(3, int(profit * 8)))

  def executer_ordre(self, action):
    frais = 0.001
    if action == "acheter" and self.solde_usd >= 20.0 and self.prix_btc > 0:
      mise = self.solde_usd * 0.25
      btc = (mise * (1 - frais)) / self.prix_btc
      self.prix_moyen_achat = ((self.solde_btc * self.prix_moyen_achat) + mise) / (
          self.solde_btc + btc
      )
      self.solde_btc, self.solde_usd, self.satiete = (
          self.solde_btc + btc,
          self.solde_usd - mise,
          min(100, self.satiete + 5),
      )
      self.derniere_action = f"ACHAT de {btc:.6f} BTC à {self.prix_btc:,.2f} $"
    elif action == "vendre" and self.solde_btc > 0.00001 and self.prix_btc > 0:
      vente = (self.solde_btc * self.prix_btc) * (1 - frais)
      profit = vente - (self.solde_btc * self.prix_moyen_achat)
      self.solde_usd, self.solde_btc, self.prix_moyen_achat = (
          self.solde_usd + vente,
          0.0,
          0.0,
      )
      self.trades_totaux += 1
      if profit > 0:
        self.trades_gagnes += 1
      if self.satiete <= 25 or self.sante <= 50:
        self.satiete, self.sante, self.xp = (
            min(100, self.satiete + 35),
            min(100, self.sante + 10),
            self.xp + 20,
        )
        self.derniere_action = (
            f"🛟 VENTE DE SURVIE ({profit:+.2f} $) : +35% Satiété, +10% Santé !"
        )
      elif profit > 0:
        self.satiete, self.sante, self.xp = (
            min(100, self.satiete + 20),
            min(100, self.sante + 5),
            self.xp + 25,
        )
        self.derniere_action = f"VENTE GAGNANTE (+{profit:.2f} $)"
      else:
        self.sante, self.xp = max(10, self.sante - 10), self.xp + 5
        self.derniere_action = f"VENTE À PERTE ({profit:.2f} $)"
    elif (
        action in ["ouvrir_long", "ouvrir_short"]
        and not self.position_levier
        and self.solde_usd >= 30.0
    ):
      lev = self.levier_max()
      if lev > 1:
        marge = self.solde_usd * 0.30
        self.solde_usd -= marge
        t = "LONG" if action == "ouvrir_long" else "SHORT"
        self.position_levier = {
            "type": t,
            "entree": self.prix_btc,
            "marge": marge,
            "levier": lev,
        }
        self.derniere_action = f"⚡ OUVERTURE {t} x{lev} ({marge:.2f} $)"
      else:
        self.derniere_action = "Attente (Niv.3 requis pour levier)"
    elif action == "fermer_levier" and self.position_levier:
      pnl, pos = self.calculer_pnl_levier(), self.position_levier
      self.solde_usd += max(0.0, pos["marge"] + pnl)
      self.position_levier = None
      self.trades_totaux += 1
      if pnl > 0:
        self.trades_gagnes += 1

      if pnl > 0:
        self.satiete, self.sante, self.xp = (
            min(100, self.satiete + 30),
            min(100, self.sante + 10),
            self.xp + (35 * pos["levier"]),
        )
        self.derniere_action = (
            f"🔥 CLÔTURE {pos['type']} (+{pnl:.2f} $) | +30% Satiété, +10% Santé"
        )
      elif self.satiete <= 20:
        self.satiete = min(100, self.satiete + 25)
        self.derniere_action = (
            f"🛟 REPLI {pos['type']} ({pnl:.2f} $) : +25% Satiété"
        )
      else:
        self.sante = max(5, self.sante - 15)
        self.derniere_action = (
            f"💥 CLÔTURE {pos['type']} EN PERTE ({pnl:.2f} $) | -15% Santé"
        )
    elif (
        action == "creer_sous_agent"
        and self.niveau >= 8
        and self.solde_usd >= 120.0
        and len(self.sous_agents) < 3
    ):
    return f"""<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="60"><title>Bitou Trading</title></head>
  <body style="background:#111; color:#eee; font-family:monospace; padding:20px; max-width:500px; margin:auto;">
    <div style="background:{c_al}22; border:1px solid {c_al}; color:{c_al}; padding:8px; border-radius:6px; margin-bottom:12px; font-weight:bold; text-align:center;">{alerte_txt}</div>
    <h2>🟠 BITOU Niv.{bitou.niveau} (XP: {bitou.xp}/100)</h2>
    <p>❤️ Santé : {bitou.sante}% | 🍔 Satiété : {bitou.satiete}% | ⚡ Levier Max : x{bitou.levier_max()}</p>
    <p>🏫 <b>Scolarité :</b> {cursus['etape']} • Moyenne : <b>{cursus['moyenne']}/20</b></p>
        
    <p>💰 <b>Marché :</b> {bitou.info_marche}</p>
    <div style="background:#1e1e1e; padding:12px; border-radius:8px; margin:15px 0;">
      <p style="margin:4px 0;">💵 <b>Cash :</b> {bitou.solde_usd:,.2f} $</p>
      <p style="margin:4px 0;">🪙 <b>Bitcoin :</b> {bitou.solde_btc:.6f} BTC ({val_btc:,.2f} $)</p>{html_lev}{html_subs}
      <p style="margin:8px 0 0 0; font-size:1.1em;">📊 <b>Total : {tot:,.2f} $</b> (<span style="color:{c_pnl};">{pnl:+.2f} $</span>)</p>
    </div><hr style="border-color:#333;">
    <p>💬 <b>Pensée :</b> « {bitou.pensee} »</p>
    <p>⚡ <b>Dernière action :</b> {bitou.derniere_action}</p><div style="background:#18181b; border-left:3px solid #a855f7; padding:10px; margin-top:12px; border-radius:4px;">
  <p style="margin:0; color:#c084fc;">📖 <b>Règle apprise :</b> {bitou.regles_apprises}</p>
</div>

    <p style="color:#666; font-size:0.8em; margin-top:20px;">Actualisation auto toutes les 60s • Cycle IA : 5 min</p>
  </body></html>"""


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
      
