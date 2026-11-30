def generer_html_scene_3d():
  return """
<div id="wrap-3d" style="position:relative;width:100%;height:520px;border-radius:16px;overflow:hidden;background:radial-gradient(circle at top,#1e293b,#090d16);border:1px solid rgba(56,189,248,0.3);box-shadow:0 12px 32px rgba(0,0,0,0.6);">
  <div style="position:absolute;top:10px;left:10px;right:10px;z-index:10;display:flex;gap:6px;flex-wrap:wrap;justify-content:space-between;align-items:center;">
    <div style="display:flex;gap:5px;flex-wrap:wrap;">
      <button type="button" onclick="setLieuIso('chambre')" id="btn-chambre" style="background:#0284c7;color:#fff;border:none;padding:6px 10px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;">🛏️ Chambre</button>
      <button type="button" onclick="setLieuIso('famille')" id="btn-famille" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🏠 Salon</button>
      <button type="button" onclick="setLieuIso('quartier')" id="btn-quartier" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🌳 Quartier</button>
      <button type="button" onclick="setLieuIso('college')" id="btn-college" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🏫 Collège</button>
    </div>
    <button type="button" onclick="document.getElementById('modal-pc-os').style.display='block'" style="background:linear-gradient(135deg,#10b981,#059669);color:#fff;border:none;padding:6px 12px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;">🖥️ PC OS</button>
  </div>

  <canvas id="canvas-iso-3d" style="width:100%;height:100%;display:block;cursor:pointer;"></canvas>

  <div id="bulle-iso" style="display:none;position:absolute;bottom:14px;left:14px;right:14px;z-index:15;background:rgba(15,23,42,0.95);border:1px solid #38bdf8;border-radius:14px;padding:12px;color:#f8fafc;">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
      <strong id="iso-titre" style="color:#38bdf8;font-size:14px;"></strong>
      <button type="button" onclick="document.getElementById('bulle-iso').style.display='none'" style="background:none;border:none;color:#94a3b8;font-size:16px;cursor:pointer;">✖</button>
    </div>
    <p id="iso-desc" style="font-size:12px;color:#cbd5e1;margin:0 0 10px 0;"></p>
    <div id="iso-actions" style="display:flex;gap:8px;flex-wrap:wrap;"></div>
  </div>
</div>

<div id="modal-pc-os" style="display:none;position:fixed;inset:0;z-index:9999;background:rgba(2,6,23,0.9);padding:12px;overflow-y:auto;">
  <div style="max-width:600px;margin:20px auto;background:#0f172a;border:2px solid #38bdf8;border-radius:16px;padding:14px;color:#fff;">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1e293b;padding-bottom:8px;margin-bottom:12px;">
      <span style="color:#38bdf8;font-weight:bold;font-size:14px;">🖥️ BITOU-OS v3.0</span>
      <button type="button" onclick="document.getElementById('modal-pc-os').style.display='none'" style="background:#ef4444;color:#fff;border:none;border-radius:8px;padding:4px 10px;font-weight:bold;cursor:pointer;">Fermer ✖</button>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
      <button type="button" onclick="infoPC('mentor')" style="background:#1e293b;color:#fff;border:1px solid #38bdf8;padding:10px;border-radius:10px;text-align:left;cursor:pointer;">📈 <strong>Trading & Mentor</strong><br><small style="color:#94a3b8;">Marché BTC & règles</small></button>
      <button type="button" onclick="infoPC('wiki')" style="background:#1e293b;color:#fff;border:1px solid #a855f7;padding:10px;border-radius:10px;text-align:left;cursor:pointer;">📖 <strong>Bible & Wiki</strong><br><small style="color:#94a3b8;">Savoir & stratégies</small></button>
      <button type="button" onclick="infoPC('agenda')" style="background:#1e293b;color:#fff;border:1px solid #10b981;padding:10px;border-radius:10px;text-align:left;cursor:pointer;">🗓️ <strong>Collège 3ème</strong><br><small style="color:#94a3b8;">Brevet & Pythagore</small></button>
      <button type="button" onclick="infoPC('sante')" style="background:#1e293b;color:#fff;border:1px solid #f43f5e;padding:10px;border-radius:10px;text-align:left;cursor:pointer;">🩺 <strong>Santé & Mental</strong><br><small style="color:#94a3b8;">Énergie & sommeil</small></button>
    </div>
    <div id="pc-txt" style="display:none;margin-top:12px;padding:10px;background:#020617;border-radius:8px;font-size:12px;color:#e2e8f0;"></div>
  </div>
</div>

<img src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" style="display:none;" onload="
window.infoPC = function(k){
  var b = document.getElementById('pc-txt'); b.style.display='block';
  var d = {
    mentor: '📈 <strong>Trading :</strong> Ne mise jamais plus de 2% de ton capital sur un seul ordre.',
    wiki: '📖 <strong>Encyclopédie :</strong> Fiches de révision et gestion financière.',
    agenda: '🗓️ <strong>Brevet 3ème :</strong> Théorème de Pythagore : BC² = AB² + AC².',
    sante: '🩺 <strong>Santé :</strong> Dors dans ton lit pour remonter ton énergie à 100%.'
  };
  b.innerHTML = d[k] || '';
};

var lieuActuel = 'chambre';
var hitboxes = [];

window.setLieuIso = function(l){
  lieuActuel = l;
  ['chambre','famille','quartier','college'].forEach(function(id){
    var b = document.getElementById('btn-'+id);
    if(b){
      b.style.background = (id===l) ? '#0284c7' : 'rgba(15,23,42,0.85)';
      b.style.color = (id===l) ? '#fff' : '#cbd5e1';
      b.style.fontWeight = (id===l) ? 'bold' : 'normal';
    }
  });
  document.getElementById('bulle-iso').style.display = 'none';
};

var cv = document.getElementById('canvas-iso-3d');
var ctx = cv.getContext('2d');

function isoProj(x, y, z, cx, cy, s){
  return { x: cx + (x - z) * s * 0.86, y: cy + (x + z) * s * 0.5 - y * s };
}

function drawBox3D(cx, cy, s, x, y, z, w, h, d, cTop, cLeft, cRight, meta){
  var p1 = isoProj(x, y+h, z, cx, cy, s);
  var p2 = isoProj(x+w, y+h, z, cx, cy, s);
  var p3 = isoProj(x+w, y+h, z+d, cx, cy, s);
  var p4 = isoProj(x, y+h, z+d, cx, cy, s);
  var b2 = isoProj(x+w, y, z, cx, cy, s);
  var b3 = isoProj(x+w, y, z+d, cx, cy, s);
  var b4 = isoProj(x, y, z+d, cx, cy, s);

  ctx.fillStyle = cTop;
  ctx.beginPath(); ctx.moveTo(p1.x,p1.y); ctx.lineTo(p2.x,p2.y); ctx.lineTo(p3.x,p3.y); ctx.lineTo(p4.x,p4.y); ctx.closePath(); ctx.fill();

  ctx.fillStyle = cLeft;
  ctx.beginPath(); ctx.moveTo(p4.x,p4.y); ctx.lineTo(p3.x,p3.y); ctx.lineTo(b3.x,b3.y); ctx.lineTo(b4.x,b4.y); ctx.closePath(); ctx.fill();

  ctx.fillStyle = cRight;
  ctx.beginPath(); ctx.moveTo(p3.x,p3.y); ctx.lineTo(p2.x,p2.y); ctx.lineTo(b2.x,b2.y); ctx.lineTo(b3.x,b3.y); ctx.closePath(); ctx.fill();

  if(meta){
    hitboxes.push({ minX: Math.min(p1.x,p4.x,b4.x), maxX: Math.max(p2.x,p3.x,b2.x), minY: Math.min(p1.y,p2.y), maxY: Math.max(b3.y,b4.y), meta: meta });
  }
}

function drawPerso3D(cx, cy, s, x, z, pull, chev, bob, meta){
  drawBox3D(cx, cy, s, x, 0+bob, z, 0.5, 0.8, 0.4, '#334155', '#1e293b', '#0f172a', null);
  drawBox3D(cx, cy, s, x-0.05, 0.8+bob, z-0.05, 0.6, 0.8, 0.5, pull, pull, '#1e293b', meta);
  drawBox3D(cx, cy, s, x, 1.6+bob, z, 0.5, 0.5, 0.5, '#fed7aa', '#fdba74', '#fb923c', meta);
  drawBox3D(cx, cy, s, x-0.02, 2.1+bob, z-0.02, 0.54, 0.2, 0.54, chev, chev, chev, null);
}

function renderLoop(t){
  if(cv.width !== cv.clientWidth || cv.height !== cv.clientHeight){
    cv.width = cv.clientWidth || 350;
    cv.height = cv.clientHeight || 520;
  }
  var W = cv.width, H = cv.height;
  ctx.clearRect(0, 0, W, H);
  hitboxes = [];
  var cx = W * 0.5, cy = H * 0.46, s = Math.min(W, H) * 0.068;
  var bob = Math.sin(t * 0.004) * 0.08;

  if(lieuActuel === 'chambre'){
    drawBox3D(cx,cy,s, -4,-0.3,-4, 8,0.3,8, '#a16207','#854d0e','#713f12', null);
    drawBox3D(cx,cy,s, -4,0,-4, 8,3.2,0.3, '#334155','#1e293b','#0f172a', null);
    drawBox3D(cx,cy,s, -4,0,-4, 0.3,3.2,8, '#1e293b','#0f172a','#020617', null);
    drawBox3D(cx,cy,s, -3.4,0,-3.2, 2.2,0.5,3.2, '#3b82f6','#2563eb','#1d4ed8', {t:'🛏️ Ton Lit', d:'Récupère ton énergie.', a:'Dormir (+100% Énergie)'});
    drawBox3D(cx,cy,s, -3.2,0.5,-3.0, 1.8,0.2,0.7, '#ffffff','#e2e8f0','#cbd5e1', null);
    drawBox3D(cx,cy,s, 0.6,0,-3.4, 2.8,1.0,1.2, '#92400e','#78350f','#451a03', null);
    drawBox3D(cx,cy,s, 1.3,1.0,-3.1, 1.4,0.9,0.2, '#38bdf8','#0284c7','#0369a1', {t:'🖥️ PC BITOU-OS', d:'Trading BTC & Agenda 3ème.', a:'Allumer le PC OS', pc:true});
    drawPerso3D(cx,cy,s, 0.2, 0.5, '#0284c7', '#1e1b18', bob, {t:'🧑 Toi (3ème & Trader)', d:'Prêt pour ta journée !', a:'Vérifier mon état'});
  } else if(lieuActuel === 'famille'){
    drawBox3D(cx,cy,s, -4,-0.3,-4, 8,0.3,8, '#d97706','#b45309','#92400e', null);
    drawBox3D(cx,cy,s, -4,0,-4, 8,3.2,0.3, '#64748b','#475569','#334155', null);
    drawBox3D(cx,cy,s, -4,0,-4, 0.3,3.2,8, '#475569','#334155','#1e293b', null);
    drawBox3D(cx,cy,s, -2.5,0,-3.2, 3.2,0.7,1.2, '#475569','#334155','#1e293b', {t:'🛋️ Canapé', d:'Détente en famille.', a:'Se reposer'});
    drawBox3D(cx,cy,s, -2.0,0,-0.8, 2.0,0.4,1.0, '#92400e','#78350f','#451a03', null);
    drawPerso3D(cx,cy,s, 1.6, -1.2, '#e11d48', '#451a03', bob, {t:'👩 Maman', d:'Elle veille sur tes études.', a:'Discuter des cours'});
  } else if(lieuActuel === 'quartier'){
    drawBox3D(cx,cy,s, -4.5,-0.3,-4.5, 9,0.3,9, '#22c55e','#16a34a','#15803d', null);
    drawBox3D(cx,cy,s, -4.5,-0.25,1.5, 9,0.32,2.5, '#475569','#334155','#1e293b', null);
    drawBox3D(cx,cy,s, -3.0,0,-2.8, 0.5,2.0,0.5, '#78350f','#451a03','#271001', null);
    drawBox3D(cx,cy,s, -3.8,1.8,-3.6, 2.1,1.6,2.1, '#16a34a','#15803d','#14532d', null);
        drawBox3D(cx,cy,s, 0.2,0,-2.2, 2.0,0.5,0.8, '#d97706','#b45309','#92400e', {t:'🪑 Banc du Parc', d:'Point de rendez-vous.', a:'S asseoir'});
    drawPerso3D(cx,cy,s, 0.8, -0.8, '#a855f7', '#facc15', bob, {t:'👧 Léa', d:'Amie du quartier.', a:'Discuter avec Léa'});
  } else if(lieuActuel === 'college'){
    drawBox3D(cx,cy,s, -4,-0.3,-4, 8,0.3,8, '#e2e8f0','#cbd5e1','#94a3b8', null);
    drawBox3D(cx,cy,s, -4,0,-4, 8,3.2,0.3, '#cbd5e1','#94a3b8','#64748b', null);
    drawBox3D(cx,cy,s, -4,0,-4, 0.3,3.2,8, '#94a3b8','#64748b','#475569', null);
    drawBox3D(cx,cy,s, -2.0,1.0,-3.7, 4.0,1.6,0.2, '#047857','#065f46','#064e3b', {t:'📐 Tableau : Pythagore', d:'BC² = AB² + AC²', a:'Réviser le Brevet (+10 Intel)'});
    drawBox3D(cx,cy,s, 0.2,0,0.2, 1.8,0.7,1.0, '#d97706','#b45309','#92400e', null);
    drawPerso3D(cx,cy,s, -2.2, -1.8, '#0f766e', '#64748b', bob, {t:'👨‍🏫 Prof de Maths', d:'Préparation au Brevet.', a:'Demander un exercice'});
  }
  requestAnimationFrame(renderLoop);
}

cv.addEventListener('pointerdown', function(e){
  var r = cv.getBoundingClientRect();
  var mx = e.clientX - r.left, my = e.clientY - r.top;
  for(var i = hitboxes.length - 1; i >= 0; i--){
    var h = hitboxes[i];
    if(mx >= h.minX && mx <= h.maxX && my >= h.minY && my <= h.maxY){
      document.getElementById('iso-titre').textContent = h.meta.t;
      document.getElementById('iso-desc').textContent = h.meta.d;
      var z = document.getElementById('iso-actions'); z.innerHTML = '';
      var b = document.createElement('button');
      b.type = 'button'; b.textContent = h.meta.a;
      b.style.cssText = 'background:#0284c7;color:#fff;border:none;padding:6px 12px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;';
      b.onclick = function(){
        if(h.meta.pc) document.getElementById('modal-pc-os').style.display = 'block';
        else document.getElementById('iso-desc').textContent = '✅ Fait : ' + h.meta.a;
      };
      z.appendChild(b);
      document.getElementById('bulle-iso').style.display = 'block';
      break;
    }
  }
});

requestAnimationFrame(renderLoop);
">
"""
  
