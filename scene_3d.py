def generer_html_scene_3d():
  return """
<div id="wrap-3d" style="position:relative;width:100%;height:520px;border-radius:16px;overflow:hidden;background:radial-gradient(circle at top,#1e293b,#090d16);border:1px solid rgba(56,189,248,0.3);box-shadow:0 12px 32px rgba(0,0,0,0.6);">
  <div style="position:absolute;top:10px;left:10px;right:10px;z-index:10;display:flex;gap:6px;flex-wrap:wrap;justify-content:space-between;align-items:center;pointer-events:none;">
    <div style="display:flex;gap:5px;flex-wrap:wrap;pointer-events:auto;">
      <button type="button" onclick="changerLieu3D('chambre')" id="btn-lieu-chambre" style="background:#0284c7;color:#fff;border:none;padding:6px 10px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;">🛏️ Chambre</button>
      <button type="button" onclick="changerLieu3D('famille')" id="btn-lieu-famille" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🏠 Salon Famille</button>
      <button type="button" onclick="changerLieu3D('quartier')" id="btn-lieu-quartier" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🌳 Quartier & Léa</button>
      <button type="button" onclick="changerLieu3D('college')" id="btn-lieu-college" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🏫 Collège 3ème</button>
    </div>
    <button type="button" onclick="ouvrirOrdiOS()" style="pointer-events:auto;background:linear-gradient(135deg,#10b981,#059669);color:#fff;border:none;padding:6px 12px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;box-shadow:0 0 12px rgba(16,185,129,0.5);">🖥️ Écran PC OS</button>
  </div>

  <div id="canvas-3d-container" style="width:100%;height:100%;touch-action:none;"></div>

  <div id="bulle-interaction-3d" style="display:none;position:absolute;bottom:14px;left:14px;right:14px;z-index:15;background:rgba(15,23,42,0.94);backdrop-filter:blur(12px);border:1px solid #38bdf8;border-radius:14px;padding:12px;color:#f8fafc;box-shadow:0 8px 24px rgba(0,0,0,0.7);">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
      <strong id="titre-obj-3d" style="color:#38bdf8;font-size:14px;">Interaction</strong>
      <button type="button" onclick="document.getElementById('bulle-interaction-3d').style.display='none'" style="background:transparent;border:none;color:#94a3b8;font-size:16px;cursor:pointer;">✖</button>
    </div>
    <p id="desc-obj-3d" style="font-size:12px;color:#cbd5e1;margin:0 0 10px 0;"></p>
    <div id="actions-obj-3d" style="display:flex;gap:8px;flex-wrap:wrap;"></div>
  </div>
</div>

<div id="modal-pc-os" style="display:none;position:fixed;inset:0;z-index:9999;background:rgba(2,6,23,0.88);backdrop-filter:blur(10px);padding:12px;overflow-y:auto;">
  <div style="max-width:680px;margin:20px auto;background:#0f172a;border:2px solid #38bdf8;border-radius:16px;padding:14px;box-shadow:0 0 40px rgba(56,189,248,0.25);">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1e293b;padding-bottom:8px;margin-bottom:12px;">
      <span style="color:#38bdf8;font-weight:bold;font-size:14px;">🖥️ BITOU-OS v3.0 — Poste de Contrôle</span>
      <button type="button" onclick="fermerOrdiOS()" style="background:#ef4444;color:#fff;border:none;border-radius:8px;padding:4px 10px;font-weight:bold;cursor:pointer;">Fermer ✖</button>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
      <button type="button" onclick="naviguerDepuisPC('trading','mentor')" style="background:#1e293b;color:#f8fafc;border:1px solid #38bdf8;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">📈 <strong>Trading & Mentor</strong><br><small style="color:#94a3b8;">Marché BTC, ordres & leçons</small></button>
      <button type="button" onclick="naviguerDepuisPC('trading','wiki')" style="background:#1e293b;color:#f8fafc;border:1px solid #a855f7;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">📖 <strong>Bible & Wikipédia</strong><br><small style="color:#94a3b8;">Savoir vérifié & règles d'or</small></button>
      <button type="button" onclick="naviguerDepuisPC('vie','agenda')" style="background:#1e293b;color:#f8fafc;border:1px solid #10b981;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">🗓️ <strong>Agenda & Collège 3ème</strong><br><small style="color:#94a3b8;">Routine, Pythagore & Carrières</small></button>
      <button type="button" onclick="naviguerDepuisPC('sante','sante')" style="background:#1e293b;color:#f8fafc;border:1px solid #f43f5e;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">🩺 <strong>Santé & Psychologie</strong><br><small style="color:#94a3b8;">Mental, dents, sommeil & stress</small></button>
      <button type="button" onclick="naviguerDepuisPC('shopping','shopping')" style="background:#1e293b;color:#f8fafc;border:1px solid #f59e0b;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">🛍️ <strong>Boutique & Équipement</strong><br><small style="color:#94a3b8;">PC 2 écrans, mode & sorties</small></button>
      <button type="button" onclick="naviguerDepuisPC('dynastie','dynastie')" style="background:#1e293b;color:#f8fafc;border:1px solid #eab308;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">🌳 <strong>Dynastie & Héritage</strong><br><small style="color:#94a3b8;">Famille, enfants & transmission</small></button>
    </div>
  </div>
</div>

<script>
const s3d = document.createElement('script');
s3d.src = 'https://unpkg.com';
s3d.onload = function(){ lancerMoteur3D(); };
document.head.appendChild(s3d);

function lancerMoteur3D(){
  const cont = document.getElementById('canvas-3d-container');
  if(!cont || typeof THREE === 'undefined') return;

  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x0b1120, 0.018);

  const aspect = cont.clientWidth / cont.clientHeight;
  const d = 6.0;
  const camera = new THREE.OrthographicCamera(-d*aspect, d*aspect, d, -d, 1, 100);
  camera.position.set(10.5, 9.2, 10.5);
  camera.lookAt(0, 1.1, 0);

  const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true});
  renderer.setSize(cont.clientWidth, cont.clientHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.outputEncoding = THREE.sRGBEncoding;
  cont.appendChild(renderer.domElement);

  // Générateur de textures PBR procédurales (légères et sans fichier externe)
  function creerTexture(type, couleurBase){
    const c = document.createElement('canvas');
    c.width = 256; c.height = 256;
    const ctx = c.getContext('2d');
    ctx.fillStyle = couleurBase;
    ctx.fillRect(0, 0, 256, 256);

    if(type === 'parquet'){
      for(let y=0; y<256; y+=32){
        ctx.fillStyle = (y%64===0) ? 'rgba(0,0,0,0.12)' : 'rgba(255,255,255,0.06)';
        ctx.fillRect(0, y, 256, 30);
        ctx.fillStyle = 'rgba(20,10,0,0.35)';
        ctx.fillRect(0, y+30, 256, 2);
        const decal = (y%64===0) ? 64 : 160;
        ctx.fillRect(decal, y, 2, 32);
      }
    } else if(type === 'route'){
      for(let i=0; i<1800; i++){
        ctx.fillStyle = Math.random()>0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.12)';
        ctx.fillRect(Math.random()*256, Math.random()*256, 2, 2);
      }
      ctx.fillStyle = '#e2e8f0';
      ctx.fillRect(20, 122, 75, 10);
      ctx.fillRect(150, 122, 75, 10);
    } else if(type === 'herbe'){
      for(let i=0; i<1400; i++){
        ctx.fillStyle = Math.random()>0.5 ? 'rgba(134,239,172,0.15)' : 'rgba(6,78,59,0.22)';
        ctx.fillRect(Math.random()*256, Math.random()*256, 3, 5);
      }
    } else if(type === 'tissu'){
      ctx.fillStyle = 'rgba(255,255,255,0.06)';
      for(let x=0; x<256; x+=8) ctx.fillRect(x, 0, 2, 256);
      for(let y=0; y<256; y+=8) ctx.fillRect(0, y, 256, 2);
    }
    const tex = new THREE.CanvasTexture(c);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(3, 3);
    tex.encoding = THREE.sRGBEncoding;
    return tex;
  }

  const texParquet = creerTexture('parquet', '#854d0e');
  const texRoute = creerTexture('route', '#334155');
  const texHerbe = creerTexture('herbe', '#15803d');
  const texTissu = creerTexture('tissu', '#2563eb');

  // Éclairage 3 points réaliste
  const hemiLight = new THREE.HemisphereLight(0xe0f2fe, 0x334155, 0.65);
  scene.add(hemiLight);

  const sunLight = new THREE.DirectionalLight(0xfffbeb, 1.15);
  sunLight.position.set(7, 15, 8);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.width = 2048;
  sunLight.shadow.mapSize.height = 2048;
  sunLight.shadow.bias = -0.0005;
  sunLight.shadow.camera.near = 1;
  sunLight.shadow.camera.far = 35;
  const dCam = 8;
  sunLight.shadow.camera.left = -dCam;
  sunLight.shadow.camera.right = dCam;
  sunLight.shadow.camera.top = dCam;
  sunLight.shadow.camera.bottom = -dCam;
  scene.add(sunLight);

  const lampLight = new THREE.PointLight(0x38bdf8, 1.1, 7);
  lampLight.position.set(1.8, 2.3, -2.2);
  scene.add(lampLight);

  const groupeMonde = new THREE.Group();
  scene.add(groupeMonde);
  let interactifs = [];
  let animes = [];

  function creerBoite(w, h, p, couleur, x, y, z, meta=null, opts={}){
    const geo = new THREE.BoxGeometry(w, h, p);
    const mat = new THREE.MeshStandardMaterial({
      color: couleur,
      roughness: opts.roughness !== undefined ? opts.roughness : 0.45,
      metalness: opts.metalness !== undefined ? opts.metalness : 0.08,
      map: opts.map || null
    });
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    def generer_html_scene_3d():
  return """
<div id="wrap-3d" style="position:relative;width:100%;height:520px;border-radius:16px;overflow:hidden;background:radial-gradient(circle at top,#1e293b,#090d16);border:1px solid rgba(56,189,248,0.3);box-shadow:0 12px 32px rgba(0,0,0,0.6);">
  <div style="position:absolute;top:10px;left:10px;right:10px;z-index:10;display:flex;gap:6px;flex-wrap:wrap;justify-content:space-between;align-items:center;pointer-events:none;">
    <div style="display:flex;gap:5px;flex-wrap:wrap;pointer-events:auto;">
      <button type="button" onclick="changerLieu3D('chambre')" id="btn-lieu-chambre" style="background:#0284c7;color:#fff;border:none;padding:6px 10px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;">🛏️ Chambre</button>
      <button type="button" onclick="changerLieu3D('famille')" id="btn-lieu-famille" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🏠 Salon Famille</button>
      <button type="button" onclick="changerLieu3D('quartier')" id="btn-lieu-quartier" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🌳 Quartier & Léa</button>
      <button type="button" onclick="changerLieu3D('college')" id="btn-lieu-college" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🏫 Collège 3ème</button>
    </div>
    <button type="button" onclick="ouvrirOrdiOS()" style="pointer-events:auto;background:linear-gradient(135deg,#10b981,#059669);color:#fff;border:none;padding:6px 12px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;box-shadow:0 0 12px rgba(16,185,129,0.5);">🖥️ Écran PC OS</button>
  </div>

  <div id="canvas-3d-container" style="width:100%;height:100%;touch-action:none;cursor:pointer;"></div>

  <div id="bulle-interaction-3d" style="display:none;position:absolute;bottom:14px;left:14px;right:14px;z-index:15;background:rgba(15,23,42,0.94);backdrop-filter:blur(12px);border:1px solid #38bdf8;border-radius:14px;padding:12px;color:#f8fafc;box-shadow:0 8px 24px rgba(0,0,0,0.7);">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
      <strong id="titre-obj-3d" style="color:#38bdf8;font-size:14px;">Interaction</strong>
      <button type="button" onclick="document.getElementById('bulle-interaction-3d').style.display='none'" style="background:transparent;border:none;color:#94a3b8;font-size:16px;cursor:pointer;">✖</button>
    </div>
    <p id="desc-obj-3d" style="font-size:12px;color:#cbd5e1;margin:0 0 10px 0;"></p>
    <div id="actions-obj-3d" style="display:flex;gap:8px;flex-wrap:wrap;"></div>
  </div>
</div>

<div id="modal-pc-os" style="display:none;position:fixed;inset:0;z-index:9999;background:rgba(2,6,23,0.88);backdrop-filter:blur(10px);padding:12px;overflow-y:auto;">
  <div style="max-width:680px;margin:20px auto;background:#0f172a;border:2px solid #38bdf8;border-radius:16px;padding:14px;box-shadow:0 0 40px rgba(56,189,248,0.25);">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1e293b;padding-bottom:8px;margin-bottom:12px;">
      <span style="color:#38bdf8;font-weight:bold;font-size:14px;">🖥️ BITOU-OS v3.0 — Poste de Contrôle</span>
      <button type="button" onclick="fermerOrdiOS()" style="background:#ef4444;color:#fff;border:none;border-radius:8px;padding:4px 10px;font-weight:bold;cursor:pointer;">Fermer ✖</button>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
      <button type="button" onclick="naviguerDepuisPC('trading','mentor')" style="background:#1e293b;color:#f8fafc;border:1px solid #38bdf8;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">📈 <strong>Trading & Mentor</strong><br><small style="color:#94a3b8;">Marché BTC, ordres & leçons</small></button>
      <button type="button" onclick="naviguerDepuisPC('trading','wiki')" style="background:#1e293b;color:#f8fafc;border:1px solid #a855f7;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">📖 <strong>Bible & Wikipédia</strong><br><small style="color:#94a3b8;">Savoir vérifié & règles d'or</small></button>
      <button type="button" onclick="naviguerDepuisPC('vie','agenda')" style="background:#1e293b;color:#f8fafc;border:1px solid #10b981;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">🗓️ <strong>Agenda & Collège 3ème</strong><br><small style="color:#94a3b8;">Routine, Pythagore & Carrières</small></button>
      <button type="button" onclick="naviguerDepuisPC('sante','sante')" style="background:#1e293b;color:#f8fafc;border:1px solid #f43f5e;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">🩺 <strong>Santé & Psychologie</strong><br><small style="color:#94a3b8;">Mental, dents, sommeil & stress</small></button>
      <button type="button" onclick="naviguerDepuisPC('shopping','shopping')" style="background:#1e293b;color:#f8fafc;border:1px solid #f59e0b;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">🛍️ <strong>Boutique & Équipement</strong><br><small style="color:#94a3b8;">PC 2 écrans, mode & sorties</small></button>
      <button type="button" onclick="naviguerDepuisPC('dynastie','dynastie')" style="background:#1e293b;color:#f8fafc;border:1px solid #eab308;padding:12px;border-radius:10px;text-align:left;cursor:pointer;">🌳 <strong>Dynastie & Héritage</strong><br><small style="color:#94a3b8;">Famille, enfants & transmission</small></button>
    </div>
    <div id="pc-os-contenu" style="margin-top:12px;padding:12px;background:#020617;border:1px solid #1e293b;border-radius:10px;color:#e2e8f0;font-size:13px;display:none;"></div>
  </div>
</div>

<script>
window.ouvrirOrdiOS = function() {
  document.getElementById('modal-pc-os').style.display = 'block';
};

window.fermerOrdiOS = function() {
  document.getElementById('modal-pc-os').style.display = 'none';
};

window.naviguerDepuisPC = function(cat, sub) {
  const zone = document.getElementById('pc-os-contenu');
  zone.style.display = 'block';
  const infos = {
    mentor: "📈 <strong>Terminal Trading :</strong> Analyse du cours BTC/EUR en direct. Conseil du mentor : ne mise jamais plus de 2% de ton capital sur un seul ordre.",
    wiki: "📖 <strong>Encyclopédie & Règles :</strong> Accès aux fiches de révision, culture générale et stratégies patrimoniales.",
    agenda: "🗓️ <strong>Planning 3ème :</strong> Révisions Brevet (Théorème de Pythagore), sport et gestion de l'énergie quotidienne.",
    sante: "🩺 <strong>Bilan Santé :</strong> Sommeil : 8h recommandées. Pense à vérifier ton niveau de stress avant les examens ou les sessions de trading.",
    shopping: "🛍️ <strong>Catalogue :</strong> Setup Double Écran (450€), Chaise Ergonomique (220€), Tenue de sortie (85€).",
    dynastie: "🌳 <strong>Arbre Familial :</strong> Suivi des relations avec tes parents, tes amis du quartier et tes projets d'avenir."
  };
  zone.innerHTML = infos[sub] || "Module chargé.";
  if (typeof window.onAppNavigate === 'function') {
    window.onAppNavigate(cat, sub);
  }
};

const s3d = document.createElement('script');
s3d.src = 'https://unpkg.com';
s3d.onload = function(){ lancerMoteur3D(); };
document.head.appendChild(s3d);

function lancerMoteur3D(){
  const cont = document.getElementById('canvas-3d-container');
  if(!cont || typeof THREE === 'undefined') return;

  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x0b1120, 0.018);

  const aspect = cont.clientWidth / cont.clientHeight;
  const d = 6.0;
  const camera = new THREE.OrthographicCamera(-d*aspect, d*aspect, d, -d, 1, 100);
  camera.position.set(10.5, 9.2, 10.5);
  camera.lookAt(0, 1.1, 0);

  const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true});
  renderer.setSize(cont.clientWidth, cont.clientHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  cont.appendChild(renderer.domElement);

  function creerTexture(type, couleurBase){
    const c = document.createElement('canvas');
    c.width = 256; c.height = 256;
    const ctx = c.getContext('2d');
    ctx.fillStyle = couleurBase;
    ctx.fillRect(0, 0, 256, 256);

    if(type === 'parquet'){
      for(let y=0; y<256; y+=32){
        ctx.fillStyle = (y%64===0) ? 'rgba(0,0,0,0.12)' : 'rgba(255,255,255,0.06)';
        ctx.fillRect(0, y, 256, 30);
        ctx.fillStyle = 'rgba(20,10,0,0.35)';
        ctx.fillRect(0, y+30, 256, 2);
        const decal = (y%64===0) ? 64 : 160;
        ctx.fillRect(decal, y, 2, 32);
      }
    } else if(type === 'route'){
      for(let i=0; i<1800; i++){
        ctx.fillStyle = Math.random()>0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.12)';
        ctx.fillRect(Math.random()*256, Math.random()*256, 2, 2);
      }
      ctx.fillStyle = '#e2e8f0';
      ctx.fillRect(20, 122, 75, 10);
      ctx.fillRect(150, 122, 75, 10);
    } else if(type === 'herbe'){
      for(let i=0; i<1400; i++){
        ctx.fillStyle = Math.random()>0.5 ? 'rgba(134,239,172,0.15)' : 'rgba(6,78,59,0.22)';
        ctx.fillRect(Math.random()*256, Math.random()*256, 3, 5);
      }
    } else if(type === 'tissu'){
      ctx.fillStyle = 'rgba(255,255,255,0.06)';
      for(let x=0; x<256; x+=8) ctx.fillRect(x, 0, 2, 256);
      for(let y=0; y<256; y+=8) ctx.fillRect(0, y, 256, 2);
    }
    const tex = new THREE.CanvasTexture(c);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(3, 3);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }


    
