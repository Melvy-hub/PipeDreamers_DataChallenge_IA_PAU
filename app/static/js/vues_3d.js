// -*- coding: utf-8 -*-
/*
 vues_3d.js : les deux vues 3D validées par Melvyn, en Three.js (on les fait tourner à la souris).

   vueLigne(...)  = maquettes/maquette_ligne_3d_troncons.png : plateau bleu de plan quadrillé, voie, arrêts en km,
                    tronçons lumineux (ambre 130-145 %, orange au-delà), gaines orange aux zones Z1 à Z3 avec
                    filaments animés, étiquettes « Z1 · km 5,35 · 180 % », rame, bascule 3D / 2D, clic sur un tronçon.
   vueRame(...)   = maquettes/maquette_metro_z1_3d.png (bloc 3D) : la rame de 5 voitures sur la zone Z1, rails
                    colorés portion par portion, murs de vibration (enveloppe x, y, z d'un passage réel), étiquettes
                    de km et de %, notre boîtier en orange, les 3 autres kits en ambre, loupe sur le bogie, clic moteur.

 Les chiffres viennent de app/static/vues_3d/vues_3d.json, écrit par app/preparation/preparer_vues_3d.py avec les
 fonctions des maquettes (aucun calcul refait ici : ce fichier ne fait que dessiner).
 Couleurs : celles des maquettes (dictionnaire PLAN de maquette_vue_3d_vibrations.py).
*/
import * as THREE from "three";
import { OrbitControls } from "three/addons/OrbitControls.js";

// Couleurs du bleu de plan (maquettes) : une seule définition pour les deux vues
const PLAN = { fond: 0x0D3A66, plateau: 0x1D4C7C, flanc: 0x0A2E52, grille: 0x2A5A8A, trace: 0xD5E2F2,
               ambre: 0xFFB547, vif: 0xEB6834, rail: 0xC9D6E6, traverse: 0x3F6A97, blanc: 0xF4F7FB };

/** Virgule française : 5.35 → « 5,35 » (les maquettes écrivent les nombres ainsi). */
const fr = (x, d = 2) => x.toFixed(d).replace(".", ",");

/** Couleur d'une portion selon son excès : normal, à surveiller (ambre), critique (orange) ; décision C4. */
function couleurExces(e, d) {
  if (e >= d.seuil_critique) return PLAN.vif;
  if (e >= d.seuil_surveiller) return PLAN.ambre;
  return PLAN.rail;
}

/** Moteur commun : scène, caméra, rendu, rotation à la souris, étiquettes HTML suivant des points 3D. */
function preparer(conteneur, hauteur) {
  let largeur = conteneur.clientWidth || 1;                 // 0 si le conteneur est caché (volet fermé)
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(PLAN.fond);
  const camera = new THREE.PerspectiveCamera(32, largeur / hauteur, 0.01, 500);
  const rendu = new THREE.WebGLRenderer({ antialias: true });
  rendu.setPixelRatio(window.devicePixelRatio);
  rendu.setSize(largeur, hauteur);
  conteneur.appendChild(rendu.domElement);
  // Volet ouvert ou fenêtre redimensionnée : on reprend la vraie largeur (sinon vue vide)
  new ResizeObserver(() => {
    const l = conteneur.clientWidth;
    if (l > 0 && l !== largeur) { largeur = l; rendu.setSize(largeur, hauteur);
      camera.aspect = largeur / hauteur; camera.updateProjectionMatrix(); }
  }).observe(conteneur);
  // Lumières douces : une ambiante et une directionnelle, comme l'ombrage léger des maquettes
  scene.add(new THREE.AmbientLight(0xffffff, 1.6));
  const soleil = new THREE.DirectionalLight(0xffffff, 1.4);
  soleil.position.set(-3, 8, 6);
  scene.add(soleil);
  // Glisser pour pivoter (validé), molette pour zoomer, sans passer sous le plateau
  const controles = new OrbitControls(camera, rendu.domElement);
  controles.enableDamping = true;
  controles.maxPolarAngle = Math.PI / 2.15;
  controles.enableZoom = false;                             // la molette fait défiler la page, pas zoomer la 3D
  // Étiquettes : des <div> posés au-dessus du canvas, replacés à chaque image (texte net, police de l'app)
  const calque = document.createElement("div");
  calque.className = "calque";
  conteneur.appendChild(calque);
  const etiquettes = [];
  function etiquette(html, point, classe = "") {
    const e = document.createElement("div");
    e.className = "etiq " + classe;
    e.innerHTML = html;
    calque.appendChild(e);
    etiquettes.push({ e, point });
    return e;
  }
  function placerEtiquettes() {
    for (const { e, point } of etiquettes) {
      const p = point.clone().project(camera);
      const devant = p.z < 1;
      e.style.display = devant ? "" : "none";
      e.style.left = `${(p.x + 1) / 2 * largeur}px`;
      e.style.top = `${(1 - p.y) / 2 * hauteur}px`;
    }
  }
  // Bulle d'information du clic : hors de la liste des étiquettes (elle n'a pas de point fixe)
  const info = document.createElement("div");
  info.className = "etiq info"; info.style.display = "none"; calque.appendChild(info);
  function placerInfo(point) {
    info.style.display = point ? "" : "none";
    if (!point) return;
    const p = point.clone().project(camera);
    info.style.left = `${(p.x + 1) / 2 * largeur}px`; info.style.top = `${(1 - p.y) / 2 * hauteur}px`;
  }
  return { scene, camera, rendu, controles, etiquette, placerEtiquettes, info, placerInfo, largeur, hauteur };
}

/** Un pavé (voiture, quai, boîtier) : boîte de couleur unie. */
function pave(l, h, p, couleur, opts = {}) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(l, h, p),
    new THREE.MeshLambertMaterial({ color: couleur, transparent: !!opts.alpha, opacity: opts.alpha ?? 1 }));
  return m;
}

/** Tube le long d'une liste de points (rails, voie) : un trait épais que la caméra voit sous tous les angles. */
function tube(points, rayon, couleur) {
  const courbe = new THREE.CatmullRomCurve3(points);
  return new THREE.Mesh(new THREE.TubeGeometry(courbe, Math.max(points.length * 2, 8), rayon, 6, false),
    new THREE.MeshLambertMaterial({ color: couleur }));
}

// =================================================================== VUE 1 : la ligne
export function vueLigne(conteneur, d, hauteur, boutons) {
  const v = preparer(conteneur, hauteur);
  const E = d.etire_y;                                       // nord-sud exagéré ×2,5 (maquette), sinon ligne plate
  const P = (x, y, z = 0) => new THREE.Vector3(x, z, -y * E); // km est → x ; km nord → profondeur ; hauteur → y
  // La trace lissée de la maquette est DÉJÀ étirée (trace_lisse) : on la ramène en km vrais pour l'étirer une fois
  const xs = d.trace.x, ys = d.trace.y.map(y => y / E);
  const X0 = Math.min(...xs) - 0.5, X1 = Math.max(...xs, ...d.arrets.x) + 0.5;
  const Y0 = Math.min(...ys, ...d.arrets.y) * E - 0.55, Y1 = Math.max(...ys) * E + 0.45;

  // Plateau quadrillé (bleu de plan), tranche plus foncée
  const plateau = pave(X1 - X0, 0.12, Y1 - Y0, PLAN.plateau);
  plateau.position.set((X0 + X1) / 2, -0.061, -(Y0 + Y1) / 2);
  plateau.material = [PLAN.flanc, PLAN.flanc, PLAN.plateau, PLAN.flanc, PLAN.flanc, PLAN.flanc]
    .map(c => new THREE.MeshLambertMaterial({ color: c }));
  v.scene.add(plateau);
  const grille = [];
  for (let gx = Math.ceil(X0 * 2) / 2; gx < X1; gx += 0.5) grille.push(gx, 0.002, -Y0, gx, 0.002, -Y1);
  for (let gy = Y0 + 0.25; gy < Y1; gy += 0.5) grille.push(X0, 0.002, -gy, X1, 0.002, -gy);
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(grille, 3));
  v.scene.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: PLAN.grille })));
  for (let km = 0; km <= Math.floor(X1); km++) v.etiquette(`km ${km}`, new THREE.Vector3(km, 0, -Y0 + 0.25), "km");

  // Voie : deux rails clairs le long de la trace lissée, traverses tous les 40 m
  const trace = xs.map((x, i) => P(x, ys[i], 0.01));
  for (const s of [-1, 1]) {
    const decale = trace.map((p, i) => {
      const a = trace[Math.max(i - 1, 0)], b = trace[Math.min(i + 1, trace.length - 1)];
      const n = new THREE.Vector3(-(b.z - a.z), 0, b.x - a.x).normalize().multiplyScalar(0.018 * s);
      return p.clone().add(n);
    });
    v.scene.add(tube(decale, 0.006, PLAN.rail));
  }
  // Point de la voie à une abscisse donnée (km) : interpolation sur la trace lissée
  const surVoie = (x, z = 0.01) => {
    let i = xs.findIndex(t => t >= x); if (i <= 0) i = 1; if (i < 0) i = xs.length - 1;
    const t = (x - xs[i - 1]) / ((xs[i] - xs[i - 1]) || 1);
    return P(x, ys[i - 1] + t * (ys[i] - ys[i - 1]), z);
  };

  // Tronçons lumineux : chaque portion au-dessus de 130 % devient une tache ambre ou orange (halo additif)
  // Tache ronde et floue (dégradé radial) : la lueur des tronçons de la maquette, pas un carré
  const toile = document.createElement("canvas"); toile.width = toile.height = 64;
  const c2d = toile.getContext("2d"), deg = c2d.createRadialGradient(32, 32, 0, 32, 32, 32);
  deg.addColorStop(0, "rgba(255,255,255,1)"); deg.addColorStop(1, "rgba(255,255,255,0)");
  c2d.fillStyle = deg; c2d.fillRect(0, 0, 64, 64);
  const lueur = new THREE.CanvasTexture(toile);
  const halo = new THREE.PlaneGeometry(0.32, 0.32);
  const cibles = [];                                          // portions cliquables
  d.portions.x.forEach((x, i) => {
    const e = d.portions.exces[i];
    const pt = surVoie(x, 0.006);
    if (e >= d.seuil_surveiller) {
      const m = new THREE.Mesh(halo, new THREE.MeshBasicMaterial({ color: couleurExces(e, d), transparent: true,
        map: lueur, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false }));
      m.rotation.x = -Math.PI / 2; m.position.copy(pt);
      v.scene.add(m);
    }
    const cible = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.05, 0.12), new THREE.MeshBasicMaterial({ visible: false }));
    cible.position.copy(pt); cible.userData = { x, e, passages: d.portions.passages[i] };
    v.scene.add(cible); cibles.push(cible);
  });

  // Zones critiques : gaine orange translucide, filaments animés, étiquette « Z1 · km 5,35 · 180 % »
  const filaments = [];
  for (const z of d.critiques) {
    const h = 0.9 * (z.exces - 1);                          // hauteur proportionnelle à l'excès (Z1 ≈ 0,7)
    const centre = surVoie(z.x);
    const gaine = pave(0.12, h, 0.12, PLAN.vif, { alpha: 0.22 });
    gaine.position.copy(centre).add(new THREE.Vector3(0, h / 2, 0));
    v.scene.add(gaine);
    const bord = new THREE.LineSegments(new THREE.EdgesGeometry(gaine.geometry),
      new THREE.LineBasicMaterial({ color: PLAN.vif }));
    bord.position.copy(gaine.position); v.scene.add(bord);
    for (let k = 0; k < 6; k++) {                             // 6 filaments par gaine, chacun sa phase
      const n = 60, geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
      const ligne = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0xFFD08A, transparent: true, opacity: 0.9 }));
      v.scene.add(ligne);
      filaments.push({ geo, n, centre, h, amp: 0.012 + 0.03 * (z.exces - 1), phase: k * 1.3, dx: (k - 2.5) * 0.012 });
    }
    const haut = centre.clone().add(new THREE.Vector3(0, h + 0.45, 0));
    const tige = new THREE.BufferGeometry().setFromPoints([centre.clone().add(new THREE.Vector3(0, h, 0)), haut]);
    v.scene.add(new THREE.Line(tige, new THREE.LineBasicMaterial({ color: PLAN.vif })));
    v.etiquette(`${z.nom} · km ${fr(z.debut)} · ${Math.round(z.exces * 100)} %`, haut, "zone");
  }

  // Arrêts : quai blanc et nom en km ; un arrêt hors de la voie mesurée est relié en pointillés (voie non mesurée)
  d.arrets.x.forEach((x, i) => {
    const y = d.arrets.y[i];
    const quai = pave(0.22, 0.03, 0.05, PLAN.blanc);
    quai.position.copy(P(x, y, 0.02)).add(new THREE.Vector3(0, 0, 0.07));
    v.scene.add(quai);
    v.etiquette(`arrêt · km ${fr(x, 1)}`, P(x, y, 0).add(new THREE.Vector3(0, 0, 0.34)), "arret");
    if (x > Math.max(...xs)) {
      const pts = [surVoie(Math.max(...xs)), P(x, y, 0.01)];
      const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts),
        new THREE.LineDashedMaterial({ color: PLAN.blanc, dashSize: 0.04, gapSize: 0.04 }));
      l.computeLineDistances(); v.scene.add(l);
    }
  });

  // Rame : trois voitures blanches posées sur la voie vers le km 1,5 (repère d'échelle, hors échelle comme la maquette)
  for (let k = 0; k < 3; k++) {
    const p0 = surVoie(1.45 + k * 0.1, 0.035), p1 = surVoie(1.55 + k * 0.1, 0.035);
    const voiture = pave(0.09, 0.05, 0.045, PLAN.blanc);
    voiture.position.copy(p0).lerp(p1, 0.5);
    voiture.lookAt(p1.x, voiture.position.y, p1.z); voiture.rotateY(Math.PI / 2);
    v.scene.add(voiture);
  }

  // Caméra de départ : la vue de la maquette (de face, en hauteur, légèrement de biais)
  const cible = new THREE.Vector3((X0 + X1) / 2, 0, -(Y0 + Y1) / 2);
  const vue3d = cible.clone().add(new THREE.Vector3(-2.2, 4.3, 6.9));     // toute la ligne et Z2 dans le cadre
  const vue2d = cible.clone().add(new THREE.Vector3(0, 9.5, 0.001));
  v.camera.position.copy(vue3d); v.controles.target.copy(cible);

  // Bascule 3D / 2D (maquette) : la 2D regarde la ligne d'en haut, comme une carte
  let objectif = null;
  boutons.forEach(b => b.addEventListener("click", () => {
    boutons.forEach(x => x.classList.toggle("actif", x === b));
    objectif = b.dataset.vue === "2D" ? vue2d : vue3d;
  }));

  // Clic sur un tronçon : son km, son % de la normale, son niveau et le nombre de passages
  const info = v.info;
  const v_info = { point: null };                            // point 3D où s'affiche la bulle du tronçon cliqué
  const rayon = new THREE.Raycaster(), souris = new THREE.Vector2();
  v.rendu.domElement.addEventListener("click", ev => {
    const r = v.rendu.domElement.getBoundingClientRect();
    souris.set((ev.clientX - r.left) / r.width * 2 - 1, -(ev.clientY - r.top) / r.height * 2 + 1);
    rayon.setFromCamera(souris, v.camera);
    const t = rayon.intersectObjects(cibles)[0];
    if (!t) { v_info.point = null; return; }
    const u = t.object.userData;
    const niveau = u.e >= d.seuil_critique ? "critique" : u.e >= d.seuil_surveiller ? "à surveiller" : "normal";
    info.innerHTML = `km ${fr(u.x)} · ${Math.round(u.e * 100)} % de la normale · ${niveau}<br>` +
                     `<span>${u.passages} passages mesurés</span>`;
    v_info.point = t.object.position.clone().add(new THREE.Vector3(0, 0.25, 0));
  });

  const horloge = new THREE.Clock();
  (function boucle() {
    requestAnimationFrame(boucle);
    const temps = horloge.getElapsedTime();
    // Filaments : ondulation verticale, amplitude proportionnelle à l'excès (forme illustrative, amplitude réelle)
    for (const f of filaments) {
      const a = f.geo.attributes.position.array;
      for (let j = 0; j < f.n; j++) {
        const s = j / (f.n - 1);
        a[j * 3] = f.centre.x + f.dx + f.amp * Math.sin(18 * s + temps * 6 + f.phase) * Math.sin(Math.PI * s);
        a[j * 3 + 1] = f.centre.y + s * f.h * (0.85 + 0.15 * Math.sin(temps * 3 + f.phase));
        a[j * 3 + 2] = f.centre.z + f.amp * Math.cos(13 * s + temps * 5 + f.phase) * Math.sin(Math.PI * s);
      }
      f.geo.attributes.position.needsUpdate = true;
    }
    if (objectif) {                                           // transition douce entre 3D et 2D
      v.camera.position.lerp(objectif, 0.08);
      if (v.camera.position.distanceTo(objectif) < 0.01) objectif = null;
    }
    v.controles.update();
    v.rendu.render(v.scene, v.camera);
    v.placerEtiquettes();
    v.placerInfo(v_info.point);
  })();
}

// =================================================================== VUE 2 : la rame sur la zone Z1
/*
 Refaite le 2026-12-06 sur la référence de Melvyn (vidéo et image WhatsApp « Site Radio ») : PEU d'objets, GRANDS et
 simples ; la donnée portée par une lumière qui CIRCULE dans les rails (comme l'électricité dans les câbles) ;
 un seul élément en couleur vive et UNE seule étiquette ; légende courte et schéma 2D posés dans les coins (HTML).
 Retirés car trop touffus : murs d'enveloppe, étiquettes de chaque portion, nom de fichier, loupe, noms des voitures.

 Ce que montre la lumière : chaque portion de 20 m est un tronçon de rail de la couleur de son niveau ; les points
 lumineux y avancent d'autant plus vite et serrés que la vibration y dépasse la normale (vitesse ∝ excès − 1).
 La forme du flux est illustrative ; sa vitesse, sa densité et sa couleur viennent des vraies mesures (rails).
*/
const KITS = { "DM2-B2-TM2": "kit4", "DM2-B2-TM1": "kit3", "DM2-B1-TM2": "kit2", "DM2-B1-TM1": "kit1" };
const NOTRE = "DM2-B2-TM1";
const VOITURES = [["DM1", 18], ["M1", 17], ["T", 17], ["M2", 17], ["DM2", 18]];   // tableaux 1 et 2 du sujet

export function vueRame(conteneur, d, hauteur) {
  const v = preparer(conteneur, hauteur);
  const seuils = { seuil_critique: 1.45, seuil_surveiller: 1.30 };
  // Repère en mètres : u le long de la voie, w en travers (vers le spectateur), y en hauteur ; centre = la rame
  const longueur = VOITURES.reduce((a, [, l]) => a + l, 0) + 0.8 * 4;
  const u0 = d.depart_m - 25, u1 = d.depart_m + longueur + 25, uc = d.depart_m + longueur / 2;
  const P = (u, w, y) => new THREE.Vector3(u - uc, y, w);

  // Sol bleu de plan, sobre
  const sol = new THREE.Mesh(new THREE.PlaneGeometry(u1 - u0 + 40, 40), new THREE.MeshLambertMaterial({ color: PLAN.plateau }));
  sol.rotation.x = -Math.PI / 2; sol.position.y = -0.02; v.scene.add(sol);

  // Rails épais, une couleur par portion de 20 m (gris normal, ambre, orange) : c'est LA donnée, donc bien visible
  const portions = [];
  for (let u = Math.floor(u0 / 20) * 20; u < u1; u += 20) {
    const e = d.rails[String(u / 20)];
    const c = e === undefined ? PLAN.rail : couleurExces(e, seuils);
    for (const w of [-0.75, 0.75]) {
      const r = pave(20, 0.22, 0.22, c); r.position.copy(P(u + 10, w, 0.11));
      r.material.emissive = new THREE.Color(c); r.material.emissiveIntensity = e >= 1.30 ? 0.45 : 0.08;
      v.scene.add(r);
    }
    // Bande de voie large et lumineuse de la même couleur : la donnée se voit autour de la rame, pas seulement dessous
    const bande = new THREE.Mesh(new THREE.PlaneGeometry(19.6, 6), new THREE.MeshBasicMaterial({ color: c, transparent: true,
      opacity: e >= 1.45 ? 0.75 : e >= 1.30 ? 0.55 : 0.12, depthWrite: false }));
    bande.rotation.x = -Math.PI / 2; bande.position.copy(P(u + 10, 0, 0.005)); v.scene.add(bande);
    portions.push({ u, e: e ?? 1, c });
  }
  for (let u = u0; u < u1; u += 1.5) {                       // traverses discrètes
    const t = pave(0.25, 0.06, 2.3, PLAN.traverse); t.position.copy(P(u, 0, 0.03)); v.scene.add(t);
  }

  // Flux lumineux : des points qui avancent sur chaque rail ; vitesse et densité selon l'excès de la portion
  const flux = [];
  for (const p of portions) {
    const n = Math.round(4 + 26 * Math.max(p.e - 1, 0));     // plus de points là où ça vibre plus
    for (const w of [-2.6, -0.75, 0.75, 2.6]) for (let k = 0; k < n; k++)   // rails et bords de la bande
      flux.push({ u: p.u, w, s: Math.random() * 20, vit: 4 + 40 * Math.max(p.e - 1, 0), c: new THREE.Color(p.c) });
  }
  const pos = new Float32Array(flux.length * 3), col = new Float32Array(flux.length * 3);
  flux.forEach((f, i) => col.set([f.c.r, f.c.g, f.c.b], i * 3));
  const geoFlux = new THREE.BufferGeometry();
  geoFlux.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geoFlux.setAttribute("color", new THREE.BufferAttribute(col, 3));
  const toile = document.createElement("canvas"); toile.width = toile.height = 32;
  const c2d = toile.getContext("2d"), deg = c2d.createRadialGradient(16, 16, 0, 16, 16, 16);
  deg.addColorStop(0, "rgba(255,255,255,1)"); deg.addColorStop(1, "rgba(255,255,255,0)");
  c2d.fillStyle = deg; c2d.fillRect(0, 0, 32, 32);
  v.scene.add(new THREE.Points(geoFlux, new THREE.PointsMaterial({ size: 1.5, vertexColors: true, map: new THREE.CanvasTexture(toile),
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })));

  // La rame : 5 voitures simples (caisse blanche, bandeau de vitres, livrée bleue), bogies sobres
  // Toute la rame dans un groupe : on peut la faire bouger légèrement sans toucher aux rails ni à la donnée
  const rame = new THREE.Group(); v.scene.add(rame);
  let u = d.depart_m, notre = null;
  const moteurs = [];
  for (const [nom, L] of VOITURES) {
    const caisse = pave(L, 2.7, 2.6, PLAN.blanc); caisse.position.copy(P(u + L / 2, 0, 2.05)); rame.add(caisse);
    const vitres = pave(L - 2.4, 0.8, 2.62, 0x1B2A44); vitres.position.copy(P(u + L / 2, 0, 2.45)); rame.add(vitres);
    const livree = pave(L + 0.02, 0.2, 2.62, 0x2F6FB0); livree.position.copy(P(u + L / 2, 0, 1.05)); rame.add(livree);
    [["B1", u + 2.8], ["B2", u + L - 2.8]].forEach(([b, ub], j) => {
      const bogie = pave(2.6, 0.4, 1.9, 0x52617A); bogie.position.copy(P(ub, 0, 0.5)); rame.add(bogie);
      if (nom === "T") return;
      // Ordre des bogies et moteurs du tableau 2 : sur M2 et DM2 le B2 est à gauche ; on ne garde que les moteurs
      const bogieNom = (nom === "M2" || nom === "DM2") ? (j === 0 ? "B2" : "B1") : b;
      ["TM1", "TM2"].forEach((m, k) => {
        const cle = `${nom}-${bogieNom}-${m}`;
        const estNotre = cle === NOTRE;
        const c = estNotre ? PLAN.vif : (KITS[cle] ? PLAN.ambre : 0x6D7D96);
        const mot = pave(0.7, 0.5, 0.8, c); mot.position.copy(P(ub + (k ? 0.55 : -0.55), 1.0, 0.55));
        if (estNotre) { mot.material.emissive = new THREE.Color(PLAN.vif); notre = mot; }
        mot.userData = { cle, kit: KITS[cle] }; rame.add(mot); moteurs.push(mot);
      });
    });
    u += L + 0.8;
  }

  // UNE étiquette (comme la référence) : la zone, son excès max et la répétition
  const pire = Math.max(...Object.entries(d.rails).filter(([n]) => +n * 20 >= d.debut_m && +n * 20 < d.fin_m).map(([, e]) => e));
  const haut = P((d.debut_m + d.fin_m) / 2, 0, 9);
  // (grande étiquette de la zone retirée : la vue zoome sur le boîtier, l'en-tête de la page donne la zone)
  const pointMoteur = notre.position.clone().add(new THREE.Vector3(0, 0.3, 0.6));   // suit la rame quand elle bouge
  v.etiquette(`boîtier B2-TM1, sur le moteur TM1<br><span>mesure 200 fois par seconde, sur 3 axes</span><br>ici : ×${fr(d.exces, 1)} la vibration normale · ${d.forts} passages sur ${d.total}`, pointMoteur, "info");

  // Caméra proche, de biais, côté DM2 (comme la maquette) : la rame remplit le cadre
  v.camera.fov = 34; v.camera.updateProjectionMatrix();
  const cible = notre.getWorldPosition(new THREE.Vector3());  // le moteur mesuré, au centre de la vue
  v.controles.target.copy(cible);
  v.camera.position.copy(cible).add(new THREE.Vector3(6, 2.6, 9));   // tout près : bogie, moteur, boîtier, rail

  // Clic sur un moteur : ses mesures (seul notre boîtier en a pour l'instant)
  let pointInfo = null;
  const rayon = new THREE.Raycaster(), souris = new THREE.Vector2();
  v.rendu.domElement.addEventListener("click", ev => {
    const r = v.rendu.domElement.getBoundingClientRect();
    souris.set((ev.clientX - r.left) / r.width * 2 - 1, -(ev.clientY - r.top) / r.height * 2 + 1);
    rayon.setFromCamera(souris, v.camera);
    const t = rayon.intersectObjects(moteurs)[0];
    if (!t) { pointInfo = null; return; }
    const { cle, kit } = t.object.userData;
    v.info.innerHTML = cle === NOTRE
      ? `${cle} · ${kit} (notre boîtier)<br><span>×${fr(d.exces, 1)} la normale · ${d.forts} passages sur ${d.total}</span>`
      : `${cle}${kit ? " · " + kit : ""}<br><span>${kit ? "mesures à venir (autre kit)" : "pas de boîtier sur ce moteur"}</span>`;
    pointInfo = t.object.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 1.2, 0));
  });

  const horloge = new THREE.Clock();
  // Solution B : la page peut relancer la vue sur une autre zone. Chaque lancement a son numéro ; l'ancienne
  // boucle voit qu'elle n'est plus la dernière, s'arrête et libère son rendu (pas d'empilement de contextes WebGL).
  const generation = (conteneur._generation = (conteneur._generation || 0) + 1);
  (function boucle() {
    if (conteneur._generation !== generation) { v.rendu.dispose(); return; }
    requestAnimationFrame(boucle);
    const dt = Math.min(horloge.getDelta(), 0.05), temps = horloge.elapsedTime;
    flux.forEach((f, i) => {                                  // les points avancent et rebouclent dans leur portion
      f.s = (f.s + f.vit * dt) % 20;
      const p = P(f.u + f.s, f.w, 0.32);
      pos[i * 3] = p.x; pos[i * 3 + 1] = p.y; pos[i * 3 + 2] = p.z;
    });
    geoFlux.attributes.position.needsUpdate = true;
    notre.material.emissiveIntensity = 0.4 + 0.6 * (0.5 + 0.5 * Math.sin(temps * 6));   // notre moteur pulse
    // Mouvement léger (demande de Melvyn) : la rame avance et recule de ±1,5 m et se balance un peu ; purement
    // visuel, la donnée (rails, bande, flux) ne bouge pas et notre moteur reste au-dessus de la zone Z1
    // (glissement avant-arrière retiré : la vue est zoomée sur le boîtier)
    rame.position.y = 0.04 * Math.sin(temps * 7);
    rame.rotation.x = 0.004 * Math.sin(temps * 5);
    pointMoteur.copy(notre.getWorldPosition(new THREE.Vector3())).add(new THREE.Vector3(0, 0.3, 0.6));
    v.controles.update();
    v.rendu.render(v.scene, v.camera);
    v.placerEtiquettes();
    v.placerInfo(pointInfo);
  })();
}
