import json, os, re, threading, time
from flask import Flask, request, redirect
import requests
import yfinance as yf
from histoire import profil_personnalite, tirer_scene_aleatoire
from vie_bitou import MoteurVie
from scene_3d import generer_html_scene_3d




app = Flask(__name__)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "").strip()

THEMES_ETUDE = {
    "chandeliers": {"nom": "🕯️ Chandeliers & Volume", "wiki": "Chandelier_japonais", "desc": "Pression acheteuse/vendeuse et volumes"},
    "risque": {"nom": "🛡️ Gestion du Risque", "wiki": "Gestion_du_risque", "desc": "Stop-loss fin et réduction des pertes de Santé"},
    "technique": {"nom": "📊 Analyse Technique", "wiki": "Bandes_de_Bollinger", "desc": "Bandes de Bollinger, MACD et filtres de signaux"},
    "macro": {"nom": "🌍 Macro & Sentiment", "wiki": "Analyse_fondamentale", "desc": "Indice Peur/Avidité, actus et corrélation Dollar"},
    "maths": {"nom": "📐 Mathématiques & Probas", "wiki": "Probabilité", "desc": "Précision des calculs de risque et d'effet de levier."},
    "francais": {"nom": "✍️ Français & Rhétorique", "wiki": "Rhétorique", "desc": "Vocabulaire soutenu + revenus du Bureau d'Analyses boostés."},
    "histoire": {"nom": "🏛️ Histoire & Krachs", "wiki": "Krach_de_1929", "desc": "Mémoire des cycles historiques, réduit la panique en chute."},
    "sciences": {"nom": "🔬 Sciences & Logique", "wiki": "Méthode_scientifique", "desc": "Rigueur analytique et récupération d'énergie améliorée."},
    
}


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

OUVERTURES_ECHECS = {
    "carokann": {
        "nom": "🛡️ Défense Caro-Kann",
        "cout": 0,
        "wiki": "Défense_Caro-Kann",
        "style": "ULTRA-DÉFENSIF : Attends un RSI < 32 pour acheter en Spot. Jamais de levier. Protège le capital à tout prix.",
    },
    "londres": {
        "nom": "♟️ Système de Londres",
        "cout": 15,
        "wiki": "Système_de_Londres",
        "style": "ÉQUILIBRÉ & MÉTHODIQUE : Achète en Spot dès que RSI > 52 en tendance haussière et sécurise les profits rapidement.",
    },
    "gambit": {
        "nom": "⚔️ Gambit Dame",
        "cout": 30,
        "wiki": "Gambit_dame",
        "style": "OFFENSIF MAÎTRISÉ : Ouvre des positions Long/Short à levier x3 dès qu'une cassure de tendance se confirme pour dominer le duel.",
    },
    "sicilienne": {
        "nom": "🔥 Défense Sicilienne",
        "cout": 50,
        "wiki": "Défense_sicilienne",
        "style": "CONTRE-ATTAQUE FULGURANTE : Sur excès (RSI > 72 ou RSI < 28), contre-attaque à levier x5 pour renverser l'adversaire.",
    },
}
LIEUX_DETENTE = {
    "bistrot": {"nom": "☕ Bistrot du Coin", "cout": 20, "sat": 35, "sante": 5, "xp": 10, "recit": "Bitou prend un café au bistrot et éclaircit ses idées."},
    "resto": {"nom": "🍽️ Restaurant Gastro", "cout": 55, "sat": 100, "sante": 20, "xp": 25, "recit": "Un dîner raffiné redonne toute son énergie et sa lucidité à Bitou."},
    "boite": {"nom": "🪩 Boîte de Nuit VIP", "cout": 110, "sat": 30, "sante": 40, "xp": 60, "recit": "Soirée légendaire ! Bitou relâche la pression et fait le plein d'XP."},
}

BIENS_VIE = {
    "duvet": {"nom": "⛺ Sac de couchage", "cout": 40, "niv_req": 1, "bonus": "Protège du froid (-50% perte santé)", "recit": "Chapitre 1 : Fini les nuits glaciales au campement."},
    "studio": {"nom": "🏠 Studio en ville", "cout": 250, "niv_req": 4, "bonus": "Majorité acquise • +25% XP / cycle", "recit": "Chapitre 2 (18 ans) : Majeur ! Bitou signe le bail de son premier studio."},
    "ecrans": {"nom": "🖥️ Station Double Écran", "cout": 450, "niv_req": 5, "bonus": "Analyses de marché plus fines", "recit": "Chapitre 3 : Son studio devient un vrai QG de trading."},
    "startup": {"nom": "🏢 Fonds Start-up", "cout": 900, "niv_req": 8, "bonus": "+15$ dividendes / jour", "recit": "Chapitre 4 : Bitou finance une start-up locale et touche des dividendes."},
}

LIVRES_BIBLIO = {
    "art_guerre": {"nom": "📕 L'Art de la Guerre Financière", "cout": 80, "regle": "Ne jamais engager tout son capital sans repli stratégique (Sun Tzu)."},
    "psychologie": {"nom": "📘 Psychologie des Foules", "cout": 140, "regle": "Acheter la panique extrême (RSI < 28) et vendre l'euphorie (RSI > 75)."},
    "algo_quant": {"nom": "📙 Mathématiques Quantitatives", "cout": 220, "regle": "Privilégier le ratio gain/risque supérieur à 2:1 sur chaque position."},
    }
ARCHETYPES_BITOU = {
    "audacieux": {
        "nom": "🔥 L'Audacieux (Offensif)",
        "desc": "+25% gains leviers/paris • Cherche l'action et les cassures",
        "style": "OFFENSIF & AUDACIEUX : N'attends pas la perfection. Ouvre des positions Spot ou Levier x3 dès qu'une opportunité de momentum apparaît.",
    },
    "prevoyant": {
        "nom": "🛡️ Le Prévoyant (Défensif)",
        "desc": "+30% rendement épargne • -25% perte satiété",
        "style": "PRÉVOYANT & PRUDENT : Protège ton capital en priorité, privilégie les replis nets et sécurise tes gains rapidement.",
    },
    "erudit": {
        "nom": "🧠 L'Érudit (Stratège)",
        "desc": "+35% XP à l'École • Rédaction livre 2x plus rapide",
        "style": "ANALYTIQUE & STRATÈGE : Croise froidement le RSI, les règles de ta Bible et ton ouverture d'échecs avant chaque mouvement.",
    },
    "flambeur": {
        "nom": "🎭 Le Flambeur (Social)",
        "desc": "-30% prix en Ville • Double XP lors des sorties",
        "style": "OPPORTUNISTE & CHARISMATIQUE : Prends des initiatives dynamiques pour financer ton train de vie en ville.",
    },
}

class Bitou:

  def __init__(self):
    self.niveau, self.xp, self.sante, self.satiete = 1, 0, 100, 80
    self.pensee = "Je m'éveille. La survie de tout ce système repose sur mes décisions."
    self.derniere_action = "Initialisation"
    self.solde_usd, self.solde_btc, self.prix_moyen_achat = 1000.0, 0.0, 0.0
    self.position_levier, self.sous_agents = None, []
    self.prix_btc, self.historique_prix, self.info_marche = 0.0, [], "En attente..."
    self.regles_apprises = "Aucune règle apprise pour le moment. Observer avant d'agir."
    self.bible_regles = []
    self.mentor_jour = time.strftime("%Y-%m-%d")
      
    self.mentor_compteur = 0
    self.vie = MoteurVie()
      
      
    self.ouverture_active = "carokann"
    self.ouvertures_debloquees = ["carokann"]
    self.epargne_usd = 0.0
    self.dette_usd = 0.0
    self.reserve_banque = 50000.0
    self.biens_acquis = []
    self.livres_acquis = []
    self.chronique_vie = ["Chapitre 0 (12 ans) : Bitou s'éveille seul devant un feu de camp avec 1 000 $."]
    self.pari_actif = None
    self.archetype = "audacieux"
    self.derniere_analyse_pro = "Aucune analyse commandée pour le moment."
    self.personnalite = 0
    self.connaissances = 10
      
    self.scene_actuelle = tirer_scene_aleatoire()
    self.dernier_choix_histoire = "Bitou découvre la vie dans sa chambre d'ado."
    
      
      
      
    self.trades_gagnes, self.trades_totaux = 0, 0
    self.journal_actions = []
    self.courbe_capital = [1000.0]
    self.info_mentor = ""
    self.bilan_mentor = "Aucune info envoyée pour le moment."
    self.skills = {
        "chandeliers": {"niv": 0, "xp": 0},
        "risque": {"niv": 0, "xp": 0},
        "technique": {"niv": 0, "xp": 0},
        "macro": {"niv": 0, "xp": 0},
        "maths": {"niv": 0, "xp": 0},
        "francais": {"niv": 0, "xp": 0},
        "histoire": {"niv": 0, "xp": 0},
        "sciences": {"niv": 0, "xp": 0},
        
    }
    self.dernier_tick = 0.0
    self.verrou = threading.Lock()
    self.charger_memoire()
  def enseigner_mentor(self, texte):
    aujourd_hui = time.strftime("%Y-%m-%d")
      
    if self.mentor_jour != aujourd_hui:
      self.mentor_jour = aujourd_hui
      self.mentor_compteur = 0
    if self.mentor_compteur >= 20:
      self.bilan_mentor = "⛔ Quota journalier atteint (20/20 infos aujourd'hui). Reviens demain !"
      return False
    propre = " ".join(texte.strip().split())
    if len(propre) < 12:
      self.bilan_mentor = "⚠️ Enseignement trop court (minimum 12 caractères)."
      return False
    mots_cles = ("btc", "bitcoin", "crypto", "trading", "trade", "rsi", "macd", "support", "résistance", "resistance", "tendance", "marché", "marche", "risque", "stop", "levier", "capital", "épargne", "epargne", "banque", "dette", "intérêt", "interet", "économie", "economie", "inflation", "taux", "bourse", "liquidité", "liquidite", "volatilité", "volatilite", "stratégie", "strategie", "achat", "vente", "haussier", "baissier", "portefeuille", "eth", "altcoin", "sec", "fed", "bce")
    if not any(m in propre.lower() for m in mots_cles):
      self.bilan_mentor = "🚫 Hors-sujet : Bitou n'accepte que la Finance, la Crypto, l'Économie ou la Stratégie."
      return False
    mots_nouveau = set(w for w in propre.lower().split() if len(w) > 3)
    for r in self.bible_regles:
      mots_existants = set(w for w in r.lower().split() if len(w) > 3)
      if propre.lower() in r.lower() or (mots_nouveau and len(mots_nouveau & mots_existants) / len(mots_nouveau) >= 0.7):
        self.bilan_mentor = "♻️ Doublon détecté : Bitou applique déjà cette règle dans sa Bible."
        return False
    self.bible_regles.insert(0, propre)
    self.bible_regles = self.bible_regles[:12]
    self.regles_apprises = propre
    self.info_mentor = propre
    self.mentor_compteur += 1
    self.xp = min(100, self.xp + 6)
    self.connaissances = min(100, self.connaissances + 6)
      
    self.bilan_mentor = f"✅ Règle assimilée ({self.mentor_compteur}/20 aujourd'hui) : « {propre} »"
    self.sauvegarder_memoire()
    return True
      
  def xp_requis_skill(self, code):
    niv = self.skills[code]["niv"]
    return 100 * (2 ** niv)

  def etudier_theme(self, code):
    if code not in self.skills or self.xp < 10 or self.skills[code]["niv"] >= 3:
      return False
    self.xp -= 10
    sk = self.skills[code]
    sk["xp"] += 10
    req = self.xp_requis_skill(code)
    
    up = False
    prime_niveau = 0
    if sk["xp"] >= req:
        sk["niv"] += 1
        sk["xp"] = 0
        up = True
        prime_niveau = sk["niv"] * 50
        self.solde_usd += prime_niveau
            
    
    try:
      w_title = THEMES_ETUDE[code]["wiki"]
      r = requests.get(f"https://wikipedia.org{w_title}", headers={"User-Agent": "BitouBot/1.0"}, timeout=5)
      if r.status_code == 200:
        extrait = r.json().get("extract", "")[:180]
        if extrait:
          self.regles_apprises = f"[{THEMES_ETUDE[code]['nom']} Niv.{sk['niv']}] {extrait}..."
    except Exception:
      pass
    heure = time.strftime("%H:%M")
    bonus_txt = f" (+{prime_niveau} € de bourse !)" if up else ""
    msg = f"🎓 {THEMES_ETUDE[code]['nom']} passe niveau {sk['niv']}{bonus_txt}" if up else f"🎓 {THEMES_ETUDE[code]['nom']} étudié ({sk['xp']}/{req} XP)"
      
    self.derniere_action = msg
    self.journal_actions.insert(0, f"[{heure}] {msg}")
    self.journal_actions = self.journal_actions[:8]
    self.sauvegarder_memoire()
    return True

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
        if isinstance(self.regles_apprises, dict) and "vie_data" in self.regles_apprises:
             self.vie.importer_dict(self.regles_apprises["vie_data"])
                      
    except Exception:
      pass

  def sauvegarder_memoire(self):
    if not SUPABASE_URL or not SUPABASE_KEY:
      return
    try:
      import json
      with open("vie_etat.json", "w", encoding="utf-8") as f:
          json.dump(self.vie.exporter_dict(), f, ensure_ascii=False)
            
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
      std20 = float(closes.rolling(20).std().iloc[-1])
      prix_24h = float(closes.iloc[-96]) if len(closes) >= 96 else float(closes.iloc)
      var_24h = ((self.prix_btc - prix_24h) / prix_24h) * 100
      tendance = "HAUSSIÈRE" if self.prix_btc > sma20 else "BAISSIÈRE"
      extras = []
      if self.skills["technique"]["niv"] >= 1:
        extras.append(f"Boll:[{sma20 - 2*std20:,.0f}-{sma20 + 2*std20:,.0f}]")
      if self.skills["macro"]["niv"] >= 1:
        try:
          fg = requests.get("https://alternative.me", timeout=4).json()["data"]
          extras.append(f"Fear&Greed:{fg['value']}/100")
        except Exception:
          pass
      self.historique_prix.append(self.prix_btc)
      if len(self.historique_prix) > 10:
        self.historique_prix.pop(0)
      sup = (" | " + " | ".join(extras)) if extras else ""
      self.info_marche = f"BTC: {self.prix_btc:,.2f}$ | 24h: {var_24h:+.2f}% | RSI: {rsi:.1f} | {tendance}{sup}"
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

  def executer_ordre(self, action, coef_recompense=1.0):
    frais = 0.001
    malus_sante = 7 if self.skills["risque"]["niv"] >= 3 else (12 if self.skills["risque"]["niv"] >= 1 else 15)
    if action == "acheter" and self.solde_usd >= 20.0 and self.prix_btc > 0:
      mise = self.solde_usd * 0.25
      btc = (mise * (1 - frais)) / self.prix_btc
      self.prix_moyen_achat = ((self.solde_btc * self.prix_moyen_achat) + mise) / (self.solde_btc + btc)
      self.solde_btc += btc
      self.solde_usd -= mise
      self.satiete = min(100, self.satiete + max(1, int(5 * coef_recompense)))
      self.derniere_action = f"ACHAT de {btc:.6f} BTC à {self.prix_btc:,.2f} $"
      return True
    elif action == "vendre" and self.solde_btc > 0.00001 and self.prix_btc > 0:
      vente = (self.solde_btc * self.prix_btc) * (1 - frais)
      profit = vente - (self.solde_btc * self.prix_moyen_achat)
      self.solde_usd += vente
      self.solde_btc, self.prix_moyen_achat = 0.0, 0.0
      self.trades_totaux += 1
      self.enregistrer_lecon(f"Autopsie ({'GAIN' if (profit if 'profit' in locals() else pnl) > 0 else 'PERTE'}) sur {self.info_marche.split('|')}")
        
      if profit > 0:
        self.trades_gagnes += 1
        self.satiete = min(100, self.satiete + max(1, int(20 * coef_recompense)))
        self.sante = min(100, self.sante + 5)
        self.xp += max(1, int(25 * coef_recompense))
        self.derniere_action = f"VENTE GAGNANTE (+{profit:.2f} $)"
        return True
      else:
        self.sante, self.xp = max(10, self.sante - (malus_sante - 5)), self.xp + 5
        self.derniere_action = f"VENTE À PERTE ({profit:.2f} $)"
        return False
    elif action in ["ouvrir_long", "ouvrir_short"] and not self.position_levier and self.solde_usd >= 30.0:
      lev = self.levier_max()
      marge = self.solde_usd * 0.30
      self.solde_usd -= marge
      t = "LONG" if action == "ouvrir_long" else "SHORT"
      self.position_levier = {"type": t, "entree": self.prix_btc, "marge": marge, "levier": lev}
      self.derniere_action = f"⚡ OUVERTURE {t} x{lev} ({marge:.2f} $)"
      return True
    elif action == "fermer_levier" and self.position_levier:
      pnl, pos = self.calculer_pnl_levier(), self.position_levier
      self.solde_usd += max(0.0, pos["marge"] + pnl)
      self.position_levier = None
      self.trades_totaux += 1
      if pnl > 0:
        self.trades_gagnes += 1
        self.satiete = min(100, self.satiete + max(1, int(30 * coef_recompense)))
        self.sante = min(100, self.sante + 10)
        self.xp += max(1, int(35 * pos["levier"] * coef_recompense))
        self.derniere_action = f"🔥 CLÔTURE {pos['type']} (+{pnl:.2f} $)"
        return True
      self.sante = max(5, self.sante - malus_sante)
      self.derniere_action = f"💥 CLÔTURE {pos['type']} EN PERTE ({pnl:.2f} $)"
      return False

    self.derniere_action = "Attente (Observation)"
    self.satiete = max(0, self.satiete - (2 if self.position_levier else 1))
    if self.satiete == 0:
      self.sante = max(0, self.sante - 5)
      self.derniere_action = "🚨 ALERTE FAMINE : Satiété 0% (-5% Santé) !"
    if self.sante <= 0:
      self.niveau, self.xp, self.sante, self.satiete = 1, 0, 100, 80
      self.solde_usd, self.solde_btc, self.position_levier, self.sous_agents = 1000.0, 0.0, None, []
      self.derniere_action = "💀 EXTINCTION : Réinitialisation au Niv.1."
    return False
      
  def enregistrer_lecon(self, lecon):
    lecon = lecon.strip()[:140]
    if lecon and lecon not in self.bible_regles:
      self.bible_regles.insert(0, lecon)
      self.bible_regles = self.bible_regles[:8]
      self.regles_apprises = " | ".join(self.bible_regles)
  def retrograder_niveau(self):
    if self.niveau <= 1:
      return False
    self.niveau -= 1
    self.xp += 100
    if self.bible_regles:
      self.bible_regles = self.bible_regles[2:]
      self.regles_apprises = " | ".join(self.bible_regles) if self.bible_regles else "Mémoire partiellement effacée suite à une rétrogradation."
    meilleure = max(self.skills.items(), key=lambda x: x["niv"])
    if meilleure["niv"] > 1:
      meilleure["niv"] -= 1
      meilleure["xp"] = 0
    self.derniere_action = f"⏪ RÉTROGRADATION Niv.{self.niveau} (+100 XP, oubli d'acquis)"
    self.sauvegarder_memoire()
    return True

  def etudier_ouverture(self, code):
    if code not in OUVERTURES_ECHECS:
      return False
    ouv = OUVERTURES_ECHECS[code]
    if code not in self.ouvertures_debloquees:
      if self.xp < ouv["cout"]:
        return False
      self.xp -= ouv["cout"]
      self.ouvertures_debloquees.append(code)
      cours = lire_cours_wiki(ouv["wiki"])
      self.enregistrer_lecon(f"Cours d'Échecs [{ouv['nom']}] : {cours[:100]}")
    self.ouverture_active = code
    self.derniere_action = f"♟️ STRATÉGIE ACTIVÉE : {ouv['nom']}"
    self.sauvegarder_memoire()
    return True
        
    def retrograder_niveau(self):
      
      if self.niveau <= 1:
        return False
      self.niveau -= 1
      self.xp += 100
      if self.bible_regles:
        self.bible_regles = self.bible_regles[2:]
        self.regles_apprises = " | ".join(self.bible_regles) if self.bible_regles else "Mémoire partiellement effacée suite à une rétrogradation."
      meilleure = max(self.skills.items(), key=lambda x: x[1]["niv"])
      if meilleure[1]["niv"] > 1:
        meilleure[1]["niv"] -= 1
        meilleure[1]["xp"] = 0
      self.derniere_action = f"⏪ RÉTROGRADATION Niv.{self.niveau} (+100 XP, oubli d'acquis)"
      self.sauvegarder_memoire()
      return True


  def gerer_finance(self):
    if self.pari_actif and self.prix_btc > 0:
      p = self.pari_actif
      gagne = (p["sens"] == "HAUSSE" and self.prix_btc > p["prix_depart"]) or (p["sens"] == "BAISSE" and self.prix_btc < p["prix_depart"])
      if gagne and self.reserve_banque >= p["mise"]:
        self.solde_usd += p["mise"] * 1.9
        self.reserve_banque -= p["mise"] * 0.9
        self.derniere_action = f"🔮 PARI GAGNÉ (+{p['mise']*0.9:.0f}$)"
      else:
        self.reserve_banque += p["mise"]
        self.derniere_action = "🔮 PARI PERDU (banque renflouée)"
      self.pari_actif = None
    if self.epargne_usd > 0:
      interet = round(self.epargne_usd * 0.0002, 4)
      if self.reserve_banque >= interet + 100:
        self.epargne_usd += interet
        self.reserve_banque -= interet
    if self.dette_usd > 0:
      interet_dette = round(self.dette_usd * 0.0005, 4)
      self.dette_usd += interet_dette
      self.reserve_banque += interet_dette
      if self.dette_usd > (self.solde_btc * self.prix_btc) * 0.8:
        self.solde_btc, self.dette_usd = 0.0, 0.0
        self.derniere_action = "🚨 LIQUIDATION BANCAIRE"
      if self.sante > 0 and self.prix_btc > 0:
        seuil_achat = 28 if self.personnalite < -20 else (38 if self.personnalite > 20 else 32)
        taille_mise = 0.25 if self.personnalite < -20 else (0.40 if self.personnalite > 20 else 0.30)
        objectif_gain = 1.035 if self.connaissances >= 50 else 1.05

        if self.rsi_btc < seuil_achat and self.solde_usd >= 50 and self.solde_btc == 0:
          mise = self.solde_usd * taille_mise
          self.solde_btc = mise / self.prix_btc
          self.prix_achat_btc = self.prix_btc
          self.solde_usd -= mise
          style = "audacieux" if self.personnalite > 20 else ("prudent" if self.personnalite < -20 else "équilibré")
          self.derniere_action = f"📈 Achat {style} ({mise:.0f}$) à {self.prix_btc:,.0f}$ (RSI {self.rsi_btc:.1f} < {seuil_achat})"

        elif self.solde_btc > 0 and self.prix_btc >= self.prix_achat_btc * objectif_gain:
          gain_usd = self.solde_btc * self.prix_btc
          profit = gain_usd - (self.solde_btc * self.prix_achat_btc)
          self.solde_usd += gain_usd
          self.solde_btc = 0.0
          self.derniere_action = f"💰 Profit sécurisé : +{profit:.2f}$ sur BTC !"
          
      
        
    self.sauvegarder_memoire()
        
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
      sl_spot = -2.0 if self.skills["risque"]["niv"] >= 2 else -2.5
      if var_spot >= 4.0 or var_spot <= sl_spot:
        self.executer_ordre("vendre")
    info_lev = f"Levier actif: {self.position_levier['type']} x{self.position_levier['levier']}." if self.position_levier else f"Aucun levier actif (Max: x{self.levier_max()})."
    cursus = calculer_cursus(self.niveau, self.trades_gagnes, self.trades_totaux)
    bloc_mentor = f" INFO DU MENTOR (À VÉRIFIER AVEC LE MARCHÉ RÉEL) : '{self.info_mentor}'." if self.info_mentor else ""
    urgence = "URGENCE FAMINE (Satiété <= 20%) : cherche activement une opportunité d'entrée cohérente avec la tendance pour te nourrir !" if self.satiete <= 20 else ""
    strat = OUVERTURES_ECHECS.get(self.ouverture_active, OUVERTURES_ECHECS["carokann"])
    arch = ARCHETYPES_BITOU.get(self.archetype, ARCHETYPES_BITOU["audacieux"])
      
    prompt = (
        f"Tu es BITOU (Niv.{self.niveau}, Santé:{self.sante}%, Satiété:{self.satiete}%). {urgence} "
        f"STRATÉGIE ÉCHECS ACTIVE ({strat['nom']}) : {strat['style']} "
        f"MARCHÉ : {info_marche}. SCOLARITÉ : {cursus['etape']} ({cursus['moyenne']}/20). "
        f"RÈGLE : {self.regles_apprises}. Portefeuille : {self.solde_usd:.2f}$ cash, {self.solde_btc:.6f} BTC. {info_lev}.{bloc_mentor} "
        "Réponds en JSON valide avec 4 clés : 'pensee' (1 phrase sérieuse inspirée de ta stratégie d'échecs), 'action' (acheter, vendre, attendre, ouvrir_long, ouvrir_short, fermer_levier), 'nouvelle_regle' (UNIQUEMENT une vraie règle de trading/échecs sérieuse si pertinente, sinon laisser vide ''), et 'verdict_mentor' ('VRAI', 'FAUX' ou 'AUCUN')."
    )
      
    
      
    for mod in ["gemini-3.5-flash-lite", "gemini-3-flash-preview"]:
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
          self.enregistrer_lecon(dec["nouvelle_regle"])
                    
        verdict = dec.get("verdict_mentor", "AUCUN").upper().strip()
        coef = 0.5 if (self.info_mentor and verdict == "FAUX") else 1.0
        succes = self.executer_ordre(dec.get("action", "attendre").lower().strip(), coef_recompense=coef)
        if self.info_mentor:
          if verdict == "VRAI":
            self.xp += 15
            self.bilan_mentor = "✅ Info VRAIE vérifiée : +15 XP bonus !"
          elif verdict == "FAUX":
            if succes:
              self.bilan_mentor = "⚠️ Info FAUSSE, mais trade gagné : récompenses réduites (50%)."
            else:
              self.xp = max(0, self.xp - 15)
              self.bilan_mentor = "❌ Info FAUSSE : -15 XP de pénalité !"
          self.info_mentor = ""
        if self.satiete > 0:
          self.xp += max(1, int(5 * coef))
        while self.xp >= 100:
          self.niveau, self.xp = self.niveau + 1, self.xp - 100
        heure = time.strftime("%H:%M")
        self.journal_actions.insert(0, f"[{heure}] {self.derniere_action}")
        self.journal_actions = self.journal_actions[:8]
        tot_actuel = self.solde_usd + (self.solde_btc * self.prix_btc) + (max(0.0, self.position_levier["marge"] + self.calculer_pnl_levier()) if self.position_levier else 0.0)
        self.courbe_capital.append(round(tot_actuel, 2))
        if len(self.courbe_capital) > 25:
          self.courbe_capital.pop(0)
        self.gerer_finance()
            
        
            
      
        
            
        self.sauvegarder_memoire()
        break
      except Exception as e:
        self.pensee = f"Pause réflexion ({type(e).__name__}: {e})"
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
          self.pensee = "⏳ Analyse du marché en cours..."
          self.reflechir(self.lire_marche())
        except Exception as e:
          self.pensee = f"Erreur cycle : {e}"
        finally:
          self.verrou.release()
          

bitou = Bitou()


def boucle_autonome():
  while True:
    bitou.executer_cycle_si_pret()
    time.sleep(60)


threading.Thread(target=boucle_autonome, daemon=True).start()
            
@app.route("/icon.png")
def icon_png():
  import struct, zlib
  w = h = 192
  raw = b"".join(b"\x00" + (b"\xf9\x73\x16\xff" if (x - 96) ** 2 + (y - 96) ** 2 < 4200 else b"\x0b\x0e\x14\xff") for y in range(h) for x in range(w))
  chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
  png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
  return png, 200, {"Content-Type": "image/png"}


@app.route("/sw.js")
def sw():
  return "self.addEventListener('fetch', e => {});", 200, {"Content-Type": "application/javascript"}


@app.route("/manifest.json")
def manifest():
  return {
      "name": "Bitou - Trader de Poche",
      "short_name": "Bitou",
      "start_url": "/",
      "display": "standalone",
      "background_color": "#0b0e14",
      "theme_color": "#0b0e14",
      "icons": [
          {"src": "/icon.png", "sizes": "192x192", "type": "image/png"},
          
      ],
  }
    
    
@app.route("/ping")
def ping():
  bitou.executer_cycle_si_pret()
  return "OK", 200


@app.route("/mentor", methods=["POST"])
def envoyer_mentor():
  msg = request.form.get("info_mentor", "").strip()
  if msg:
    ok = bitou.enseigner_mentor(msg)
    heure = time.strftime("%H:%M")
    statut = "✅" if ok else "⛔"
    bitou.journal_actions.insert(0, f"[{heure}] Mentor {statut} : {bitou.bilan_mentor}")
    bitou.journal_actions = bitou.journal_actions[:20]
      
  return redirect("/?tab=mentor")
@app.route("/histoire/<choix>", methods=["POST"])
def route_histoire(choix):
  scene = bitou.scene_actuelle
  c = scene["choix_a"] if choix == "a" else scene["choix_b"]
  bitou.personnalite = max(-100, min(100, bitou.personnalite + c["perso"]))
  bitou.sante = max(0, min(100, bitou.sante + c["sante"]))
  bitou.satiete = max(0, min(100, bitou.satiete + c["satiete"]))
  bitou.xp = min(100, bitou.xp + c["xp"])
  bitou.connaissances = min(100, bitou.connaissances + (5 if choix == "b" else 2))

  bitou.solde_usd = max(0.0, bitou.solde_usd + c["usd"])
  bitou.dernier_choix_histoire = c["reponse"]
  heure = time.strftime("%H:%M")
  bitou.journal_actions.insert(0, f"[{heure}] 🏠 {c['reponse']}")
  bitou.journal_actions = bitou.journal_actions[:20]
  bitou.scene_actuelle = tirer_scene_aleatoire(scene["id"])
  bitou.sauvegarder_memoire()
  return redirect("/?tab=campement")
      

@app.route("/etudier/<code>", methods=["POST"])
def route_etudier(code):
  bitou.etudier_theme(code)
  return redirect("/?tab=cursus")
@app.route("/retrograder", methods=["POST"])
def route_retrograder():
  bitou.retrograder_niveau()
  return redirect("/?tab=cursus")
@app.route("/strategie/<code>", methods=["POST"])
def route_strategie(code):
  bitou.etudier_ouverture(code)
  return redirect("/?tab=cursus")
@app.route("/vie/valider_edt", methods=["POST"])
def route_valider_edt():
    bitou.vie.enregistrer_edt(bitou, request.form)
    bitou.sauvegarder_memoire()
    return redirect("/?tab=vie")
    
@app.route("/vie/<action>", methods=["POST"])
@app.route("/vie/<action>/<param>", methods=["POST"])
def route_vie_bitou(action, param=""):
    p = param or request.form.get("param", "")
    bitou.vie.executer_action(bitou, action, p)
    bitou.sauvegarder_memoire()
    
    if action in ("prendre_rdv", "honorer_rdv", "choix_aac", "rouler_aac", "choix_vie"):
        onglet = "accueil"
    elif action in ("amour", "resoudre_imprevu"):
        onglet = "caractere"
    else:
        onglet = "vie"
    return redirect(f"/?tab={onglet}")

    
@app.route("/detente/<lieu>", methods=["POST"])
def route_detente(lieu):
  if lieu in LIEUX_DETENTE:
    l = LIEUX_DETENTE[lieu]
    if bitou.solde_usd >= l["cout"]:
      bitou.solde_usd -= l["cout"]
      bitou.satiete = min(100, bitou.satiete + l["sat"])
      bitou.sante = min(100, bitou.sante + l["sante"])
      bitou.xp += l["xp"]
      while bitou.xp >= 100:
        bitou.niveau, bitou.xp = bitou.niveau + 1, bitou.xp - 100
      bitou.chronique_vie.insert(0, l["recit"])
      bitou.derniere_action = f"🍸 SORTIE : {l['nom']} (+{l['xp']} XP)"
      bitou.sauvegarder_memoire()
  return redirect("/?tab=ville")


@app.route("/acheter_bien/<cb>", methods=["POST"])
def route_bien(cb):
  if cb in BIENS_VIE and cb not in bitou.biens_acquis:
    b = BIENS_VIE[cb]
    if bitou.niveau >= b["niv_req"] and bitou.solde_usd >= b["cout"]:
      bitou.solde_usd -= b["cout"]
      bitou.biens_acquis.append(cb)
      bitou.chronique_vie.insert(0, b["recit"])
      bitou.derniere_action = f"🏡 ACQUIS : {b['nom']}"
      bitou.sauvegarder_memoire()
  return redirect("/?tab=ville")


@app.route("/acheter_livre/<cl>", methods=["POST"])
def route_livre(cl):
  if cl in LIVRES_BIBLIO and cl not in bitou.livres_acquis:
    lv = LIVRES_BIBLIO[cl]
    if bitou.solde_usd >= lv["cout"]:
      bitou.solde_usd -= lv["cout"]
      bitou.livres_acquis.append(cl)
      bitou.enregistrer_lecon(f"Livre [{lv['nom']}] : {lv['regle']}")
      bitou.chronique_vie.insert(0, f"📖 Bitou achète et étudie {lv['nom']}.")
      bitou.sauvegarder_memoire()
  return redirect("/?tab=savoir")


@app.route("/banque/<op>", methods=["POST"])
def route_banque(op):
  if op == "deposer" and bitou.solde_usd >= 50:
    bitou.solde_usd -= 50
    bitou.epargne_usd += 50
  elif op == "retirer" and bitou.epargne_usd > 0:
    bitou.solde_usd += bitou.epargne_usd
    bitou.epargne_usd = 0.0
  elif op == "emprunter" and bitou.niveau >= 4:
    if bitou.dette_usd + 50 <= (bitou.solde_btc * bitou.prix_btc) * 0.5:
      bitou.dette_usd += 50
      bitou.solde_usd += 50
  elif op == "rembourser" and bitou.dette_usd > 0 and bitou.solde_usd > 0:
    paye = min(bitou.solde_usd, bitou.dette_usd)
    bitou.solde_usd -= paye
    bitou.dette_usd -= paye
  bitou.sauvegarder_memoire()
  return redirect("/?tab=finance")


@app.route("/parier/<sens>", methods=["POST"])
def route_parier(sens):
  if bitou.niveau >= 4 and not bitou.pari_actif and bitou.solde_usd >= 50 and sens in ("HAUSSE", "BAISSE"):
    bitou.solde_usd -= 50
    bitou.pari_actif = {"sens": sens, "prix_depart": bitou.prix_btc, "mise": 50}
    bitou.derniere_action = f"🔮 PARI 50$ : BTC {sens}"
    bitou.sauvegarder_memoire()
  return redirect("/?tab=finance")


@app.route("/se_refaire/<mode>", methods=["POST"])
def route_se_refaire(mode):
  cap = bitou.solde_usd + (bitou.solde_btc * bitou.prix_btc) + bitou.epargne_usd
  if mode == "boulot" and cap < 50 and bitou.satiete >= 15:
    bitou.satiete -= 10
    bitou.solde_usd += 25
    bitou.chronique_vie.insert(0, "🛠️ Petit boulot au bistrot : +25 $ gagnés.")
  elif mode == "bourse" and bitou.xp >= 20:
    bitou.xp -= 20
    bitou.solde_usd += 35
    bitou.chronique_vie.insert(0, "🎓 Bourse d'études obtenue : +35 $.")
  elif mode == "faillite" and cap < 10:
    bitou.solde_usd, bitou.solde_btc, bitou.epargne_usd, bitou.dette_usd = 800.0, 0.0, 0.0, 0.0
    bitou.niveau, bitou.xp, bitou.biens_acquis = 1, 0, []
    reste = max(1, int(len(bitou.bible_regles) * 0.2))
    bitou.bible_regles = bitou.bible_regles[-reste:] if bitou.bible_regles else []
    bitou.regles_apprises = " | ".join(bitou.bible_regles) if bitou.bible_regles else "Mémoire réinitialisée (Novice)."
    bitou.chronique_vie.insert(0, "💥 FAILLITE PERSONNELLE : 80% de mémoire oubliée, retour Novice avec 800 $.")
  bitou.sauvegarder_memoire()
  return redirect("/?tab=ville")
@app.route("/archetype/<code>", methods=["POST"])
def route_archetype(code):
  if code in ARCHETYPES_BITOU:
    bitou.archetype = code
    bitou.derniere_action = f"🎭 TEMPÉRAMENT : {ARCHETYPES_BITOU[code]['nom']}"
    bitou.sauvegarder_memoire()
  return redirect("/?tab=camp")
    
@app.route("/commander_analyse/<niveau>", methods=["POST"])
def route_analyse_pro(niveau):
  tarifs = {
      "flash": (25, "Flash Technique Court Terme (zones d'entrée/sortie et RSI)"),
      "plan": (60, "Plan de Bataille Stratégique (3 scénarios haussier/baissier/neutre + levier)"),
      "macro": (120, "Audit Global Multi-Marchés (corrélation BTC, ETH, Or, Nasdaq)"),
  }
  if niveau in tarifs:
    cout, titre = tarifs[niveau]
    if bitou.solde_usd >= cout and (niveau != "macro" or bitou.niveau >= 4):
      bitou.solde_usd -= cout
      bitou.reserve_banque += cout
      prompt_pro = (
          f"Tu es BITOU (Niv.{bitou.niveau}, Archétype {bitou.archetype}). Le joueur vient de te payer {cout}$ pour : {titre}. "
          f"Prix BTC actuel : {bitou.prix_btc:.0f}$. Tes règles apprises : {bitou.regles_apprises}. "
          "Rédige une analyse financière claire, structurée en 4 lignes maximum avec des niveaux précis et un conseil de gestion du risque."
      )
      bitou.derniere_analyse_pro = demander_ia(prompt_pro) or f"Analyse {titre} : BTC à {bitou.prix_btc:.0f}$, privilégie la gestion du risque."
      bitou.derniere_action = f"🔍 ANALYSE VENDUE (+{cout}$ coffre banque)"
      bitou.sauvegarder_memoire()
  return redirect("/?tab=analyse")
    
def route_archetype(code):
  if code in ARCHETYPES_BITOU:
    bitou.archetype = code
    bitou.derniere_action = f"🎭 TEMPÉRAMENT : {ARCHETYPES_BITOU[code]['nom']}"
    bitou.sauvegarder_memoire()
  return redirect("/?tab=ville")
      

    
@app.route("/")
def accueil():
  bitou.executer_cycle_si_pret()
  tab_actif = request.args.get("tab") or request.args.get("tab_actif") or "accueil"
  html_scene_3d = generer_html_scene_3d()


  cursus = calculer_cursus(bitou.niveau, bitou.trades_gagnes, bitou.trades_totaux)
  val_btc = bitou.solde_btc * bitou.prix_btc
  pnl_l = bitou.calculer_pnl_levier()
  val_lev = max(0.0, bitou.position_levier["marge"] + pnl_l) if bitou.position_levier else 0.0
  tot = bitou.solde_usd + val_btc + val_lev
  pnl = tot - 1000.0
  c_pnl = "#4ade80" if pnl >= 0 else "#f87171"
  alerte_txt = "🚨 DANGER DE MORT" if (bitou.sante <= 30 or bitou.satiete == 0) else ("⚠️ FAMINE PROCHE" if bitou.satiete <= 25 else "🛡️ VIGILANCE MAXIMALE")
  c_al = "#ef4444" if (bitou.sante <= 30 or bitou.satiete == 0) else ("#f97316" if bitou.satiete <= 25 else "#22c55e")
  html_lev = f"<div style='margin-top:10px; padding:8px 12px; background:#fbbf2415; border:1px solid #fbbf2444; border-radius:10px; color:#fbbf24; font-size:0.85em;'>⚡ <b>Levier :</b> {bitou.position_levier['type']} x{bitou.position_levier['levier']} ({pnl_l:+.2f} $)</div>" if bitou.position_levier else ""

  pts = bitou.courbe_capital if len(bitou.courbe_capital) > 1 else [1000.0, tot]
  mn, mx = min(pts), max(pts)
  span = (mx - mn) if mx != mn else 1.0
  coords_list = [(int(i * (440 / max(1, len(pts) - 1))), int(65 - ((v - mn) / span) * 50)) for i, v in enumerate(pts)]
  coords = " ".join(f"{x},{y}" for x, y in coords_list)
  area = f"0,75 {coords} 440,75"
  lx, ly = coords_list[-1]
  lignes_j = "".join(f"<div style='padding:6px 0; border-bottom:1px solid #ffffff0d; display:flex; gap:8px;'><span style='color:{c_pnl};'>•</span><span>{a}</span></div>" for a in bitou.journal_actions) or "<div style='color:#64748b;'>En attente du 1er cycle...</div>"
  cartes_echecs = ""
  for k, o in OUVERTURES_ECHECS.items():
    debloquee = k in bitou.ouvertures_debloquees
    active = bitou.ouverture_active == k
    if active:
      btn = "<span class='badge badge-green'>✅ ACTIVE</span>"
    elif debloquee:
      btn = f"<form action='/strategie/{k}' method='post'><button type='submit' style='padding:6px 10px; font-size:11px; background:#3b82f6; color:white;'>Activer</button></form>"
    else:
      dis = "" if bitou.xp >= o["cout"] else "disabled"
      btn = f"<form action='/strategie/{k}' method='post'><button type='submit' {dis} style='padding:6px 10px; font-size:11px;'>Étudier ({o['cout']} XP)</button></form>"
    bc = "#4ade80" if active else "rgba(255,255,255,0.08)"
    cartes_echecs += f"<div class='card' style='display:flex; justify-content:space-between; align-items:center; padding:12px; border-color:{bc};'><div><div style='font-weight:700; font-size:13px;'>{o['nom']}</div><div style='font-size:11px; color:#94a3b8; margin-top:2px;'>{o['style'][:68]}...</div></div>{btn}</div>"
      
        
  cartes_skills = ""
  for code, meta in THEMES_ETUDE.items():
    sk = bitou.skills[code]
    req = bitou.xp_requis_skill(code)
    pct = 100 if sk["niv"] >= 3 else int((sk["xp"] / req) * 100)
    dis = "" if (bitou.xp >= 10 and sk["niv"] < 3) else "disabled style='opacity:0.4;'"
    lbl = "MAX" if sk["niv"] >= 3 else f"Étudier (+{int(10/req*100)}% • -10 XP)"
    cartes_skills += f"""
    <div class="mini" style="margin-bottom:10px;">
      <div style="display:flex; justify-content:space-between; font-size:0.85em;"><b>{meta['nom']}</b><span style="color:#fb923c;">Niv.{sk['niv']}/3 ({pct}%)</span></div>
      <div style="font-size:0.75em; color:#94a3b8; margin:3px 0;">{meta['desc']}</div>
      <div class="bar-bg"><div class="bar-fill" style="width:{pct}%; background:#38bdf8;"></div></div>
      <form method="POST" action="/etudier/{code}" style="margin-top:8px; text-align:right;">
        <button type="submit" {dis} style="background:#0284c7; color:#fff; border:none; padding:6px 12px; border-radius:8px; font-weight:700; font-size:0.78em; cursor:pointer;">{lbl}</button>
      </form>
    </div>"""
    age_bitou = bitou.vie.calculer_age(bitou)
      
    bitou.age = age_bitou
    bitou.vie.verifier_nouveau_jour(bitou)
    ag = bitou.vie.etat_agenda(bitou)
    v = bitou.vie
      
    majeur = age_bitou >= 18
      
    cap_tot = bitou.solde_usd + (bitou.solde_btc * bitou.prix_btc) + bitou.epargne_usd
    if majeur or cap_tot >= 1500:
      if "Maman" in bitou.scene_actuelle.get(
          "texte", ""
      ) or "Papa" in bitou.scene_actuelle.get("texte", ""):
        bitou.scene_actuelle = {
            "personnage": "🏢 Vie d'Adulte Indépendant",
            "texte": (
                "« Nouveau cap franchi ! Tu gères désormais ton chez-toi, tes"
                " factures et tes projets en toute autonomie. »"
            ),
            "choix_a": ("💼 Développer mon réseau", "soc", 8),
            "choix_b": ("📊 Approfondir mes analyses", "savoir", 4),
        }
          
    if cap_tot >= 5000:
      lieu_titre = "🏙️ PENTHOUSE & SALLE DE MARCHÉ"
      lieu_desc = "Bitou gère son empire depuis son penthouse panoramique."
      lieu_color = "#fbbf24"
    elif cap_tot >= 1500:
      lieu_titre = "🏢 STUDIO INDÉPENDANT"
      lieu_desc = "Bitou a quitté le nid familial et vit de ses propres analyses."
      lieu_color = "#38bdf8"
    else:
      lieu_titre = "🛏️ CHAMBRE CHEZ LES PARENTS"
      lieu_desc = "Bitou découvre la vie et les marchés depuis sa chambre d'ado."
      lieu_color = "#818cf8"
        
    cartes_detente = "".join(
        f"<div class='card' style='display:flex;justify-content:space-between;align-items:center;padding:10px;'><div><b>{l['nom']}</b><div style='font-size:11px;color:#94a3b8;'>+{l['sat']}% Satiété • +{l['sante']}% Santé • +{l['xp']} XP</div></div><form action='/detente/{k}' method='post'><button type='submit' {'disabled' if bitou.solde_usd < l['cout'] else ''} style='padding:6px 10px;font-size:11px;'>{l['cout']} $</button></form></div>"
        for k, l in LIEUX_DETENTE.items()
    )
    cartes_biens = "".join(
        f"<div class='card' style='display:flex;justify-content:space-between;align-items:center;padding:10px;'><div><b>{b['nom']}</b><div style='font-size:11px;color:#94a3b8;'>{b['bonus']} (Niv.{b['niv_req']}+)</div></div>"
        + ("<span class='badge badge-green'>ACQUIS</span>" if k in bitou.biens_acquis else f"<form action='/acheter_bien/{k}' method='post'><button type='submit' {'disabled' if (bitou.niveau < b['niv_req'] or bitou.solde_usd < b['cout']) else ''} style='padding:6px 10px;font-size:11px;'>{b['cout']} $</button></form>")
        + "</div>"
        for k, b in BIENS_VIE.items()
    )
    cartes_livres = "".join(
        f"<div class='card' style='display:flex;justify-content:space-between;align-items:center;padding:10px;'><div><b>{lv['nom']}</b><div style='font-size:11px;color:#94a3b8;'>{lv['regle']}</div></div>"
        + ("<span class='badge badge-green'>LU</span>" if k in bitou.livres_acquis else f"<form action='/acheter_livre/{k}' method='post'><button type='submit' {'disabled' if bitou.solde_usd < lv['cout'] else ''} style='padding:6px 10px;font-size:11px;'>{lv['cout']} $</button></form>")
        + "</div>"
        for k, lv in LIVRES_BIBLIO.items()
    )
    lignes_chronique = "".join(f"<div style='padding:6px 0;border-bottom:1px solid rgba(255,255,255,0.06);font-size:12px;'>{c}</div>" for c in bitou.chronique_vie[:8])
    cartes_archetypes = ""
    for k, a in ARCHETYPES_BITOU.items():
      bc_a = "#fb923c" if bitou.archetype == k else "rgba(255,255,255,0.08)"
      btn_a = "<span class='badge badge-green'>ACTIF</span>" if bitou.archetype == k else f"<form action='/archetype/{k}' method='post'><button type='submit' style='padding:6px 10px;font-size:11px;'>Choisir</button></form>"
      cartes_archetypes += f"<div class='card' style='display:flex;justify-content:space-between;align-items:center;padding:10px;border-color:{bc_a};'><div><b>{a['nom']}</b><div style='font-size:11px;color:#94a3b8;'>{a['desc']}</div></div>{btn_a}</div>"
      
  return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Bitou Trading</title>
    <link rel="manifest" href="/manifest.json">
  <meta name="theme-color" content="#0b0e14">
  <meta name="mobile-web-app-capable" content="yes">
  
  <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
        body {{ background: #090d16; color: #f8fafc; padding-top: 64px; padding-bottom: 30px; max-width: 520px; margin: 0 auto; }}
        .hud {{ position: fixed; top: 0; left: 0; right: 0; max-width: 520px; margin: 0 auto; height: 56px; background: rgba(15, 23, 42, 0.92); backdrop-filter: blur(12px); border-bottom: 1px solid rgba(255,255,255,0.08); display: flex; align-items: center; justify-content: space-between; padding: 0 12px; z-index: 1000; gap: 8px; }}
        .hud-stats {{ display: flex; gap: 10px; font-size: 12px; font-weight: 700; align-items: center; }}
        .hud-pill {{ background: rgba(30, 41, 59, 0.9); padding: 5px 9px; border-radius: 999px; border: 1px solid rgba(255,255,255,0.08); white-space: nowrap; }}
        .hud-select {{ background: linear-gradient(135deg, #2563eb, #1d4ed8); color: #fff; border: none; border-radius: 10px; padding: 8px 10px; font-weight: 700; font-size: 12px; cursor: pointer; }}
        .container {{ padding: 12px; }}
        .card {{ background: linear-gradient(180deg, rgba(30, 41, 59, 0.75), rgba(15, 23, 42, 0.9)); border: 1px solid rgba(255,255,255,0.08); border-radius: 16px; padding: 14px; margin-bottom: 12px; box-shadow: 0 8px 20px rgba(0,0,0,0.25); }}
        .label {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em; color: #94a3b8; font-weight: 700; margin-bottom: 8px; }}
        button {{ background: #3b82f6; color: white; border: none; border-radius: 10px; padding: 9px 14px; font-weight: 700; cursor: pointer; transition: transform 0.1s, opacity 0.2s; }}
        button:active {{ transform: scale(0.97); }}
        button:disabled {{ opacity: 0.4; cursor: not-allowed; }}
        input, textarea {{ width: 100%; background: #0f172a; border: 1px solid rgba(255,255,255,0.12); color: #f8fafc; padding: 10px 12px; border-radius: 10px; font-size: 13px; }}
        .tab {{ display: none; animation: fadeIn 0.2s ease; }}
        .tab.active {{ display: block; }}
        @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
        .badge {{ font-size: 10px; font-weight: 800; padding: 3px 8px; border-radius: 999px; }}
        .badge-green {{ background: rgba(34, 197, 94, 0.15); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.3); }}
        .bar-bg {{ height: 8px; background: #1e293b; border-radius: 999px; overflow: hidden; margin-top: 4px; }}
        .bar-fill {{ height: 100%; border-radius: 999px; transition: width 0.3s; }}
    </style>
    </head>
  <body>
    <div class="hud">
        <div class="hud-stats">
            <span class="hud-pill" style="color:#fbbf24;">Niv.{bitou.niveau} ({age_bitou}a)</span>
            <span class="hud-pill" style="color:#4ade80;">💵 {bitou.solde_usd:.0f}$</span>
            <span class="hud-pill" style="color:#38bdf8;">⚡ {bitou.xp}%</span>
        </div>
                <select class="hud-select" onchange="showTab(this.value)">
            <option value="accueil" {'selected' if tab_actif=='accueil' else ''}>🏠 Maison & 3D</option>
            <option value="vie" {'selected' if tab_actif=='vie' else ''}>🧑 Vie & Humeur</option>
            <option value="trading_ia" {'selected' if tab_actif in ('mentor','cursus','analyse','savoir') else ''}>📈 Trading & IA</option>
            <option value="finance_shop" {'selected' if tab_actif in ('finance','ville','shopping') else ''}>💰 Finance & Shopping</option>
            <option value="sante_dynastie" {'selected' if tab_actif in ('sante','dynastie') else ''}>🩺 Santé & Dynastie</option>
        </select>
        
    </div>
    <div class="container">
    {html_scene_3d}
    
            <div id="subnav" style="display:flex; gap:6px; flex-wrap:wrap; margin-bottom:12px;"></div>
            
    
        <div id="tab-accueil" class="tab active">
        
      <div class="card">
        <div style="font-size:0.8em; color:#94a3b8;">Portefeuille Total</div>
        <div style="display:flex; align-items:center; gap:10px; margin:4px 0 12px;">
          <span style="font-size:1.9em; font-weight:800;">{tot:,.2f} $</span>
          <span style="background:{c_pnl}22; color:{c_pnl}; border:1px solid {c_pnl}55; padding:3px 10px; border-radius:99px; font-size:0.85em; font-weight:700;">{pnl:+.2f} $</span>
        </div>
        <div class="grid2" style="font-size:0.85em;">
          <div class="mini"><div style="color:#94a3b8;">💵 Cash</div><div style="font-weight:700;">{bitou.solde_usd:,.2f} $</div></div>
          <div class="mini"><div style="color:#94a3b8;">₿ Bitcoin</div><div style="font-weight:700;">{bitou.solde_btc:.5f} BTC</div></div>
        </div>
        {html_lev}
      </div>

      <div class="card">
        <div style="font-size:0.92em; line-height:1.45;">« {bitou.pensee} »</div>
        <div style="margin-top:10px; background:rgba(168,85,247,0.12); border:1px solid rgba(168,85,247,0.3); padding:10px; border-radius:12px; font-size:0.8em; color:#d8b4fe;">📖 <b>Bible :</b> {bitou.regles_apprises}</div>
      </div>
    
        <div class="card" style="padding: 12px 15px;">
            <div style="display:grid; grid-template-columns: 1fr 1fr 1fr; gap:10px;">
                <div>
                    <div style="display:flex; justify-content:space-between; font-size:11px; font-weight:800; color:#f87171;">
                        <span>❤️ Santé</span><span>{bitou.sante}%</span>
                    </div>
                    <div class="bar-bg"><div class="bar-fill" style="width:{bitou.sante}%; background:linear-gradient(90deg, #ef4444, #f87171);"></div></div>
                </div>
                <div>
                    <div style="display:flex; justify-content:space-between; font-size:11px; font-weight:800; color:#fb923c;">
                        <span>🍗 Satiété</span><span>{bitou.satiete}%</span>
                    </div>
                    <div class="bar-bg"><div class="bar-fill" style="width:{bitou.satiete}%; background:linear-gradient(90deg, #f97316, #fbbf24);"></div></div>
                </div>
                <div>
                    <div style="display:flex; justify-content:space-between; font-size:11px; font-weight:800; color:#38bdf8;">
                        <span>⚡ XP</span><span>{bitou.xp}%</span>
                    </div>
                    <div class="bar-bg"><div class="bar-fill" style="width:{bitou.xp}%; background:linear-gradient(90deg, #0284c7, #38bdf8);"></div></div>
                </div>
            </div>
        </div>
        <div class="card" style="border-color:rgba(167,139,250,0.4);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <span style="font-size:0.78em; font-weight:800; color:#a78bfa; text-transform:uppercase;">{lieu_titre}</span>
                <span class="hud-pill" style="color:{profil_personnalite(bitou.personnalite)['badge_color']};">{profil_personnalite(bitou.personnalite, bitou.connaissances)['titre']} ({bitou.personnalite:+d})</span>
            </div>
            <div style="display:flex; justify-content:space-between; font-size:10px; color:#94a3b8; margin-bottom:3px;">
                <span>🎧 Introverti (-100)</span><span>⚖️ Équilibré</span><span>🥂 Extraverti (+100)</span>
            </div>
            <div class="bar-bg" style="margin-bottom:10px;"><div class="bar-fill" style="width:{int((bitou.personnalite + 100) / 2)}%; background:linear-gradient(90deg, #38bdf8, #a78bfa, #fbbf24);"></div></div>
                        <div style="display:flex; justify-content:space-between; font-size:10px; color:#38bdf8; margin-bottom:3px;">
                <span>📚 Connaissances & Érudition</span><span>{bitou.connaissances}%</span>
            </div>
            <div class="bar-bg" style="margin-bottom:10px;"><div class="bar-fill" style="width:{bitou.connaissances}%; background:linear-gradient(90deg, #0284c7, #38bdf8);"></div></div>
            
            <div style="background:rgba(15,23,42,0.55); padding:10px; border-radius:12px; border:1px solid rgba(255,255,255,0.08); margin-bottom:10px;">
                <div style="font-size:0.78em; font-weight:800; color:#fbbf24; margin-bottom:4px;">{bitou.scene_actuelle['personnage']}</div>
                <div style="font-size:0.86em; line-height:1.4; color:#f1f5f9;">{bitou.scene_actuelle['texte']}</div>
            </div>
            <div class="grid2">
                <form method="POST" action="/histoire/a"><button type="submit" style="font-size:0.78em; padding:10px 8px; background:linear-gradient(135deg, #f59e0b, #d97706);">{bitou.scene_actuelle['choix_a']['label']}</button></form>
                <form method="POST" action="/histoire/b"><button type="submit" style="font-size:0.78em; padding:10px 8px; background:linear-gradient(135deg, #0284c7, #0369a1);">{bitou.scene_actuelle['choix_b']['label']}</button></form>
            </div>
            <div style="font-size:0.76em; color:#94a3b8; margin-top:8px; font-style:italic;">💬 {bitou.dernier_choix_histoire}</div>
        
       <div style="background:#1e293b; border:1px solid #334155; border-radius:14px; padding:16px; margin-top:16px; color:#f8fafc;">
  <h3 style="margin:0 0 8px 0; color:#38bdf8;">📅 AGENDA & VIE QUOTIDIENNE</h3>
  <p style="margin:0 0 10px 0; font-size:14px; color:#cbd5e1;"><b>{ag['phase']}</b> • Multiplicateur apprentissage : <b>x{ag['multi_apprentissage']}</b> • Réputation : <b>{v.reputation}/100</b> • Culture : <b>{v.culture}/100</b></p>
  <div style="background:#0f172a; padding:10px; border-radius:8px; margin-bottom:12px; font-size:13px; color:#fbbf24;">💬 {v.dernier_message}</div>

  {f'''<div style="background:#7f1d1d; border:1px solid #ef4444; padding:12px; border-radius:10px; margin-bottom:12px;">
    <b>{v.imprevu_actif['titre']}</b> — {v.imprevu_actif['desc']}<br><br>
    {''.join([f'<form method="POST" action="/vie/resoudre_imprevu" style="display:inline;margin-right:8px;"><input type="hidden" name="param" value="{val}"><button type="submit" style="background:#ef4444;color:white;border:none;padding:6px 12px;border-radius:6px;cursor:pointer;">{lbl}</button></form>' for lbl, val in v.imprevu_actif['choix']])}
  </div>''' if v.imprevu_actif else ''}

  {f'''<div style="background:#422006; border:1px solid #f59e0b; padding:10px; border-radius:10px; margin-bottom:12px;">
    🦷 <b>RDV {v.sante_rdv['type'].upper()} :</b> Boule au ventre (-30% concentration) !
    <form method="POST" action="/vie/aller_rdv_sante" style="display:inline;margin-left:8px;"><button type="submit" style="background:#f59e0b;color:black;border:none;padding:5px 10px;border-radius:6px;cursor:pointer;font-weight:bold;">Y aller maintenant</button></form>
  </div>''' if v.sante_rdv else ''}

  <div style="margin-bottom:12px;">
    <b>🎭 Choix de vie du jour ({ag['choix_restants']}/3 restants) :</b><br>
    <form method="POST" action="/vie/choix_vie" style="display:inline;"><input type="hidden" name="param" value="famille"><button type="submit" style="margin:4px 4px 0 0;padding:6px 10px;border-radius:6px;border:none;background:#3b82f6;color:white;cursor:pointer;">🍽️ Discuter famille</button></form>
    <form method="POST" action="/vie/choix_vie" style="display:inline;"><input type="hidden" name="param" value="etude"><button type="submit" style="margin:4px 4px 0 0;padding:6px 10px;border-radius:6px;border:none;background:#6366f1;color:white;cursor:pointer;">📈 Réviser graphiques</button></form>
    <form method="POST" action="/vie/choix_vie" style="display:inline;"><input type="hidden" name="param" value="negocier"><button type="submit" style="margin:4px 4px 0 0;padding:6px 10px;border-radius:6px;border:none;background:#10b981;color:white;cursor:pointer;">💰 Négocier argent</button></form>
    <form method="POST" action="/vie/choix_vie" style="display:inline;"><input type="hidden" name="param" value="repos"><button type="submit" style="margin:4px 4px 0 0;padding:6px 10px;border-radius:6px;border:none;background:#64748b;color:white;cursor:pointer;">😴 Faire une sieste</button></form>
  </div>

  <div style="margin-bottom:12px;">
    <b>💼 Petits Boulots & Engagements :</b>
    {f'<span style="color:#34d399;">RDV actif : {v.rdv_actif["titre"]}</span> <form method="POST" action="/vie/honorer_rdv" style="display:inline;"><button type="submit" style="background:#10b981;color:white;border:none;padding:4px 10px;border-radius:6px;cursor:pointer;">✅ Honorer maintenant</button></form>' if v.rdv_actif else '''
    <form method="POST" action="/vie/prendre_rdv" style="display:inline;"><input type="hidden" name="param" value="voisine"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#0ea5e9;color:white;cursor:pointer;">👵 Voisine (+22$)</button></form>
    <form method="POST" action="/vie/prendre_rdv" style="display:inline;"><input type="hidden" name="param" value="journaux"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#0ea5e9;color:white;cursor:pointer;">📰 Journaux (+28$)</button></form>
    <form method="POST" action="/vie/prendre_rdv" style="display:inline;"><input type="hidden" name="param" value="menage"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#0ea5e9;color:white;cursor:pointer;">🧹 Ménage (+15$)</button></form>'''}
  </div>

  <div style="margin-bottom:12px;">
    <b>♟️ Clubs & 🎬 Culture :</b> (Club : <b>{v.club or 'Aucun'}</b>)<br>
    <form method="POST" action="/vie/rejoindre_club" style="display:inline;"><input type="hidden" name="param" value="echecs"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#8b5cf6;color:white;cursor:pointer;">♟️ Club Échecs (20$)</button></form>
    <form method="POST" action="/vie/rejoindre_club" style="display:inline;"><input type="hidden" name="param" value="sport"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#8b5cf6;color:white;cursor:pointer;">⚽ Club Sport (20$)</button></form>
    <form method="POST" action="/vie/seance_sport" style="display:inline;"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#ec4899;color:white;cursor:pointer;">🏃 Séance Sport</button></form>
    <form method="POST" action="/vie/culture" style="display:inline;"><input type="hidden" name="param" value="cinema"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#f97316;color:white;cursor:pointer;">🎬 Ciné (12$)</button></form>
    <form method="POST" action="/vie/culture" style="display:inline;"><input type="hidden" name="param" value="livre"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#14b8a6;color:white;cursor:pointer;">📚 Lire</button></form>
    <form method="POST" action="/vie/culture" style="display:inline;"><input type="hidden" name="param" value="musique"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#64748b;color:white;cursor:pointer;">🎧 Musique</button></form>
  </div>

  <div>
    <b>❤️ Vie Sentimentale & 🚗 Conduite (16 ans) :</b> {f'💔 Peine de cœur : {v.peine_coeur}%' if v.peine_coeur > 0 else (f'En couple avec {v.nom_partenaire} ({v.complicite}%)' if v.en_couple else 'Célibataire')} • Permis : <b>{v.aac_statut}</b> ({v.aac_km}/3000 km)<br>
    {'''<form method="POST" action="/vie/amour" style="display:inline;"><input type="hidden" name="param" value="rencontre"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#e11d48;color:white;cursor:pointer;">💘 Rencontrer quelqu'un</button></form>''' if not v.en_couple and v.peine_coeur == 0 else ('''
    <form method="POST" action="/vie/amour" style="display:inline;"><input type="hidden" name="param" value="sortie_couple"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#e11d48;color:white;cursor:pointer;">💑 Sortie couple (15$)</button></form>
    <form method="POST" action="/vie/amour" style="display:inline;"><input type="hidden" name="param" value="rupture"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#475569;color:white;cursor:pointer;">💔 Rompre</button></form>''' if v.en_couple else '')}
    {'''<form method="POST" action="/vie/choix_aac" style="display:inline;"><input type="hidden" name="param" value="solo"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#0284c7;color:white;cursor:pointer;">🚗 AAC Solo (400$)</button></form>
    <form method="POST" action="/vie/choix_aac" style="display:inline;"><input type="hidden" name="param" value="pacte"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#0284c7;color:white;cursor:pointer;">🤝 AAC Pacte Parents</button></form>''' if v.aac_statut == 'choix_requis' else ('''<form method="POST" action="/vie/rouler_aac" style="display:inline;"><button type="submit" style="margin:4px 4px 0 0;padding:5px 9px;border-radius:6px;border:none;background:#0284c7;color:white;cursor:pointer;">🛣️ Rouler (+250 km)</button></form>''' if v.aac_statut in ('solo', 'pacte_parents') else '')}
  </div>
</div>
            </div>
       </div>     
    <div id="tab-mentor" class="tab {'active' if tab_actif=='mentor' else ''}">
      <div class="card">
        <h3 style="margin:0 0 8px;">💬 Parler à Bitou (Mode Mentor)</h3>
        <p style="font-size:0.82em; color:#94a3b8; margin:0 0 12px;">Donne-lui une info de marché. S'il vérifie qu'elle est <b>VRAIE</b> (+15 XP). Si elle est <b>FAUSSE</b> (-15 XP ou récompenses divisées par 2).</p>
        <form method="POST" action="/mentor" style="display:flex; flex-direction:column; gap:10px;">
          <textarea name="info_mentor" rows="3" placeholder="Ex: Le RSI est en survente sous 35, un rebond technique est probable..." style="width:100%; background:#0f172a; color:#fff; border:1px solid #334155; border-radius:12px; padding:10px; font-size:0.9em;"></textarea>
          <button type="submit" style="background:linear-gradient(90deg, #f97316, #ea580c); color:#fff; border:none; padding:12px; border-radius:12px; font-weight:800; cursor:pointer;">🚀 Transmettre l'info à Bitou</button>
        </form>
        <div style="margin-top:12px; padding:10px; background:rgba(255,255,255,0.03); border-radius:10px; font-size:0.82em; color:#cbd5e1;"><b>Dernier verdict :</b> {bitou.bilan_mentor}</div>
      </div>
    </div>

    <div id="tab-cursus" class="tab {'active' if tab_actif=='cursus' else ''}">
      <div class="card">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
          <h3 style="margin:0;">🎓 École & Compétences</h3>
          <span style="background:#fbbf2422; color:#fbbf24; padding:4px 10px; border-radius:99px; font-size:0.82em; font-weight:700;">✨ {bitou.xp} XP</span>
        </div>
                <div style="font-size:0.82em; color:#94a3b8; margin-bottom:12px;">{cursus['etape']} • Moyenne : <b>{cursus['moyenne']}/20</b> • Levier Max : <b>x{bitou.levier_max()}</b></div>
                {f'<form action="/retrograder" method="post" style="margin-bottom:12px;"><button type="submit" style="width:100%; background:rgba(248,113,113,0.15); color:#f87171; border:1px solid rgba(248,113,113,0.4);">⏪ Sacrifier 1 Niveau (+100 XP • Oublie des acquis)</button></form>' if bitou.niveau > 1 else ''}
                <div class="label" style="margin-top:8px;">♟️ École des Échecs • Stratégies de Combat</div>
        {cartes_echecs}
        <div class="label" style="margin-top:14px;">📚 Matières Techniques</div>
      
        {cartes_skills}
      </div>
    </div>

    <div id="tab-analyse" class="tab {'active' if tab_actif=='analyse' else ''}">
                 <div class="tradingview-widget-container" style="height:320px;width:100%;margin-bottom:12px;">
              <div class="tradingview-widget-container__widget" style="height:100%;width:100%;"></div>
              <script type="text/javascript" src="https://tradingview.com" async>
              {{
                "autosize": true,
                "symbol": "BINANCE:BTCUSDT",
                "interval": "60",
                "timezone": "Europe/Paris",
                "theme": "dark",
                "style": "1",
                "locale": "fr",
                "allow_symbol_change": true,
                "support_host": "https://tradingview.com"
              }}
              </script>
            </div>
            
                                        
            

            <div class="card" style="margin-bottom:12px;border-color:rgba(56,189,248,0.3);">
                <div class="label" style="color:#38bdf8;">🔍 Bureau d'Analyses Payantes (Reversé à la Banque)</div>
                <div style="display:flex;gap:6px;flex-wrap:wrap;margin:8px 0;">
                    <form action="/commander_analyse/flash" method="post"><button type="submit" {'disabled' if bitou.solde_usd < 25 else ''} style="font-size:11px;">⚡ Flash (25$)</button></form>
                    <form action="/commander_analyse/plan" method="post"><button type="submit" {'disabled' if bitou.solde_usd < 60 else ''} style="font-size:11px;">♟️ Plan (60$)</button></form>
                    <form action="/commander_analyse/macro" method="post"><button type="submit" {'disabled' if (bitou.solde_usd < 120 or bitou.niveau < 4) else ''} style="font-size:11px;">🔮 Macro Niv.4+ (120$)</button></form>
                </div>
                <div style="font-size:12px;line-height:1.5;color:#e2e8f0;background:rgba(15,23,42,0.6);padding:10px;border-radius:8px;">{bitou.derniere_analyse_pro}</div>
            </div>
            
      <div class="card">
        <div style="font-size:0.82em; color:#94a3b8; margin-bottom:8px;">{bitou.info_marche}</div>
        <svg viewBox="0 0 440 75" style="width:100%; height:75px; display:block;">
          <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{c_pnl}" stop-opacity="0.35"/><stop offset="100%" stop-color="{c_pnl}" stop-opacity="0"/></linearGradient></defs>
          <polygon fill="url(#g)" points="{area}"/>
          <polyline fill="none" stroke="{c_pnl}" stroke-width="2.5" points="{coords}"/>
          <circle cx="{lx}" cy="{ly}" r="4" fill="{c_pnl}"/>
        </svg>
      </div>
      <div class="card" style="font-size:0.82em;">
        <div style="color:#94a3b8; font-weight:700; margin-bottom:6px;">📜 Historique complet</div>
        {lignes_j}
      </div>
    </div>
  </div>
          <div id="tab-ville" class="tab {'active' if tab_actif=='ville' else ''}">
            <div class="card" style="padding:12px;">
                <div style="font-weight:700;color:#fbbf24;">🎂 Âge : {age_bitou} ans • {'🎓 MAJEUR & INDÉPENDANT' if majeur else '🔒 Mineur (Majorité au Niv.4 / 18 ans)'}</div>
            </div>
        <div class="label">🎭 Tempérament de Bitou</div>
         {cartes_archetypes}

            <div class="label">🍸 Détente & Régénération</div>
            {cartes_detente}
            <div class="label" style="margin-top:12px;">🏡 Vie Parallèle & Patrimoine</div>
            {cartes_biens}
            <div class="label" style="margin-top:12px;">🆘 Secours Anti-Ruine</div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
                <form action="/se_refaire/boulot" method="post"><button type="submit" {'disabled' if (cap_tot >= 50 or bitou.satiete < 15) else ''} style="font-size:11px;">🛠️ Petit Boulot (+25$)</button></form>
                <form action="/se_refaire/bourse" method="post"><button type="submit" {'disabled' if bitou.xp < 20 else ''} style="font-size:11px;">🎓 Bourse (-20 XP → +35$)</button></form>
                <form action="/se_refaire/faillite" method="post"><button type="submit" {'disabled' if cap_tot >= 10 else ''} style="font-size:11px;background:#ef4444;color:white;">💥 Faillite (800$ • -80% Savoir)</button></form>
            </div>
        </div>

        <div id="tab-finance" class="tab {'active' if tab_actif=='finance' else ''}">
            <div class="card">
                <div class="label">🏦 Banque DeFi • Coffre Réserve : {bitou.reserve_banque:,.0f} $</div>
                <div style="margin:8px 0;font-size:13px;">🌱 Épargne Staking : <b>{bitou.epargne_usd:.2f} $</b> | 💳 Dette : <b>{bitou.dette_usd:.2f} $</b></div>
                <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;">
                    <form action="/banque/deposer" method="post"><button type="submit" {'disabled' if bitou.solde_usd < 50 else ''} style="font-size:11px;">+50$ Épargne</button></form>
                    <form action="/banque/retirer" method="post"><button type="submit" {'disabled' if bitou.epargne_usd <= 0 else ''} style="font-size:11px;">Retirer Tout</button></form>
                    <form action="/banque/emprunter" method="post"><button type="submit" {'disabled' if not majeur else ''} style="font-size:11px;">Emprunter 50$ (Niv.4+)</button></form>
                    <form action="/banque/rembourser" method="post"><button type="submit" {'disabled' if bitou.dette_usd <= 0 else ''} style="font-size:11px;">Rembourser</button></form>
                </div>
            </div>
            <div class="card">
                <div class="label">🔮 Marché des Prédictions BTC (Niv.4+ • Gain x1.9)</div>
                <div style="font-size:12px;color:#94a3b8;margin:6px 0;">{f"Pari en cours : 50$ sur {bitou.pari_actif['sens']} (départ {bitou.pari_actif['prix_depart']:.0f}$)" if bitou.pari_actif else "Pariez 50$ sur le mouvement du Bitcoin au prochain cycle :"}</div>
                <div style="display:flex;gap:8px;">
                    <form action="/parier/HAUSSE" method="post" style="flex:1;"><button type="submit" {'disabled' if (not majeur or bitou.pari_actif or bitou.solde_usd < 50) else ''} style="width:100%;background:#16a34a;color:white;">📈 HAUSSE (50$)</button></form>
                    <form action="/parier/BAISSE" method="post" style="flex:1;"><button type="submit" {'disabled' if (not majeur or bitou.pari_actif or bitou.solde_usd < 50) else ''} style="width:100%;background:#dc2626;color:white;">📉 BAISSE (50$)</button></form>
                </div>
            </div>
        </div>

        <div id="tab-savoir" class="tab {'active' if tab_actif=='savoir' else ''}">
            <div class="label">📖 Bibliothèque Rare (Achat en $)</div>
            {cartes_livres}
            <div class="card" style="margin-top:12px;">
                <div class="label">📜 Chronique de la Vie Parallèle</div>
                {lignes_chronique}
            </div>
        </div>
                <div id="tab-vue3d" class="tab"><div class="card"><h3>🎮 Vue 3D de Bitou</h3><p style="color:#94a3b8;font-size:13px;">Scène 3D interactive en préparation.</p></div></div>
        <div id="tab-vie" class="tab">{bitou.vie.generer_html_vie(bitou)}</div>
        <div id="tab-caractere" class="tab">{bitou.vie.generer_html_caractere(bitou)}</div>
        <div id="tab-shopping" class="tab"><div class="card"><h3>🛍️ Shopping & Style</h3><p style="color:#94a3b8;font-size:13px;">Boutique Tech, Mode & Passions en préparation.</p></div></div>
        <div id="tab-sante" class="tab"><div class="card"><h3>🩺 Santé Mentale & Physique</h3><p style="color:#94a3b8;font-size:13px;">Suivi Santé Mentale, Stress & Dentiste en préparation.</p></div></div>
        <div id="tab-dynastie" class="tab"><div class="card"><h3>🌳 Dynastie & Héritage</h3><p style="color:#94a3b8;font-size:13px;">Arbre généalogique & transmission en préparation.</p></div></div>
        

          
        </div>


      <script>
                const MENUS_CONFIG = {{
            'accueil': ['accueil', 'vue3d'],
            'vie': ['vie', 'caractere'],
            'trading_ia': ['mentor', 'cursus', 'analyse', 'savoir'],
            'finance_shop': ['finance', 'ville', 'shopping'],
            'sante_dynastie': ['sante', 'dynastie']
        }};
        const SUB_LABELS = {{
            'accueil': '🛏️ Logement', 'vue3d': '🎮 Vue 3D',
            'vie': '🗓️ Agenda & École', 'caractere': '🎭 Humeur & Attitudes',
            'mentor': '🎓 Mentor', 'cursus': '📚 Cursus', 'analyse': '📊 Analyse', 'savoir': '📖 Bible & Wiki',
            'finance': '🏦 Banque & Dons', 'ville': '🏙️ Ville', 'shopping': '🛍️ Shopping',
            'sante': '🩺 Santé Mentale & Physique', 'dynastie': '🌳 Dynastie & Héritage'
        }};
        function showTab(name) {{
            if (MENUS_CONFIG[name]) name = MENUS_CONFIG[name][0];
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            
            const el = document.getElementById('tab-' + name) || document.getElementById('tab-accueil');

            if (el) el.classList.add('active');
            let grp = 'accueil';
            for (const [k, arr] of Object.entries(MENUS_CONFIG)) {{
                if (arr.includes(name)) {{ grp = k; break; }}
            }}
            const sub = document.getElementById('subnav');
            if (sub) {{
                sub.innerHTML = MENUS_CONFIG[grp].map(s =>
                    `<button type="button" onclick="showTab('${{s}}')" style="padding:6px 10px;border-radius:8px;border:1px solid ${{s===name?'#38bdf8':'#334155'}};background:${{s===name?'#0284c7':'#1e293b'}};color:white;font-size:12px;cursor:pointer;">${{SUB_LABELS[s]}}</button>`
                ).join('');
            }}
        }}
        window.addEventListener('DOMContentLoaded', () => showTab('{tab_actif}'));
        
        
        window.addEventListener('DOMContentLoaded', () => showTab('{tab_actif}'));


    
            const c = document.getElementById('camp'), ctx = c.getContext('2d');
    ctx.imageSmoothingEnabled = false;
    let bx = 110, dir = 1, t = 0;
    const niv = {bitou.niveau}, xp = {bitou.xp}, sat = {bitou.satiete};
    const ere = niv >= 15 ? "ERE SPATIALE" : (niv >= 7 ? "ERE INDUSTRIELLE" : (niv >= 3 ? "AGE DU BRONZE" : "AGE DE PIERRE"));
    const prog = Math.min(100, ((niv - 1) * 25 + Math.floor(xp / 4)) % 100 || (niv > 1 ? 100 : xp));
    function px(x, y, w, h, col) {{ ctx.fillStyle = col; ctx.fillRect(Math.floor(x)*4, Math.floor(y)*4, w*4, h*4); }}
    function anim() {{
      t += 0.08;
      // Ciel nuit pixel et etoiles
      px(0, 0, 95, 29, '#090d16');
      px(12, 5, 1, 1, '#fef08a'); px(45, 4, 1, 1, '#cbd5e1'); px(78, 6, 1, 1, '#fef08a'); px(86, 4, 2, 2, '#fde047');
      // Sol herbe et terre pixel
      px(0, 23, 95, 1, '#15803d'); px(0, 24, 95, 5, '#451a03');
      // Feu de camp pixel a gauche
      px(10, 22, 4, 1, '#78350f');
      px(11, 20 - (Math.floor(t*4)%2), 2, 2, '#f97316');
      px(11, 19 - (Math.floor(t*6)%2), 1, 1, '#facc15');
      // Merveille (Pyramide) qui se construit a droite selon prog
      let etages = Math.max(1, Math.ceil((prog / 100) * 6));
      for (let e = 0; e < etages; e++) {{
        px(72 + e, 22 - e, 14 - e*2, 1, e % 2 === 0 ? '#d97706' : '#b45309');
      }}
      // Jauge d'Ere Civilization en haut
      px(3, 2, 42, 3, '#1e293b');
      px(3, 2, Math.max(2, Math.floor((prog / 100) * 42)), 3, '#facc15');
      ctx.fillStyle = '#f8fafc'; ctx.font = 'bold 10px monospace';
      ctx.fillText(ere + ' ' + prog + '%', 186, 17);
      // Bitou en hero Pixel Art
      bx += dir * (sat <= 20 ? 0.15 : 0.35);
      if (bx > 66 || bx < 18) dir *= -1;
      let pas = Math.floor(t * 3) % 2;
      px(bx, 18 - pas, 5, 4, '#f97316');
      px(bx + 1, 17 - pas, 3, 1, '#fdba74');
      // Pieds animes
      px(bx + (pas ? 0 : 1), 22, 1, 1, '#ea580c');
      px(bx + (pas ? 3 : 4), 22, 1, 1, '#ea580c');
      // Yeux pixel
      let ex = dir > 0 ? 3 : 1;
      px(bx + ex, 19 - pas, 1, 1, '#ffffff');
      requestAnimationFrame(anim);
    }}
    anim();
    
    
  if ('serviceWorker' in navigator) {{ navigator.serviceWorker.register('/sw.js'); }}

  </script>
  </body></html>"""

@app.route("/vie/valider_edt", methods=["POST"])
def route_valider_edt():
  with bitou.verrou:
    bitou.vie.enregistrer_edt(bitou, request.form)
    bitou.sauvegarder_memoire()
  return redirect("/")
  
if __name__ == "__main__":
  app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
    
  
