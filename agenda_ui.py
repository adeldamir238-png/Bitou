import time
from agenda import (
    CATALOGUE, OFFRES, Jour, Semaine, PlanLong,
    nouvelle_semaine, appliquer_routine, creer_plan_long,
    enregistrer, rejouer, compte_a_rebours, JOURS
)

JOURS_FR = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]


class GestionnaireAgenda:
  def __init__(self):
    self.debut_jeu_ts = time.time()
    self.prochain_jour = 0
    self.plans = {}  # {num_semaine: Semaine}
    self.plan_long = None
    self.routine = {"semaine": ["etudier", "sports"], "weekend": ["amis", "lire", "match_amis"]}
    self.dernier_bilan = ""

  def _ser_jour(self, j: Jour) -> dict:
    return {
        "type": j.type,
        "cible": j.cible,
        "blocs": [(b.cle, b.nom, b.duree, b.auto) for b in j.blocs],
    }

  def _deser_jour(self, d: dict) -> Jour:
    j = Jour(d["type"], d["cible"])
    for cle, nom, duree, auto in d.get("blocs", []):
      b = CATALOGUE[cle]
      from dataclasses import replace
      nb = replace(b, nom=nom, duree=duree, auto=auto)
      j.blocs.append(nb)
    return j

  def exporter_dict(self) -> dict:
    return {
        "debut_jeu_ts": self.debut_jeu_ts,
        "prochain_jour": self.prochain_jour,
        "routine": self.routine,
        "plans": {
            str(num): {
                "numero": s.numero,
                "validee": s.validee,
                "auto": s.auto,
                "jours": [self._ser_jour(j) for j in s.jours],
            }
            for num, s in self.plans.items()
        },
        "plan_long": None if not self.plan_long else {
            "offre": self.plan_long.offre,
            "numero_depart": self.plan_long.numero_depart,
            "routine": self.plan_long.routine,
            "semaines": [
                {
                    "numero": s.numero,
                    "validee": s.validee,
                    "auto": s.auto,
                    "jours": [self._ser_jour(j) for j in s.jours],
                }
                for s in self.plan_long.semaines
            ],
        },
    }

  def importer_dict(self, data: dict):
    if not isinstance(data, dict):
      return
    self.debut_jeu_ts = float(data.get("debut_jeu_ts", time.time()))
    self.prochain_jour = int(data.get("prochain_jour", 0))
    self.routine = data.get("routine", self.routine)
    self.plans = {}
    for k, sd in data.get("plans", {}).items():
      self.plans[int(k)] = Semaine(
          sd["numero"], [self._deser_jour(jd) for jd in sd["jours"]],
          sd.get("validee", False), sd.get("auto", False)
      )
    pl = data.get("plan_long")
    if pl:
      self.plan_long = PlanLong(pl["offre"], pl["numero_depart"], pl["routine"])
      self.plan_long.semaines = [
          Semaine(sd["numero"], [self._deser_jour(jd) for jd in sd["jours"]],
                  sd.get("validee", False), sd.get("auto", False))
          for sd in pl.get("semaines", [])
      ]

  def obtenir_semaine(self, num: int) -> Semaine:
    if num not in self.plans:
      self.plans[num] = nouvelle_semaine(num)
    return self.plans[num]

  def rattraper_temps(self, bitou):
    traits = getattr(bitou.vie.p, "traits", {})
    resultats, nouveau = rejouer(
        self.plans, self.debut_jeu_ts, self.prochain_jour, time.time(), traits=traits
    )
    if not resultats:
      return
    self.prochain_jour = nouveau
    gain_xp, gain_arg = 0.0, 0.0
    for num_sem, idx_j, eff in resultats:
      bitou.vie.p.jour += 1
      if "energie" in eff:
        bitou.satiete = max(0, min(100, int(round(bitou.satiete + eff["energie"]))))
        bitou.vie.p.s["energie"] = float(bitou.satiete)
      if "xp" in eff:
        gain_xp += eff["xp"]
        bitou.ado.ajouter_xp_regulee(bitou, eff["xp"], "agenda")
      if "argent" in eff:
        gain_arg += eff["argent"]
        bitou.solde_usd = max(0.0, bitou.solde_usd + eff["argent"])
        bitou.vie.p.s["argent"] = bitou.solde_usd
      if "sante" in eff:
        bitou.vie.p.change("sante", eff["sante"], "Agenda")
      if "bien_etre" in eff:
        bitou.vie.p.change("mental", eff["bien_etre"], "Agenda")
    self.dernier_bilan = (
        f"⏱️ Rattrapage de {len(resultats)} jour(s) écoulé(s) : "
        f"{gain_xp:+.1f} XP, {gain_arg:+.1f} $."
    )

  def generer_html_agenda(self, bitou, jour_sel: int = 0) -> str:
    sem_courante = self.prochain_jour // JOURS
    sem = self.obtenir_semaine(sem_courante)
    jour_sel = max(0, min(6, jour_sel))
    j = sem.jours[jour_sel]
    eff = j.effets()

    # Barre des 7 jours
    onglets_j = ""
    for i, nom in enumerate(JOURS_FR):
      actif = (i == jour_sel)
      vides = sem.jours[i].vides()
      onglets_j += (
          f"<a href='/?j_ag={i}#tab-vie' style='text-decoration:none;padding:6px 9px;border-radius:8px;"
          f"background:{'#0284c7' if actif else '#0f172a'};border:1px solid {'#38bdf8' if actif else '#334155'};"
          f"color:#fff;font-size:11px;display:inline-block;margin-right:4px;'>"
          f"<b>{nom[:3]}</b> <span style='font-size:9px;color:#cbd5e1;'>({vides:.1f}h)</span></a>"
      )

    # Liste des blocs du jour sélectionné
    blocs_html = ""
    for idx, b in enumerate(j.blocs):
      badge = "🔒" if b.obligatoire else ("🤖" if b.auto else "📌")
      btn_del = "" if b.obligatoire else (
          f"<form method='POST' action='/agenda/retirer/{sem_courante}/{jour_sel}/{idx}' style='margin:0;'>"
          "<button type='submit' style='padding:3px 8px;font-size:10px;background:#dc2626;'>✕</button></form>"
      )
      blocs_html += (
          "<div style='display:flex;justify-content:space-between;align-items:center;padding:7px 10px;"
          "background:#0f172a;border-radius:8px;border:1px solid #334155;margin-bottom:5px;'>"
          f"<span style='font-size:12px;'>{badge} <b>{b.nom}</b> <span style='color:#38bdf8;'>({b.duree}h)</span></span>"
          f"{btn_del}</div>"
      )

    # Boutons d'ajout de blocs disponibles
    ajout_html = ""
    for cle, b in CATALOGUE.items():
      if b.obligatoire:
        continue
      dis = "disabled" if b.duree > j.vides() + 1e-9 else ""
      ajout_html += (
          f"<form method='POST' action='/agenda/ajouter/{sem_courante}/{jour_sel}/{cle}' style='margin:0;'>"
          f"<button type='submit' {dis} style='width:100%;padding:7px;font-size:11px;background:{'#1e293b' if dis else '#0369a1'};'>"
          f"+ {b.nom} ({b.duree}h)</button></form>"
      )

    # Offres 1 mois / 2 mois
    restant = compte_a_rebours(self.plan_long, self.debut_jeu_ts, time.time())
    info_plan = f"⏳ Prochaine validation dans <b>{restant/3600:.1f}h</b>" if restant is not None else "Aucune option mois active."

    bilan_box = f"<div class='log-item' style='border-left-color:#10b981;margin-bottom:8px;'>{self.dernier_bilan}</div>" if self.dernier_bilan else ""

    return (
        "<div class='card' style='border-color:#38bdf8;'>"
        f"<h3>📅 Agenda en Blocs • Semaine {sem_courante + 1} ({'✅ Validée' if sem.validee else '📝 Brouillon'})</h3>"
        f"{bilan_box}"
        f"<p style='font-size:11px;color:#94a3b8;'>3h15 réelles = 1 semaine de jeu • {info_plan}</p>"
        f"<div style='overflow-x:auto;white-space:nowrap;margin-bottom:10px;'>{onglets_j}</div>"
        f"<div style='display:flex;justify-content:space-between;font-size:12px;margin-bottom:6px;'>"
        f"<span><b>{JOURS_FR[jour_sel]}</b> ({j.type})</span>"
        f"<span>Rempli : <b>{j.total():.1f}h / {j.cible:.0f}h</b> (Libre : {j.vides():.1f}h)</span></div>"
        f"{blocs_html}"
        f"<div style='font-size:11px;color:#fbbf24;margin:8px 0;'>Effets prévus ce jour : {eff}</div>"
        f"<div class='grid2' style='margin-bottom:10px;'>{ajout_html}</div>"
        "<div style='display:flex;gap:6px;'>"
        f"<form method='POST' action='/agenda/auto/{sem_courante}/{jour_sel}' style='flex:1;margin:0;'>"
        "<button type='submit' style='width:100%;background:#475569;font-size:11px;'>🤖 Remplir cases vides</button></form>"
        f"<form method='POST' action='/agenda/valider/{sem_courante}' style='flex:1;margin:0;'>"
        "<button type='submit' style='width:100%;background:#10b981;font-size:11px;'>✅ Valider la semaine</button></form>"
        "</div></div>"
        "<div class='card'><h3>📆 Plan Longue Durée (1 mois / 2 mois)</h3>"
        "<p style='font-size:11px;color:#94a3b8;'>Programme 4 ou 8 semaines d'avance avec ta routine :</p>"
        "<div style='display:flex;gap:6px;'>"
        "<form method='POST' action='/agenda/offre/1_mois' style='flex:1;margin:0;'><button type='submit' style='width:100%;font-size:11px;background:#7c3aed;'>Option 1 mois (100 $)</button></form>"
        "<form method='POST' action='/agenda/offre/2_mois' style='flex:1;margin:0;'><button type='submit' style='width:100%;font-size:11px;background:#6d28d9;'>Option 2 mois (200 $)</button></form>"
        "</div></div>"
                              )
        
