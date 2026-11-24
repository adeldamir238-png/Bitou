  def executer_ordre(self, action):
    frais = 0.001
    if action == "acheter" and self.solde_usd >= 20.0 and self.prix_btc > 0:
      mise = self.solde_usd * 0.25
      btc = (mise * (1 - frais)) / self.prix_btc
      self.prix_moyen_achat = ((self.solde_btc * self.prix_moyen_achat) + mise) / (self.solde_btc + btc)
      self.solde_btc += btc
      self.solde_usd -= mise
      self.derniere_action = f"ACHAT de {btc:.6f} BTC à {self.prix_btc:,.2f} $"
      self.satiete = min(100, self.satiete + 5)

    elif action == "vendre" and self.solde_btc > 0.00001 and self.prix_btc > 0:
      vente = (self.solde_btc * self.prix_btc) * (1 - frais)
      profit = vente - (self.solde_btc * self.prix_moyen_achat)
      self.solde_usd += vente
      self.solde_btc, self.prix_moyen_achat = 0.0, 0.0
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
      else:
        self.derniere_action = "Attente (Niv.3 requis pour levier)"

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
      self.solde_usd -= 100.0
      self.satiete = max(5, self.satiete - 20)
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
    url = f"https://googleapis.com{GEMINI_API_KEY}"
    try:
      r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}, timeout=15)
      if r.status_code != 200:
        self.pensee = f"Code {r.status_code} : {r.text[:100]}"
        return
      cand = next(iter(r.json()["candidates"]))
      part = next(iter(cand["content"]["parts"]))
      dec = json.loads(part["text"])
      self.pensee = dec.get("pensee", "...")
      self.executer_ordre(dec.get("action", "attendre").lower().strip())
      if self.satiete > 0: self.xp += 5
      while self.xp >= 100:
        self.niveau += 1
        self.xp -= 100
      self.sauvegarder_memoire()
    except Exception as e:
      self.pensee = f"Pause réflexion ({type(e).__name__}: {e})"


bitou = Bitou()


def boucle_autonome():
  while True:
    bitou.reflechir(bitou.lire_marche())
    time.sleep(300)


@app.route("/ping")
def ping():
  return "OK", 200


@app.route("/")
def accueil():
  val_btc = bitou.solde_btc * bitou.prix_btc
  pnl_l = bitou.calculer_pnl_levier()
  val_lev = max(0.0, bitou.position_levier["marge"] + pnl_l) if bitou.position_levier else 0.0
  val_subs = sum(s["cash"] + (s["btc"] * bitou.prix_btc) for s in bitou.sous_agents)
  tot = bitou.solde_usd + val_btc + val_lev + val_subs
  pnl = tot - 1000.0
  c_pnl = "#4ade80" if pnl >= 0 else "#f87171"
  alerte_txt = "🚨 DANGER DE MORT" if (bitou.sante <= 30 or bitou.satiete == 0) else ("⚠️ FAMINE PROCHE" if bitou.satiete <= 25 else "🛡️ VIGILANCE MAXIMALE")
  c_al = "#ef4444" if (bitou.sante <= 30 or bitou.satiete == 0) else ("#f97316" if bitou.satiete <= 25 else "#22c55e")
  html_lev = f"<p style='margin:4px 0; color:#fbbf24;'>⚡ <b>Levier :</b> {bitou.position_levier['type']} x{bitou.position_levier['levier']} ({pnl_l:+.2f}$)</p>" if bitou.position_levier else ""
  html_subs = f"<p style='margin:4px 0; color:#60a5fa;'>🧬 <b>Sous-agents actifs :</b> {len(bitou.sous_agents)}/3 ({val_subs:.2f}$)</p>" if bitou.sous_agents else ""
  return f"""<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="60"><title>Bitou Trading</title></head>
  <body style="background:#111; color:#eee; font-family:monospace; padding:20px; max-width:500px; margin:auto;">
    <div style="background:{c_al}22; border:1px solid {c_al}; color:{c_al}; padding:8px; border-radius:6px; margin-bottom:12px; font-weight:bold; text-align:center;">{alerte_txt}</div>
    <h2>🟠 BITOU Niv.{bitou.niveau} (XP: {bitou.xp}/100)</h2>
    <p>❤️ Santé : {bitou.sante}% | 🍔 Satiété : {bitou.satiete}% | ⚡ Levier Max : x{bitou.levier_max()}</p>
    <p>💰 <b>Marché :</b> {bitou.info_marche}</p>
    <div style="background:#1e1e1e; padding:12px; border-radius:8px; margin:15px 0;">
      <p style="margin:4px 0;">💵 <b>Cash :</b> {bitou.solde_usd:,.2f} $</p>
      <p style="margin:4px 0;">🪙 <b>Bitcoin :</b> {bitou.solde_btc:.6f} BTC ({val_btc:,.2f} $)</p>{html_lev}{html_subs}
      <p style="margin:8px 0 0 0; font-size:1.1em;">📊 <b>Total : {tot:,.2f} $</b> (<span style="color:{c_pnl};">{pnl:+.2f} $</span>)</p>
    </div><hr style="border-color:#333;">
    <p>💬 <b>Pensée :</b> « {bitou.pensee} »</p>
    <p>⚡ <b>Dernière action :</b> {bitou.derniere_action}</p>
    <p style="color:#666; font-size:0.8em; margin-top:20px;">Actualisation auto toutes les 60s • Cycle IA : 5 min</p>
  </body></html>"""


if __name__ == "__main__":
  threading.Thread(target=boucle_autonome, daemon=True).start()
  app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
      
