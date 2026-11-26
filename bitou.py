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
    return {"etape": "🎓 Master Finance & Algo", "moyenne": moyenne, "conseil": "Optimise tes ratios risque/rendement."}
  elif niveau >= 7:
    return {"etape": "📘 Licence Marchés", "moyenne": moyenne, "conseil": "Analyse les tendances de fond avant le levier."}
  elif niveau >= 3:
    return {"etape": "📙 DEUG Trading", "moyenne": moyenne, "conseil": "Protège ton capital et coupe tes pertes vite."}
  return {"etape": "🎒 Première Année", "moyenne": moyenne, "conseil": "Observe le RSI et la SMA20 pour prendre tes premiers trades."}


class Bitou:

  def __init__(self):
    self.niveau, self.xp, self.sante, self.satiete = 1, 0, 100, 80
    self.pensee = "Je m'éveille. La survie de tout ce système repose sur mes décisions."
    self.derniere_action = "Initialisation"
    self.solde_usd, self.solde_btc, self.prix_moyen_achat = 1000.0, 0.0, 0.0
    self.position_levier, self.sous_agents = None, []
    self.prix_btc, self.historique_prix, self.info_marche = 0.0, [], "En attente..."
    self.regles_apprises = "Aucune règle apprise pour le moment. Observer avant d'agir."
    self.trades_gagnes, self.trades_totaux = 0, 0
    self.journal_actions = []
    self.courbe_capital = [1000.0]
    
    self.dernier_tick = 0.0
    self.verrou = threading.Lock()
    self.charger_memoire()

  def levier_max(self):
    return 10 if self.niveau >= 15 else (5 if self.niveau >= 7 else 2)

  def charger_memoire(self):
    if not SUPABASE_URL or not SUPABASE_KEY:
      return
    try:
      r = requests.get(
          f"{SUPABASE_URL}/rest/v1/etat_bitou?select=*&limit=1",
          headers={"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"},
          timeout=10,
      )
      if r.status_code == 200 and len(r.json()) > 0:
        e = next(iter(r.json()))
        self.niveau = int(e.get("niveau", 1))
        self.xp = int(e.get("xp", 0))
        self.sante = int(e.get("sante", 100))
        self.satiete = int(e.get("satiete", 80))
        self.solde_usd = float(e.get("solde_usd", 1000.0))
        self.solde_btc = float(e.get("solde_btc", 0.0))
        self.prix_moyen_achat = float(e.get("prix_moyen_achat", 0.0))
        self.derniere_action = f"💾 Mémoire restaurée (Niv.{self.niveau})"
        if e.get("regles_apprises"):
          self.regles_apprises = e["regles_apprises"]
    except Exception:
      pass

  def sauvegarder_memoire(self):
    if not SUPABASE_URL or not SUPABASE_KEY:
      return
    try:
      requests.post(
          f"{SUPABASE_URL}/rest/v1/etat_bitou",
          headers={
              "apikey": SUPABASE_KEY,
              "Authorization": f"Bearer {SUPABASE_KEY}",
              "Content-Type": "application/json",
              "Prefer": "resolution=merge-duplicates",
          },
          json={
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
          },
          timeout=10,
      )
    except Exception:
      pass

  def lire_marche(self):
    try:
      hist = yf.Ticker("BTC-USD").history(period="2d", interval="15m")
      closes = hist["Close"].dropna()
      self.prix_btc = float(closes.iloc[-1])
      delta = closes.diff()
      gain = delta.clip(lower=0).rolling(14).mean()
      perte = (-delta.clip(upper=0)).rolling(14).mean()
      rsi = float(100 - (100 / (1 + (gain / perte).iloc[-1])))
      sma20 = float(closes.rolling(20).mean().iloc[-1])
      prix_24h = float(closes.iloc[-96]) if len(closes) >= 96 else float(closes.iloc)
      var_24h = ((self.prix_btc - prix_24h) / prix_24h) * 100
      tendance = "HAUSSIÈRE (Prix > SMA20)" if self.prix_btc > sma20 else "BAISSIÈRE (Prix < SMA20)"
      self.historique_prix.append(self.prix_btc)
      if len(self.historique_prix) > 10:
        self.historique_prix.pop(0)
      self.info_marche = f"BTC: {self.prix_btc:,.2f}$ | 24h: {var_24h:+.2f}% | RSI: {rsi:.1f} | {tendance}"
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

  def executer_ordre(self, action):
    frais = 0.001
    if action == "acheter" and self.solde_usd >= 20.0 and self.prix_btc > 0:
      mise = self.solde_usd * 0.25
      btc = (mise * (1 - frais)) / self.prix_btc
      self.prix_moyen_achat = ((self.solde_btc * self.prix_moyen_achat) + mise) / (self.solde_btc + btc)
      self.solde_btc += btc
      self.solde_usd -= mise
      self.satiete = min(100, self.satiete + 5)
      self.derniere_action = f"ACHAT de {btc:.6f} BTC à {self.prix_btc:,.2f} $"
    elif action == "vendre" and self.solde_btc > 0.00001 and self.prix_btc > 0:
      vente = (self.solde_btc * self.prix_btc) * (1 - frais)
      profit = vente - (self.solde_btc * self.prix_moyen_achat)
      self.solde_usd += vente
      self.solde_btc, self.prix_moyen_achat = 0.0, 0.0
      self.trades_totaux += 1
      if profit > 0:
        self.trades_gagnes += 1
        self.satiete, self.sante, self.xp = min(100, self.satiete + 20), min(100, self.sante + 5), self.xp + 25
        self.derniere_action = f"VENTE GAGNANTE (+{profit:.2f} $)"
      else:
        self.sante, self.xp = max(10, self.sante - 10), self.xp + 5
        self.derniere_action = f"VENTE À PERTE ({profit:.2f} $)"
    elif action in ["ouvrir_long", "ouvrir_short"] and not self.position_levier and self.solde_usd >= 30.0:
      lev = self.levier_max()
      marge = self.solde_usd * 0.30
      self.solde_usd -= marge
      t = "LONG" if action == "ouvrir_long" else "SHORT"
      self.position_levier = {"type": t, "entree": self.prix_btc, "marge": marge, "levier": lev}
      self.derniere_action = f"⚡ OUVERTURE {t} x{lev} ({marge:.2f} $)"
    elif action == "fermer_levier" and self.position_levier:
      pnl, pos = self.calculer_pnl_levier(), self.position_levier
      self.solde_usd += max(0.0, pos["marge"] + pnl)
      self.position_levier = None
      self.trades_totaux += 1
      if pnl > 0:
        self.trades_gagnes += 1
        self.satiete, self.sante, self.xp = min(100, self.satiete + 30), min(100, self.sante + 10), self.xp + (35 * pos["levier"])
        self.derniere_action = f"🔥 CLÔTURE {pos['type']} (+{pnl:.2f} $)"
      else:
        self.sante = max(5, self.sante - 15)
        self.derniere_action = f"💥 CLÔTURE {pos['type']} EN PERTE ({pnl:.2f} $)"
    else:
      self.derniere_action = "Attente (Observation)"
      self.satiete = max(0, self.satiete - (2 if self.position_levier else 1))

    if self.satiete == 0:
      self.sante = max(0, self.sante - 5)
      self.derniere_action = "🚨 ALERTE FAMINE : Satiété 0% (-5% Santé) !"
    if self.sante <= 0:
      self.niveau, self.xp, self.sante, self.satiete = 1, 0, 100, 80
      self.solde_usd, self.solde_btc, self.position_levier, self.sous_agents = 1000.0, 0.0, None, []
      self.derniere_action = "💀 EXTINCTION : Réinitialisation au Niv.1."

  def reflechir(self, info_marche):
    if not GEMINI_API_KEY or self.prix_btc == 0:
      self.pensee = "En attente de connexion API..."
      return

    if self.position_levier:
      pnl_pct = (self.calculer_pnl_levier() / self.position_levier["marge"]) * 100
      if pnl_pct >= 12.0 or pnl_pct <= -15.0:
        self.executer_ordre("fermer_levier")
    if self.solde_btc > 0.00001 and self.prix_moyen_achat > 0:
      var_spot = ((self.prix_btc - self.prix_moyen_achat) / self.prix_moyen_achat) * 100
      if var_spot >= 4.0 or var_spot <= -2.5:
        self.executer_ordre("vendre")

    info_lev = f"Levier actif: {self.position_levier['type']} x{self.position_levier['levier']}." if self.position_levier else f"Aucun levier actif (Max: x{self.levier_max()})."
    cursus = calculer_cursus(self.niveau, self.trades_gagnes, self.trades_totaux)
    prompt = (
        f"Tu es BITOU (Niv.{self.niveau}, Santé:{self.sante}%, Satiété:{self.satiete}%). "
        f"MARCHÉ : {info_marche}. SCOLARITÉ : {cursus['etape']} ({cursus['moyenne']}/20). {cursus['conseil']} "
        f"RÈGLE : {self.regles_apprises}. Portefeuille : {self.solde_usd:.2f}$ cash, {self.solde_btc:.6f} BTC. {info_lev}. "
        "Réponds en JSON valide avec 3 clés : 'pensee' (1 phrase), 'action' (acheter, vendre, attendre, ouvrir_long, ouvrir_short, fermer_levier), 'nouvelle_regle'."
    )

    for mod in ["gemini-3.5-flash-lite", "gemini-3.8-flash"]:
          
      url = "".join(["https://generativelanguage.googleapis", f".com/v1beta/models/{mod}:generateContent?key=", GEMINI_API_KEY])
      
      
      try:
        r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}, timeout=15)
        if r.status_code == 503:
          continue
        if r.status_code != 200:
          self.pensee = f"Code {r.status_code} ({mod}) : {r.text[:100]}"
          break
        dec = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])

        self.pensee = dec.get("pensee", "...")     
        if dec.get("nouvelle_regle"):
          self.regles_apprises = dec["nouvelle_regle"][:300]
        self.executer_ordre(dec.get("action", "attendre").lower().strip())
        if self.satiete > 0:
          self.xp += 5
        while self.xp >= 100:
          self.niveau, self.xp = self.niveau + 1, self.xp - 100
        self.sauvegarder_memoire()
        heure = time.strftime("%H:%M")
        self.journal_actions.insert(0, f"[{heure}] {self.derniere_action}")
        self.journal_actions = self.journal_actions[:8]
        tot_actuel = self.solde_usd + (self.solde_btc * self.prix_btc) + (max(0.0, self.position_levier["marge"] + self.calculer_pnl_levier()) if self.position_levier else 0.0)
        self.courbe_capital.append(round(tot_actuel, 2))
        if len(self.courbe_capital) > 25:
          self.courbe_capital.pop(0)
          
        break
      except Exception as e:
        self.pensee = f"Pause réflexion ({type(e).__name__}: {e})"
        break

  def executer_cycle_si_pret(self):
    maintenant = time.time()
    if maintenant - self.dernier_tick >= 240:
      if self.verrou.acquire(blocking=False):
        try:
          self.dernier_tick = maintenant
          self.reflechir(self.lire_marche())
        finally:
          self.verrou.release()


bitou = Bitou()


def boucle_autonome():
  while True:
    bitou.executer_cycle_si_pret()
    time.sleep(60)


threading.Thread(target=boucle_autonome, daemon=True).start()


@app.route("/ping")
def ping():
  bitou.executer_cycle_si_pret()
  return "OK", 200


@app.route("/")
def accueil():
  bitou.executer_cycle_si_pret()
  cursus = calculer_cursus(bitou.niveau, bitou.trades_gagnes, bitou.trades_totaux)
  val_btc = bitou.solde_btc * bitou.prix_btc
  pnl_l = bitou.calculer_pnl_levier()
  val_lev = max(0.0, bitou.position_levier["marge"] + pnl_l) if bitou.position_levier else 0.0
  tot = bitou.solde_usd + val_btc + val_lev
  pnl = tot - 1000.0
  c_pnl = "#4ade80" if pnl >= 0 else "#f87171"
  alerte_txt = "🚨 DANGER DE MORT" if (bitou.sante <= 30 or bitou.satiete == 0) else ("⚠️ FAMINE PROCHE" if bitou.satiete <= 25 else "🛡️ VIGILANCE MAXIMALE")
  c_al = "#ef4444" if (bitou.sante <= 30 or bitou.satiete == 0) else ("#f97316" if bitou.satiete <= 25 else "#22c55e")
  html_lev = f"<p style='margin:4px 0; color:#fbbf24;'>⚡ <b>Levier :</b> {bitou.position_levier['type']} x{bitou.position_levier['levier']} ({pnl_l:+.2f}$)</p>" if bitou.position_levier else ""
    pts = bitou.courbe_capital if len(bitou.courbe_capital) > 1 else [1000.0, tot]
  mn, mx = min(pts), max(pts)
  span = (mx - mn) if mx != mn else 1.0
  coords = " ".join(f"{int(i * (440 / max(1, len(pts) - 1)))},{int(65 - ((v - mn) / span) * 55)}" for i, v in enumerate(pts))
  html_graph = f"<svg viewBox='0 0 440 75' style='width:100%; height:75px; background:#18181b; border-radius:6px; margin-top:12px;'><polyline fill='none' stroke='{c_pnl}' stroke-width='2.5' points='{coords}'/></svg>"
  lignes_j = "".join(f"<li style='margin:3px 0;'>{a}</li>" for a in bitou.journal_actions) or "<li>En attente du 1er cycle...</li>"
  html_journal = f"<div style='background:#18181b; padding:10px; border-radius:6px; margin-top:12px;'><p style='margin:0 0 6px 0; color:#94a3b8;'>📜 <b>Historique récent :</b></p><ul style='margin:0; padding-left:18px; font-size:0.85em; color:#cbd5e1;'>{lignes_j}</ul></div>"
  
  return f"""<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="60"><title>Bitou Trading</title></head>
  <body style="background:#111; color:#eee; font-family:monospace; padding:20px; max-width:500px; margin:auto;">
    <div style="background:{c_al}22; border:1px solid {c_al}; color:{c_al}; padding:8px; border-radius:6px; margin-bottom:12px; font-weight:bold; text-align:center;">{alerte_txt}</div>
    <h2>🟠 BITOU Niv.{bitou.niveau} (XP: {bitou.xp}/100)</h2>
    <p>❤️ Santé : {bitou.sante}% | 🍔 Satiété : {bitou.satiete}% | ⚡ Levier Max : x{bitou.levier_max()}</p>
    <p>🏫 <b>Scolarité :</b> {cursus['etape']} • Moyenne : <b>{cursus['moyenne']}/20</b></p>
    <p>💰 <b>Marché :</b> {bitou.info_marche}</p>
    <div style="background:#1e1e1e; padding:12px; border-radius:8px; margin:15px 0;">
      <p style="margin:4px 0;">💵 <b>Cash :</b> {bitou.solde_usd:,.2f} $</p>
      <p style="margin:4px 0;">🪙 <b>Bitcoin :</b> {bitou.solde_btc:.6f} BTC ({val_btc:,.2f} $)</p>{html_lev}
      <p style="margin:8px 0 0 0; font-size:1.1em;">📊 <b>Total : {tot:,.2f} $</b> (<span style="color:{c_pnl};">{pnl:+.2f} $</span>)</p>
    </div><hr style="border-color:#333;">
    <p>💬 <b>Pensée :</b> « {bitou.pensee} »</p>
    <p>⚡ <b>Dernière action :</b> {bitou.derniere_action}</p>
    <div style="background:#18181b; border-left:3px solid #a855f7; padding:10px; margin-top:12px; border-radius:4px;">
      <p style="margin:0; color:#c084fc;">📖 <b>Règle apprise :</b> {bitou.regles_apprises}</p>
    </div>
    {html_graph}{html_journal}
        
    <p style="color:#666; font-size:0.8em; margin-top:20px;">Actualisation auto toutes les 60s • Cycle IA : 5 min</p>
  </body></html>"""


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
      
    
