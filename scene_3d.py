def generer_html_scene_3d():
  return """
<div id="wrap-3d" style="position:relative;width:100%;height:520px;border-radius:16px;overflow:hidden;background:#090d16;border:1px solid rgba(56,189,248,0.3);box-shadow:0 12px 32px rgba(0,0,0,0.6);">
  <iframe id="frame-3d" style="width:100%;height:100%;border:none;display:block;" sandbox="allow-scripts allow-same-origin" srcdoc='
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: sans-serif; }
  body { background: radial-gradient(circle at top, #1e293b, #090d16); overflow: hidden; width: 100vw; height: 100vh; }
  #hud { position: absolute; top: 10px; left: 10px; right: 10px; z-index: 10; display: flex; gap: 6px; flex-wrap: wrap; justify-content: space-between; pointer-events: none; }
  .nav-group { display: flex; gap: 5px; flex-wrap: wrap; pointer-events: auto; }
  .btn-lieu { background: rgba(15,23,42,0.85); color: #cbd5e1; border: 1px solid #334155; padding: 6px 10px; border-radius: 8px; font-size: 12px; cursor: pointer; }
  .btn-lieu.actif { background: #0284c7; color: #fff; border: none; font-weight: bold; }
  #btn-pc { pointer-events: auto; background: linear-gradient(135deg,#10b981,#059669); color: #fff; border: none; padding: 6px 12px; border-radius: 8px; font-size: 12px; font-weight: bold; cursor: pointer; }
  #bulle { display: none; position: absolute; bottom: 14px; left: 14px; right: 14px; z-index: 15; background: rgba(15,23,42,0.95); border: 1px solid #38bdf8; border-radius: 14px; padding: 12px; color: #f8fafc; }
  #modal-pc { display: none; position: fixed; inset: 0; z-index: 99; background: rgba(2,6,23,0.92); padding: 14px; overflow-y: auto; }
  .pc-box { max-width: 600px; margin: 10px auto; background: #0f172a; border: 2px solid #38bdf8; border-radius: 14px; padding: 14px; color: #fff; }
  .grid-pc { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 10px; }
  .card-pc { background: #1e293b; color: #f8fafc; border: 1px solid #38bdf8; padding: 10px; border-radius: 8px; text-align: left; cursor: pointer; font-size: 12px; }
</style>
<script src="https://jsdelivr.net"></script>
</head>
<body>
  <div id="hud">
    <div class="nav-group">
      <button class="btn-lieu actif" id="btn-chambre" onclick="changerLieu(&quot;chambre&quot;)">🛏️ Chambre</button>
      <button class="btn-lieu" id="btn-famille" onclick="changerLieu(&quot;famille&quot;)">🏠 Salon Famille</button>
      <button class="btn-lieu" id="btn-quartier" onclick="changerLieu(&quot;quartier&quot;)">🌳 Quartier &amp; Léa</button>
      <button class="btn-lieu" id="btn-college" onclick="changerLieu(&quot;college&quot;)">🏫 Collège 3ème</button>
    </div>
    <button id="btn-pc" onclick="document.getElementById(&quot;modal-pc&quot;).style.display=&quot;block&quot;">🖥️ Écran PC OS</button>
  </div>

  <div id="bulle">
    <div style="display:flex;justify-content:space-between;margin-bottom:6px;">
      <strong id="b-titre" style="color:#38bdf8;font-size:14px;"></strong>
      <button onclick="document.getElementById(&quot;bulle&quot;).style.display=&quot;none&quot;" style="background:none;border:none;color:#94a3b8;font-size:16px;cursor:pointer;">✖</button>
    </div>
    <p id="b-desc" style="font-size:12px;color:#cbd5e1;margin-bottom:10px;"></p>
    <div id="b-actions" style="display:flex;gap:8px;flex-wrap:wrap;"></div>
  </div>

  <div id="modal-pc">
    <div class="pc-box">
      <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1e293b;padding-bottom:8px;">
        <span style="color:#38bdf8;font-weight:bold;font-size:13px;">🖥️ BITOU-OS v3.0</span>
        <button onclick="document.getElementById(&quot;modal-pc&quot;).style.display=&quot;none&quot;" style="background:#ef4444;color:#fff;border:none;border-radius:6px;padding:4px 8px;cursor:pointer;">✖</button>
      </div>
      <div class="grid-pc">
        <button class="card-pc" onclick="ouvrirModule(&quot;mentor&quot;)">📈 <strong>Trading &amp; Mentor</strong><br><small style="color:#94a3b8;">Marché BTC &amp; règles</small></button>
        <button class="card-pc" onclick="ouvrirModule(&quot;wiki&quot;)">📖 <strong>Bible &amp; Wikipédia</strong><br><small style="color:#94a3b8;">Savoir vérifié</small></button>
        <button class="card-pc" onclick="ouvrirModule(&quot;agenda&quot;)">🗓️ <strong>Collège 3ème</strong><br><small style="color:#94a3b8;">Brevet &amp; Pythagore</small></button>
        <button class="card-pc" onclick="ouvrirModule(&quot;sante&quot;)">🩺 <strong>Santé &amp; Mental</strong><br><small style="color:#94a3b8;">Énergie &amp; sommeil</small></button>
      </div>
      <div id="pc-info" style="display:none;margin-top:10px;padding:10px;background:#020617;border-radius:8px;font-size:12px;color:#e2e8f0;"></div>
    </div>
  </div>

<script>
function ouvrirModule(m) {
  const box = document.getElementById("pc-info");
  box.style.display = "block";
  const txt = {
    mentor: "📈 <strong>Trading :</strong> Ne mise jamais plus de 2% de ton capital sur un seul trade.",
    wiki: "📖 <strong>Encyclopédie :</strong> Fiches de culture générale et règles financières.",
    agenda: "🗓️ <strong>Brevet 3ème :</strong> Théorème de Pythagore : BC² = AB² + AC².",
    sante: "🩺 <strong>Santé :</strong> Pense à dormir pour recharger ta barre d&apos;énergie."
  };
  box.innerHTML = txt[m] || "";
}

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x0b1120, 0.018);
const d = 6.2;
let aspect = window.innerWidth / window.innerHeight;
const camera = new THREE.OrthographicCamera(-d*aspect, d*aspect, d, -d, 1, 100);
camera.position.set(10.5, 9.2, 10.5);
camera.lookAt(0, 1.1, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.shadowMap.enabled = true;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x334155, 0.9));
const sun = new THREE.DirectionalLight(0xfffbeb, 1.1);
sun.position.set(7, 15, 8);
sun.castShadow = true;
scene.add(sun);

const monde = new THREE.Group();
scene.add(monde);
let interactifs = [];
let animes = [];

function boite(w, h, p, col, x, y, z, meta=null, em=0) {
  const m = new THREE.Mesh(
    new THREE.BoxGeometry(w, h, p),
    new THREE.MeshStandardMaterial({ color: col, roughness: 0.45, emissive: em, emissiveIntensity: em ? 0.4 : 0 })
  );
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  if (meta) { m.userData = meta; interactifs.push(m); }
  monde.add(m);
  return m;
}

function perso(x, z, pull, chev, meta) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  const p1 = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.75, 0.28), new THREE.MeshStandardMaterial({color: 0x1e293b}));
  p1.position.y = 0.375; g.add(p1);
  const p2 = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.75, 0.34), new THREE.MeshStandardMaterial({color: pull}));
  p2.position.y = 1.12; g.add(p2);
  const p3 = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.42, 0.42), new THREE.MeshStandardMaterial({color: 0xfdba74}));
  p3.position.y = 1.72; g.add(p3);
  const p4 = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.16, 0.45), new THREE.MeshStandardMaterial({color: chev}));
  p4.position.y = 1.96; g.add(p4);
  if (meta) g.traverse(c => { if (c.isMesh) { c.userData = meta; interactifs.push(c); } });
  monde.add(g);
  animes.push({ obj: g, y: 0, v: 2.2, a: 0.04 });
}

function pieceBase(sol, mur) {
  boite(8.5, 0.3, 8.5, sol, 0, -0.15, 0);
  boite(8.5, 3.6, 0.25, mur, 0, 1.8, -4.12);
  boite(0.25, 3.6, 8.5, mur, -4.12, 1.8, 0);
}

function changerLieu(lieu) {
  document.querySelectorAll(".btn-lieu").forEach(b => b.classList.remove("actif"));
  const btn = document.getElementById("btn-" + lieu);
  if (btn) btn.classList.add("actif");
  while (monde.children.length > 0) monde.remove(monde.children[0]);
  interactifs = []; animes = [];
  document.getElementById("bulle").style.display = "none";

  if (lieu === "chambre") {
    pieceBase(0x854d0e, 0x1e293b);
    boite(2.2, 0.45, 3.4, 0x334155, -2.5, 0.22, -1.8);
    boite(2.0, 0.25, 3.2, 0x2563eb, -2.5, 0.55, -1.8, { titre: "🛏️ Ton Lit", desc: "Récupère ton énergie.", act: "Dormir (+100% Énergie)" });
    boite(1.4, 0.18, 0.6, 0xf8fafc, -2.5, 0.72, -3.0);
    boite(2.8, 0.14, 1.3, 0x78350f, 1.8, 1.1, -2.8);
    boite(0.14, 1.1, 1.1, 0x451a03, 0.55, 0.55, -2.8);
    boite(0.14, 1.1, 1.1, 0x451a03, 3.05, 0.55, -2.8);
    const ec = boite(1.5, 0.85, 0.08, 0x0284c7, 1.8, 1.75, -3.0, { titre: "🖥️ PC Trading", desc: "Ouvre BITOU-OS.", pc: true, act: "Allumer le PC OS" }, 0x0284c7);
    animes.push({ obj: ec, y: 1.75, v: 1.5, a: 0.015 });
    boite(0.85, 0.14, 0.85, 0x0f172a, 1.8, 0.65, -1.7);
    boite(0.8, 1.1, 0.14, 0x0284c7, 1.8, 1.2, -1.32);
    perso(0.2, 0.5, 0x0284c7, 0x1e1b18, { titre: "🧑 Toi (3ème & Trader)", desc: "Prêt à trader et réviser.", act: "Vérifier mon état" });
  } else if (lieu === "famille") {
    pieceBase(0xb45309, 0x475569);
    boite(3.4, 0.55, 1.2, 0x334155, -1.2, 0.28, -2.8, { titre: "🛋️ Canapé", desc: "Détente en famille.", act: "Se reposer" });
    boite(3.4, 0.75, 0.25, 0x1e293b, -1.2, 0.85, -3.3);
    boite(1.8, 0.35, 1.0, 0x92400e, -1.2, 0.18, -1.1);
    boite(2.4, 1.25, 0.12, 0x090d16, -1.2, 1.5, 2.2, { titre: "📺 Télévision", desc: "Infos boursières.", act: "Regarder les actus" });
    perso(1.8, -1.5, 0xe11d48, 0x451a03, { titre: "👩 Maman", desc: "Elle veille sur tes études.", act: "Discuter des cours" });
  } else if (lieu === "quartier") {
    boite(9.0, 0.3, 9.0, 0x15803d, 0, -0.15, 0);
    boite(9.0, 0.32, 2.6, 0x334155, 0, -0.14, 2.2);
    boite(0.45, 2.0, 0.45, 0x78350f, -2.5, 1.0, -2.2);
    boite(2.2, 1.8, 2.2, 0x16a34a, -2.5, 2.6, -2.2);
        boite(2.0, 0.12, 0.7, 0xb45309, 0.5, 0.55, -1.8, { titre: "🪑 Banc du Parc", desc: "Point de rendez-vous.", act: "S&apos;asseoir" });
    perso(0.8, -1.0, 0xa855f7, 0xfacc15, { titre: "👧 Léa", desc: "Amie du quartier.", act: "Discuter avec Léa" });
  } else if (lieu === "college") {
    pieceBase(0xcbd5e1, 0x94a3b8);
    boite(4.2, 1.8, 0.12, 0x065f46, 0, 1.9, -3.95, { titre: "📐 Tableau : Pythagore", desc: "BC² = AB² + AC²", act: "Réviser le Brevet (+10 Intel)" });
    boite(2.2, 0.85, 1.0, 0x78350f, -2.0, 0.42, -2.4);
    boite(1.6, 0.75, 0.9, 0xd97706, 0.5, 0.38, 0.5);
    boite(1.6, 0.75, 0.9, 0xd97706, 0.5, 0.38, 2.3);
    perso(-2.0, -1.4, 0x0f766e, 0x64748b, { titre: "👨‍🏫 Prof de Maths", desc: "Préparation au Brevet.", act: "Demander un exercice" });
  }
}

const ray = new THREE.Raycaster();
const ptr = new THREE.Vector2();
renderer.domElement.addEventListener("pointerdown", e => {
  ptr.x = (e.clientX / window.innerWidth) * 2 - 1;
  ptr.y = -(e.clientY / window.innerHeight) * 2 + 1;
  ray.setFromCamera(ptr, camera);
  const hits = ray.intersectObjects(interactifs, false);
  if (hits.length > 0 && hits.object.userData.titre) {
    const data = hits.object.userData;
    document.getElementById("b-titre").textContent = data.titre;
    document.getElementById("b-desc").textContent = data.desc;
    const z = document.getElementById("b-actions");
    z.innerHTML = "";
    const b = document.createElement("button");
    b.textContent = data.act;
    b.style.cssText = "background:#0284c7;color:#fff;border:none;padding:6px 12px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;";
    b.onclick = () => {
      if (data.pc) document.getElementById("modal-pc").style.display = "block";
      else document.getElementById("b-desc").textContent = "✅ Fait : " + data.act;
    };
    z.appendChild(b);
    document.getElementById("bulle").style.display = "block";
  }
});

window.addEventListener("resize", () => {
  aspect = window.innerWidth / window.innerHeight;
  camera.left = -d * aspect; camera.right = d * aspect;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

changerLieu("chambre");
const clock = new THREE.Clock();
function loop() {
  requestAnimationFrame(loop);
  const t = clock.getElapsedTime();
  animes.forEach(i => i.obj.position.y = i.y + Math.sin(t * i.v) * i.a);
  renderer.render(scene, camera);
}
loop();
</script>
</body>
</html>
'></iframe>
</div>
"""
  
