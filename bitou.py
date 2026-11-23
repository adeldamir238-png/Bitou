import json
import os
import threading
import time
import urllib.request
from flask import Flask

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")


class Bitou:

  def __init__(self):
    self.niveau = 1
    self.xp = 0
    self.sante = 100
    self.satiete = 80
    self.pensee = "Je me réveille dans le cloud !"
    self.derniere_action = "Initialisation"
    self.prix_btc = 0.0

  def lire_kraken(self):
    try:
      url = "https://kraken.com"
      req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
      with urllib.request.urlopen(req, timeout=10) as r:
        res = json.loads(r.read().decode())
        donnees = next(iter(res["result"].values()))
        self.prix_btc = float(next(iter(donnees["c"])))
        return f"Prix actuel du Bitcoin : {self.prix_btc} $"
    except Exception as e:
      return f"Erreur lecture marché : {e}"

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

    url = f"https://googleapis.com{GEMINI_API_KEY}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }

    try:
      req = urllib.request.Request(
          url,
          data=json.dumps(payload).encode("utf-8"),
          headers={"Content-Type": "application/json"},
          method="POST",
      )
      with urllib.request.urlopen(req, timeout=15) as r:
        res = json.loads(r.read().decode())
        candidat = next(iter(res["candidates"]))
        partie = next(iter(candidat["content"]["parts"]))
        decision = json.loads(partie["text"])

        self.pensee = decision.get("pensee", "...")
        self.derniere_action = decision.get("action", "observer")
        self.xp += 10
        if self.xp >= 100:
          self.niveau += 1
          self.xp = 0
    except Exception as e:
      self.pensee = f"Pause réflexion ({type(e).__name__}: {e})"


bitou = Bitou()


def boucle_autonome():
  while True:
    marche = bitou.lire_kraken()
    bitou.reflechir(marche)
    time.sleep(180)


@app.route("/")
def accueil():
  return f"""
    <html>
    <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"></head>
    <body style="background:#111; color:#eee; font-family:monospace; padding:20px;">
        <h2>🟠 BITOU Niv.{bitou.niveau} (XP: {bitou.xp}/100)</h2>
        <p>❤️ Santé : {bitou.sante}% | 🍔 Satiété : {bitou.satiete}%</p>
        <p>💰 BTC : {bitou.prix_btc} $</p>
        <hr>
        <p>💬 <b>Pensée :</b> « {bitou.pensee} »</p>
        <p>⚡ <b>Action :</b> {bitou.derniere_action}</p>
    </body>
    </html>
    """


if __name__ == "__main__":
  threading.Thread(target=boucle_autonome, daemon=True).start()
  port = int(os.environ.get("PORT", 10000))
  app.run(host="0.0.0.0", port=port)
        
