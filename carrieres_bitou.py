CARRIERES = {
    "bitou_mecanicien": {
        "nom": "🔧 Bitou Mécanicien",
        "salaire": 1950,
        "brevet_min": 45,
        "reqs": {"manuel": 20},
        "bonus_desc": "+1950$/mois • Frais scooter/voiture gratuits & +Manuel",
        "xp_mult": 0.05,
        "frais_red": 0.0,
    },
    "bitou_cuisinier": {
        "nom": "👨‍🍳 Bitou Cuisinier",
        "salaire": 1850,
        "brevet_min": 45,
        "reqs": {"manuel": 18, "creativite": 15},
        "bonus_desc": "+1850$/mois • Repas équilibrés gratuits (+Santé & +Énergie)",
        "xp_mult": 0.05,
        "frais_red": 0.0,
    },
    "bitou_comptable": {
        "nom": "📊 Bitou Comptable",
        "salaire": 2400,
        "brevet_min": 55,
        "reqs": {"intellect": 22},
        "bonus_desc": "+2400$/mois • Intérêts de dettes annulés & gestion optimisée",
        "xp_mult": 0.10,
        "frais_red": 0.15,
    },
    "bitou_banquier": {
        "nom": "🏦 Bitou Banquier",
        "salaire": 3100,
        "brevet_min": 62,
        "reqs": {"intellect": 25, "social": 20},
        "bonus_desc": "+3100$/mois • Frais de trading -25% & +Réputation",
        "xp_mult": 0.15,
        "frais_red": 0.25,
    },
    "bitou_styliste": {
        "nom": "👗 Bitou Styliste",
        "salaire": 2300,
        "brevet_min": 50,
        "reqs": {"creativite": 25, "social": 18},
        "bonus_desc": "+2300$/mois • +Confiance & +Réputation quotidiennes",
        "xp_mult": 0.10,
        "frais_red": 0.0,
    },
    "bitou_analyste_financier": {
        "nom": "📈 Bitou Analyste Financier",
        "salaire": 3800,
        "brevet_min": 68,
        "reqs": {"intellect": 32},
        "bonus_desc": "+3800$/mois • +25% XP Trading & Frais de marché -40%",
        "xp_mult": 0.25,
        "frais_red": 0.40,
    },
    "bitou_programmeur": {
        "nom": "💻 Bitou Programmeur Informatique",
        "salaire": 3600,
        "brevet_min": 65,
        "reqs": {"intellect": 30, "creativite": 20},
        "bonus_desc": "+3600$/mois • +30% XP globale & synergie IA",
        "xp_mult": 0.30,
        "frais_red": 0.20,
    },
    "bitou_professeur": {
        "nom": "🎓 Bitou Professeur",
        "salaire": 2500,
        "brevet_min": 62,
        "reqs": {"intellect": 25, "social": 22},
        "bonus_desc": "+2500$/mois • Moral stable & +15% XP Savoir",
        "xp_mult": 0.15,
        "frais_red": 0.0,
    },
    "bitou_avocat": {
        "nom": "⚖️ Bitou Avocat",
        "salaire": 4200,
        "brevet_min": 72,
        "reqs": {"intellect": 32, "social": 28},
        "bonus_desc": "+4200$/mois • +Confiance maximale & protection litiges",
        "xp_mult": 0.20,
        "frais_red": 0.10,
    },
    "bitou_dentiste": {
        "nom": "🦷 Bitou Dentiste",
        "salaire": 4800,
        "brevet_min": 74,
        "reqs": {"intellect": 35, "manuel": 24},
        "bonus_desc": "+4800$/mois • Précision manuelle, +Santé & +Hygiène",
        "xp_mult": 0.20,
        "frais_red": 0.10,
    },
    "bitou_medecin": {
        "nom": "🩺 Bitou Médecin",
        "salaire": 5200,
        "brevet_min": 76,
        "reqs": {"intellect": 38},
        "bonus_desc": "+5200$/mois • Soins gratuits, immunité +20% & haut revenu",
        "xp_mult": 0.25,
        "frais_red": 0.10,
    },
}


def verifier_eligibilite(bitou, cid):
  c = CARRIERES.get(cid)
  if not c:
    return False, "Carrière inconnue"
  brevet = bitou.vie.score_brevet()
  if brevet < c["brevet_min"]:
    return False, f"Brevet {c['brevet_min']}/100 requis (actuel : {brevet:.1f})"
  for stat, val_min in c["reqs"].items():
    actuel = bitou.vie.p.s.get(stat, 0)
    if actuel < val_min:
      return False, f"{stat.capitalize()} {val_min} requis (actuel : {actuel:.1f})"
  return True, "Éligible"


def generer_html_carrieres(bitou, carriere_actuelle):
  brevet = bitou.vie.score_brevet()
  jour = bitou.vie.p.jour
  if carriere_actuelle and carriere_actuelle in CARRIERES:
    c = CARRIERES[carriere_actuelle]
    return (
        "<div class='card' style='border-color:#10b981;'>"
        f"<h3>🎓 Carrière Active : {c['nom']}</h3>"
        f"<p style='font-size:12px;color:#cbd5e1;'>Salaire mensuel : <b>+{c['salaire']} $</b> • {c['bonus_desc']}</p>"
        "</div>"
    )

  cartes = ""
  for cid, c in CARRIERES.items():
    ok, raison = verifier_eligibilite(bitou, cid)
    dis = "" if (ok and jour >= 84) else "disabled"
    etat = "✅ Débloqué (Fin de 3ème)" if (ok and jour >= 84) else (f"🔓 Prêt pour le Jour 84" if ok else f"🔒 {raison}")
    cartes += (
        "<div style='padding:10px;background:#0f172a;border-radius:10px;border:1px solid #334155;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;gap:8px;'>"
        f"<div><strong style='font-size:13px;'>{c['nom']}</strong> <span class='hud-pill' style='color:#4ade80;'>{c['salaire']} $/mois</span>"
        f"<div style='font-size:11px;color:#94a3b8;margin-top:3px;'>{c['bonus_desc']}</div>"
        f"<div style='font-size:10px;color:{'#4ade80' if ok else '#f87171'};margin-top:2px;'>{etat}</div></div>"
        f"<form method='POST' action='/vie/choisir_carriere/{cid}' style='margin:0;'>"
        f"<button type='submit' {dis} style='padding:8px 12px;font-size:11px;background:{'#10b981' if (ok and jour >= 84) else '#334155'};'>Choisir</button></form></div>"
    )

  return (
      "<div class='card' style='border-color:#f59e0b;'>"
      f"<h3>🎓 Orientation Post-3ème (Jour {jour}/84 • Brevet actuel : {brevet:.1f}/100)</h3>"
      "<p style='font-size:12px;color:#cbd5e1;'>Atteins le Jour 84 (Brevet) et développe tes compétences pour débloquer l'une des 11 carrières !</p>"
      f"{cartes}</div>"
)
  
