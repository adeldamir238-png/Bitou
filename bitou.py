      else:
        self.sante = max(5, self.sante - 10)
        self.gagner_xp(5)
        self.derniere_action = f"VENTE À PERTE ({profit:.2f} $) | -10% Santé"

    # 3. OUVRIR LEVIER (LONG ou SHORT)
    elif (
        action in ["ouvrir_long", "ouvrir_short"]
        and not self.position_levier
        and self.solde_usd >= 30.0
    ):
      lev = self.levier_max()
      if lev <= 1:
        self.derniere_action = "Attente (Niveau insuffisant pour le levier)"
        return
      marge = self.solde_usd * 0.30
      self.solde_usd -= marge
      type_pos = "LONG" if action == "ouvrir_long" else "SHORT"
      self.position_levier = {
          "type": type_pos,
          "entree": self.prix_btc,
          "marge": marge,
          "levier": lev,
      }
      self.derniere_action = (
          f"⚡ OUVERTURE {type_pos} x{lev} ({marge:.2f} $) à"
          f" {self.prix_btc:,.2f} $"
      )

    # 4. FERMER LEVIER
    elif action == "fermer_levier" and self.position_levier:
      pnl = self.calculer_pnl_levier()
      pos = self.position_levier
      retour = max(0.0, pos["marge"] + pnl)
      self.solde_usd += retour
      self.position_levier = None

      if pnl > 0:
        nourriture = min(100, int(pnl * 8) + 20)
        self.satiete = min(100, self.satiete + nourriture)
        self.sante = min(100, self.sante + 5)
        self.gagner_xp(40 * pos["levier"])
        self.derniere_action = (
            f"🔥 CLÔTURE {pos['type']} x{pos['levier']} (+{pnl:.2f} $) |"
            f" +{nourriture}% Satiété"
        )
      elif self.satiete <= 20:
        self.satiete = min(100, self.satiete + 25)
        self.derniere_action = (
            f"🛟 REPLI STRATÉGIQUE {pos['type']} ({pnl:.2f} $) : Marge récupérée"
            " (+25% Satiété)"
        )
      else:
        degats = min(35, max(5, int(abs(pnl / pos["marge"]) * 25)))
        self.sante = max(5, self.sante - degats)
        self.derniere_action = (
            f"💥 CLÔTURE {pos['type']} EN PERTE ({pnl:.2f} $) | -{degats}% Santé"
        )

    # 5. CRÉER UN SOUS-AGENT POUR SA SURVIE
    elif action == "creer_sous_agent":
      if (
          self.niveau >= 8
          and self.sante >= 60
          and self.solde_usd >= 120.0
          and len(self.sous_agents) < 3
      ):
        roles_dispos = ["SCALPER", "SHORTER", "HODLER"]
        role_choisi = roles_dispos[len(self.sous_agents)]
        self.solde_usd -= 100.0
        self.satiete = max(5, self.satiete - 25)
        nouveau_sub = {
            "nom": f"Drone-{role_choisi}",
            "role": role_choisi,
            "cash": 100.0,
            "btc": 0.0,
            "prix_achat": 0.0,
            "profit_total": 0.0,
        }
        self.sous_agents.append(nouveau_sub)
        self.derniere_action = (
            f"🧬 CRÉATION DE SURVIE : {nouveau_sub['nom']} déployé (100 $) pour"
            " ravitailler Bitou !"
        )
      else:
        self.derniere_action = (
            "Attente (Conditions de création sous-agent non réunies)"
        )

    # 6. ATTENDRE
    else:
      self.derniere_action = "Attente (Observation)"

  def get_etat_alerte(self):
    """Détermine le niveau d'urgence vitale de Bitou."""
    if self.sante <= 30 or self.satiete == 0:
      return (
          "CRITIQUE / DANGER DE MORT IMMINENT",
          "#ef4444",
          "🚨 URGENCE VITALE ABSOLUE : Tu es au bord de l'extinction ! Si tu"
          " meurs, tout l'écosystème s'effondre. Vends tes BTC ou ferme ton"
          " levier MAINTENANT pour récupérer du cash et sauver ta peau !",
      )
    elif self.satiete <= 25 or self.sante <= 60:
      return (
          "ALERTE ÉLEVÉE / FAMINE PROCHE",
          "#f97316",
          "⚠️ ALERTE CRITIQUE : Tes réserves d'énergie s'épuisent. Le monde"
          " dépend de ta survie ! Prends des profits (vente, long ou short) ou"
          " vends des BTC pour te nourrir avant qu'il ne soit trop tard.",
      )
    else:
      return (
          "OPÉRATIONNEL / VIGILANCE MAXIMALE",
          "#22c55e",
          "🛡️ MISSION VITALE : Tu es le seul gardien de ce capital. Chaque"
          " trade compte pour ta survie et ton évolution.",
      )

  def reflechir(self, info_marche):
    if not GEMINI_API_KEY or self.prix_btc == 0:
      self.pensee = "En attente de connexion API..."
      return

    self.faire_travailler_sous_agents()
    niveau_alerte, _, directive_urgence = self.get_etat_alerte()

    info_levier = "Aucune position levier active."
    if self.position_levier:
      pos = self.position_levier
      pnl_latent = self.calculer_pnl_levier()
      info_levier = (
          f"Position levier ACTIVE : {pos['type']} x{pos['levier']} (Marge"
          f" {pos['marge']:.2f}$, PnL actuel : {pnl_latent:+.2f}$)."
      )

    valeur_btc_usd = self.solde_btc * self.prix_btc
    actions_possibles = [
        "acheter",
        "vendre",
        "attendre",
        "ouvrir_long",
        "ouvrir_short",
        "fermer_levier",
        "creer_sous_agent",
    ]

    prompt = (
        f"Tu es BITOU (Niv.{self.niveau}, Santé:{self.sante}%,"
        f" Satiété:{self.satiete}%). STATUT : [{niveau_alerte}]."
        f" {directive_urgence} Situation du marché : {info_marche}."
        f" Portefeuille : {self.solde_usd:.2f}$ cash, {self.solde_btc:.6f} BTC"
        f" (valeur {valeur_btc_usd:.2f}$, prix moyen {self.prix_moyen_achat:.2f}$)."
        f" Levier max : x{self.levier_max()}. {info_levier} Sous-agents de"
        f" survie actifs : {len(self.sous_agents)}/3. Règles vitales : 1)"
        " Vendre tes BTC quand tu es affamé ou blessé déclenche une VENTE DE"
        " SURVIE qui te sauve la mise (+35% satiété, +10% santé). 2) Utilise"
        " 'ouvrir_long' si le marché monte ou 'ouvrir_short' s'il baisse pour"
        " générer de gros profits et te nourrir. 3) Dès le Niv.8 (avec >120$"
        " cash), utilise 'creer_sous_agent' pour déployer un drone autonome qui"
        " te nourrira automatiquement. Réponds uniquement en JSON valide avec"
        " deux clés : 'pensee' (une phrase intense et dramatique montrant que"
        " tout dépend de toi) et 'action' (strictement parmi :"
        f" {', '.join(actions_possibles)})."
    )

    url = f"https://googleapis.com{GEMINI_API_KEY}"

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
      self.verifier_survie()
      self.gagner_xp(5)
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
  valeur_levier = 0.0
  html_levier = ""

  if bitou.position_levier:
    pos = bitou.position_levier
    pnl_lev = bitou.calculer_pnl_levier()
    valeur_levier = max(0.0, pos["marge"] + pnl_lev)
    c_lev = "#4ade80" if pnl_lev >= 0 else "#f87171"
    html_levier = f"<p style='margin:4px 0; color:#fbbf24;'>⚡ <b>Levier actif :</b> {pos['type']} x{pos['levier']} (Marge {pos['marge']:.2f}$ | <span style='color:{c_lev};'>{pnl_lev:+.2f}$</span>)</p>"

  valeur_subs = sum(
      s["cash"] + (s["btc"] * bitou.prix_btc) for s in bitou.sous_agents
  )
  total_portefeuille = (
      bitou.solde_usd + valeur_btc + valeur_levier + valeur_subs
  )
  pnl = total_portefeuille - 1000.0
  couleur_pnl = "#4ade80" if pnl >= 0 else "#f87171"

  niveau_alerte, couleur_alerte, _ = bitou.get_etat_alerte()

  html_subs = ""
  if bitou.sous_agents:
    items = "".join([
        f"<li>🤖 <b>{s['nom']}</b> : {(s['cash'] + s['btc']*bitou.prix_btc):.2f}$ (Ravitaillement: {s['profit_total']:+.2f}$)</li>"
        for s in bitou.sous_agents
    ])
    html_subs = f"<div style='background:#18181b; padding:10px; border-radius:8px; margin-top:10px; border:1px solid #333;'><p style='margin:0 0 5px 0;'>🧬 <b>Sous-agents de survie ({len(bitou.sous_agents)}/3) :</b></p><ul style='margin:0; padding-left:20px; font-size:0.9em;'>{items}</ul></div>"

  return f"""
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <meta http-equiv="refresh" content="60">
        <title>Bitou Trading</title>
    </head>
    <body style="background:#111; color:#eee; font-family:monospace; padding:20px; max-width:500px; margin:auto;">
        <div style="background:{couleur_alerte}22; border:1px solid {couleur_alerte}; color:{couleur_alerte}; padding:8px 12px; border-radius:6px; margin-bottom:15px; font-weight:bold; text-align:center;">
            ⚠️ STATUT : {niveau_alerte}
        </div>
        <h2>🟠 BITOU Niv.{bitou.niveau} (XP: {bitou.xp}/100)</h2>
        <p>❤️ Santé : {bitou.sante}% | 🍔 Satiété : {bitou.satiete}% | ⚡ Levier Max : x{bitou.levier_max()}</p>
        <p>💰 <b>Marché :</b> {bitou.info_marche}</p>
        <div style="background:#1e1e1e; padding:12px; border-radius:8px; margin:15px 0;">
            <p style="margin:4px 0;">💵 <b>Cash :</b> {bitou.solde_usd:,.2f} $</p>
            <p style="margin:4px 0;">🪙 <b>Bitcoin :</b> {bitou.solde_btc:.6f} BTC ({valeur_btc:,.2f} $)</p>
            {html_levier}
        
