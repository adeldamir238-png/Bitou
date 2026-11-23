  def reflechir(self, info_marche):
    if not GEMINI_API_KEY:
      self.pensee = "Il me manque ma clé GEMINI_API_KEY !"
      return

    prompt = (
        f"Tu es Bitou, une créature virtuelle autonome (Niv.{self.niveau},"
        f" Santé:{self.sante}%, Satiété:{self.satiete}%). {info_marche}."
        " Réponds uniquement en JSON valide avec deux clés : 'pensee' (une"
        " phrase courte et vivante sur ce que tu ressens ou observes) et"
        " 'action' (choisis parmi : observer, se_reposer, analyser)."
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }

    # Modèles testés par ordre de priorité (avec secours en cas de saturation)
    modeles = ["gemini-2.5-flash", "gemini-2.5-flash-lite"]

    for tentative in range(3):
      modele_actuel = modeles[tentative % len(modeles)]
      url = f"https://googleapis.com{modele_actuel}:generateContent?key={GEMINI_API_KEY}"

      try:
        r = requests.post(url, json=payload, timeout=15)

        if r.status_code == 200:
          res = r.json()
          texte_brut = res["candidates"][0]["content"]["parts"][0]["text"]
          decision = json.loads(texte_brut)
          self.pensee = decision.get("pensee", "Je regarde les graphiques...")
          self.derniere_action = decision.get("action", "observer")
          return  # Succès, on sort de la fonction !

        elif r.status_code in:
          # Serveur occupé : on attend 4 secondes et on réessaie avec l'autre modèle
          time.sleep(4)
          continue

      except Exception:
        time.sleep(2)
        continue

    # Si les 3 essais échouent, Bitou garde une pensée naturelle sans afficher de bug
    self.pensee = (
        "Les serveurs saturent un peu, je reprends mon souffle avant la"
        " prochaine analyse..."
    )
    self.derniere_action = "se_reposer"
    
