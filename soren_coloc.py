import time


class SorenColoc:
    def __init__(self):
        self.nom = "Soren"
        self.principes = [
            "Bienveillance envers Bitou",
            "Organisation et rigueur",
            "Stratégie long terme",
        ]
        self.confiance = 60.0
        self.complicite = 55.0
        self.sang_froid = 75.0
        self.solde_usd = 1000.0
        self.solde_btc = 0.0
        self.prix_achat_btc = 0.0
        self.fauche = False
        self.dette_bitou_vers_soren = 0.0
        self.dette_soren_vers_bitou = 0.0
        self.faveurs_soren = 0
        self.proprete_habits = 100.0
        self.dernier_tick_survie = time.time()
        self.dernier_jour_courses = -1
        self.repas_pris_aujourd_hui = 0
        self.dernier_jour_repas = -1
        self.derniere_pensee = "Salut Bitou ! Je prépare le planning de la semaine."
        self.position_3d = "bureau_soren"
        self.recit_absence = [
            "Soren a emménagé avec 1 000 $ et ses livres de code."
        ]

    def log_recit(self, texte):
        heure = time.strftime("%H:%M")
        entree = f"[{heure}] {texte}"
        if not self.recit_absence or self.recit_absence[0] != entree:
            self.recit_absence.insert(0, entree)
            self.recit_absence = self.recit_absence[:15]

    def capital_total(self, prix_btc):
        return round(self.solde_usd + (self.solde_btc * max(0.0, prix_btc)), 2)

    def caractere_actuel(self):
        if self.fauche:
            return "Humble & Serviable (en reconstruction)"
        if self.confiance >= 75 and self.complicite >= 70:
            return "Complice & Protecteur"
        if self.confiance < 40:
            return "Réservé & Prudent"
        return "Studieux & Stratège"
          def mettre_a_jour_survie(self, bitou):
        maintenant = time.time()
        ecoule = maintenant - self.dernier_tick_survie
        if ecoule < 120:
            return
        heures_jeu = max(1, int(ecoule // 120))
        self.dernier_tick_survie = maintenant
        p = bitou.vie.p
        inv = getattr(p, "inventaire", {})

        # Baisse naturelle faim, soif et propreté des habits
        p.s["faim"] = max(0.0, p.s.get("faim", 80.0) - 3.5 * heures_jeu)
        p.s["soif"] = max(0.0, p.s.get("soif", 80.0) - 4.5 * heures_jeu)
        self.proprete_habits = max(0.0, self.proprete_habits - 2.0 * heures_jeu)

        if self.proprete_habits < 30:
            p.s["popularite"] = max(0.0, p.s.get("popularite", 40.0) - 0.5)
            if inv.get("lessive", 0) > 0:
                inv["lessive"] -= 1
                self.proprete_habits = 100.0
                self.position_3d = "buanderie"
                self.log_recit("🧺 Soren a lancé une lessive : vos vêtements sont propres !")

        # Courses du lundi (jour 1, 8, 15...)
        if p.jour % 7 == 1 and self.dernier_jour_courses != p.jour:
            self.dernier_jour_courses = p.jour
            if bitou.solde_usd >= 20.0:
                bitou.solde_usd = round(bitou.solde_usd - 20.0, 2)
                inv["pain"] = inv.get("pain", 0) + 6
                inv["jus_fruits"] = inv.get("jus_fruits", 0) + 6
                inv["lessive"] = inv.get("lessive", 0) + 2
                self.log_recit("🛒 Courses du lundi (-20 $) : pain, jus et lessive rangés.")

        # Réflexe automatique boire et manger (3 repas/jour)
        if p.jour != self.dernier_jour_repas:
            self.dernier_jour_repas = p.jour
            self.repas_pris_aujourd_hui = 0

        if p.s["soif"] < 40:
            if inv.get("jus_fruits", 0) > 0:
                inv["jus_fruits"] -= 1
                p.s["soif"] = min(100.0, p.s["soif"] + 45.0)
                self.log_recit("🧃 Bitou a bu un jus de fruits pris dans le frigo.")
            elif bitou.solde_usd >= 3.0:
                bitou.solde_usd = round(bitou.solde_usd - 3.0, 2)
                p.s["soif"] = min(100.0, p.s["soif"] + 40.0)
                self.log_recit("💧 Bitou s'est acheté une boisson fraîche (-3 $).")

        if p.s["faim"] < 45 and self.repas_pris_aujourd_hui < 3:
            self.repas_pris_aujourd_hui += 1
            if inv.get("pain", 0) > 0:
                inv["pain"] -= 1
                p.s["faim"] = min(100.0, p.s["faim"] + 40.0)
                p.s["energie"] = min(100.0, p.s.get("energie", 80.0) + 12.0)
                self.position_3d = "table_repas"
                self.log_recit(f"🥖 Repas {self.repas_pris_aujourd_hui}/3 pris à table.")
            elif bitou.solde_usd >= 8.0:
                bitou.solde_usd = round(bitou.solde_usd - 8.0, 2)
                p.s["faim"] = min(100.0, p.s["faim"] + 45.0)
                p.s["energie"] = min(100.0, p.s.get("energie", 80.0) + 15.0)
                self.log_recit(f"🍽 Repas {self.repas_pris_aujourd_hui}/3 acheté en ville (-8 $).")
            elif self.solde_usd >= 10.0 and self.confiance >= 40:
                self.solde_usd = round(self.solde_usd - 8.0, 2)
                p.s["faim"] = min(100.0, p.s["faim"] + 40.0)
                self.complicite = min(100.0, self.complicite + 3.0)
                self.log_recit("🤝 Frigo vide et Bitou sans cash : Soren lui a payé son repas !")

        if p.s["faim"] <= 5 or p.s["soif"] <= 5:
            p.s["sante"] = max(0.0, p.s.get("sante", 100.0) - 4.0)
            p.s["energie"] = max(0.0, p.s.get("energie", 80.0) - 6.0)
                def cycle_trading_soren(self, bitou):
        prix = float(getattr(bitou, "prix_btc", 0.0))
        rsi = float(getattr(bitou, "rsi_btc", 50.0))
        if prix <= 0:
            return
        if self.fauche:
            self.solde_usd = round(self.solde_usd + 12.0, 2)
            self.faveurs_soren += 1
            self.log_recit("🧹 Soren (fauché) a rangé la chambre et gagné +12 $.")
            if self.solde_usd >= 100.0:
                self.fauche = False
                self.log_recit("💪 Soren s'est refait (100 $) et reprend la compétition !")
            return

        if rsi < 38 and self.solde_usd >= 100.0:
            mise = round(self.solde_usd * 0.35, 2)
            btc = (mise * 0.999) / prix
            tot_btc = self.solde_btc + btc
            self.prix_achat_btc = ((self.solde_btc * self.prix_achat_btc) + mise) / tot_btc
            self.solde_btc = tot_btc
            self.solde_usd = round(self.solde_usd - mise, 2)
            self.position_3d = "trading"
            self.derniere_pensee = f"Opportunité RSI {rsi:.0f} : j'accumule pour le long terme."
            self.log_recit(f"📈 Soren saisit un repli BTC (RSI {rsi:.0f}) : achat de {mise:.0f} $.")
        elif self.solde_btc > 0.00001 and self.prix_achat_btc > 0:
            gain_pct = ((prix - self.prix_achat_btc) / self.prix_achat_btc) * 100
            if gain_pct >= 6.0 and rsi > 68:
                vente = round(self.solde_btc * prix * 0.999, 2)
                profit = round(vente - (self.solde_btc * self.prix_achat_btc), 2)
                self.solde_usd = round(self.solde_usd + vente, 2)
                self.solde_btc = 0.0
                self.prix_achat_btc = 0.0
                self.derniere_pensee = f"Prise de profit patiente (+{profit:.0f} $). À toi de jouer Bitou !"
                self.log_recit(f"💰 Soren encaisse +{profit:.0f} $ sur sa position long terme.")

        if self.capital_total(prix) < 15.0:
            self.fauche = True
            self.solde_usd = 0.0
            self.solde_btc = 0.0
            self.log_recit("📉 Soren est à sec ! Il passe en mode reconstruction (Option A).")

    def action_interaction(self, bitou, action):
        p = bitou.vie.p
        if action == "emprunter_soren":
            if self.fauche or self.solde_usd < 60.0:
                return False, "Soren n'a pas assez de cash à prêter."
            if self.confiance < 35:
                return False, "Soren hésite : rembourse d'abord ta dette ou gagne sa confiance."
            self.solde_usd = round(self.solde_usd - 50.0, 2)
            bitou.solde_usd = round(bitou.solde_usd + 50.0, 2)
            self.dette_bitou_vers_soren += 50.0
            self.confiance = max(0.0, self.confiance - 5.0)
            self.derniere_pensee = "Tiens 50 $, je te fais confiance pour me les rendre."
            self.log_recit("💸 Soren a prêté 50 $ à Bitou.")
            return True, "Prêt de 50 $ accordé par Soren !"

        elif action == "rembourser_soren":
            if self.dette_bitou_vers_soren <= 0:
                return False, "Tu ne dois rien à Soren."
            montant = min(bitou.solde_usd, self.dette_bitou_vers_soren)
            if montant <= 0:
                return False, "Pas assez de cash pour rembourser."
            bitou.solde_usd = round(bitou.solde_usd - montant, 2)
            self.solde_usd = round(self.solde_usd + montant, 2)
            self.dette_bitou_vers_soren = round(self.dette_bitou_vers_soren - montant, 2)
            self.confiance = min(100.0, self.confiance + 12.0)
            self.complicite = min(100.0, self.complicite + 6.0)
            self.derniere_pensee = "Parole tenue ! Tu gagnes mon respect."
            self.log_recit(f"✅ Bitou a remboursé {montant:.0f} $ à Soren (+Confiance).")
            return True, f"Remboursé {montant:.0f} $ à Soren !"

        elif action == "service_soren":
            if p.s.get("energie", 80.0) < 15:
                return False, "Trop fatigué pour rendre service."
            p.s["energie"] = max(0.0, p.s.get("energie", 80.0) - 10.0)
            self.faveurs_soren += 1
            self.confiance = min(100.0, self.confiance + 8.0)
            self.complicite = min(100.0, self.complicite + 10.0)
            self.proprete_habits = 100.0
            self.derniere_pensee = "Merci pour le coup de main, je te revaudrai ça !"
            self.log_recit("🤝 Bitou a rendu service à Soren (ménage/lessive) : complicité en hausse.")
            return True, "Service rendu à Soren !"

        elif action == "reviser_duo":
            if p.s.get("energie", 80.0) < 15:
                return False, "Pas assez d'énergie pour réviser."
            p.s["energie"] = max(0.0, p.s.get("energie", 80.0) - 10.0)
            p.s["intellect"] = min(100.0, p.s.get("intellect", 10.0) + 4.0)
            bitou.xp += 12
            self.complicite = min(100.0, self.complicite + 5.0)
            self.position_3d = "bureau_soren"
            self.derniere_pensee = "On révise le Brevet et le code ensemble, c'est carré."
            self.log_recit("📚 Session révisions & code en duo entre Bitou et Soren (+12 XP).")
            return True, "Révisions en duo terminées (+12 XP) !"

        return False, "Action inconnue."

    def exporter_dict(self):
        return {
            "nom": self.nom,
            "principes": self.principes,
            "caractere": self.caractere_actuel(),
            "confiance": round(self.confiance, 1),
            "complicite": round(self.complicite, 1),
            "sang_froid": round(self.sang_froid, 1),
            "solde_usd": self.solde_usd,
            "solde_btc": round(self.solde_btc, 6),
            "fauche": self.fauche,
            "dette_bitou": self.dette_bitou_vers_soren,
            "faveurs": self.faveurs_soren,
            "proprete_habits": round(self.proprete_habits, 1),
            "repas_jour": self.repas_pris_aujourd_hui,
            "pensee": self.derniere_pensee,
            "position_3d": self.position_3d,
            "recit": self.recit_absence,
        }
      
  }
              
