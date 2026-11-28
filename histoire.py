import random

SCENES_PARENTS = [
    {
        "id": "maman_diner",
        "personnage": "👩 Maman (à la porte de la chambre)",
        "texte": "« Bitou, le dîner est prêt ! Éteins tes graphiques cinq minutes et viens manger avec nous en bas. »",
        "choix_a": {
            "label": "🍽️ Descendre manger en famille",
            "perso": 12,
            "sante": 8,
            "satiete": 25,
            "xp": 3,
            "usd": 0,
            "reponse": "Tu partages le repas en famille et racontes tes projets : ton sens du contact progresse !"
        },
        "choix_b": {
            "label": "💻 Rester devant le code blockchain",
            "perso": -12,
            "sante": -5,
            "satiete": -5,
            "xp": 14,
            "usd": 0,
            "reponse": "Tu restes concentré sur les blocs on-chain : ta maîtrise technique grimpe en flèche."
        }
    },
    {
        "id": "papa_electricite",
        "personnage": "👨 Papa (facture à la main)",
        "texte": "« Ton ordinateur tourne jour et nuit ! Soit tu participes de 15 $ au courant, soit tu m'expliques comment marche ton truc. »",
        "choix_a": {
            "label": "🗣️ Lui présenter ta stratégie comme un pro",
            "perso": 15,
            "sante": 0,
            "satiete": 0,
            "xp": 8,
            "usd": 0,
            "reponse": "Papa est bluffé par ton aisance orale et décide de t'offrir l'électricité ce mois-ci !"
        },
        "choix_b": {
            "label": "💵 Payer 15 $ sans discuter et retourner coder",
            "perso": -10,
            "sante": 0,
            "satiete": 0,
            "xp": 10,
            "usd": -15,
            "reponse": "Tu règles la facture en silence pour garder ta tranquillité dans ta chambre."
        }
    },
    {
        "id": "sortie_amis",
        "personnage": "📱 Message des amis",
        "texte": "« On sort en ville ce soir ! Viens décompresser loin de ton écran. »",
        "choix_a": {
            "label": "🥂 Sortir en ville réseauter (-20 $ / fatigue)",
            "perso": 18,
            "sante": -10,
            "satiete": -8,
            "xp": 6,
            "usd": -20,
            "reponse": "Soirée mémorable ! Tu te fais des contacts utiles en finance, mais tu rentres épuisé."
        },
        "choix_b": {
            "label": "🎧 Refuser et étudier la sécurité crypto",
            "perso": -15,
            "sante": 5,
            "satiete": 0,
            "xp": 15,
            "usd": 0,
            "reponse": "Au calme dans ta chambre, tu décortiques les protocoles cryptographiques."
        }
    },
    {
        "id": "maman_rangement",
        "personnage": "👩 Maman (avec un panier à linge)",
        "texte": "« Tu n'as pas ouvert tes volets depuis deux jours ! Viens prendre l'air au jardin avec moi. »",
        "choix_a": {
            "label": "☀️ Aller discuter au soleil avec Maman",
            "perso": 10,
            "sante": 12,
            "satiete": 5,
            "xp": 4,
            "usd": 0,
            "reponse": "Prendre l'air te redonne de l'énergie et renforce ton équilibre social."
        },
        "choix_b": {
            "label": "🖥️ Fermer les rideaux pour optimiser l'algo",
            "perso": -12,
            "sante": -6,
            "satiete": 0,
            "xp": 12,
            "usd": 0,
            "reponse": "Dans la pénombre de ton bureau, tu affines ta précision mathématique."
        }
    },
    {
        "id": "papa_conseil",
        "personnage": "👨 Papa (sur le pas de la porte)",
        "texte": "« Un collègue cherche quelqu'un pour lui expliquer le Bitcoin. Tu veux lui passer un coup de fil ? »",
        "choix_a": {
            "label": "📞 Appeler et vendre une consultation (+25 $)",
            "perso": 16,
            "sante": -4,
            "satiete": 0,
            "xp": 8,
            "usd": 25,
            "reponse": "Ton charisme fait mouche : premier client convaincu par téléphone !"
        },
        "choix_b": {
            "label": "📄 Lui envoyer un rapport technique écrit (+10 $)",
            "perso": -10,
            "sante": 0,
            "satiete": 0,
            "xp": 12,
            "usd": 10,
            "reponse": "Pas besoin de parler : ton dossier technique ultra-précis parle pour toi."
        }
    }
]


def profil_personnalite(score_social, connaissances=0):
    extraverti = score_social >= 25
    introverti = score_social <= -25
    erudit = connaissances >= 50
    if extraverti and erudit:
        return {
            "titre": "👑 Visionnaire Charismatique",
            "badge_color": "#fbbf24",
            "resume": "Extraverti & Érudit : +35% revenus Analyses, excellent réseau et solide culture crypto.",
            "bonus_xp": 1.25,
            "bonus_finance": 1.35,
            "fatigue_mult": 1.2
        }
    elif extraverti and not erudit:
        return {
            "titre": "🥂 Opportuniste Mondain",
            "badge_color": "#fb923c",
            "resume": "Très sociable (+20% Analyses) mais encore novice : s'épuise vite en sortie.",
            "bonus_xp": 0.95,
            "bonus_finance": 1.2,
            "fatigue_mult": 1.35
        }
    elif introverti and erudit:
        return {
            "titre": "🧠 Savant Solitaire",
            "badge_color": "#38bdf8",
            "resume": "Introverti & Érudit : maîtrise redoutable de la blockchain (+35% XP Tech) et prudence.",
            "bonus_xp": 1.35,
            "bonus_finance": 0.95,
            "fatigue_mult": 0.8
        }
    elif introverti and not erudit:
        return {
            "titre": "🎧 Geek en Formation",
            "badge_color": "#60a5fa",
            "resume": "Reste concentré dans sa chambre pour bâtir ses bases techniques au calme.",
            "bonus_xp": 1.15,
            "bonus_finance": 0.9,
            "fatigue_mult": 0.85
        }
    return {
        "titre": "⚖️ Ado Équilibré" if not erudit else "📘 Esprit Curieux",
        "badge_color": "#a78bfa",
        "resume": "Équilibre harmonieux entre vie sociale et apprentissage.",
        "bonus_xp": 1.1 if erudit else 1.0,
        "bonus_finance": 1.1 if erudit else 1.0,
        "fatigue_mult": 1.0
    }
    



def tirer_scene_aleatoire(exclude_id=None):
    candidates = [s for s in SCENES_PARENTS if s["id"] != exclude_id]
    return random.choice(candidates or SCENES_PARENTS)
