from flask import jsonify, request


def enregistrer_api(app, get_bitou):
    from vie_bitou import ACTIONS, ACTIONS_META, JOURS_NOMS, jour_semaine, saison

    def etat():
        bitou = get_bitou()
        vie = bitou.vie
        vie.verifier_nouveau_jour(bitou)
        p = vie.p
        s = p.s
        cles = ("sante", "energie", "immunite", "forme", "sommeil",
                "mental", "stress", "hygiene", "faim", "dettes")
        return {
            "cash": float(bitou.solde_usd),
            "btc": float(bitou.solde_btc),
            "prix_btc": float(bitou.prix_btc),
            "epargne": float(getattr(bitou, "epargne_usd", 0.0)),
            "niveau": bitou.niveau,
            "xp": bitou.xp,
            "age": vie.calculer_age(bitou),
            "jour": p.jour,
            "jour_nom": JOURS_NOMS[jour_semaine(p.jour)],
            "saison": saison(p.jour),
            "actions_restantes": max(0, vie.nb_actions_jour() - vie.actions_faites_jour),
            "stats": {k: round(s[k], 1) for k in cles},
            "statuts": [k for k, j in p.statuts.items() if j > 0],
            "brevet": round(vie.score_brevet(), 1),
            "message": getattr(vie, "dernier_message", ""),
            "evenements": list(getattr(vie, "derniers_evenements", [])),
            "actions": [{"id": a, "label": label, "cat": cat}
                        for a, (label, cat) in ACTIONS_META.items() if a in ACTIONS],
        }

    @app.route("/api/etat", endpoint="api3d_etat")
    def api3d_etat():
        return jsonify(etat())

    @app.route("/api/action", methods=["POST"], endpoint="api3d_action")
    def api3d_action():
        bitou = get_bitou()
        action = (request.get_json(silent=True) or {}).get("action", "")
        if action == "simuler_jour":
            bitou.vie.executer_action(bitou, "simuler_jour")
        elif action in ACTIONS:
            bitou.vie.executer_action(bitou, "action_rpg", action)
        else:
            return jsonify({"erreur": "Action inconnue"}), 400
        bitou.sauvegarder_memoire()
        return jsonify(etat())

    @app.route("/chambre", endpoint="api3d_chambre")
    def api3d_chambre():
        return app.send_static_file("chambre3d.html")
      
