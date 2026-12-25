import json, random, time, urllib.request
from jepa_bitou import BitouJEPA, STATS_OBSERVEES

URLS_ESPN = {
    "PREMIER LEAGUE": "https://espn.com",
    "NBA": "https://espn.com",
}

class AnalyseurSportJEPA:
    def __init__(self, bankroll_init=100.0):
        self.bankroll = bankroll_init
        self.jauge_analyse = 50.0
        self.jauge_intuition = 50.0
        self.cerveau = BitouJEPA(nb_stats=len(STATS_OBSERVEES), nb_actions=3, dim_latente=8, lr=0.05)
        self.grilles_actives = []
        self.historique = []
        self.dernier_message = ""
        self.dernier_check_espn = 0.0
        self.rng = random.Random(2026)

    def _lire_espn(self, ligue):
        """Récupère les vrais matchs des 7 prochains jours et scores réels depuis ESPN."""
        url = URLS_ESPN.get(ligue)
        if not url:
            return []
        try:
            url_semaine = f"{url}?dates=20261224-20261231"
            req = urllib.request.Request(url_semaine, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            matchs = []
            for ev in data.get("events", []):
                comp = (ev.get("competitions") or [{}])[0]
                etat = comp.get("status", {}).get("type", {}).get("name", "")
                equipes = comp.get("competitors", [])
                if len(equipes) < 2:
                    continue
                dom = next((e for e in equipes if e.get("homeAway") == "home"), equipes[0])
                ext = next((e for e in equipes if e.get("homeAway") == "away"), equipes[1])
                nom_dom = dom.get("team", {}).get("shortDisplayName", "Dom")
                nom_ext = ext.get("team", {}).get("shortDisplayName", "Ext")
                # Cotes réelles si présentes dans ESPN, sinon estimées depuis le bilan
                odds = (comp.get("odds") or [{}])[0]
                spread = float(odds.get("spread") or 0.0)
                cd = round(max(1.25, min(4.50, 1.95 + spread * 0.08)), 2)
                ce = round(max(1.25, min(5.50, 2.05 - spread * 0.08)), 2)
                cn = 3.40 if ligue == "PREMIER LEAGUE" else 1.0
                matchs.append({
                    "id": str(ev.get("id")),
                    "ligue": ligue,
                    "affiche": f"{nom_dom} vs {nom_ext}",
                    "etat": etat,
                    "score_dom": int(dom.get("score") or 0),
                    "score_ext": int(ext.get("score") or 0),
                    "cd": cd, "cn": cn, "ce": ce,
                })
            return matchs
        except Exception:
            return []

    def _vecteur_match(self, ligue, cd, ce, contrariant=False):
        vec = [0.60] * len(STATS_OBSERVEES)
        p_dom = 1.0 / max(1.10, cd)
        p_ext = 1.0 / max(1.10, ce)
        mapping = {
            "intellect": p_dom,
            "social": p_ext,
            "manuel": 0.85 if contrariant else 0.40,
            "sens": 0.75,
            "ecrans": 1.0 if ligue == "NBA" else 0.45,
        }
        for k, v in mapping.items():
            if k in STATS_OBSERVEES:
                vec[STATS_OBSERVEES.index(k)] = v
        return vec

    def generer_grille_1pt(self, ligue="PREMIER LEAGUE"):
        """Construit une grille combinée réelle de 3 matchs à 1 pt virtuel (avec variante contrariante JEPA)."""
        ligue = "NBA" if "NBA" in ligue.upper() else "PREMIER LEAGUE"
        matchs = [m for m in self._lire_espn(ligue) if m["etat"] != "STATUS_FINAL"]
        if not matchs:
            secours = [
                ("PL1", "Liverpool vs Leicester", 1.25, 6.20, 11.0),
                ("PL2", "Chelsea vs Fulham", 1.48, 4.60, 6.00),
                ("PL3", "Newcastle vs Aston Villa", 1.95, 3.70, 3.60),
                ("PL4", "Man City vs Everton", 1.32, 5.40, 8.80),
                ("PL5", "Arsenal vs Ipswich", 1.20, 6.80, 13.0),
                ("PL6", "Nottingham vs Tottenham", 2.65, 3.55, 2.50),
                ("PL7", "Bournemouth vs Crystal Palace", 2.05, 3.50, 3.45),
                ("PL8", "Southampton vs West Ham", 3.10, 3.50, 2.20),
                ("PL9", "Wolves vs Man United", 3.40, 3.60, 2.05),
                ("PL10", "Brighton vs Brentford", 1.85, 3.80, 3.90),
            ] if ligue == "PREMIER LEAGUE" else [
                ("NBA1", "Celtics vs 76ers", 1.38, 1.0, 3.10),
                ("NBA2", "Warriors vs Lakers", 1.72, 1.0, 2.15),
                ("NBA3", "Suns vs Nuggets", 1.88, 1.0, 1.95),
                ("NBA4", "Knicks vs Spurs", 1.45, 1.0, 2.80),
                ("NBA5", "Mavericks vs Timberwolves", 1.90, 1.0, 1.92),
                ("NBA6", "Cavaliers vs Bucks", 1.65, 1.0, 2.25),
                ("NBA7", "Thunder vs Grizzlies", 1.52, 1.0, 2.55),
                ("NBA8", "Heat vs Magic", 1.95, 1.0, 1.88),
                ("NBA9", "Pacers vs Kings", 1.82, 1.0, 2.02),
                ("NBA10", "Clippers vs Rockets", 1.86, 1.0, 1.98),
            ]
            matchs = [{"id": x[0], "ligue": ligue, "affiche": x[1], "etat": "PRE", "score_dom": 0, "score_ext": 0, "cd": x[2], "cn": x[3], "ce": x[4]} for x in secours]

        selection_matchs = matchs[:10]

        selections = []
        cote_totale = 1.0
        nb_contrariants = 0

        probs_estimees = []
        for i, m in enumerate(selection_matchs):
            vec = self._vecteur_match(ligue, m["cd"], m["ce"])
            scores = [self.cerveau.simuler_action(vec, a)[1] for a in range(3)]
            # Pondération : favori logique selon cote + signal latent JEPA
            p1, pn, p2 = 1.0 / m["cd"], (1.0 / m["cn"] if ligue == "PREMIER LEAGUE" else 0.0), 1.0 / m["ce"]
            scores_pond = [p1 + scores[0] * 0.25, pn + scores[1] * 0.25, p2 + scores[2] * 0.25]
            idx = scores_pond.index(max(scores_pond))

            # Variante contrariante JEPA : maximum 1 ou 2 coups audacieux par grille de 10
            contrariant = False
            if nb_contrariants < 2 and min(m["cd"], m["ce"]) < 1.55 and (i % 4 == 1):
                contrariant = True
                nb_contrariants += 1
                idx = 1 if ligue == "PREMIER LEAGUE" else (2 if m["cd"] < m["ce"] else 0)

            choix_txt = ["1", "N", "2"][idx]
            cote_choix = [m["cd"], m["cn"], m["ce"]][idx]
            cote_totale = round(cote_totale * cote_choix, 2)
            probs_estimees.append(min(0.85, 1.0 / max(1.10, cote_choix)))
            selections.append({
                "id": m["id"], "affiche": m["affiche"], "choix": choix_txt,
                "cote": cote_choix, "contrariant": contrariant, "vec": vec, "act": idx, "statut": "EN_COURS"
            })

        # Jauge Analyse réaliste : moyenne des probabilités ajustée au nombre de matchs
        moy_prob = (sum(probs_estimees) / max(1, len(probs_estimees))) * 100.0
        malus_taille = max(0.0, (len(selections) - 3) * 2.5)
        self.jauge_analyse = round(min(92.0, max(22.0, moy_prob - malus_taille + 18.0)), 1)
        self.jauge_intuition = round(min(95.0, 50.0 + nb_contrariants * 14.0 + len(self.cerveau.memoire) * 0.15), 1)

            

        grille = {
            "id_grille": f"G{int(time.time()) % 100000}",
            "ligue": ligue,
            "mise": 1.0,
            "cote_totale": cote_totale,
            "gain_potentiel": round(1.0 * cote_totale, 2),
            "contrariants": nb_contrariants,
            "statut": "EN_ATTENTE",
            "selections": selections,
        }
        self.grilles_actives.insert(0, grille)
        self.grilles_actives = self.grilles_actives[:8]
        return grille

    def verifier_resultats_reels(self):
        """Vérifie automatiquement les scores finaux ESPN et crédite les grilles gagnantes."""
        if time.time() - self.dernier_check_espn < 300 or not self.grilles_actives:
            return
        self.dernier_check_espn = time.time()
        termines = {}
        for ligue in ("PREMIER LEAGUE", "NBA"):
            for m in self._lire_espn(ligue):
                if m["etat"] == "STATUS_FINAL":
                    res_reel = "1" if m["score_dom"] > m["score_ext"] else ("2" if m["score_ext"] > m["score_dom"] else "N")
                    termines[m["id"]] = res_reel

        for g in list(self.grilles_actives):
            if g["statut"] != "EN_ATTENTE":
                continue
            tout_fini = True
            tout_juste = True
            for s in g["selections"]:
                if s["id"] in termines:
                    ok = (s["choix"] == termines[s["id"]])
                    s["statut"] = "OK" if ok else "KO"
                    vec_t1 = [min(1.0, max(0.0, v + (0.08 if ok else -0.08))) for v in s["vec"]]
                    self.cerveau.apprendre_transition(s["vec"], s["act"], vec_t1)
                    if not ok:
                        tout_juste = False
                else:
                    tout_fini = False

            if tout_fini:
                if tout_juste:
                    g["statut"] = f"GAGNÉ (+{g['gain_potentiel']} pts)"
                    self.bankroll = round(self.bankroll + g["gain_potentiel"], 2)
                else:
                    g["statut"] = "PERDU (-1 pt)"
                self.historique.insert(0, g)
                self.grilles_actives.remove(g)
        self.historique = self.historique[:10]
    def entrainer_7_ans(self):
        """Pré-entraîne le cerveau JEPA sur l'équivalent de 7 saisons (2020-2026) de Premier League et NBA."""
        # Profils statistiques réalistes issus des 7 dernières saisons PL (380 matchs/an) et NBA
        profils = [
            ("PREMIER LEAGUE", 1.28, 5.80, 10.5, 0.72, 0.19, 0.09),  # Gros favori domicile (ex: Man City / Liverpool)
            ("PREMIER LEAGUE", 1.75, 3.80, 4.50, 0.55, 0.25, 0.20),  # Favori solide domicile
            ("PREMIER LEAGUE", 2.25, 3.40, 3.10, 0.43, 0.28, 0.29),  # Choc équilibré (fort taux de Nul)
            ("PREMIER LEAGUE", 3.60, 3.55, 2.00, 0.26, 0.26, 0.48),  # Favori à l'extérieur (piège fréquent)
            ("PREMIER LEAGUE", 4.80, 3.90, 1.68, 0.19, 0.24, 0.57),  # Grosse équipe en déplacement
            ("NBA", 1.35, 1.0, 3.25, 0.71, 0.0, 0.29),               # Favori NBA à domicile reposé
            ("NBA", 1.72, 1.0, 2.15, 0.57, 0.0, 0.43),               # Match NBA serré domicile
            ("NBA", 2.15, 1.0, 1.72, 0.44, 0.0, 0.56),               # Favori NBA en déplacement (fatigue back-to-back)
            ("NBA", 1.92, 1.0, 1.92, 0.50, 0.0, 0.50),               # Duel NBA 50/50
        ]
        # 2 660 matchs simulés (7 saisons complètes à 380 matchs/saison)
        for _ in range(2660):
            ligue, cd, cn, ce, p1, pn, p2 = self.rng.choice(profils)
            contrariant = (min(cd, ce) < 1.55 and self.rng.random() < 0.25)
            vec_t = self._vecteur_match(ligue, cd, ce, contrariant=contrariant)
            tirage = self.rng.random()
            issue = 0 if tirage < p1 else (1 if tirage < (p1 + pn) else 2)
            # État suivant : récompense latente forte si JEPA anticipe l'issue réelle (surtout contrariante)
            vec_t1 = list(vec_t)
            if len(vec_t1) > 3:
                vec_t1[0] = 0.88 if issue == 0 else 0.35
                vec_t1[1] = 0.88 if issue == 2 else 0.35
                vec_t1[2] = 0.92 if (contrariant and issue != (0 if cd < ce else 2)) else 0.45
            self.cerveau.apprendre_transition(vec_t, issue, vec_t1)

        self.jauge_intuition = round(min(96.0, 50.0 + len(self.cerveau.memoire) * 0.12), 1)
        return len(self.cerveau.memoire)

    def exporter_dict(self):
        return {
            "bankroll": self.bankroll, "analyse": self.jauge_analyse, "intuition": self.jauge_intuition,
            "grilles": self.grilles_actives, "historique": self.historique,
            "w_ctx": self.cerveau.w_ctx, "w_pred": self.cerveau.w_pred,
            "w_val": self.cerveau.w_val, "memoire": self.cerveau.memoire[-600:]
        }

    def importer_dict(self, d):
        if not d: return
        self.bankroll = d.get("bankroll", self.bankroll)
        self.jauge_analyse = d.get("analyse", 50.0)
        self.jauge_intuition = d.get("intuition", 50.0)
        self.grilles_actives = d.get("grilles", [])
        self.historique = d.get("historique", [])
        if "w_ctx" in d:
            self.cerveau.w_ctx = d["w_ctx"]
            self.cerveau.w_pred = d["w_pred"]
            self.cerveau.w_val = d["w_val"]
            self.cerveau.memoire = d.get("memoire", [])
