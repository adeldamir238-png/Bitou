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
        const texParquet = creerTexture('parquet', '#854d0e');
  const texRoute = creerTexture('route', '#334155');
  const texHerbe = creerTexture('herbe', '#15803d');
  const texTissu = creerTexture('tissu', '#2563eb');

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
      map: opts.map || null,
      emissive: opts.emissive || 0x000000,
      emissiveIntensity: opts.emissiveIntensity || 0
    });
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    m.castShadow = opts.castShadow !== undefined ? opts.castShadow : true;
    m.receiveShadow = opts.receiveShadow !== undefined ? opts.receiveShadow : true;
    if(meta){
      m.userData = meta;
      interactifs.push(m);
    }
    groupeMonde.add(m);
    return m;
  }

  function creerPersonnage(x, z, couleurPull, couleurCheveux, meta){
    const perso = new THREE.Group();
    perso.position.set(x, 0, z);

    const jambes = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.75, 0.28), new THREE.MeshStandardMaterial({color: 0x1e293b}));
    jambes.position.y = 0.375;
    jambes.castShadow = true;
    perso.add(jambes);

    const torse = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.75, 0.34), new THREE.MeshStandardMaterial({color: couleurPull}));
    torse.position.y = 1.12;
    torse.castShadow = true;
    perso.add(torse);

    const tete = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.42, 0.42), new THREE.MeshStandardMaterial({color: 0xfdba74}));
    tete.position.y = 1.72;
    tete.castShadow = true;
    perso.add(tete);

    const cheveux = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.16, 0.45), new THREE.MeshStandardMaterial({color: couleurCheveux}));
    cheveux.position.y = 1.96;
    perso.add(cheveux);

    if(meta){
      perso.traverse(child => {
        if(child.isMesh){
          child.userData = meta;
          interactifs.push(child);
        }
      });
    }
    groupeMonde.add(perso);
    animes.push({ obj: perso, baseY: 0, vitesse: 2.2, amplitude: 0.04 });
    return perso;
  }

  function creerBasePiece(solTex, solCouleur, murCouleur){
    creerBoite(8.5, 0.3, 8.5, solCouleur, 0, -0.15, 0, null, {map: solTex, castShadow: false});
    creerBoite(8.5, 3.6, 0.25, murCouleur, 0, 1.8, -4.12);
    creerBoite(0.25, 3.6, 8.5, murCouleur, -4.12, 1.8, 0);
  }

  function construireLieu(lieu){
    while(groupeMonde.children.length > 0){
      groupeMonde.remove(groupeMonde.children);
    }
    interactifs = [];
    animes = [];
    document.getElementById('bulle-interaction-3d').style.display = 'none';

    if(lieu === 'chambre'){
      lampLight.intensity = 1.2;
      creerBasePiece(texParquet, 0xffffff, 0x1e293b);

      creerBoite(2.2, 0.45, 3.4, 0x334155, -2.5, 0.22, -1.8);
      creerBoite(2.0, 0.25, 3.2, 0xffffff, -2.5, 0.55, -1.8, {
        titre: "🛏️ Ton Lit",
        desc: "Idéal pour récupérer ton énergie mentale et physique avant une grosse journée.",
        actions: [{ label: "Dormir (+100% Énergie)", action: "dormir" }]
      }, {map: texTissu});
      creerBoite(1.4, 0.18, 0.6, 0xf8fafc, -2.5, 0.72, -3.0);

      creerBoite(2.8, 0.14, 1.3, 0x78350f, 1.8, 1.1, -2.8);
      creerBoite(0.14, 1.1, 1.1, 0x451a03, 0.55, 0.55, -2.8);
      creerBoite(0.14, 1.1, 1.1, 0x451a03, 3.05, 0.55, -2.8);

      const ecran = creerBoite(1.5, 0.85, 0.08, 0x0284c7, 1.8, 1.75, -3.0, {
        titre: "🖥️ Poste de Trading BITOU-OS",
        desc: "Accède aux marchés crypto, à ton agenda de 3ème et à l'encyclopédie.",
        actions: [{ label: "Allumer le PC OS", action: "ouvrir_pc" }]
      }, {emissive: 0x0284c7, emissiveIntensity: 0.45});
      animes.push({ obj: ecran, baseY: 1.75, vitesse: 1.5, amplitude: 0.015 });

      creerBoite(0.85, 0.14, 0.85, 0x0f172a, 1.8, 0.65, -1.7);
      creerBoite(0.8, 1.1, 0.14, 0x0284c7, 1.8, 1.2, -1.32);

      creerPersonnage(0.2, 0.5, 0x0284c7, 0x1e1b18, {
        titre: "🧑 Toi (Élève de 3ème & Trader)",
        desc: "Prêt à gérer tes cours, tes relations et ton portefeuille.",
        actions: [{ label: "Vérifier mon état", action: "statut_perso" }]
      });
    }
        else if(lieu === 'famille'){
      lampLight.intensity = 0.6;
      creerBasePiece(texParquet, 0xfef3c7, 0x475569);

      creerBoite(3.4, 0.55, 1.2, 0x334155, -1.2, 0.28, -2.8, {
        titre: "🛋️ Canapé Familial",
        desc: "Un endroit calme pour discuter avec tes parents ou te détendre.",
        actions: [{ label: "Se reposer un moment", action: "repos_salon" }]
      });
      creerBoite(3.4, 0.75, 0.25, 0x1e293b, -1.2, 0.85, -3.3);

      creerBoite(1.8, 0.35, 1.0, 0x92400e, -1.2, 0.18, -1.1);
      creerBoite(2.4, 1.25, 0.12, 0x090d16, -1.2, 1.5, 2.2, {
        titre: "📺 Télévision du Salon",
        desc: "Les infos économiques passent en boucle.",
        actions: [{ label: "Regarder les actus marché", action: "actus_tv" }]
      }, {emissive: 0x1e293b, emissiveIntensity: 0.3});

      creerPersonnage(1.8, -1.5, 0xe11d48, 0x451a03, {
        titre: "👩 Maman",
        desc: "Elle veille sur tes études et ton équilibre quotidien.",
        actions: [{ label: "Discuter des cours", action: "parler_maman" }]
      });
    }

    else if(lieu === 'quartier'){
      lampLight.intensity = 0.2;
      creerBoite(9.0, 0.3, 9.0, 0xffffff, 0, -0.15, 0, null, {map: texHerbe, castShadow: false});
      creerBoite(9.0, 0.32, 2.6, 0xffffff, 0, -0.14, 2.2, null, {map: texRoute, castShadow: false});

      creerBoite(0.45, 2.0, 0.45, 0x78350f, -2.5, 1.0, -2.2);
      creerBoite(2.2, 1.8, 2.2, 0x16a34a, -2.5, 2.6, -2.2);
      creerBoite(2.0, 0.12, 0.7, 0xb45309, 0.5, 0.55, -1.8, {
        titre: "🪑 Banc du Parc",
        desc: "Lieu de rendez-vous habituel après les cours.",
        actions: [{ label: "S'asseoir avec Léa", action: "banc_lea" }]
      });

      creerPersonnage(0.8, -1.0, 0xa855f7, 0xfacc15, {
        titre: "👧 Léa (Amie du quartier)",
        desc: "Toujours partante pour discuter musique, sorties ou projets.",
        actions: [{ label: "Discuter avec Léa", action: "parler_lea" }]
      });
    }

    else if(lieu === 'college'){
      lampLight.intensity = 0.4;
      creerBasePiece(texParquet, 0xe2e8f0, 0xcbd5e1);

      creerBoite(4.2, 1.8, 0.12, 0x065f46, 0, 1.9, -3.95, {
        titre: "📐 Tableau : Théorème de Pythagore",
        desc: "Dans un triangle rectangle, le carré de l'hypoténuse est égal à la somme des carrés des deux autres côtés (BC² = AB² + AC²).",
        actions: [{ label: "Réviser le Brevet (+10 Intel)", action: "reviser_brevet" }]
      });

      creerBoite(2.2, 0.85, 1.0, 0x78350f, -2.0, 0.42, -2.4);
      creerBoite(1.6, 0.75, 0.9, 0xd97706, 0.5, 0.38, 0.5);
      creerBoite(1.6, 0.75, 0.9, 0xd97706, 0.5, 0.38, 2.3);

      creerPersonnage(-2.0, -1.4, 0x0f766e, 0x94a3b8, {
        titre: "👨‍🏫 Professeur de Maths",
        desc: "Il prépare la classe de 3ème pour l'examen du Brevet.",
        actions: [{ label: "Demander un exercice", action: "exercice_prof" }]
      });
    }
  }

  window.changerLieu3D = function(lieu){
    ['chambre','famille','quartier','college'].forEach(id => {
      const btn = document.getElementById('btn-lieu-' + id);
      if(btn){
        btn.style.background = (id === lieu) ? '#0284c7' : 'rgba(15,23,42,0.85)';
        btn.style.color = (id === lieu) ? '#fff' : '#cbd5e1';
        btn.style.fontWeight = (id === lieu) ? 'bold' : 'normal';
      }
    });
    construireLieu(lieu);
  };

  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();

  function gererSelection(clientX, clientY){
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((clientY - rect.top) / rect.height) * 2 + 1;

    raycaster.setFromCamera(pointer, camera);
    const touches = raycaster.intersectObjects(interactifs, false);

    if(touches.length > 0){
      const data = touches.object.userData;
      if(data && data.titre){
        afficherBulleInteraction(data);
      }
    }
  }

  function afficherBulleInteraction(data){
    const bulle = document.getElementById('bulle-interaction-3d');
    document.getElementById('titre-obj-3d').textContent = data.titre;
    document.getElementById('desc-obj-3d').textContent = data.desc;
    const zoneActions = document.getElementById('actions-obj-3d');
    zoneActions.innerHTML = '';

    (data.actions || []).forEach(act => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = act.label;
      b.style.cssText = 'background:#0284c7;color:#fff;border:none;padding:6px 12px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;';
      b.onclick = function(){
        if(act.action === 'ouvrir_pc'){
          ouvrirOrdiOS();
        } else {
          document.getElementById('desc-obj-3d').textContent = "✅ Action effectuée : " + act.label;
        }
        if(typeof window.onAction3D === 'function'){
          window.onAction3D(act.action);
        }
      };
      zoneActions.appendChild(b);
    });

    bulle.style.display = 'block';
  }

  renderer.domElement.addEventListener('pointerdown', (e) => {
    gererSelection(e.clientX, e.clientY);
  });

  window.addEventListener('resize', () => {
    if(!cont.clientWidth) return;
    const newAspect = cont.clientWidth / cont.clientHeight;
    camera.left = -d * newAspect;
    camera.right = d * newAspect;
    camera.updateProjectionMatrix();
    renderer.setSize(cont.clientWidth, cont.clientHeight);
  });

  construireLieu('chambre');

  const clock = new THREE.Clock();
  function animer(){
    requestAnimationFrame(animer);
    const t = clock.getElapsedTime();
    animes.forEach(item => {
      item.obj.position.y = item.baseY + Math.sin(t * item.vitesse) * item.amplitude;
    });
    renderer.render(scene, camera);
  }
  animer();
}
</script>
"""
  
  

