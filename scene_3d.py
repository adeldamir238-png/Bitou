def generer_html_scene_3d(bitou=None):
  solde = f"{bitou.solde_usd:,.2f} $" if bitou else "1 000.00 $"
  prix = f"{bitou.prix_btc:,.0f} $" if (bitou and bitou.prix_btc > 0) else "En direct"
  age = bitou.vie.calculer_age(bitou) if bitou else 14
  moyenne = round(sum(bitou.vie.notes.values()) / max(1, len(bitou.vie.notes)), 1) if bitou else 11.5

  html = """
<div id="wrap-3d" style="position:relative;width:100%;height:500px;border-radius:16px;overflow:hidden;background:#090d16;border:1px solid rgba(56,189,248,0.35);box-shadow:0 12px 32px rgba(0,0,0,0.6);">
  <div style="position:absolute;top:10px;left:10px;right:10px;z-index:10;display:flex;gap:6px;flex-wrap:wrap;justify-content:space-between;align-items:center;">
    <div style="display:flex;gap:5px;flex-wrap:wrap;">
      <button type="button" onclick="setLieu3D('chambre')" id="btn-3d-chambre" style="background:#0284c7;color:#fff;border:none;padding:6px 10px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;">🛏️ Chambre</button>
      <button type="button" onclick="setLieu3D('famille')" id="btn-3d-famille" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🏠 Salon</button>
      <button type="button" onclick="setLieu3D('quartier')" id="btn-3d-quartier" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🌳 Quartier</button>
      <button type="button" onclick="setLieu3D('college')" id="btn-3d-college" style="background:rgba(15,23,42,0.85);color:#cbd5e1;border:1px solid #334155;padding:6px 10px;border-radius:8px;font-size:12px;cursor:pointer;">🏫 Collège</button>
    </div>
    <button type="button" onclick="document.getElementById('modal-pc-os').style.display='block'" style="background:linear-gradient(135deg,#10b981,#059669);color:#fff;border:none;padding:6px 12px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;">🖥️ PC OS</button>
  </div>

  <div style="position:absolute;top:46px;left:12px;z-index:9;font-size:11px;color:#94a3b8;background:rgba(15,23,42,0.75);padding:4px 8px;border-radius:6px;pointer-events:none;">
    🔄 Glisse pour tourner • 👆 Touche un objet
  </div>

  <div id="three-container" style="width:100%;height:100%;"></div>

  <div id="bulle-3d" style="display:none;position:absolute;bottom:14px;left:14px;right:14px;z-index:15;background:rgba(15,23,42,0.96);border:1px solid #38bdf8;border-radius:14px;padding:12px;color:#f8fafc;box-shadow:0 10px 25px rgba(0,0,0,0.8);">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
      <strong id="t3d-titre" style="color:#38bdf8;font-size:14px;"></strong>
      <button type="button" onclick="document.getElementById('bulle-3d').style.display='none'" style="background:none;border:none;color:#94a3b8;font-size:16px;cursor:pointer;">✖</button>
    </div>
    <p id="t3d-desc" style="font-size:12px;color:#cbd5e1;margin:0 0 10px 0;"></p>
    <div id="t3d-actions" style="display:flex;gap:8px;flex-wrap:wrap;"></div>
  </div>
</div>

<div id="modal-pc-os" style="display:none;position:fixed;inset:0;z-index:9999;background:rgba(2,6,23,0.92);padding:12px;overflow-y:auto;">
  <div style="max-width:600px;margin:20px auto;background:#0f172a;border:2px solid #38bdf8;border-radius:16px;padding:16px;color:#fff;">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1e293b;padding-bottom:10px;margin-bottom:12px;">
      <span style="color:#38bdf8;font-weight:bold;font-size:14px;">🖥️ BITOU-OS v4.0 • Cash: __SOLDE__</span>
      <button type="button" onclick="document.getElementById('modal-pc-os').style.display='none'" style="background:#ef4444;color:#fff;border:none;border-radius:8px;padding:4px 10px;font-weight:bold;cursor:pointer;">Fermer ✖</button>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
      <button type="button" onclick="infoPC('mentor')" style="background:#1e293b;color:#fff;border:1px solid #38bdf8;padding:10px;border-radius:10px;text-align:left;cursor:pointer;">📈 <strong>Terminal BTC</strong><br><small style="color:#94a3b8;">Cours : __PRIX__</small></button>
      <button type="button" onclick="infoPC('wiki')" style="background:#1e293b;color:#fff;border:1px solid #a855f7;padding:10px;border-radius:10px;text-align:left;cursor:pointer;">📖 <strong>Encyclopédie</strong><br><small style="color:#94a3b8;">Règles & Échecs</small></button>
      <button type="button" onclick="infoPC('agenda')" style="background:#1e293b;color:#fff;border:1px solid #10b981;padding:10px;border-radius:10px;text-align:left;cursor:pointer;">🗓️ <strong>Scolarité (__AGE__ ans)</strong><br><small style="color:#94a3b8;">Moyenne : __MOY__/20</small></button>
      <button type="button" onclick="infoPC('sante')" style="background:#1e293b;color:#fff;border:1px solid #f43f5e;padding:10px;border-radius:10px;text-align:left;cursor:pointer;">🩺 <strong>Biométrie</strong><br><small style="color:#94a3b8;">Énergie & Sommeil</small></button>
    </div>
    <div id="pc-txt" style="display:none;margin-top:12px;padding:10px;background:#020617;border:1px solid #334155;border-radius:8px;font-size:12px;color:#e2e8f0;"></div>
  </div>
</div>

<script>
var p = window.location.protocol + "//";
document.write('<scr'+'ipt src="' + p + '://cloudflare.com"></scr'+'ipt>');
document.write('<scr'+'ipt src="' + p + 'cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></scr'+'ipt>');
</script>


<script>
(function(){
  window.infoPC = function(k){
    var b = document.getElementById('pc-txt'); b.style.display='block';
    var d = {
      mentor: '📈 <strong>Terminal BTC (__PRIX__) :</strong> Enseigne des règles dans l\\'onglet Trading IA.',
      wiki: '📖 <strong>Encyclopédie :</strong> Débloque les ouvertures d\\'échecs pour changer le style de trading.',
      agenda: '🗓️ <strong>Scolarité (__MOY__/20) :</strong> Lis tes leçons puis fais les exercices pour le Brevet.',
      sante: '🩺 <strong>Biométrie :</strong> Dors dans ton lit pour remonter ton énergie et ta santé mentale.'
    };
    b.innerHTML = d[k] || '';
  };

  var container = document.getElementById('three-container');
  if(!container || typeof THREE === 'undefined') return;

  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x090d16);
  scene.fog = new THREE.FogExp2(0x090d16, 0.035);

  var camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
  camera.position.set(7, 6.5, 7.5);

  var renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  var controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.07;
  controls.maxPolarAngle = Math.PI / 2.1;
  controls.minDistance = 4;
  controls.maxDistance = 16;

  var ambient = new THREE.AmbientLight(0x94a3b8, 0.75);
  scene.add(ambient);

  var dirLight = new THREE.DirectionalLight(0xffffff, 0.9);
  dirLight.position.set(6, 10, 5);
  dirLight.castShadow = true;
  dirLight.shadow.mapSize.width = 1024;
  dirLight.shadow.mapSize.height = 1024;
  scene.add(dirLight);

  var pointLight = new THREE.PointLight(0x38bdf8, 1.2, 10);
  pointLight.position.set(1.5, 2.5, -1.5);
  scene.add(pointLight);

  var worldGroup = new THREE.Group();
  scene.add(worldGroup);
  var interactifs = new Array();
  var bitouMesh = null;

  function addBox(w, h, d, x, y, z, color, meta, emissive){
    var geo = new THREE.BoxGeometry(w, h, d);
    var mat = new THREE.MeshStandardMaterial({
      color: color,
      roughness: 0.55,
      metalness: 0.15,
      emissive: emissive || 0x000000,
      emissiveIntensity: emissive ? 0.5 : 0
    });
    var mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(x, y + h / 2, z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    worldGroup.add(mesh);
    if(meta){
      mesh.userData = meta;
      interactifs.push(mesh);
    }
    return mesh;
  }

  function addPerso(x, z, pullColor, hairColor, meta){
    var g = new THREE.Group();
    var jambes = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.85, 0.35), new THREE.MeshStandardMaterial({color: 0x1e293b}));
    jambes.position.y = 0.425; jambes.castShadow = true; g.add(jambes);
    var torse = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.85, 0.4), new THREE.MeshStandardMaterial({color: pullColor}));
    torse.position.y = 1.275; torse.castShadow = true; g.add(torse);
    var tete = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.48, 0.48), new THREE.MeshStandardMaterial({color: 0xfdba74}));
    tete.position.y = 1.94; tete.castShadow = true; g.add(tete);
    var cheveux = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.18, 0.52), new THREE.MeshStandardMaterial({color: hairColor}));
    cheveux.position.y = 2.22; g.add(cheveux);
    g.position.set(x, 0, z);
    worldGroup.add(g);
    if(meta){
      torse.userData = meta; tete.userData = meta;
      interactifs.push(torse); interactifs.push(tete);
    }
    return g;
  }
  window.setLieu3D = function(lieu){
  // 1. La mémoire et l'état de Bitou
var bitou = {
    soldeUSD: 1000,
    soldeBTC: 0,
    historiqueTrades: [],
    // Sa règle actuelle (du texte qu'il pourra réécrire lui-même)
    regleCode: "if (prix < moyenne) { return 'ACHETER'; } else { return 'VENDRE'; }"
};

// 2. Le "coin virtuel" (Bac à sable) pour exécuter sa règle sans tout casser
function faireReflechirBitou(prixActuel, moyenneMobile) {
    try {
        // Transforme le texte de sa règle en vraie fonction JavaScript
        var cerveauDynamique = new Function("prix", "moyenne", bitou.regleCode);
        return cerveauDynamique(prixActuel, moyenneMobile);
    } catch (erreur) {
        // Garde-fou : si Bitou fait une erreur de syntaxe en réécrivant son code, il ne plante pas le jeu
        console.log("Bitou a fait une erreur de code, il garde son ancienne règle.");
        return "ATTENDRE";
    }
}
async function ameliorerCodeBitou() {
    var prompt = "Tu es Bitou, une IA de trading. Voici tes derniers résultats : " + 
                 JSON.stringify(bitou.historiqueTrades) + 
                 ". Voici ton code actuel : '" + bitou.regleCode + 
                 "'. Réécris uniquement le code JavaScript (avec les variables 'prix' et 'moyenne') pour gagner plus d'argent.";

    // Appel à une API d'IA (exemple générique)
    var reponse = await fetch("URL_DE_TON_API_IA", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Authorization": "Bearer TA_CLE_API" },
        body: JSON.stringify({ prompt: prompt })
    });
    
    var data = await reponse.json();
    var nouveauCode = data.nouvelleRegle; // Le texte renvoyé par l'IA

    // Test dans le bac à sable avant d'accepter le nouveau code
    try {
        new Function("prix", "moyenne", nouveauCode); // Vérifie si le code est valide
        bitou.regleCode = nouveauCode; // Bitou vient de mettre à jour son propre cerveau !
        console.log("Nouveau code adopté par Bitou :", bitou.regleCode);
    } catch (e) {
        console.log("Nouveau code rejeté car invalide.");
    }
}

    while(worldGroup.children.length > 0){ worldGroup.remove(worldGroup.children[0]); }
    interactifs = new Array();
    bitouMesh = null;

    ['chambre','famille','quartier','college'].forEach(function(id){
      var b = document.getElementById('btn-3d-'+id);
      if(b){
        b.style.background = (id===lieu) ? '#0284c7' : 'rgba(15,23,42,0.85)';
        b.style.color = (id===lieu) ? '#fff' : '#cbd5e1';
        b.style.fontWeight = (id===lieu) ? 'bold' : 'normal';
      }
    });
    document.getElementById('bulle-3d').style.display = 'none';

    if(lieu === 'chambre'){
      pointLight.color.setHex(0x38bdf8);
      addBox(8, 0.3, 8, 0, -0.3, 0, 0x78350f, null);
      addBox(8, 3.2, 0.25, 0, 0, -3.88, 0x1e293b, null);
      addBox(0.25, 3.2, 8, -3.88, 0, 0, 0x0f172a, null);
      // Lit + Oreiller
      addBox(2.1, 0.5, 3.2, -2.4, 0, -1.9, 0x2563eb, {t:'🛏️ Lit de Bitou', d:'Dors pour récupérer ton énergie et ta santé mentale.', a:'Dormir (+25% Énergie)', url:'/vie/repos_3d'});
      addBox(1.7, 0.2, 0.65, -2.4, 0.5, -2.9, 0xf8fafc, null);
      // Bureau + Double Ecran lumineux + Tour PC
      addBox(2.8, 0.9, 1.2, 1.8, 0, -2.9, 0x92400e, null);
      addBox(1.5, 0.85, 0.12, 1.8, 0.95, -3.1, 0x0284c7, {t:'🖥️ PC BITOU-OS', d:'Terminal BTC temps réel & Scolarité.', a:'Allumer le PC OS', pc:true}, 0x38bdf8);
      addBox(0.45, 0.8, 0.85, 2.85, 0.9, -2.9, 0x0f172a, null, 0x10b981);
      bitouMesh = addPerso(0.2, 0.4, 0x0284c7, 0x1e1b18, {t:'🧑 Bitou (__AGE__ ans)', d:'Prêt pour sa journée de cours et de trading.', a:'Ouvrir mon Agenda', go:'vie'});
    } else if(lieu === 'famille'){
      pointLight.color.setHex(0xfbbf24);
      addBox(8, 0.3, 8, 0, -0.3, 0, 0xb45309, null);
      addBox(8, 3.2, 0.25, 0, 0, -3.88, 0x334155, null);
      addBox(0.25, 3.2, 8, -3.88, 0, 0, 0x1e293b, null);
      addBox(3.2, 0.75, 1.2, -1.4, 0, -2.6, 0x475569, {t:'🛋️ Canapé Familial', d:'Prends une pause au calme dans le salon.', a:'Se détendre (+25% Énergie)', url:'/vie/repos_3d'});
      addBox(2.0, 0.4, 1.0, -1.4, 0, -0.4, 0x78350f, null);
      addBox(2.2, 1.2, 0.15, -1.4, 0.9, 2.8, 0x0f172a, null, 0x38bdf8);
      bitouMesh = addPerso(1.8, -1.0, 0xe11d48, 0x451a03, {t:'👩 Maman', d:'Elle veille sur ton équilibre et tes études.', a:'Aller au Logement', go:'accueil'});
    } else if(lieu === 'quartier'){
      pointLight.color.setHex(0x4ade80);
      addBox(9, 0.3, 9, 0, -0.3, 0, 0x15803d, null);
      addBox(9, 0.32, 2.4, 0, -0.28, 2.6, 0x334155, null);
      // Arbre 3D
      addBox(0.55, 2.2, 0.55, -2.5, 0, -2.2, 0x451a03, null);
      addBox(2.2, 1.8, 2.2, -2.5, 2.0, -2.2, 0x16a34a, null);
      // Banc + Lampadaire
      addBox(2.0, 0.5, 0.8, 1.2, 0, -1.8, 0xb45309, {t:'🪑 Banc du Parc', d:'Prends l\'air dans le quartier.', a:'Se reposer', url:'/vie/repos_3d'});
      addBox(0.2, 2.8, 0.2, 2.8, 0, 1.2, 0x1e293b, null);
      addBox(0.45, 0.35, 0.45, 2.8, 2.8, 1.2, 0xfef08a, null, 0xfacc15);
      bitouMesh = addPerso(1.2, -0.5, 0xa855f7, 0xfacc15, {t:'👧 Léa', d:'Retrouve Léa pour discuter ou sortir.', a:'Voir Léa & Caractère', go:'caractere'});
    } else if(lieu === 'college'){
      pointLight.color.setHex(0x38bdf8);
      addBox(8, 0.3, 8, 0, -0.3, 0, 0x94a3b8, null);
      addBox(8, 3.2, 0.25, 0, 0, -3.88, 0x64748b, null);
      addBox(0.25, 3.2, 8, -3.88, 0, 0, 0x475569, null);
      addBox(4.0, 1.6, 0.15, 0, 1.1, -3.7, 0x065f46, {t:'📐 Tableau : Maths & Brevet', d:'Révise une leçon du programme officiel de 3ème.', a:'Étudier les Maths', url:'/vie/etudier_lecon/maths'}, 0x10b981);
      addBox(1.8, 0.7, 1.0, 1.2, 0, 0.5, 0xb45309, null);
      addBox(1.8, 0.7, 1.0, -1.4, 0, 0.5, 0xb45309, null);
      bitouMesh = addPerso(-2.0, -1.8, 0x0f766e, 0x475569, {t:'👨‍🏫 Professeur Principal', d:'Suivi des notes et du Brevet.', a:'Ouvrir l\'École', go:'vie'});
    }
  };

  setLieu3D('chambre');

  var raycaster = new THREE.Raycaster();
  var pointer = new THREE.Vector2();
  var downPos = { x: 0, y: 0 };

  renderer.domElement.addEventListener('pointerdown', function(e){
    downPos.x = e.clientX; downPos.y = e.clientY;
  });

  renderer.domElement.addEventListener('pointerup', function(e){
    if(Math.hypot(e.clientX - downPos.x, e.clientY - downPos.y) > 8) return;
    var rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    var hits = raycaster.intersectObjects(interactifs);
    if(hits.length > 0){
      var meta = hits[0].object.userData;
      document.getElementById('t3d-titre').textContent = meta.t;
      document.getElementById('t3d-desc').textContent = meta.d;
      var zone = document.getElementById('t3d-actions');
      zone.innerHTML = '';
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = meta.a;
      btn.style.cssText = 'background:#0284c7;color:#fff;border:none;padding:7px 12px;border-radius:8px;font-size:12px;font-weight:bold;cursor:pointer;';
      btn.onclick = function(){
        if(meta.pc){
          document.getElementById('modal-pc-os').style.display = 'block';
        } else if(meta.url){
          fetch(meta.url, {method:'POST'}).then(function(){ window.location.href='/?tab=vue3d'; });
        } else if(meta.go && window.showTab){
          window.showTab(meta.go);
        }
      };
      zone.appendChild(btn);
      document.getElementById('bulle-3d').style.display = 'block';
    }
  });

  function resize3D(){
    var w = container.clientWidth;
    var h = container.clientHeight;
    if(w > 0 && h > 0){
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    }
  }
  window.addEventListener('resize', resize3D);
  setInterval(resize3D, 500);

  var clock = new THREE.Clock();
  function animate(){
    requestAnimationFrame(animate);
    var t = clock.getElapsedTime();
    if(bitouMesh){
      bitouMesh.position.y = Math.abs(Math.sin(t * 3)) * 0.08;
    }
    controls.update();
    renderer.render(scene, camera);
  }
  resize3D();
  animate();
})();
</script>
"""
  return (
      html.replace("__SOLDE__", solde)
      .replace("__PRIX__", prix)
      .replace("__AGE__", str(age))
      .replace("__MOY__", str(moyenne))
  )

