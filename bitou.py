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

    url = "".join([
        "https://generativelanguage.googleapis",
        ".com/v1beta/models/gemini-2.5-flash-lite:generateContent?key=",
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
      
