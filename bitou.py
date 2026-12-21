import json, os, threading, time
from flask import Flask, request, redirect, render_template
import requests
import yfinance as yf
from histoire import profil_personnalite, tirer_scene_aleatoire
from vie_bitou import MoteurVie
from scene_3d import generer_html_scene_3d
from ado_moteur import MoteurAdo, JOURS_PROTECTION
from agenda_ui import GestionnaireAgenda
from carrieres_bitou import generer_html_carrieres
from orientation_diplomes import ParcoursScolaire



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

OUVERTURES_ECHECS = {
    "carokann": {
        "nom": "🛡️ Défense Caro-Kann", "cout": 0, "wiki": "Défense_Caro-Kann",
        "style": "ULTRA-DÉFENSIF : Attends un RSI < 32 pour acheter en Spot. Jamais de levier. Protège le capital à tout prix.",
    },
    "londres": {
        "nom": "♟️ Système de Londres", "cout": 15, "wiki": "Système_de_Londres",
        "style": "ÉQUILIBRÉ & MÉTHODIQUE : Achète en Spot dès que RSI > 52 en tendance haussière et sécurise les profits rapidement.",
    },
    "gambit": {
        "nom": "⚔️ Gambit Dame", "cout": 30, "wiki": "Gambit_dame",
        "style": "OFFENSIF MAÎTRISÉ : Ouvre des positions Long/Short à levier x3 dès qu'une cassure de tendance se confirme pour dominer le duel.",
    },
    "sicilienne": {
        "nom": "🔥 Défense Sicilienne", "cout": 50, "wiki": "Défense_sicilienne",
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
        "nom": "🔥 L'Audacieux (Offensif)", "desc": "+25% gains leviers/paris • Cherche l'action et les cassures",
        "style": "OFFENSIF & AUDACIEUX : N'attends pas la perfection. Ouvre des positions Spot ou Levier x3 dès qu'une opportunité de momentum apparaît.",
    },
    "prevoyant": {
        "nom": "🛡️ Le Prévoyant (Défensif)", "desc": "+30% rendement épargne • -25% perte satiété",
        "style": "PRÉVOYANT & PRUDENT : Protège ton capital en priorité, privilégie les replis nets et sécurise tes gains rapidement.",
    },
    "erudit": {
        "nom": "🧠 L'Érudit (Stratège)", "desc": "+35% XP à l'École • Rédaction livre 2x plus rapide",
        "style": "ANALYTIQUE & STRATÈGE : Croise froidement le RSI, les règles de ta Bible et ton ouverture d'échecs avant chaque mouvement.",
    },
    "flambeur": {
        "nom": "🎭 Le Flambeur (Social)", "desc": "-30% prix en Ville • Double XP lors des sorties",
        "style": "OPPORTUNISTE & CHARISMATIQUE : Prends des initiatives dynamiques pour financer ton train de vie en ville.",
    },
}


def demander_ia(prompt, json_mode=False):
    if not GEMINI_API_KEY:
        return None
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    if json_mode:
        payload["generationConfig"] = {"responseMimeType": "application/json"}
    for mod in ["gemini-3.5-flash-lite", "gemini-2.0-flash"]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{mod}:generateContent?key={GEMINI_API_KEY}"
        try:
            r = requests.post(url, json=payload, timeout=15)
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            continue
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    if groq_key:
        try:
            r = requests.post(
                "https://groq.com" + "/openai/v1/chat/completions",
                
                headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.7,
                    "max_tokens": 220,
                },
                timeout=12,
            )
            if r.status_code == 200:
                return r.json()["choices"][0]["message"]["content"].strip()
        except Exception as e:
            print("Warning Groq:", e)
            
    return None


def calculer_cursus(niveau, gagnes, totaux):
    taux = (gagnes / totaux * 100) if totaux > 0 else 50.0
    moyenne = round(min(20.0, max(5.0, (taux / 5.0) + (niveau * 0.4))), 1)
    if niveau >= 15 and moyenne >= 14:
        return {"etape": "🎓 Master Finance & Algo", "moyenne": moyenne}
    elif niveau >= 7:
        return {"etape": "📘 Licence Marchés", "moyenne": moyenne}
    elif niveau >= 3:
        return {"etape": "📙 DEUG Trading", "moyenne": moyenne}
    return {"etape": "🎒 Première Année", "moyenne": moyenne}

import math, time

JALONS_BTC_2020_2026 = [
    (0, 7195.0, "Jan 2020"), (72, 4107.0, "Mar 2020 (Krach)"), (365, 29002.0, "Déc 2020"),
    (469, 63500.0, "Avr 2021"), (567, 29800.0, "Juil 2021"), (679, 68789.0, "Nov 2021 (ATH)"),
    (730, 46306.0, "Déc 2021"), (817, 48086.0, "Mar 2022"), (895, 18900.0, "Juin 2022"),
    (1055, 15599.0, "Nov 2022 (Creux)"), (1095, 16548.0, "Déc 2022"), (1277, 30400.0, "Juil 2023"),
    (1460, 42265.0, "Déc 2023"), (1483, 38522.0, "Jan 2024"), (1534, 73000.0, "Mar 2024"),
    (1678, 53900.0, "Août 2024"), (1812, 108268.0, "Déc 2024"), (1826, 93425.0, "Jan 2025"),
    (1923, 74437.0, "Avr 2025"), (2105, 126198.0, "Oct 2025 (ATH)"), (2191, 87509.0, "Déc 2025"),
    (2205, 97861.0, "Jan 2026"), (2373, 57950.0, "Juil 2026"), (2530, 40864.0, "Déc 2026 (Creux)"),
    (2556, 46962.0, "Fin Déc 2026"),
]

def prix_btc_prorata(timestamp_debut, maintenant=None):
    """Simule 2020-2026 (600s = 1 jour), puis renvoie None pour basculer sur le marché réel."""
    if maintenant is None:
        maintenant = time.time()
    jours_ecoules = (maintenant - timestamp_debut) / 600.0
    if jours_ecoules >= 2557.0:
        return None, "🌍 MARCHÉ RÉEL EN DIRECT"

    jour_int = int(jours_ecoules)
    for idx in range(len(JALONS_BTC_2020_2026) - 1):
        j0, p0, lbl0 = JALONS_BTC_2020_2026[idx]
        j1, p1, lbl1 = JALONS_BTC_2020_2026[idx + 1]
        if j0 <= jours_ecoules <= j1:
            ratio = (jours_ecoules - j0) / max(1.0, (j1 - j0))
            prix_base = p0 * ((p1 / p0) ** ratio)
            onde = math.sin(jour_int * 1.7) * 0.015 + math.cos(jour_int * 0.43) * 0.01
            return round(prix_base * (1.0 + onde), 2), f"⏳ Simu {lbl0} → {lbl1} (J{jour_int}/2557)"
    return None, "🌍 MARCHÉ RÉEL EN DIRECT"

class Bitou:
    def __init__(self):
        self.niveau, self.xp, self.sante, self.satiete = 1, 0, 100, 80
        self.pensee = "Je m'éveille. La survie de tout ce système repose sur mes décisions."
        self.derniere_action = "Initialisation"
        self.solde_usd, self.solde_btc, self.prix_moyen_achat = 4000.0, 0.0, 0.0
        self.position_levier = None
        self.prix_btc, self.rsi_btc, self.historique_prix, self.info_marche = 0.0, 50.0, [], "En attente..."
        self.regles_apprises = "Aucune règle apprise pour le moment. Observer avant d'agir."
        self.bible_regles = []
        self.mentor_jour = time.strftime("%Y-%m-%d")
        self.mentor_compteur = 0
        self.vie = MoteurVie()
        self.ado = MoteurAdo()
        self.agenda = GestionnaireAgenda()
        self.portefeuille_100 = {}  # ex: {"NVDA": {"qte": 2.0, "pru": 138.0}, "XAU": {...}}
        

        self.ouverture_active = "londres"
        self.ouvertures_debloquees = ["carokann", "londres"]
        
        self.epargne_usd = 0.0
        self.dette_usd = 0.0
        self.reserve_banque = 500000.0
        self.biens_acquis = []
        self.livres_acquis = []
        self.chronique_vie = ["Chapitre 0 (14 ans) : Bitou démarre son aventure avec 4 000 $."]
        self.pari_actif = None
        self.archetype = "audacieux"
        self.derniere_analyse_pro = "Aucune analyse commandée pour le moment."
        self.personnalite = 0
        self.connaissances = 10
        self.scene_actuelle = tirer_scene_aleatoire()
        self.dernier_choix_histoire = "Bitou découvre la vie dans sa chambre d'ado."
        self.trades_gagnes, self.trades_totaux = 0, 0
        self.journal_actions = []
        self.courbe_capital = [4000.0]
        self.info_mentor = ""
        self.scolaire = ParcoursScolaire()
        
        self.bilan_mentor = "Aucune info envoyée pour le moment."
        self.skills = {k: {"niv": 0, "xp": 0} for k in THEMES_ETUDE}
        self.dernier_tick = 0.0
        self.verrou = threading.Lock()
        self.code_strategie = """
def decider_action(prix, rsi, solde_usd, solde_btc, position_levier):
    if position_levier is None:
        if rsi < 30 and solde_usd >= 20:
            return 'acheter'
    else:
        if rsi > 70 and solde_btc > 0.00001:
            return 'vendre'
    return 'attendre'
    """
        self.charger_memoire()
        try:
            self.lire_marche()
        except Exception:
            pass
            

    def reflechir_avec_son_code(self):
        bac_a_sable = {}
        try:
            exec(self.code_strategie, {}, bac_a_sable)
            action = bac_a_sable["decider_action"](
                self.prix_btc, self.rsi_btc, self.solde_usd, self.solde_btc, self.position_levier
            )
            if action in ["acheter", "vendre", "ouvrir_long", "ouvrir_short", "fermer_levier"]:
                return action
            return "attendre"
        except Exception as e:
            self.derniere_action = f"⚠️ Bug code Bitou : {type(e).__name__}"
            return "attendre"

    def auto_ameliorer_code(self):
        prompt = f"Tu es le cerveau de Bitou (Niv.{self.niveau}). Trades gagnés: {self.trades_gagnes}/{self.trades_totaux}. Règles apprises: {self.bible_regles[:3]}. Marché: {self.info_marche}. Code actuel:\n{self.code_strategie}\nRéécris UNIQUEMENT la fonction Python `def decider_action(prix, rsi, solde_usd, solde_btc, position_levier):` pour améliorer tes gains. Retours autorisés: 'acheter', 'vendre', 'ouvrir_long', 'ouvrir_short', 'fermer_levier', 'attendre'. Sans texte ni markdown."
        nouveau_code = demander_ia(prompt)
        if not nouveau_code:
            return False
        nouveau_code = nouveau_code.replace("```python", "").replace("```", "").strip()
        bac_test = {}
        try:
            exec(nouveau_code, {}, bac_test)
            test_res = bac_test["decider_action"](60000.0, 45.0, 500.0, 0.0, None)
            if test_res in ["acheter", "vendre", "ouvrir_long", "ouvrir_short", "fermer_levier", "attendre"]:
                self.code_strategie = nouveau_code
                self.derniere_action = "🧠 Bitou a réécrit son propre code !"
                self.sauvegarder_memoire()
                return True
        except Exception:
            self.derniere_action = "❌ Nouveau code rejeté (erreur)."
        return False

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
        mots_cles = (
            "btc", "bitcoin", "crypto", "trading", "trade", "rsi", "macd", "support",
            "résistance", "resistance", "tendance", "marché", "marche", "risque", "stop",
            "levier", "capital", "épargne", "epargne", "banque", "dette", "intérêt",
            "interet", "économie", "economie", "inflation", "taux", "bourse", "liquidité",
            "liquidite", "volatilité", "volatilite", "stratégie", "strategie", "achat",
            "vente", "haussier", "baissier", "portefeuille", "eth", "altcoin", "sec",
            "fed", "bce",
        )
        if not any(m in propre.lower() for m in mots_cles):
            self.bilan_mentor = "🚫 Hors-sujet : Bitou n'accepte que la Finance, la Crypto, l'Économie ou la Stratégie."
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

    def etudier_ouverture(self, code):
        if code not in OUVERTURES_ECHECS:
            return False
        if code in self.ouvertures_debloquees:
            self.ouverture_active = code
            self.derniere_action = f"♟️ Stratégie activée : {OUVERTURES_ECHECS[code]['nom']}"
            self.sauvegarder_memoire()
            return True
        cout = OUVERTURES_ECHECS[code]["cout"]
        if self.xp >= cout:
            self.xp -= cout
            self.ouvertures_debloquees.append(code)
            self.ouverture_active = code
            self.derniere_action = f"♟️ Ouverture débloquée : {OUVERTURES_ECHECS[code]['nom']}"
            self.sauvegarder_memoire()
            return True
        return False

    def xp_requis_skill(self, code):
        return 100 * (2 ** self.skills[code]["niv"])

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
        heure = time.strftime("%H:%M")
        bonus_txt = f" (+{prime_niveau} $ de bourse !)" if up else ""
        msg = f"🎓 {THEMES_ETUDE[code]['nom']} passe niveau {sk['niv']}{bonus_txt}" if up else f"🎓 {THEMES_ETUDE[code]['nom']} étudié ({sk['xp']}/{req} XP)"
        self.derniere_action = msg
        self.journal_actions.insert(0, f"[{heure}] {msg}")
        self.journal_actions = self.journal_actions[:12]
        self.sauvegarder_memoire()
        return True

    def levier_max(self):
        return 10 if self.niveau >= 5 else 5
         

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
                e = r.json()[0]
                self.niveau = int(e.get("niveau", 1))
                self.xp = int(e.get("xp", 0))
                self.sante = int(e.get("sante", 100))
                self.satiete = int(e.get("satiete", 80))
                self.solde_usd = float(e.get("solde_usd", 1000.0))
                self.solde_btc = float(e.get("solde_btc", 0.0))
                self.prix_moyen_achat = float(e.get("prix_moyen_achat", 0.0))
                self.derniere_action = f"💾 Mémoire restaurée (Niv.{self.niveau})"
                raw_regles = e.get("regles_apprises")
                if isinstance(raw_regles, str) and raw_regles.strip().startswith("{"):
                    try:
                        blob = json.loads(raw_regles)
                        self.regles_apprises = blob.get("texte", "")
                        if "vie_data" in blob:
                            self.vie.importer_dict(blob["vie_data"])
                        if "ado_data" in blob:
                            self.ado.importer_dict(blob["ado_data"])
                        
                        
                    
                            
                        self.epargne_usd = float(blob.get("epargne_usd", 0.0))
                        self.dette_usd = float(blob.get("dette_usd", 0.0))
                        self.biens_acquis = blob.get("biens_acquis", [])
                        self.livres_acquis = blob.get("livres_acquis", [])
                        if "agenda_data" in blob:
                            self.agenda.importer_dict(blob["agenda_data"])
                        if "soren_data" in blob and blob["soren_data"]:
                            from soren_coloc import SorenColoc
                            if not hasattr(self, "soren"):
                                self.soren = SorenColoc()
                            self.soren.importer_dict(blob["soren_data"])

                        self.bible_regles = blob.get("bible_regles", [])
                        self.personnalite = int(blob.get("personnalite", 0))
                        self.connaissances = int(blob.get("connaissances", 10))
                        self.archetype = blob.get("archetype", "audacieux")
                        self.ouverture_active = blob.get("ouverture_active", "carokann")
                        self.ouvertures_debloquees = blob.get("ouvertures_debloquees", ["carokann"])
                    except Exception:
                        self.regles_apprises = raw_regles
                elif raw_regles:
                    self.regles_apprises = str(raw_regles)
        except Exception:
            pass
        if self.solde_usd <= 1000.0 and self.solde_btc == 0:
            self.solde_usd = 4000.0
        if not hasattr(self, "soren"):
            from soren_coloc import SorenColoc
            self.soren = SorenColoc()
        if self.soren.solde_usd <= 1000.0 and self.soren.solde_btc == 0:
            self.soren.solde_usd = 4000.0
         
    def sauvegarder_memoire(self):
            

        if not SUPABASE_URL or not SUPABASE_KEY:
            return
        try:
            blob = json.dumps({
                "texte": self.regles_apprises,
                "vie_data": self.vie.exporter_dict(),
                "ado_data": self.ado.exporter_dict(),
                "agenda_data": self.agenda.exporter_dict(),
                "epargne_usd": self.epargne_usd,
                "dette_usd": self.dette_usd,
                "biens_acquis": self.biens_acquis,
                "livres_acquis": self.livres_acquis,
                "bible_regles": self.bible_regles,
                "personnalite": self.personnalite,
                "connaissances": self.connaissances,
                "archetype": self.archetype,
                "ouverture_active": self.ouverture_active,
                "ouvertures_debloquees": self.ouvertures_debloquees,
                "soren_data": self.soren.exporter_dict() if hasattr(self, "soren") else {},
                
            }, ensure_ascii=False)
            requests.post(
                f"{SUPABASE_URL}/rest/v1/etat_bitou",
                headers={
                    "apikey": SUPABASE_KEY,
                    "Authorization": f"Bearer {SUPABASE_KEY}",
                    "Content-Type": "application/json",
                    "Prefer": "resolution=merge-duplicates",
                },
                json={
                    "id": 1, "niveau": self.niveau, "xp": self.xp,
                    "sante": self.sante, "satiete": self.satiete,
                    "pensee": self.pensee, "derniere_action": self.derniere_action,
                    "solde_usd": round(self.solde_usd, 2),
                    "solde_btc": round(self.solde_btc, 8),
                    "prix_moyen_achat": round(self.prix_moyen_achat, 2),
                    "regles_apprises": blob,
                },
                timeout=10,
            )
        except Exception:
            pass

    def lire_marche(self):
        
        if not hasattr(self, "debut_simulation_btc"):
            self.debut_simulation_btc = time.time()
        prix_simu, periode = prix_btc_prorata(self.debut_simulation_btc)
        self.periode_btc_actuelle = periode

        if prix_simu is not None:
            ancien_prix = getattr(self, "prix_btc", prix_simu) or prix_simu
            self.prix_btc = prix_simu
            self.historique_prix.append(self.prix_btc)
            if len(self.historique_prix) > 100:
                self.historique_prix.pop(0)
            # Calcul RSI simplifié sur l'historique simulé pour que l'IA garde ses indicateurs
            if len(self.historique_prix) >= 5:
                diffs = [self.historique_prix[i] - self.historique_prix[i-1] for i in range(1, len(self.historique_prix))][-14:]
                gains = sum(d for d in diffs if d > 0) / max(1, len(diffs))
                pertes = sum(-d for d in diffs if d < 0) / max(1, len(diffs))
                rs = gains / max(1e-6, pertes)
                self.rsi_btc = round(100.0 - (100.0 / (1.0 + rs)), 1)
            else:
                self.rsi_btc = 50.0
            var_24h = ((self.prix_btc - ancien_prix) / max(1.0, ancien_prix)) * 100.0
            tendance = "HAUSSIÈRE" if var_24h >= 0 else "BAISSIÈRE"
            from marches_100 import simuler_marches_100
            jour_simu = int((time.time() - self.debut_simulation_btc) / 600.0)
            self.marches_100 = simuler_marches_100(jour_simu, var_24h)
            if not hasattr(self, "jumeau"):
                from jumeau_numerique import JumeauNumerique
                self.jumeau = JumeauNumerique(capital_init=5000.0, drawdown_max=0.30)
            self.jumeau.cycle_decision(jour_simu, self.marches_100)
            
            
            
            return {"prix": self.prix_btc, "rsi": self.rsi_btc, "var_24h": round(var_24h, 2), "tendance": tendance, "extras": [periode]}

        # Une fois les 7 ans terminés (2557 jours), il continue automatiquement ci-dessous sur Yahoo Finance en réel !
        

        try:
            hist = yf.Ticker("BTC-USD").history(period="2d", interval="15m")
            closes = hist["Close"].dropna()
            self.prix_btc = float(closes.iloc[-1])
            delta = closes.diff()
            gain = delta.clip(lower=0).rolling(14).mean()
            perte = (-delta.clip(upper=0)).rolling(14).mean()
            self.rsi_btc = float(100 - (100 / (1 + (gain / perte).iloc[-1])))
            sma20 = float(closes.rolling(20).mean().iloc[-1])
            std20 = float(closes.rolling(20).std().iloc[-1])
            prix_24h = float(closes.iloc[-96]) if len(closes) >= 96 else float(closes.iloc[0])
            var_24h = ((self.prix_btc - prix_24h) / prix_24h) * 100
            tendance = "HAUSSIÈRE" if self.prix_btc > sma20 else "BAISSIÈRE"
            extras = []
            
                            
            if self.skills["technique"]["niv"] >= 1:
                extras.append(f"Boll:[{sma20 - 2*std20:,.0f}-{sma20 + 2*std20:,.0f}]")
            if self.skills["macro"]["niv"] >= 1:
                try:
                    fg = requests.get("https://api.alternative.me/fng/", timeout=4).json()["data"][0]
                    extras.append(f"Fear&Greed:{fg['value']}/100")
                except Exception:
                    pass
            self.historique_prix.append(self.prix_btc)
            if len(self.historique_prix) > 10:
                self.historique_prix.pop(0)
            sup = (" | " + " | ".join(extras)) if extras else ""
            self.info_marche = f"BTC: {self.prix_btc:,.2f}$ | 24h: {var_24h:+.2f}% | RSI: {self.rsi_btc:.1f} | {tendance}{sup}"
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
            self.enregistrer_lecon(f"Autopsie ({'GAIN' if profit > 0 else 'PERTE'}) sur {self.info_marche.split('|')[0]}")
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
                self.auto_ameliorer_code()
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
        elif action == "manger" and self.solde_usd >= 15.0:
            self.solde_usd -= 15.0
            self.satiete = min(100, self.satiete + 45)
            self.sante = min(100, self.sante + 5)
            self.derniere_action = "🍔 REPAS ACHETÉ (-15 $ | +45% Énergie)"
            return True
                
        self.derniere_action = "Attente (Observation)"
        self.satiete = max(0, self.satiete - (2 if self.position_levier else 1))
        if self.satiete == 0:
            self.sante = max(0, self.sante - 5)
            self.derniere_action = "🚨 ALERTE FAMINE : Énergie 0% (-5% Santé) !"
        if self.sante <= 0:
            self.niveau, self.xp, self.sante, self.satiete = 1, 0, 100, 80
            self.solde_usd, self.solde_btc, self.position_levier = 1000.0, 0.0, None
            self.derniere_action = "💀 EXTINCTION : Réinitialisation au Niv.1."
        return False

    def enregistrer_lecon(self, lecon):
        lecon = lecon.strip()[:140]
        if lecon and lecon not in self.bible_regles:
            self.bible_regles.insert(0, lecon)
            self.bible_regles = self.bible_regles[:10]
            self.regles_apprises = " | ".join(self.bible_regles)

    def retrograder_niveau(self):
        if self.niveau <= 1:
            return False
        self.niveau -= 1
        self.xp += 100
        if self.bible_regles:
            self.bible_regles = self.bible_regles[2:]
            self.regles_apprises = " | ".join(self.bible_regles) if self.bible_regles else "Mémoire partiellement effacée."
        self.derniere_action = f"⏪ RÉTROGRADATION Niv.{self.niveau} (+100 XP)"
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
        self.sauvegarder_memoire()

    def reflechir(self, info_marche):
        if not GEMINI_API_KEY or self.prix_btc == 0:
            self.pensee = "En attente de connexion API..."
            return
                    # --- TRADING MULTI-ACTIFS SUR LES 100 MARCHÉS ---
        if not hasattr(self, "portefeuille_100"):
            self.portefeuille_100 = {}  # {sym: {"qte": float, "pru": float}}
        if getattr(self, "marches_100", None):
            # 1. Surveillance Take-Profit (+8%) et Stop-Loss (-5%) sur les positions ouvertes
            for sym in list(self.portefeuille_100.keys()):
                pos = self.portefeuille_100[sym]
                px_actuel = self.marches_100.get(sym, {}).get("prix", pos["pru"])
                var_pos = ((px_actuel - pos["pru"]) / max(1e-6, pos["pru"])) * 100.0
                if var_pos >= 8.0 or var_pos <= -5.0:
                    gain_usd = pos["qte"] * px_actuel
                    self.solde_usdt += gain_usd
                    del self.portefeuille_100[sym]
                    self.journal_actions.insert(0, f"📊 Vente {sym} ({var_pos:+.1f}%) → +{gain_usd:.2f}$")

            # 2. Ouverture d'une nouvelle position (max 4 actifs simultanés, 10% du cash par actif)
            if len(self.portefeuille_100) < 4 and self.solde_usdt >= 25.0:
                candidats = [s for s in self.marches_100 if s != "BTC" and s not in self.portefeuille_100]
                if candidats:
                    choix = self.vie.p.rng.choice(candidats)
                    px_achat = self.marches_100[choix]["prix"]
                    mise = round(self.solde_usdt * 0.10, 2)
                    self.solde_usdt -= mise
                    self.portefeuille_100[choix] = {"qte": mise / px_achat, "pru": px_achat}
                    self.journal_actions.insert(0, f"🛒 Achat {choix} à {px_achat}$ (mise {mise}$)")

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
        urgence = "URGENCE FAMINE (Énergie <= 20%) : cherche une opportunité cohérente pour te nourrir !" if self.satiete <= 20 else ""
        strat = OUVERTURES_ECHECS.get(self.ouverture_active, OUVERTURES_ECHECS["carokann"])
        arch = ARCHETYPES_BITOU.get(self.archetype, ARCHETYPES_BITOU["audacieux"])
        resume_100 = ", ".join(f"{k}({round(((self.marches_100.get(k,{}).get('prix',v['pru'])-v['pru'])/v['pru'])*100,1):+.1f}%)" for k, v in getattr(self, "portefeuille_100", {}).items()) or "aucune"
        
        prompt = (
            f"Tu es BITOU (Niv.{self.niveau}, Santé:{self.sante}%, Énergie:{self.satiete}%). {urgence} "
            f"ARCHÉTYPE ({arch['nom']}) : {arch['style']} "
            f"STRATÉGIE ÉCHECS ({strat['nom']}) : {strat['style']} "
            f"MARCHÉ : {info_marche}. SCOLARITÉ : {cursus['etape']} ({cursus['moyenne']}/20). "
            f"RÈGLE : {self.regles_apprises}. Portefeuille : {self.solde_usd:.2f}$ cash, {self.solde_btc:.6f} BTC. {info_lev}.{bloc_mentor} "
            "Réponds en JSON valide avec 4 clés : 'pensee' (1 phrase sérieuse), 'action' (acheter, vendre, attendre, ouvrir_long, ouvrir_short, fermer_levier, manger), 'nouvelle_regle' (règle courte ou ''), et 'verdict_mentor' ('VRAI', 'FAUX' ou 'AUCUN')."
        )
        txt = demander_ia(prompt, json_mode=True)
        if not txt:
            self.pensee = "Pause réflexion API."
            return
        try:
            dec = json.loads(txt)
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
            self.journal_actions = self.journal_actions[:12]
            tot_actuel = self.solde_usd + (self.solde_btc * self.prix_btc) + (max(0.0, self.position_levier["marge"] + self.calculer_pnl_levier()) if self.position_levier else 0.0)
            self.courbe_capital.append(round(tot_actuel, 2))
            if len(self.courbe_capital) > 25:
                self.courbe_capital.pop(0)
            self.gerer_finance()
        except Exception as e:
            self.pensee = f"Erreur analyse JSON : {type(e).__name__}"

    def executer_cycle_si_pret(self, force=False):
        maintenant = time.time()
        if force or (maintenant - self.dernier_tick >= 240):
            if self.verrou.acquire(blocking=False):
                try:
                    self.dernier_tick = maintenant
                    self.reflechir(self.lire_marche())
                    jour_jeu = getattr(self.vie.p, "jour", 1)
                    if getattr(self, "_dernier_jour_trade", 0) != jour_jeu and self.prix_btc > 0:
                        self._dernier_jour_trade = jour_jeu
                        if self.position_levier:
                            self.executer_ordre("fermer_levier")
                        elif self.solde_usd >= 50.0:
                            sens = "ouvrir_long" if self.rsi_btc < 52 else "ouvrir_short"
                            self.executer_ordre(sens)
                        sk = "technique" if jour_jeu % 2 == 1 else "risque"
                        self.skills[sk]["xp"] += 15
                        self.xp += 10
                        self.enregistrer_lecon(f"Jour {jour_jeu} : trade levier x{self.levier_max()} (RSI {self.rsi_btc:.0f}) -> +15 XP {sk}.")
                 
                finally:
                    self.verrou.release()
bitou = Bitou()

from api_3d import enregistrer_api
enregistrer_api(app, lambda: bitou)


from vie_bitou import agir_avec_jepa

def boucle_autonome():
    while True:
        bitou.executer_cycle_si_pret()
        nom_act, msg_vie = agir_avec_jepa(bitou.vie.p)
        bitou.journal_actions.insert(0, f"[JEPA] {msg_vie}")
        bitou.journal_actions = bitou.journal_actions[:12]
        if hasattr(bitou, "soren"):
            bitou.soren.traiter_cycle_ia(bitou)
        bitou.sauvegarder_memoire()
        time.sleep(600)
        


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
        "name": "Bitou - Simulateur de Vie & Trading",
        "short_name": "Bitou",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#090d16",
        "theme_color": "#090d16",
        "icons": [{"src": "/icon.png", "sizes": "192x192", "type": "image/png"}],
    }
@app.route("/forcer_cycle", methods=["POST"])
def forcer_cycle():
    bitou.executer_cycle_si_pret(force=True)
    nom_act, msg_vie = agir_avec_jepa(bitou.vie.p)
    bitou.journal_actions.insert(0, f"[JEPA] {msg_vie}")
    bitou.journal_actions = bitou.journal_actions[:12]
    bitou.sauvegarder_memoire()
    return redirect("/?tab=accueil")
    

@app.route("/ping")
def ping():
    bitou.sauvegarder_memoire()
    return "OK", 200




@app.route("/mentor", methods=["POST"])
def envoyer_mentor():
    msg = request.form.get("info_mentor", "").strip()
    if msg:
        ok = bitou.enseigner_mentor(msg)
        heure = time.strftime("%H:%M")
        bitou.journal_actions.insert(0, f"[{heure}] Mentor {'✅' if ok else '⛔'} : {bitou.bilan_mentor}")
        bitou.journal_actions = bitou.journal_actions[:12]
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
    bitou.journal_actions = bitou.journal_actions[:12]
    bitou.scene_actuelle = tirer_scene_aleatoire(scene["id"])
    bitou.sauvegarder_memoire()
    return redirect("/?tab=accueil")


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
    if action in ("amour", "resoudre_imprevu"):
        onglet = "caractere"
    elif action == "acheter_shop":
        onglet = "shopping"
    elif action in ("soin_sante", "aller_rdv_sante"):
        onglet = "sante"
    elif action == "transmettre_dynastie":
        onglet = "dynastie"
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
        bitou.chronique_vie.insert(0, "💥 FAILLITE PERSONNELLE : retour Novice avec 800 $.")
    bitou.sauvegarder_memoire()
    return redirect("/?tab=ville")


@app.route("/archetype/<code>", methods=["POST"])
def route_archetype(code):
    if code in ARCHETYPES_BITOU:
        bitou.archetype = code
        bitou.derniere_action = f"🎭 TEMPÉRAMENT : {ARCHETYPES_BITOU[code]['nom']}"
        bitou.sauvegarder_memoire()
    return redirect("/?tab=mentor")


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


@app.route("/ado/acheter/<iid>", methods=["POST"])
def route_ado_acheter(iid):
    ok, msg = bitou.ado.acheter_item(bitou, iid)
    bitou.derniere_action = msg
    bitou.sauvegarder_memoire()
    return redirect("/#tab-shopping")


@app.route("/ado/perk/<pid>", methods=["POST"])
def route_ado_perk(pid):
    ok, msg = bitou.ado.choisir_perk(pid)
    bitou.derniere_action = msg
    bitou.sauvegarder_memoire()
    return redirect("/#tab-shopping")


@app.route("/vie/choisir_carriere/<cid>", methods=["POST"])
def route_choisir_carriere(cid):
    from carrieres_bitou import CARRIERES, verifier_eligibilite
    ok, msg = verifier_eligibilite(bitou, cid)
    if ok and bitou.vie.p.jour >= 84:
        bitou.vie.carriere = cid
        bitou.derniere_action = f"🎓 Nouvelle carrière : {CARRIERES[cid]['nom']}"
        bitou.sauvegarder_memoire()
    return redirect("/#tab-carrieres")


@app.route("/agenda/ajouter/<int:num>/<int:j>/<cle>", methods=["POST"])
def route_agenda_ajouter(num, j, cle):
    try:
        bitou.agenda.obtenir_semaine(num).jours[j].ajouter(cle)
        bitou.sauvegarder_memoire()
    except ValueError as e:
        bitou.agenda.dernier_bilan = f"⚠️ {e}"
    return redirect(f"/?j_ag={j}#tab-vie")


@app.route("/agenda/retirer/<int:num>/<int:j>/<int:idx>", methods=["POST"])
def route_agenda_retirer(num, j, idx):
    try:
        bitou.agenda.obtenir_semaine(num).jours[j].retirer(idx)
        bitou.sauvegarder_memoire()
    except ValueError as e:
        bitou.agenda.dernier_bilan = f"⚠️ {e}"
    return redirect(f"/?j_ag={j}#tab-vie")


@app.route("/agenda/auto/<int:num>/<int:j>", methods=["POST"])
def route_agenda_auto(num, j):
    traits = getattr(bitou.vie.p, "traits", {})
    bitou.agenda.obtenir_semaine(num).jours[j].completer_auto(traits=traits)
    bitou.sauvegarder_memoire()
    return redirect(f"/?j_ag={j}#tab-vie")


@app.route("/agenda/valider/<int:num>", methods=["POST"])
def route_agenda_valider(num):
    sem = bitou.agenda.obtenir_semaine(num)
    traits = getattr(bitou.vie.p, "traits", {})
    for jr in sem.jours:
        jr.completer_auto(traits=traits)
    sem.validee = True
    bitou.agenda.dernier_bilan = f"✅ Semaine {num + 1} validée et verrouillée !"
    bitou.sauvegarder_memoire()
    return redirect("/#tab-vie")


@app.route("/agenda/offre/<offre>", methods=["POST"])
def route_agenda_offre(offre):
    from agenda import OFFRES, creer_plan_long, enregistrer
    if offre in OFFRES and bitou.solde_usd >= OFFRES[offre]["prix"]:
        bitou.solde_usd -= OFFRES[offre]["prix"]
        sem_dep = bitou.agenda.prochain_jour // 7
        plan = creer_plan_long(offre, sem_dep, bitou.agenda.routine, getattr(bitou.vie.p, "traits", {}))
        enregistrer(bitou.agenda.plans, plan)
        bitou.agenda.plan_long = plan
        bitou.agenda.dernier_bilan = f"📆 Option {offre} activée (-{OFFRES[offre]['prix']} $) !"
        bitou.sauvegarder_memoire()
    else:
        bitou.agenda.dernier_bilan = "⚠️ Cash insuffisant pour cette option."
    return redirect("/#tab-vie")
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0



    
@app.route("/")
def racine_3d():
    bitou.vie.verifier_nouveau_jour(bitou)
    bitou.agenda.rattraper_temps(bitou)
    bitou.executer_cycle_si_pret()
    return app.send_static_file("chambre3d.html")



    
@app.route("/dashboard")
def accueil():
    bitou.vie.verifier_nouveau_jour(bitou)
    bitou.agenda.rattraper_temps(bitou)

    bitou.executer_cycle_si_pret()
    while bitou.xp >= 100:
        bitou.niveau += 1
        bitou.xp -= 100

    tab_actif = request.args.get("tab") or "accueil"
    pnl_lev = bitou.calculer_pnl_levier()
    lev_val = max(0.0, bitou.position_levier["marge"] + pnl_lev) if bitou.position_levier else 0.0
    capital_total = bitou.solde_usd + (bitou.solde_btc * bitou.prix_btc) + bitou.epargne_usd + lev_val
    winrate = round((bitou.trades_gagnes / bitou.trades_totaux) * 100) if bitou.trades_totaux > 0 else 0

    pts = bitou.courbe_capital if len(bitou.courbe_capital) >= 2 else [1000.0, capital_total]
    mn, mx = min(pts), max(pts)
    span = max(1.0, mx - mn)
    svg_points = " ".join(f"{int(i * (300 / (len(pts) - 1)))},{int(54 - ((v - mn) / span) * 48)}" for i, v in enumerate(pts))

    return render_template(
        "index.html",
        bitou=bitou,
        tab_actif=tab_actif,
        age=bitou.vie.calculer_age(bitou),
        capital_total=capital_total,
        pnl_levier=pnl_lev,
        winrate=winrate,
        svg_points=svg_points,
        profil=profil_personnalite(bitou.personnalite, bitou.connaissances),
        archetypes=ARCHETYPES_BITOU,
        ouvertures=OUVERTURES_ECHECS,
        themes=THEMES_ETUDE,
        livres=LIVRES_BIBLIO,
        lieux=LIEUX_DETENTE,
        biens=BIENS_VIE,
        html_scene_3d=generer_html_scene_3d(bitou),
        html_vie=(
            f"<div class='card' style='border-color:#a855f7;margin-bottom:10px;'>"
            f"<div style='display:flex;justify-content:space-between;align-items:center;'>"
            f"<span>🎓 <b>Projection Brevet :</b> <b style='color:#4ade80;'>{bitou.vie.score_brevet():.1f}/100</b></span>"
            f"<span style='font-size:11px;color:#94a3b8;'>Efficacité : {int(bitou.vie.p.efficacite()*100)}% • Moral : {bitou.vie.p.s['mental']:.0f}%</span>"
            f"</div></div>"
            + bitou.agenda.generer_html_agenda(bitou, int(request.args.get("j_ag", 0)))
            + bitou.vie.generer_html_vie(bitou)
        ),
        html_carrieres=generer_html_carrieres(bitou, bitou.vie.carriere),
        html_caractere=bitou.vie.generer_html_caractere(bitou),
        html_shopping=bitou.vie.generer_html_shopping(bitou),
        html_sante=bitou.vie.generer_html_sante(bitou),
        html_dynastie=bitou.vie.generer_html_dynastie(bitou),
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
    
