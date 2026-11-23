  def lire_marche(self):
    sources = [
        (
            "https://coincap.io",
            lambda d: float(d["data"]["priceUsd"]),
        ),
        (
            "https://gemini.com",
            lambda d: float(d["last"]),
        ),
        (
            "https://blockchain.info",
            lambda d: float(d),
        ),
    ]

    dernier_statut = ""
    for url, extracteur in sources:
      try:
        r = requests.get(url, timeout=10)
        texte = r.text.strip()
        dernier_statut = f"{r.status_code}:{texte[:45]}"
        if r.status_code == 200 and texte:
          if url.endswith("24hrprice"):
            self.prix_btc = float(texte)
          else:
            self.prix_btc = extracteur(r.json())
          break
      except Exception as e:
        dernier_statut = f"{type(e).__name__}:{r.text[:35] if 'r' in locals() else e}"

    if self.prix_btc == 0:
      self.info_marche = f"Indisponible [{dernier_statut}]"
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
    
