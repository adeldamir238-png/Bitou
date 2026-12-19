def generer_html_scene_3d(bitou=None):
  solde = f"{bitou.solde_usd:,.2f} $" if bitou else "1 000.00 $"
  prix = f"{bitou.prix_btc:,.0f} $" if (bitou and bitou.prix_btc > 0) else "En direct"
  age = bitou.vie.calculer_age(bitou) if bitou else 14
  moyenne = round(bitou.vie.score_brevet() / 5.0, 1) if bitou else 11.5


  html = """
<div id="wrap-3d" style="position:relative;width:100%;height:480px;border-radius:16px;overflow:hidden;background:radial-gradient(circle at top,#1e293b,#090d16);border:1px solid rgba(56,189,248,0.35);">
  <div style="position:absolute;top:10px;left:10px;right:10px;z-index:10;display:flex;gap:5px;flex-wrap:wrap;justify-content:space-between;">
    <div style="display:flex;gap:4px;flex-wrap:wrap;">
      <button type="button" onclick="setLieuIso('chambre')" id="btn-chambre" style="background:#0284c7;color:#fff;border:none;padding:6px 9px;border-radius:8px;font-size:11px;font-weight:bold;">🛏️ Chambre</button>
      <button type="button" onclick="setLieuIso('famille')" id="btn-famille" style="background:#0f172a;color:#cbd5e1;border:1px solid #334155;padding:6px 9px;border-radius:8px;font-size:11px;">🏠 Salon</button>
      <button type="button" onclick="setLieuIso('quartier')" id="btn-quartier" style="background:#0f172a;color:#cbd5e1;border:1px solid #334155;padding:6px 9px;border-radius:8px;font-size:11px;">🌳 Quartier</button>
      <button type="button" onclick="setLieuIso('college')" id="btn-college" style="background:#0f172a;color:#cbd5e1;border:1px solid #334155;padding:6px 9px;border-radius:8px;font-size:11px;">🏫 Collège</button>
    </div>
    <button type="button" onclick="document.getElementById('modal-pc-os').style.display='block'" style="background:#10b981;color:#fff;border:none;padding:6px 10px;border-radius:8px;font-size:11px;font-weight:bold;">🖥️ PC OS</button><form action="/forcer_cycle" method="POST" style="display:inline-block;margin:6px 0;">
  <button type="submit" style="background:#f59e0b;color:#000;border:none;padding:8px 14px;border-radius:10px;font-weight:bold;">⚡ Faire réfléchir Bitou (JEPA)</button>
</form>

  </div>

  <canvas id="canvas-iso-3d" style="width:100%;height:100%;display:block;"></canvas>

  <div id="bulle-iso" style="display:none;position:absolute;bottom:12px;left:12px;right:12px;z-index:15;background:rgba(15,23,42,0.96);border:1px solid #38bdf8;border-radius:12px;padding:12px;color:#f8fafc;">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
      <strong id="iso-titre" style="color:#38bdf8;font-size:13px;"></strong>
      <button type="button" onclick="document.getElementById('bulle-iso').style.display='none'" style="background:none;border:none;color:#94a3b8;font-size:15px;">✖</button>
    </div>
    <p id="iso-desc" style="font-size:12px;color:#cbd5e1;margin:0 0 8px 0;"></p>
    <div id="iso-actions"></div>
  </div>
</div>

<div id="modal-pc-os" style="display:none;position:fixed;inset:0;z-index:9999;background:rgba(2,6,23,0.92);padding:12px;overflow-y:auto;">
  <div style="max-width:600px;margin:20px auto;background:#0f172a;border:2px solid #38bdf8;border-radius:16px;padding:16px;color:#fff;">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1e293b;padding-bottom:10px;margin-bottom:12px;">
      <span style="color:#38bdf8;font-weight:bold;font-size:14px;">🖥️ BITOU-OS • Cash: __SOLDE__</span>
      <button type="button" onclick="document.getElementById('modal-pc-os').style.display='none'" style="background:#ef4444;color:#fff;border:none;border-radius:8px;padding:4px 10px;">Fermer ✖</button>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
      <button type="button" onclick="infoPC('mentor')" style="background:#1e293b;color:#fff;border:1px solid #38bdf8;padding:10px;border-radius:10px;text-align:left;">📈 <strong>Terminal BTC</strong><br><small style="color:#94a3b8;">Cours : __PRIX__</small></button>
      <button type="button" onclick="infoPC('wiki')" style="background:#1e293b;color:#fff;border:1px solid #a855f7;padding:10px;border-radius:10px;text-align:left;">📖 <strong>Encyclopédie</strong><br><small style="color:#94a3b8;">Règles & Échecs</small></button>
      <button type="button" onclick="infoPC('agenda')" style="background:#1e293b;color:#fff;border:1px solid #10b981;padding:10px;border-radius:10px;text-align:left;">🗓️ <strong>Scolarité (__AGE__ ans)</strong><br><small style="color:#94a3b8;">Moyenne : __MOY__/20</small></button>
      <button type="button" onclick="infoPC('sante')" style="background:#1e293b;color:#fff;border:1px solid #f43f5e;padding:10px;border-radius:10px;text-align:left;">🩺 <strong>Biométrie</strong><br><small style="color:#94a3b8;">Énergie & Sommeil</small></button>
    </div>
    <div id="pc-txt" style="display:none;margin-top:12px;padding:10px;background:#020617;border:1px solid #334155;border-radius:8px;font-size:12px;"></div>
  </div>
</div>

<script>
window.infoPC = function(k) {
  var b = document.getElementById('pc-txt'); b.style.display = 'block';
  var d = {
    mentor: '📈 Terminal BTC (__PRIX__) : Enseigne des règles dans Trading IA.',
    wiki: '📖 Encyclopédie : Débloque les ouvertures d\\'échecs pour guider l\\'IA.',
    agenda: '🗓️ Scolarité (__MOY__/20) : Lis tes leçons puis fais les exercices pour le Brevet.',
    sante: '🩺 Biométrie : Dors dans ton lit pour remonter ton énergie.'
  };
  b.innerHTML = d[k] || '';
};

var lieuActuel = 'chambre';
var hitboxes = new Array();

window.setLieuIso = function(l) {
  lieuActuel = l;
  ['chambre','famille','quartier','college'].forEach(function(id) {
    var b = document.getElementById('btn-' + id);
    if (b) {
      b.style.background = (id === l) ? '#0284c7' : '#0f172a';
      b.style.color = (id === l) ? '#fff' : '#cbd5e1';
    }
  });
  document.getElementById('bulle-iso').style.display = 'none';
};

(function() {
  var cv = document.getElementById('canvas-iso-3d');
  if (!cv) return;
  var ctx = cv.getContext('2d');

  function isoProj(x, y, z, cx, cy, s) {
    return { x: cx + (x - z) * s * 0.86, y: cy + (x + z) * s * 0.5 - y * s };
  }

  function drawBox3D(cx, cy, s, x, y, z, w, h, d, cTop, cLeft, cRight, meta) {
    var p1 = isoProj(x, y+h, z, cx, cy, s), p2 = isoProj(x+w, y+h, z, cx, cy, s);
    var p3 = isoProj(x+w, y+h, z+d, cx, cy, s), p4 = isoProj(x, y+h, z+d, cx, cy, s);
    var b2 = isoProj(x+w, y, z, cx, cy, s), b3 = isoProj(x+w, y, z+d, cx, cy, s), b4 = isoProj(x, y, z+d, cx, cy, s);
    ctx.fillStyle = cTop; ctx.beginPath(); ctx.moveTo(p1.x,p1.y); ctx.lineTo(p2.x,p2.y); ctx.lineTo(p3.x,p3.y); ctx.lineTo(p4.x,p4.y); ctx.fill();
    ctx.fillStyle = cLeft; ctx.beginPath(); ctx.moveTo(p4.x,p4.y); ctx.lineTo(p3.x,p3.y); ctx.lineTo(b3.x,b3.y); ctx.lineTo(b4.x,b4.y); ctx.fill();
    ctx.fillStyle = cRight; ctx.beginPath(); ctx.moveTo(p3.x,p3.y); ctx.lineTo(p2.x,p2.y); ctx.lineTo(b2.x,b2.y); ctx.lineTo(b3.x,b3.y); ctx.fill();
    if (meta) hitboxes.push({ minX: Math.min(p1.x,p4.x,b4.x), maxX: Math.max(p2.x,p3.x,b2.x), minY: Math.min(p1.y,p2.y), maxY: Math.max(b3.y,b4.y), meta: meta });
  }

  function drawPerso3D(cx, cy, s, x, z, pull, chev, bob, meta) {
    drawBox3D(cx, cy, s, x, bob, z, 0.5, 0.8, 0.4, '#334155', '#1e293b', '#0f172a', null);
    drawBox3D(cx, cy, s, x-0.05, 0.8+bob, z-0.05, 0.6, 0.8, 0.5, pull, pull, '#1e293b', meta);
    drawBox3D(cx, cy, s, x, 1.6+bob, z, 0.5, 0.5, 0.5, '#fed7aa', '#fdba74', '#fb923c', meta);
    drawBox3D(cx, cy, s, x-0.02, 2.1+bob, z-0.02, 0.54, 0.2, 0.54, chev, chev, chev, null);
  }

  function renderLoop(t) {
    var W = cv.clientWidth || 350, H = cv.clientHeight || 480;
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
    ctx.clearRect(0, 0, W, H);
    hitboxes = new Array();
    var cx = W * 0.5, cy = H * 0.46, s = Math.min(W, H) * 0.068, bob = Math.sin(t * 0.004) * 0.08;

    if (lieuActuel === 'chambre') {
      drawBox3D(cx,cy,s, -4,-0.3,-4, 8,0.3,8, '#a16207','#854d0e','#713f12', null);
      drawBox3D(cx,cy,s, -4,0,-4, 8,3.2,0.3, '#334155','#1e293b','#0f172a', null);
      drawBox3D(cx,cy,s, -4,0,-4, 0.3,3.2,8, '#1e293b','#0f172a','#020617', null);
      drawBox3D(cx,cy,s, -3.4,0,-3.2, 2.2,0.5,3.2, '#3b82f6','#2563eb','#1d4ed8', {t:'🛏️ Lit de Bitou', d:'Dors pour récupérer ton énergie.', a:'Dormir (+25% Énergie)', url:'/vie/repos_3d'});
      drawBox3D(cx,cy,s, -3.2,0.5,-3.0, 1.8,0.2,0.7, '#ffffff','#e2e8f0','#cbd5e1', null);
      drawBox3D(cx,cy,s, 0.6,0,-3.4, 2.8,1.0,1.2, '#92400e','#78350f','#451a03', null);
      drawBox3D(cx,cy,s, 1.3,1.0,-3.1, 1.4,0.9,0.2, '#38bdf8','#0284c7','#0369a1', {t:'🖥️ PC BITOU-OS', d:'Terminal BTC & Scolarité.', a:'Ouvrir PC OS', pc:true});
      drawPerso3D(cx,cy,s, 0.2, 0.5, '#0284c7', '#1e1b18', bob, {t:'🧑 Bitou (__AGE__ ans)', d:'Prêt pour sa journée !', a:'Voir mon Agenda', go:'vie'});
    } else if (lieuActuel === 'famille') {
      drawBox3D(cx,cy,s, -4,-0.3,-4, 8,0.3,8, '#d97706','#b45309','#92400e', null);
      drawBox3D(cx,cy,s, -4,0,-4, 8,3.2,0.3, '#64748b','#475569','#334155', null);
      drawBox3D(cx,cy,s, -4,0,-4, 0.3,3.2,8, '#475569','#334155','#1e293b', null);
      drawBox3D(cx,cy,s, -2.5,0,-3.2, 3.2,0.7,1.2, '#475569','#334155','#1e293b', {t:'🛋️ Canapé', d:'Pause au calme.', a:'Se détendre', url:'/vie/repos_3d'});
      drawPerso3D(cx,cy,s, 1.6, -1.2, '#e11d48', '#451a03', bob, {t:'👩 Maman', d:'Elle veille sur tes études.', a:'Retour Accueil', go:'accueil'});
    } else if (lieuActuel === 'quartier') {
      drawBox3D(cx,cy,s, -4.5,-0.3,-4.5, 9,0.3,9, '#22c55e','#16a34a','#15803d', null);
      drawBox3D(cx,cy,s, -3.0,0,-2.8, 0.5,2.0,0.5, '#78350f','#451a03','#271001', null);
      drawBox3D(cx,cy,s, -3.8,1.8,-3.6, 2.1,1.6,2.1, '#16a34a','#15803d','#14532d', null);
      drawPerso3D(cx,cy,s, 0.8, -0.8, '#a855f7', '#facc15', bob, {t:'👧 Léa', d:'Amie du quartier.', a:'Voir Léa', go:'caractere'});
    } else if (lieuActuel === 'college') {
      drawBox3D(cx,cy,s, -4,-0.3,-4, 8,0.3,8, '#e2e8f0','#cbd5e1','#94a3b8', null);
      drawBox3D(cx,cy,s, -4,0,-4, 8,3.2,0.3, '#cbd5e1','#94a3b8','#64748b', null);
        drawBox3D(cx,cy,s, -2.0,1.0,-3.7, 4.0,1.6,0.2, '#047857','#065f46','#064e3b', {t:'📐 Tableau : Maths', d:'Révise le Brevet.', a:'Étudier les Maths', url:'/vie/etudier_lecon/maths'});
      drawPerso3D(cx,cy,s, -2.2, -1.8, '#0f766e', '#64748b', bob, {t:'👨‍🏫 Prof Principal', d:'Suivi scolaire.', a:'Ouvrir École', go:'vie'});
    }
    requestAnimationFrame(renderLoop);
  }

  cv.addEventListener('pointerdown', function(e) {
    var r = cv.getBoundingClientRect();
    var mx = e.clientX - r.left, my = e.clientY - r.top;
    for (var i = hitboxes.length - 1; i >= 0; i--) {
      var h = hitboxes[i];
      if (mx >= h.minX && mx <= h.maxX && my >= h.minY && my <= h.maxY) {
        document.getElementById('iso-titre').textContent = h.meta.t;
        document.getElementById('iso-desc').textContent = h.meta.d;
        var z = document.getElementById('iso-actions'); z.innerHTML = '';
        var b = document.createElement('button');
        b.type = 'button'; b.textContent = h.meta.a;
        b.style.cssText = 'background:#0284c7;color:#fff;border:none;padding:7px 12px;border-radius:8px;font-size:12px;font-weight:bold;';
        b.onclick = function() {
          if (h.meta.pc) document.getElementById('modal-pc-os').style.display = 'block';
          else if (h.meta.url) fetch(h.meta.url, {method:'POST'}).then(function() { window.location.href='/?tab=vue3d'; });
          else if (h.meta.go && window.showTab) window.showTab(h.meta.go);
        };
        z.appendChild(b);
        document.getElementById('bulle-iso').style.display = 'block';
        break;
      }
    }
  });

  requestAnimationFrame(renderLoop);
})();
</script>
"""
  return html.replace("__SOLDE__", solde).replace("__PRIX__", prix).replace("__AGE__", str(age)).replace("__MOY__", str(moyenne))
  
