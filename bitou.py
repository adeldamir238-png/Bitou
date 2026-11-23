  def lire_marche(self):
    headers = {"User-Agent": "BitouBot/1.0"}
    try:
      # 1. Source principale : Kraken
      url = "https://kraken.com"
      r = requests.get(url, headers=headers, timeout=10)
      data = r.json()
      self.prix_btc = float(data["result"]["XXBTZUSD"]["c"][0])
    except Exception:
      try:
        # 2. Source de secours : CoinGecko
        url_cg = "https://coingecko.com"
        r = requests.get(url_cg, headers=headers, timeout=10)
        self.prix_btc = float(r.json()["bitcoin"]["usd"])
      except Exception as e:
        self.info_marche = f"Erreur marché : {e}"
        return self.info_marche

    self.historique_prix.append(self.prix_btc)
    if len(self.historique_prix) > 10:
      self.historique_prix.pop(0)

    variation = 0.0
    if len(self.historique_prix) > 1:
      premier = self.historique_prix[0]
      variation = ((self.prix_btc - premier) / premier) * 100

    self.info_marche = (
        f"Bitcoin : {self.prix_btc:,.2f} $ (Tendance récente :"
        f" {variation:+.2f}%)"
    )
    return self.info_marche
    
