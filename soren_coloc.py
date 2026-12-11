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
        self.solde_usd = 4000.0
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
        self.appareil_en_panne = None
        self.fiches_lecture = []
        self.livres_lus = []
        self.conscience_nutrition = 35.0
        self.envie_bitou = "✨ Mon planning est top, je me sens prêt pour la semaine !"
        self.messages_en_attente = []
        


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
        if getattr(self, "messages_en_attente", []):
            self.traiter_cycle_ia(bitou)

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
        import random
        if p.jour % 7 == 1 and not self.appareil_en_panne and random.random() < 0.02:
            self.appareil_en_panne = random.choice(["Machine à laver", "Frigo"])
            self.log_recit(f"⚠️ Panne rare (2%) : {self.appareil_en_panne} en panne !")

        if getattr(bitou, "brevet", 45) < 55:
            self.envie_bitou = "📚 J'ai besoin de réviser davantage pour le Brevet cette semaine !"
        elif p.s.get("stress", 20) > 65 or p.s.get("mental", 70) < 45:
            self.envie_bitou = "🎮 Je sature un peu... Mets-moi du repos ou un créneau console !"
        elif p.s.get("forme", 50) < 55:
            self.envie_bitou = "⚽ J'aimerais aller au sport pour me défouler et préparer le club !"
        elif self.solde_usd - bitou.solde_usd > 120:
            self.envie_bitou = "💼 Soren prend de l'avance ! Programme-moi quelques petits boulots."
        else:
            self.envie_bitou = "✨ Mon planning est top, je me sens prêt pour la semaine !"
        
    def cycle_trading_soren(self, bitou):
        prix = float(getattr(bitou, "prix_btc", 0.0))
        rsi = float(getattr(bitou, "rsi_btc", 50.0))
        if prix <= 0:
            return
        jour_jeu = getattr(bitou.vie.p, "jour", 1)
        if getattr(self, "_dernier_jour_trade_soren", 0) != jour_jeu and self.solde_usd >= 100.0:
            self._dernier_jour_trade_soren = jour_jeu
            lev = 10 if self.sang_froid >= 80 else 5
            mise = round(self.solde_usd * 0.15, 2)
            sens = "LONG" if rsi < 52 else "SHORT"
            variation = ((prix - getattr(self, "_dernier_prix_soren", prix)) / prix) * (1 if sens == "LONG" else -1)
            self._dernier_prix_soren = prix
            pnl = round(max(-mise * 0.25, min(mise * 0.40, mise * variation * lev)), 2)
            self.solde_usd = round(self.solde_usd + pnl, 2)
            self.sang_froid = min(100.0, self.sang_froid + 1.5)
            self.derniere_pensee = f"Trade quotidien {sens} x{lev} ({pnl:+.2f} $) : j'affine mes modèles !"
            self.log_recit(f"⚡ Soren trade du jour ({sens} x{lev}, mise {mise:.0f} $) : {pnl:+.2f} $.")
         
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
        elif action.startswith("lire_livre:"):
            livres = {
                "mecanique": ("Comment ça marche ?", "Poulies, engrenages et circuits : réparer l'électroménager.", "brevet", 3),
                "physique": ("Une brève histoire du temps", "Gravité, énergie et probabilités de l'univers.", "brevet", 5),
                "python": ("Apprendre à programmer avec Python", "Boucles, fonctions et automatisation de stratégies.", "complicite", 15),
                "cyber": ("L'Art de la Supercherie", "Vérifier les sources et éviter les pièges financiers.", "sang_froid", 15),
                "finance": ("Père Riche, Père Pauvre", "Distinguer les actifs qui rapportent des passifs qui coûtent.", "epargne", 20),
                "invest": ("L'Investisseur Intelligent", "Acheter sur repli fort avec marge de sécurité.", "sang_froid", 12),
                "brevet": ("Annales du Brevet Tout-en-un", "Méthodologie Maths, Français et Histoire-Géo.", "brevet", 8),
                "nutrition": ("Bien manger et garder la forme", "Équilibre glucides/protéines et conscience alimentaire.", "nutrition", 25),
                "kahneman": ("Système 1 / Système 2 (Kahneman)", "Freiner l'impulsion rapide (S1) par l'analyse lente (S2).", "sang_froid", 15),
                "yampolskiy": ("Sécurité & Contrôle de l'IA (Yampolskiy)", "Alignement, imprévisibilité et garde-fous des agents IA.", "complicite", 15),
                "spinoza": ("L'Éthique (Spinoza)", "Maîtriser ses affects par la raison et cultiver la joie active.", "mental", 15),
                "nietzsche": ("Ainsi parlait Zarathoustra (Nietzsche)", "Dépasser les épreuves et affirmer sa propre volonté.", "mental", 15),
                "freud": ("L'Interprétation du rêve (Freud)", "Décoder l'inconscient et les mécanismes psychiques.", "brevet", 4),
                "bem": ("Feeling the Future (Daryl Bem)", "Protocole expérimental, intuition et esprit critique.", "sang_froid", 8),
                "intuition": ("L'Intelligence de l'intuition", "Décider vite grâce aux heuristiques et à l'expérience.", "sang_froid", 10),
                "memoire": ("L'Art de la Mémoire (Palais Mental)", "Associations visuelles et répétition espacée.", "brevet", 6),
                
            }
            cle = action.split(":", 1)[1]
            if cle not in livres:
                return False, "Livre introuvable."
            if cle in self.livres_lus:
                return False, "Tu as déjà lu ce livre (fiche mémorisée à vie) !"
            if p.s.get("energie", 80.0) < 15:
                return False, "Trop fatigué pour lire (énergie < 15%)."
            titre, fiche, bonus_type, val = livres[cle]
            p.s["energie"] = max(0.0, p.s.get("energie", 80.0) - 10.0)
            self.livres_lus.append(cle)
            self.fiches_lecture.append({"theme": cle, "titre": titre, "lecon": fiche})
            if bonus_type == "brevet":
                bitou.brevet = min(100, getattr(bitou, "brevet", 45) + val)
            elif bonus_type == "complicite":
                self.complicite = min(100.0, self.complicite + val)
            elif bonus_type == "sang_froid":
                self.sang_froid = min(100.0, self.sang_froid + val)
            elif bonus_type == "epargne":
                bitou.epargne_usd = round(getattr(bitou, "epargne_usd", 0.0) + val, 2)
            elif bonus_type == "nutrition":
                self.conscience_nutrition = min(100.0, self.conscience_nutrition + val)
                p.s["forme"] = min(100.0, p.s.get("forme", 50.0) + 10.0)
            elif bonus_type == "mental":
             p.s["mental"] = min(100.0, p.s.get("mental", 70.0) + val)
                                 
            bitou.xp += 10
            self.log_recit(f"📖 Livre lu : « {titre} » (fiche ajoutée au carnet).")
            return True, f"Livre « {titre} » terminé ! Fiche mémorisée à vie."

        elif action == "reparer_appareil":
            if not self.appareil_en_panne:
                return False, "Aucun appareil en panne."
            app_nom = self.appareil_en_panne
            if "mecanique" in self.livres_lus:
                self.appareil_en_panne = None
                bitou.xp += 15
                self.complicite = min(100.0, self.complicite + 8.0)
                self.log_recit(f"🔧 Bitou a réparé {app_nom} gratuitement grâce à son livre de mécanique !")
                return True, f"{app_nom} réparé gratuitement (+15 XP) !"
            elif bitou.solde_usd >= 35.0:
                bitou.solde_usd = round(bitou.solde_usd - 35.0, 2)
                self.appareil_en_panne = None
                self.log_recit(f"🛠️ Réparateur payé (-35 $) pour {app_nom}.")
                return True, f"{app_nom} réparé par un technicien (-35 $)."
            return False, "Lis le livre de mécanique ou économise 35 $ !"
        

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
            "livres_lus": self.livres_lus,
            "fiches": self.fiches_lecture,
            "panne": self.appareil_en_panne,
            "envie_bitou": self.envie_bitou,
            
        }

    def parler_a_soren(self, bitou, message):
        from bitou import demander_ia
        prompt = (
            f"Tu es Soren, un jeune colocataire studieux, organisé, passionné d'informatique, de code et de trading patient long terme. "
            f"Tu parles DIRECTEMENT au joueur (le tuteur/mentor de Bitou et de la colocation) qui vient de t'écrire : « {message} ». "
            f"Ne parle pas à Bitou à la 3e personne comme s'il était là : adresse-toi directement à l'utilisateur ('tu' / 'vous') et réponds clairement à sa question en 2 à 3 phrases naturelles en français."
        )
        rep = demander_ia(prompt)
        if not rep:
            rep = "Bien reçu ! Je prends note de ton message et je continue à veiller sur nos révisions et nos investissements."
        import json, re
        m = re.search(r'\{.*\}', rep, re.DOTALL)
        if m:
            try:
                data = json.loads(m.group(0))
                rep = data.get("pensee") or data.get("reponse") or rep
            except Exception:
                pass
        rep = rep.strip().strip('"')
        self.derniere_pensee = rep
        self.confiance = min(100.0, self.confiance + 2.0)
        self.log_recit(f"🗣️ Toi → Soren : « {message} » | 🧑‍💻 Soren : « {rep} »")
        return rep
        
            

    def traiter_cycle_ia(self, bitou):
        from bitou import demander_ia
        questions = list(self.messages_en_attente)
        q_txt = ("Messages du tuteur pour Soren : " + " | ".join(questions)) if questions else "Aucun message du tuteur, Soren fait un point spontané avec Bitou."
        prompt = (
            f"Tu es Soren, colocataire studieux, organisé, codeur et trader opportuniste (stratégie patiente long terme). "
            f"Caractère: '{self.caractere_actuel()}', confiance: {self.confiance}%, capital Soren: {self.solde_usd}$ vs Bitou: {bitou.solde_usd}$. "
            f"{q_txt} Réponds en 2 à 3 phrases naturelles et bienveillantes à toutes les questions."
        )
        rep = demander_ia(prompt)
        if rep:
            self.derniere_pensee = rep
            self.messages_en_attente.clear()
            self.confiance = min(100.0, self.confiance + (3.0 if questions else 0.5))
            self.log_recit(f"🧑‍💻 Soren (cycle 10m) : « {rep} »")

    def importer_dict(self, d):
        if not isinstance(d, dict):
            return
        for k in ["confiance", "complicite", "sang_froid", "solde_usd", "solde_btc", "fauche",
                  "dette_bitou_vers_soren", "faveurs_soren", "proprete_habits", "livres_lus",
                  "fiches_lecture", "appareil_en_panne", "conscience_nutrition", "recit_absence"]:
            if k in d:
                setattr(self, k, d[k])
             
         
      
  
              
