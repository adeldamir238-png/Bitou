import os
import time
import threading
from flask import Flask

# 1. Définition de la classe Bitou (collée à gauche, 0 espace)
class Bitou:
    def __init__(self, nom="Bitou"):
        self.nom = nom
        self.sante = 100      # 0 à 100
        self.faim = 0         # 0 (rassasié) à 100 (affamé)
        self.humeur = "Heureux"

    # 4 espaces d'indentation pour les méthodes de la classe
    def reflechir(self, info_marche):
        # --- COLLEZ VOTRE LOGIQUE DE TRADING ICI ---
        # Exemple :
        variation = info_marche.get("variation", 0)
        
        if variation > 0:
            self.humeur = "En pleine forme 🚀"
            self.faim = max(0, self.faim - 10)
        elif variation < -2:
            self.humeur = "Stressé 😰"
            self.sante = max(0, self.sante - 5)
        else:
            self.humeur = "Calme 😴"
            self.faim = min(100, self.faim + 2)

        print(f"[{self.nom}] Humeur: {self.humeur} | Santé: {self.sante}% | Faim: {self.faim}%")

# 2. Boucle principale du bot en arrière-plan
def lancer_bot():
    bot = Bitou()
    while True:
        # Remplacez ceci par la récupération réelle de vos données de marché
        donnees_test = {"variation": 1.2}
        bot.reflechir(donnees_test)
        time.sleep(60)  # Analyse toutes les 60 secondes

# 3. Petit serveur web obligatoire pour que Render garde le service actif
app = Flask(__name__)

@app.route("/")
def accueil():
    return "Bitou est en ligne et surveille les marchés !"

if __name__ == "__main__":
    # Lancement du bot dans un thread séparé
    thread_bot = threading.Thread(target=lancer_bot, daemon=True)
    thread_bot.start()
    
    # Démarrage du serveur web sur le port attribué par Render
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
    
