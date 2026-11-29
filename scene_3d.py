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
s3d.src = 'https://unpkg.com' + '/three@0.128.0/build/three.min.js';
s3d.onload = function(){ lancerMoteur3D(); };
document.head.appendChild(s3d);
function lancerMoteur3D(){


  const cont = document.getElementById('canvas-3d-container');
  if(!cont || typeof THREE === 'undefined') return;

  const scene = new THREE.Scene();
  const aspect = cont.clientWidth / cont.clientHeight;
  const d = 6.2;
  const camera = new THREE.OrthographicCamera(-d*aspect, d*aspect, d, -d, 1, 100);
  camera.position.set(10, 9.5, 10);
  camera.lookAt(0, 1.2, 0);

  const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true});
  renderer.setSize(cont.clientWidth, cont.clientHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  cont.appendChild(renderer.domElement);

  const ambLight = new THREE.AmbientLight(0xdbeafe, 0.72);
  scene.add(ambLight);
  const sunLight = new THREE.DirectionalLight(0xfffbeb, 0.95);
  sunLight.position.set(8, 14, 6);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.width = 1024;
  sunLight.shadow.mapSize.height = 1024;
  scene.add(sunLight);

  const lampLight = new THREE.PointLight(0x38bdf8, 0.85, 8);
  lampLight.position.set(1.8, 2.6, -1.8);
  scene.add(lampLight);

  const groupeMonde = new THREE.Group();
  scene.add(groupeMonde);
  let interactifs = [];

  function creerBoite(w, h, p, couleur, x, y, z, meta=null){
    const geo = new THREE.BoxGeometry(w, h, p);
    const mat = new THREE.MeshStandardMaterial({color: couleur, roughness: 0.55, metalness: 0.1});
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    m.castShadow = true;
    m.receiveShadow = true;
    if(meta){ m.userData = meta; interactifs.push(m); }
    groupeMonde.add(m);
    return m;
  }

  function creerPersonnage(nom, couleurHaut, couleurPantalon, x, z, titre, desc, boutons){
    const g = new THREE.Group();
    const jambes = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.75, 0.35), new THREE.MeshStandardMaterial({color: couleurPantalon}));
    jambes.position.y = 0.38;
    const torse = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.8, 0.38), new THREE.MeshStandardMaterial({color: couleurHaut}));
    torse.position.y = 1.15;
    const tete = new THREE.Mesh(new THREE.SphereGeometry(0.28, 16, 16), new THREE.MeshStandardMaterial({color: 0xfcd5b5}));
    tete.position.y = 1.82;
    [jambes, torse, tete].forEach(part => {
      part.castShadow = true;
      part.userData = {titre, desc, boutons};
      interactifs.push(part);
      g.add(part);
    });
    g.position.set(x, 0, z);
    groupeMonde.add(g);
    return g;
  }

  function creerChat(x, z){
    const g = new THREE.Group();
    const corps = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.24, 0.5), new THREE.MeshStandardMaterial({color: 0xf97316}));
    corps.position.y = 0.16;
    const tete = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 12), new THREE.MeshStandardMaterial({color: 0xf97316}));
    tete.position.set(0, 0.32, 0.24);
    [corps, tete].forEach(p => {
      p.castShadow = true;
      p.userData = {
        titre: "🐱 Félix (Le Chat de Bitou)",
        desc: "Ronronne près du bureau. Le caresser apaise le stress et améliore la santé mentale !",
        boutons: [{label:"🐾 Caresser Félix (+Santé Mentale)", action:"vie_etape", val:"dents_matin"}]
      };
      interactifs.push(p);
      g.add(p);
    });
    g.position.set(x, 0, z);
    groupeMonde.add(g);
  }

  window.changerLieu3D = function(lieu){
    while(groupeMonde.children.length > 0){ groupeMonde.remove(groupeMonde.children[0]); }
    interactifs = [];
    ['chambre','famille','quartier','college'].forEach(l => {
      const b = document.getElementById('btn-lieu-'+l);
      if(b) b.style.background = (l === lieu) ? '#0284c7' : 'rgba(15,23,42,0.85)';
    });

    if(lieu === 'chambre'){
      creerBoite(7.5, 0.25, 7.5, 0x92400e, 0, -0.12, 0);
      creerBoite(7.5, 3.8, 0.2, 0x334155, 0, 1.8, -3.65);
      creerBoite(0.2, 3.8, 7.5, 0x475569, -3.65, 1.8, 0);
      // Fenêtre lumineuse
      creerBoite(2.2, 1.7, 0.25, 0x7dd3fc, -1.2, 2.2, -3.62, {
        titre:"🪟 Fenêtre sur le Quartier", desc:"Vue sur la rue et la maison de Mme Moreau.",
        boutons:[{label:"🌳 Sortir dans le Quartier", js:"changerLieu3D('quartier')"}]
      });
      // Lit
      creerBoite(1.9, 0.45, 2.8, 0x78350f, -2.3, 0.22, -1.6);
      creerBoite(1.75, 0.25, 2.5, 0x2563eb, -2.3, 0.55, -1.5, {
        titre:"🛏️ Lit de Bitou", desc:"Faire son lit le matin renforce l'organisation (+5%) et la santé mentale.",
        boutons:[
          {label:"🛏️ Faire son lit (10 min)", action:"vie_etape", val:"lit"},
          {label:"📵 Couper écrans & Dormir", action:"vie_etape", val:"ecrans_off"}
        ]
      });
      // Bureau + Grand Écran PC OS
      creerBoite(2.8, 0.14, 1.3, 0xd97706, 1.8, 1.15, -2.5);
      creerBoite(1.7, 1.05, 0.12, 0x0f172a, 1.8, 1.9, -2.7);
      const ecran = creerBoite(1.56, 0.92, 0.14, 0x10b981, 1.8, 1.9, -2.68, {
        titre:"🖥️ Grand Écran PC (BITOU-OS)", desc:"Accédez au Trading Bitcoin, à la Bible, à Wikipédia et aux cours.",
        boutons:[{label:"🚀 Ouvrir BITOU-OS", js:"ouvrirOrdiOS()"}]
      });
      ecran.material.emissive = new THREE.Color(0x059669);
      ecran.material.emissiveIntensity = 0.6;
      // Sac de cours 3ème
      creerBoite(0.55, 0.65, 0.4, 0xef4444, 3.1, 0.35, -1.8, {
        titre:"🎒 Sac de Collège (3ème)", desc:"Préparer son sac augmente la ponctualité (+8%) ou lance la révision du jour.",
        boutons:[
          {label:"🎒 Préparer son sac (5 min)", action:"vie_etape", val:"sac"},
          {label:"📖 Ouvrir l'Agenda 3ème", js:"naviguerDepuisPC('vie','agenda')"}
        ]
      });
      // Porte Salle de Bain
      creerBoite(0.22, 2.6, 1.1, 0x0ea5e9, -3.55, 1.3, 2.1, {
        titre:"🚿 Salle de Bain & Hygiène", desc:"La douche et le brossage de dents protègent la santé buccale et évitent le dentiste.",
        boutons:[
          {label:"🚿 Prendre sa douche (15 min)", action:"vie_etape", val:"douche"},
          {label:"🪥 Brosser les dents (15 min)", action:"vie_etape", val:"dents_matin"}
        ]
      });
      creerPersonnage("Bitou", 0x3b82f6, 0x1e293b, 0.6, 0.3, "🧑 Bitou (14 ans - 3ème)", "Prêt pour sa journée : routine, révisions et trading.", [{label:"🖥️ Aller sur son PC", js:"ouvrirOrdiOS()"}]);
      creerChat(1.4, 0.8);
    }
    else if(lieu === 'famille'){
      creerBoite(8, 0.25, 8, 0xb45309, 0, -0.12, 0);
      creerBoite(2.6, 0.65, 1.1, 0x475569, 0, 0.32, -2.2);
      creerPersonnage("Maman", 0xec4899, 0x334155, -1.4, -0.5, "👩 Maman de Bitou", "Veille sur sa chambre rangée, ses notes de 3ème et son équilibre.", [
        {label:"🗑️ Aider aux tâches maison (15 min)", action:"vie_etape", val:"poubelles"}
      ]);
      creerPersonnage("Papa", 0x0284c7, 0x1e293b, 1.4, -0.5, "👨 Papa de Bitou", "Discute de ses projets d'avenir, du permis AAC à 16 ans et des études à 18 ans.", [
        {label:"🍽️ Dîner en famille (30 min)", action:"vie_etape", val:"diner"}
      ]);
      creerPersonnage("Petite Sœur", 0xf59e0b, 0x4f46e5, 0.2, 1.4, "👧 Chloé (Petite Sœur)", "Taquine Bitou et lui demande parfois de l'aide pour ses devoirs.", [
        {label:"🤝 Aider sa sœur (+Patience & Réput)", action:"vie_etape", val:"gouter"}
      ]);
      creerChat(-2.2, 1.5);
    }
    else if(lieu === 'quartier'){
      creerBoite(8.5, 0.25, 8.5, 0x15803d, 0, -0.12, 0);
      creerBoite(8.5, 0.27, 2.2, 0x334155, 0, -0.11, 2.4);
      creerPersonnage("Léa", 0xf43f5e, 0x1e293b, -1.2, 0.4, "❤️ Léa (Camarade & Amie proche)", "Toujours partante pour réviser ensemble ou sortir au parc.", [
        {label:"💬 Voir Léa & SMS", js:"naviguerDepuisPC('vie','agenda')"}
      ]);
      creerPersonnage("Mme Moreau", 0xa855f7, 0x475569, 2.2, -1.2, "👵 Mme Moreau (La Voisine)", "Propose des petits boulots rémunérés (jardinage, courses) pour gagner du cash honnêtement.", [
        {label:"💼 Voir ses missions", js:"naviguerDepuisPC('vie','agenda')"}
      ]);
      creerPersonnage("Ami", 0x10b981, 0x0f172a, -2.4, 2.0, "⚽ Lucas (Pote du collège)", "Propose une partie de foot ou une session jeux vidéo.", [
        {label:"🛍️ Sorties & Loisirs", js:"naviguerDepuisPC('shopping','shopping')"}
      ]);
    }
    else if(lieu === 'college'){
      creerBoite(8, 0.25, 8, 0x64748b, 0, -0.12, 0);
      creerBoite(3.4, 1.6, 0.15, 0x065f46, 0, 1.8, -3.2);
      creerPersonnage("Professeur Principal", 0x1e3a8a, 0x0f172a, 0, -1.8, "👨‍🏫 Professeur Principal (3ème)", "Prépare la classe au Brevet : Maths, Sciences, Techno, Histoire-Éco, Français et Anglais.", [
        {label:"📚 Passer aux cours & exercices", js:"naviguerDepuisPC('vie','agenda')"}
      ]);
      creerPersonnage("Bitou Élève", 0x3b82f6, 0x1e293b, -1.2, 0.8, "🧑 Bitou en classe", "Suit le programme officiel de 3ème.", [
        {label:"🖥️ Ouvrir le Cahier de Textes", js:"naviguerDepuisPC('vie','agenda')"}
      ]);
      creerPersonnage("Léa Classe", 0xf43f5e, 0x1e293b, 1.2, 0.8, "👧 Léa (Binôme de classe)", "Révise le théorème de Pythagore avec Bitou.", [
        {label:"📖 Réviser ensemble", js:"naviguerDepuisPC('vie','agenda')"}
      ]);
    }
  };

  window.ouvrirOrdiOS = function(){
    document.getElementById('modal-pc-os').style.display = 'block';
  };
  window.fermerOrdiOS = function(){
    document.getElementById('modal-pc-os').style.display = 'none';
  };
  window.naviguerDepuisPC = function(grand, sous){
    fermerOrdiOS();
    if(typeof ouvrirGrandMenu === 'function'){ ouvrirGrandMenu(grand, sous); }
  };

  const raycaster = new THREE.Raycaster();
  const mouse = new THREE.Vector2();
  let isDragging = false, prevX = 0;

  function onTap(clientX, clientY){
    const rect = renderer.domElement.getBoundingClientRect();
    mouse.x = ((clientX - rect.left) / rect.width) * 2 - 1;
    
    mouse.y = -((clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(mouse, camera);
    const hits = raycaster.intersectObjects(interactifs);
    if(hits.length > 0){
      const data = hits[0].object.userData;
      if(data && data.titre){
        document.getElementById('titre-obj-3d').innerText = data.titre;
        document.getElementById('desc-obj-3d').innerText = data.desc;
        const box = document.getElementById('actions-obj-3d');
        box.innerHTML = '';
        (data.boutons || []).forEach(b => {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.innerText = b.label;
          btn.style.cssText = 'background:#0284c7;color:#fff;border:none;padding:7px 11px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;';
          btn.onclick = function(){
            if(b.js){ eval(b.js); }
            else if(b.action){
              const f = document.createElement('form');
              f.method = 'POST'; f.action = '/action';
              f.innerHTML = '<input type="hidden" name="action" value="'+b.action+'"><input type="hidden" name="val" value="'+(b.val||'')+'">';
              document.body.appendChild(f); f.submit();
            }
          };
          box.appendChild(btn);
        });
        document.getElementById('bulle-interaction-3d').style.display = 'block';
      }
    }
  }

  renderer.domElement.addEventListener('pointerdown', e => { isDragging = false; prevX = e.clientX; });
  renderer.domElement.addEventListener('pointermove', e => {
    if(e.buttons === 1 && Math.abs(e.clientX - prevX) > 4){
      isDragging = true;
      groupeMonde.rotation.y += (e.clientX - prevX) * 0.012;
      prevX = e.clientX;
    }
  });
  renderer.domElement.addEventListener('pointerup', e => { if(!isDragging) onTap(e.clientX, e.clientY); });

  changerLieu3D('chambre');
  function animate(){
    requestAnimationFrame(animate);
    renderer.render(scene, camera);
  }
  animate();
}
</script>
"""
  
