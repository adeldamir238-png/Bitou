from dataclasses import dataclass, field

AGE_DEPART = 14.0
TICKS_PAR_AN = 7
MOIS_PAR_TICK = 12 / TICKS_PAR_AN
JOURS_PROTECTION = 5
JOURS_BONUS_DEPART = 21
XP_MAX_PAR_JOUR = 150.0
FRAIS_BASE = 0.001


def borne(x: float, bas: float = 0.0, haut: float = 100.0) -> float:
  return max(bas, min(haut, x))


@dataclass
class Item:
  id: str
  nom: str
  prix: float
  desc: str
  cat: str = "Équipement"
  age_min: int = 14
  niveau_min: int = 1
  passif: dict = field(default_factory=dict)
  instant: dict = field(default_factory=dict)
  mensuel: float = 0.0
  consommable: bool = False
  synergies: dict = field(default_factory=dict)


BOUTIQUE_ADO = {i.id: i for i in [
    Item("pc", "💻 Ordinateur puissant", 250, "+15 % d'XP.", "Tech", passif={"xp_mult": 0.15}),
    Item("ecran", "🖥️ Second écran", 120, "+5 % d'XP, fatigue visuelle (-1 énergie/j).", "Tech", passif={"xp_mult": 0.05, "energie_jour": -1}),
    Item("livres", "📚 Livres de finance", 40, "+10 % d'XP.", "Savoir", passif={"xp_mult": 0.10}),
    Item("cours", "🎓 Cours en ligne", 90, "+20 % d'XP.", "Savoir", niveau_min=2, passif={"xp_mult": 0.20}),
    Item("indicateur", "📊 Données marché pro", 60, "20j d'historique IA (6 $/mois).", "Trading", niveau_min=2, passif={"indicateur": 1}, mensuel=6),
    Item("stoploss", "🛡️ Ordres stop-loss", 80, "Vente auto si BTC -8 % sous prix moyen.", "Trading", niveau_min=3, passif={"stop_loss": 0.08}),
    Item("broker", "🏦 Compte frais réduits", 150, "Frais de trading divisés par deux.", "Trading", niveau_min=3, passif={"frais_reduction": 0.5}),
    Item("coach", "🧠 Coach de trading", 400, "+25 % XP, sang-froid, +10 % exposition max.", "Trading", niveau_min=4, passif={"xp_mult": 0.25, "sang_froid": 0.3, "exposition_bonus": 0.1}),
    Item("velo", "🚲 Vélo", 150, "Forme +1.5/j, moral +0.5/j, -1 énergie/j.", "Sport", passif={"forme_jour": 1.5, "mental_jour": 0.5, "energie_jour": -1}),
    Item("salle", "🏋️ Salle de sport", 30, "Forme +2/j, moral +1/j (15 $/mois).", "Sport", passif={"forme_jour": 2.0, "energie_jour": -2, "mental_jour": 1.0}, mensuel=15),
    Item("matelas", "🛏️ Bon matelas + casque", 90, "Meilleur sommeil : +3 énergie/jour.", "Confort", passif={"energie_jour": 3}),
    Item("console", "🎮 Console de jeux", 300, "Moral +2/j, mais -5 % d'XP.", "Loisir", passif={"mental_jour": 2, "xp_mult": -0.05, "energie_jour": -1}),
    Item("job", "💼 Petit boulot étudiant", 0, "+120 $/mois, mais -3 énergie/j.", "Revenu", age_min=16, passif={"revenu_mensuel": 120, "energie_jour": -3, "mental_jour": -0.5}),
    Item("scooter", "🛵 Scooter", 700, "+4 énergie/j, -0.5 forme/j (20 $/mois).", "Transport", age_min=16, passif={"energie_jour": 4, "forme_jour": -0.5}, mensuel=20),
    Item("voiture", "🚗 Voiture d'occasion", 3500, "+10 énergie/j, -1.5 forme/j (synergie vélo/salle, 45 $/mois).", "Transport", age_min=18, passif={"energie_jour": 10, "forme_jour": -1.5}, mensuel=45, synergies={"salle": {"forme_jour": 1.0}, "velo": {"forme_jour": 0.8}}),
    Item("sortie", "🎉 Sortie entre amis", 25, "Moral +15, -10 énergie (Consommable).", "Sortie", consommable=True, instant={"mental": 15, "energie": -10, "forme": 2}),
    Item("voyage", "✈️ Voyage scolaire", 180, "Moral +30, confiance parents +5 (Consommable).", "Sortie", consommable=True, instant={"mental": 30, "confiance": 5, "energie": -15}),
    Item("cadeau", "🎁 Cadeau aux parents", 40, "Confiance des parents +10 (Consommable).", "Famille", consommable=True, instant={"confiance": 10}),
]}

PERKS_ADO = {
    "sang_froid": ("🧊 Sang-froid", "Pertes de marché : -30 % de stress."),
    "negociateur": ("🤝 Négociateur", "Frais de trading -30 %."),
    "discipline": ("📏 Discipline", "+10 % d'exposition maximale au BTC."),
    "apprenti": ("📖 Apprenti", "+10 % d'XP gagnée."),
}


class MoteurAdo:
  def __init__(self):
    self.jours = 0
    self.confiance = 50.0
    self.dette = 0.0
    self.xp_reserve = 0.0
    self.points = 0
    self.xp_jour = 0.0
    self.rep_jour = {}
    self.situations_vues = []
    self.possedes = []
    self.perks = []

  def exporter_dict(self):
    return self.__dict__.copy()

  def importer_dict(self, data):
    if isinstance(data, dict):
      for k, v in data.items():
        if hasattr(self, k):
          setattr(self, k, v)

  @property
  def age(self) -> float:
    return AGE_DEPART + self.jours / TICKS_PAR_AN

  def plafond_niveau(self) -> int:
    return max(1, int(self.age) - 11)

  def effet(self, nom: str) -> float:
    total = 0.0
    for iid in self.possedes:
      it = BOUTIQUE_ADO.get(iid)
      if not it:
        continue
      total += it.passif.get(nom, 0.0)
      for autre, extra in it.synergies.items():
        if autre in self.possedes:
          total += extra.get(nom, 0.0)
    return total

  def bonus_depart(self) -> float:
    return 1 + max(0.0, (JOURS_BONUS_DEPART - self.jours) / JOURS_BONUS_DEPART)

  def frais(self) -> float:
    red = min(0.8, self.effet("frais_reduction") + (0.3 if "negociateur" in self.perks else 0.0))
    return FRAIS_BASE * (1 - red)

  def exposition_max(self, niveau: int) -> float:
    base = 0.2 + 0.1 * niveau + self.effet("exposition_bonus")
    base += 0.1 if "discipline" in self.perks else 0.0
    return min(1.0, base)

  def ajouter_xp_regulee(self, bitou, base: float, action: str) -> float:
    rep = self.rep_jour.get(action, 0)
    self.rep_jour[action] = rep + 1
    mult = max(0.3, 1 + self.effet("xp_mult") + (0.10 if "apprenti" in self.perks else 0.0))
    mult *= self.bonus_depart()
    if bitou.satiete < 30 or bitou.vie.p.s["mental"] < 30:
      mult *= 0.7
    elif bitou.satiete > 80:
      mult *= 1.1
    gain = base * mult * (0.5 ** rep)
    gain = max(0.0, min(gain, XP_MAX_PAR_JOUR - self.xp_jour))
    self.xp_jour += gain

    if bitou.niveau >= self.plafond_niveau():
      self.xp_reserve += gain
      return gain

    bitou.xp += int(round(gain))
    while bitou.niveau < self.plafond_niveau() and bitou.xp >= 100:
      bitou.xp -= 100
      bitou.niveau += 1
      self.points += 1
    if bitou.niveau >= self.plafond_niveau() and bitou.xp >= 100:
      surplus = bitou.xp - 99
      bitou.xp = 99
      self.xp_reserve += surplus
    return gain

  def liberer_reserve(self, bitou):
    if self.xp_reserve > 0 and bitou.niveau < self.plafond_niveau():
      r, self.xp_reserve = self.xp_reserve, 0.0
      self.ajouter_xp_regulee(bitou, r, "reserve_debloquee")

  def choisir_perk(self, nom: str) -> tuple[bool, str]:
    if nom not in PERKS_ADO:
      return False, "Compétence inconnue."
    if nom in self.perks:
      return False, "Déjà acquise."
    if self.points < 1:
      return False, "Aucun point de compétence disponible."
    self.points -= 1
    self.perks.append(nom)
    return True, f"Compétence débloquée : {PERKS_ADO[nom]}"

  def acheter_item(self, bitou, iid: str) -> tuple[bool, str]:
    it = BOUTIQUE_ADO.get(iid)
    if not it:
      return False, "Objet inconnu."
    if iid in self.possedes and not it.consommable:
      return False, "Déjà possédé."
    if self.age < it.age_min:
      return False, f"Âge minimum requis : {it.age_min} ans."
    if bitou.niveau < it.niveau_min:
      return False, f"Niveau {it.niveau_min} requis."
    if bitou.solde_usd < it.prix:
      return False, "Pas assez de cash : vends du BTC d'abord !"

    bitou.solde_usd -= it.prix
    bitou.vie.p.s["argent"] = bitou.solde_usd
    if it.consommable:
      for stat, delta in it.instant.items():
        if stat == "confiance":
          self.confiance = borne(self.confiance + delta)
        elif stat == "energie":
          bitou.satiete = int(borne(bitou.satiete + delta))
          bitou.vie.p.s["energie"] = float(bitou.satiete)
        elif stat in bitou.vie.p.s:
          bitou.vie.p.change(stat, delta, it.nom)
    else:
      self.possedes.append(iid)
    return True, f"🛍️ Achat réussi : {it.nom} (-{it.prix:.0f} $)"

  def appliquer_tick_ado(self, bitou, var_btc: float):
    self.jours += 1
    self.xp_jour, self.rep_jour = 0.0, {}
    self.liberer_reserve(bitou)

    # Finances périodiques (argent de poche + revenus - frais mensuels)
    poche = max(0.0, 40 - 8 * (self.age - 14)) * (0.5 + self.confiance / 100)
    revenu = (poche + self.effet("revenu_mensuel")) * MOIS_PAR_TICK
    if self.dette > 0:
      remb = min(self.dette, revenu * 0.5)
      self.dette -= remb
      revenu -= remb
    bitou.solde_usd += revenu

    couts = sum(BOUTIQUE_ADO[i].mensuel for i in self.possedes if i in BOUTIQUE_ADO) * MOIS_PAR_TICK
    if couts > 0:
      if bitou.solde_usd < couts and bitou.solde_btc > 0 and bitou.prix_btc > 0:
        manque = couts - bitou.solde_usd
        qty = min(bitou.solde_btc, manque / (bitou.prix_btc * (1 - self.frais())) + 1e-9)
        bitou.solde_btc -= qty
        bitou.solde_usd += qty * bitou.prix_btc * (1 - self.frais())
        bitou.vie.p.change("mental", -5, "Vente forcée BTC")
      if bitou.solde_usd < couts:
        pret = couts - bitou.solde_usd
        self.dette += pret
        bitou.solde_usd += pret
        self.confiance = borne(self.confiance - 10)
      bitou.solde_usd = max(0.0, bitou.solde_usd - couts)

    # Effets passifs corps & mental
    bitou.satiete = int(borne(bitou.satiete + self.effet("energie_jour")))
    bitou.vie.p.s["energie"] = float(bitou.satiete)
    bitou.vie.p.change("forme", self.effet("forme_jour"), "Équipement")
    m = self.effet("mental_jour")
    sang_froid = min(0.6, self.effet("sang_froid") + (0.3 if "sang_froid" in self.perks else 0.0))
    if var_btc <= -0.03:
      m -= min(8.0, abs(var_btc) * 80) * (1 - sang_froid)
    elif var_btc >= 0.03:
      m += min(5.0, var_btc * 50)
    bitou.vie.p.change("mental", m, "Évolution quotidienne")
    self.confiance = borne(self.confiance + (0.5 if self.dette == 0 else -0.5))

  def generer_html_boutique_ado(self, bitou) -> str:
    perks_html = ""
    for pid, (nom, desc) in PERKS_ADO.items():
      acquis = pid in self.perks
      perks_html += (
          "<div style='padding:8px;background:#0f172a;border-radius:8px;border:1px solid #334155;margin-bottom:6px;display:flex;justify-content:space-between;align-items:center;'>"
          f"<div><strong style='font-size:12px;'>{nom}</strong><div style='font-size:11px;color:#94a3b8;'>{desc}</div></div>"
          f"<form method='POST' action='/ado/perk/{pid}' style='margin:0;'>"
          f"<button type='submit' {'disabled' if acquis or self.points < 1 else ''} style='padding:5px 10px;font-size:11px;background:{'#10b981' if acquis else '#7c3aed'};'>"
          f"{'✅ Acquis' if acquis else 'Débloquer (1 pt)'}</button></form></div>"
      )

    items_html = ""
    for iid, it in BOUTIQUE_ADO.items():
      deja = (iid in self.possedes) and not it.consommable
      bloque = (self.age < it.age_min) or (bitou.niveau < it.niveau_min) or (bitou.solde_usd < it.prix)
      conds = []
      if it.age_min > 14:
        conds.append(f"{it.age_min}+ ans")
      if it.niveau_min > 1:
        conds.append(f"Niv.{it.niveau_min}+")
      if it.mensuel > 0:
        conds.append(f"{it.mensuel:.0f}$/mois")
      cond_str = f" <span style='color:#fbbf24;'>({' • '.join(conds)})</span>" if conds else ""
      items_html += (
          "<div style='padding:10px;background:#0f172a;border-radius:10px;border:1px solid #334155;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;gap:8px;'>"
          f"<div><span class='hud-pill'>{it.cat}</span> <strong style='font-size:13px;'>{it.nom}</strong>{cond_str}"
          f"<div style='font-size:11px;color:#94a3b8;margin-top:4px;'>{it.desc}</div></div>"
          f"<form method='POST' action='/ado/acheter/{iid}' style='margin:0;'>"
          f"<button type='submit' {'disabled' if deja or bloque else ''} style='padding:8px 12px;font-size:12px;background:{'#10b981' if deja else '#0284c7'};'>"
          f"{'✅ Possédé' if deja else ('Gratuit' if it.prix == 0 else f'{it.prix:.0f} $')}</button></form></div>"
      )

    return (
        "<div class='card' style='border-color:#38bdf8;'>"
        f"<h3>📈 Progression Ado-Trader (Âge {self.age:.1f} ans)</h3>"
        f"<p style='font-size:12px;color:#cbd5e1;'>Plafond Niveau actuel : <b>Niv.{bitou.niveau}/{self.plafond_niveau()}</b> • XP en réserve : <b>{self.xp_reserve:.0f} XP</b> • Bonus départ : <b>x{self.bonus_depart():.2f}</b></p>"
        f"<p style='font-size:12px;color:#cbd5e1;'>🤝 Confiance Parents : <b>{self.confiance:.0f}%</b> • 💳 Dette Parents : <b>{self.dette:.0f}$</b> • 📊 Exposition Max BTC : <b>{int(self.exposition_max(bitou.niveau)*100)}%</b></p>"
        "</div>"
        f"<div class='card'><h3>⭐ Compétences & Perks ({self.points} point{'s' if self.points > 1 else ''} disponible{'s' if self.points > 1 else ''})</h3>{perks_html}</div>"
        f"<div class='card'><h3>🛍️ Boutique Unique (Cash & BTC partagés)</h3>{items_html}</div>"
    )
    
