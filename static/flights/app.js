/* Captured Territory — UI + map rendering. Data logic lives in pipeline.js (CT). */
'use strict';
const FERRULE_PAD_PX = 0;  // reserved gutter for the legend rail

/* ===================================================================== MAP */
const map = L.map('map', { preferCanvas: true, zoomControl: true, worldCopyJump: true })
  .setView([37.5, -121.9], 9);

L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
  subdomains: 'abc', maxZoom: 19, maxNativeZoom: 17,  // overzoom past native res for thermal detail
  className: 'topo-muted',  // CSS desaturates the basemap so flights + territory pop
  attribution: 'map data &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, <a href="https://viewfinderpanoramas.org">SRTM</a> &middot; style &copy; <a href="https://opentopomap.org">OpenTopoMap</a> (CC-BY-SA)'
}).addTo(map);

L.control.scale({ imperial: true, metric: true, position: 'bottomleft' }).addTo(map);

map.createPane('terr');  map.getPane('terr').style.zIndex = 350;
map.createPane('halo');  map.getPane('halo').style.zIndex = 360;
map.createPane('track'); map.getPane('track').style.zIndex = 370;
const rTrack = L.canvas({ pane: 'track', tolerance: 5 });
const rHalo  = L.canvas({ pane: 'halo' });
const rTerr  = L.canvas({ pane: 'terr' });  // canvas handles the ~10k capture polygons smoothly

let flights = [];
let trackLayers = [];
let terrLayer = null;
let siteBounds = [];      // L.latLngBounds per cluster, sorted by flight count desc
let curSite = 0;
const sleep = ms => new Promise(r => setTimeout(r, ms));

/* ============================================================ SITE NAV */
function buildSiteBounds() {
  const sites = CT.unionFindSites(flights);
  siteBounds = sites
    .map(members => {
      const b = L.latLngBounds([]);
      for (const m of members) for (const p of flights[m].pts) b.extend(p);
      return { bounds: b, n: members.length };
    })
    .filter(s => s.bounds.isValid())
    .sort((a, b) => b.n - a.n);
  curSite = 0;
  updateNavLabel();
}
function gotoSite(i) {
  if (!siteBounds.length) return;
  curSite = (i + siteBounds.length) % siteBounds.length;
  map.fitBounds(siteBounds[curSite].bounds.pad(0.12));
  updateNavLabel();
}
function updateNavLabel() {
  const el = document.getElementById('nav-label');
  if (!siteBounds.length) { el.textContent = ''; return; }
  el.textContent = `site ${curSite + 1} / ${siteBounds.length} · ${siteBounds[curSite].n} flt`;
}
function fitWorld() {
  const grp = L.featureGroup(trackLayers.map(t => t.line));
  try { map.fitBounds(grp.getBounds().pad(0.05)); } catch (e) {}
  document.getElementById('nav-label').textContent = 'all flights';
}
document.getElementById('nav-home').addEventListener('click', () => gotoSite(0));
document.getElementById('nav-prev').addEventListener('click', () => gotoSite(curSite - 1));
document.getElementById('nav-next').addEventListener('click', () => gotoSite(curSite + 1));
document.getElementById('nav-world').addEventListener('click', fitWorld);

/* ============================================================ RENDER */
function renderTracks() {
  trackLayers.forEach(t => { map.removeLayer(t.halo); map.removeLayer(t.line); });
  trackLayers = [];
  for (const f of flights) {
    const halo = L.polyline(f.pts, { renderer: rHalo, pane: 'halo', color: '#ffffff',
      weight: 4.5, opacity: 0.7, lineJoin: 'round', lineCap: 'round', interactive: false }).addTo(map);
    const line = L.polyline(f.pts, { renderer: rTrack, pane: 'track', color: f.color,
      weight: 2.5, opacity: 0.95, lineJoin: 'round', lineCap: 'round' }).addTo(map);
    line.on('mouseover', () => { line.setStyle({ weight: 5.5, opacity: 1 }); showReadout(f); });
    line.on('mousemove', e => moveReadout(e));
    line.on('mouseout', () => { line.setStyle({ weight: 2.5, opacity: 0.95 }); hideReadout(); });
    trackLayers.push({ flight: f, halo, line });
  }
}
function setTerritory(feature) {
  if (terrLayer) { map.removeLayer(terrLayer); terrLayer = null; }
  if (!feature || !feature.geometry.coordinates.length) return;
  terrLayer = L.geoJSON(feature, {
    renderer: rTerr, pane: 'terr', interactive: false,
    style: { color: '#b8431a', weight: 1, opacity: 0.6, fillColor: '#f07d24', fillOpacity: 0.33, fillRule: 'evenodd' }
  }).addTo(map);
  if (!document.getElementById('t-terr').checked) map.removeLayer(terrLayer);
}

/* ---- hover readout ---- */
const readout = document.getElementById('readout');
function showReadout(f) {
  readout.innerHTML =
    `<div><span class="swatch" style="background:${f.color}"></span><b>${CT.prettyDate(f.date) || f.name}</b></div>` +
    `<div class="r-row">${CT.fmtKm(f.lengthM)} flown &middot; ${Math.round(f.climbM).toLocaleString()} m climbed</div>` +
    `<div class="r-row">peak ${Math.round(f.maxAltM).toLocaleString()} m</div>`;
  readout.classList.remove('hidden');
}
function moveReadout(e) {
  const pt = e.containerPoint || map.latLngToContainerPoint(e.latlng);
  readout.style.left = pt.x + 'px'; readout.style.top = pt.y + 'px';
}
function hideReadout() { readout.classList.add('hidden'); }

/* ============================================================ STATS */
function fmtDuration(sec) {
  const h = sec / 3600;
  if (h >= 48) return (h / 24).toFixed(1) + ' days';
  return h >= 10 ? Math.round(h) + ' h' : h.toFixed(1) + ' h';
}
function peakCompare(m) {
  const peaks = [['Half Dome', 2693], ['the Matterhorn', 4478], ['Mont Blanc', 4808],
    ['Denali', 6190], ['Aconcagua', 6961], ['Everest', 8849]];
  let below = null;
  for (const p of peaks) if (m >= p[1]) below = p;
  return below ? `higher than ${below[0]} (${below[1].toLocaleString()} m)`
    : `${(m / CT.EVEREST_M * 100).toFixed(0)}% of Everest&rsquo;s height`;
}
function updateStats(areaM2) {
  const climbM = flights.reduce((s, f) => s + f.climbM, 0);
  const distM = flights.reduce((s, f) => s + f.lengthM, 0);
  const airSec = flights.reduce((s, f) => s + (f.durationSec || 0), 0);
  const maxAlt = flights.reduce((m, f) => Math.max(m, f.maxAltM || 0), 0);
  const dates = flights.map(f => f.date).filter(Boolean).sort();

  document.getElementById('s-climb').textContent = CT.fmtKm(climbM);
  document.getElementById('s-climb-note').innerHTML =
    `&approx; ${(climbM / CT.EVEREST_M).toFixed(1)}&times; Everest, sea&#8209;to&#8209;summit`;

  document.getElementById('s-dist').textContent = CT.fmtKm(distM);
  document.getElementById('s-dist-note').innerHTML =
    `${(distM / CT.EARTH_CIRC_M * 100).toFixed(1)}% of the way around the Earth`;

  const km2 = areaM2 / 1e6, pct = km2 / CT.EARTH_AREA_KM2 * 100;
  document.getElementById('s-area').textContent = CT.fmtArea(areaM2);
  const pctStr = pct >= 0.001 ? pct.toFixed(4) + '%'
    : (pct === 0 ? '0%' : pct.toExponential(1).replace(/e(-?\d+)/, '×10<sup>$1</sup>') + '%');
  document.getElementById('s-area-note').innerHTML =
    `${Math.round(areaM2).toLocaleString()} m² &middot; ${pctStr} of the globe<br>${CT.landmarkCompare(km2)}`;

  document.getElementById('s-air').textContent = fmtDuration(airSec);
  document.getElementById('s-air-note').innerHTML =
    `&approx; ${Math.round(airSec / 3600 / 2).toLocaleString()} feature films back&#8209;to&#8209;back`;

  document.getElementById('s-flights').textContent = flights.length.toLocaleString();
  if (dates.length)
    document.getElementById('s-flights-note').textContent =
      `${CT.prettyDate(dates[0])} – ${CT.prettyDate(dates[dates.length - 1])}`;

  document.getElementById('s-high').textContent = Math.round(maxAlt).toLocaleString() + ' m';
  document.getElementById('s-high-note').innerHTML = peakCompare(maxAlt);
}

/* ============================================================ PIPELINE
 * `precomputed` ({areaM2, feature}) is supplied for the baked demo so it
 * renders instantly; uploads pass nothing and the capture is computed live. */
async function rebuild(fitView, precomputed) {
  veil(true, 'Drawing flight tracks…');
  showProgress(!precomputed);
  setProgress(0.06);
  if (!precomputed) CT.assignColors(flights);   // demo colours are baked into flights.json
  renderTracks();
  buildSiteBounds();
  if (fitView) gotoSite(0);   // open on the busiest site; "World" button fits everything
  await sleep(30);
  if (precomputed) {
    setTerritory(precomputed.feature);
    updateStats(precomputed.areaM2);
    showProgress(false);
    veil(false);
  } else {
    veil(true, 'Mapping your captured territory…');
    const cap = await CT.computeCapture(flights, (i, n) => {
      veilMsg(`Mapping captured territory… ${i}/${n} sites`);
      setProgress(0.1 + 0.9 * i / n);
    });
    setTerritory(cap.feature);
    updateStats(cap.areaM2);
    setProgress(1);
    showProgress(false);
    veil(false);
    showToast(`✓ Mapped <span class="t-accent">${flights.length}</span> flight${flights.length > 1 ? 's' : ''} &middot; <span class="t-accent">${CT.fmtArea(cap.areaM2)}</span> captured`);
  }
}

/* ============================================================ VEIL + TOAST */
const veilEl = document.getElementById('veil'), veilMsgEl = document.getElementById('veil-msg');
const veilBar = document.querySelector('.veil-bar'), veilFill = document.getElementById('veil-fill');
function veil(on, msg) { if (msg) veilMsgEl.textContent = msg; veilEl.classList.toggle('gone', !on); }
function veilMsg(m) { veilMsgEl.textContent = m; }
function showProgress(on) { veilBar.style.display = on ? 'block' : 'none'; if (!on) veilFill.style.width = '0%'; }
function setProgress(frac) { veilFill.style.width = Math.round(Math.max(0, Math.min(1, frac)) * 100) + '%'; }

const toastEl = document.getElementById('toast');
let toastTimer = null;
function showToast(html, ms = 4500) {
  toastEl.innerHTML = html;
  toastEl.classList.remove('hidden');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.add('hidden'), ms);
}

/* ============================================================ CONTROLS */
document.getElementById('panel-min').addEventListener('click', () => {
  const collapsed = document.getElementById('panel').classList.toggle('collapsed');
  const btn = document.getElementById('panel-min');
  btn.textContent = collapsed ? '+' : '–';
  btn.title = collapsed ? 'Expand' : 'Minimize';
});
document.getElementById('t-terr').addEventListener('change', e => {
  if (!terrLayer) return;
  if (e.target.checked) terrLayer.addTo(map); else map.removeLayer(terrLayer);
});
document.getElementById('t-track').addEventListener('change', e => {
  trackLayers.forEach(t => {
    if (e.target.checked) { t.halo.addTo(map); t.line.addTo(map); }
    else { map.removeLayer(t.halo); map.removeLayer(t.line); }
  });
});

/* ============================================================ DATASET STATE */
let isDemo = false;
const welcomeEl = document.getElementById('welcome');
const HASH_RE = /@(-?[\d.]+),(-?[\d.]+),(\d+(?:\.\d+)?)/;
function showWelcome() { welcomeEl.classList.remove('gone'); }
function hideWelcome() { welcomeEl.classList.add('gone'); }
function freshMode() { return flights.length === 0 || isDemo; }  // replace demo/empty, else append
function updateBadge() {
  const b = document.getElementById('dataset');
  if (isDemo) { b.textContent = `Demo · ${flights.length} flights by Kasey Markel`; b.className = 'badge demo'; }
  else { b.textContent = `Your flights · ${flights.length.toLocaleString()}`; b.className = 'badge'; }
}

async function loadDemo(applyHash) {
  hideWelcome();
  veil(true, 'Loading demo…');
  let data;
  try {
    data = await (await fetch('flights.json')).json();
    flights = data.flights.map((f, i) => ({ ...f, id: i }));  // includes baked .color
    isDemo = true;
  } catch (e) {
    veil(true, 'Could not load the demo — try uploading your own IGC files.'); return;
  }
  const m = applyHash && location.hash.match(HASH_RE);
  await rebuild(!m, data.capture || null);   // baked capture -> instant
  if (m) map.setView([+m[1], +m[2]], +m[3]);
  updateBadge();
}

/* ---- uploads ----
 * Accepts .igc files and .zip archives (e.g. XContest's "Download: IGC" bulk
 * export — unzipped client-side with fflate). Parse into a temp list first so a
 * bad/unreadable file never wipes what's on screen. On success we drop the demo's
 * shareable #@hash so a later reload of this (embedded) page can't snap back. */
function unzipIgc(buf) {
  return new Promise(resolve => {
    if (!window.fflate || !fflate.unzip) { resolve([]); return; }
    fflate.unzip(buf, { filter: f => /\.igc$/i.test(f.name) }, (err, files) => {
      if (err || !files) { resolve([]); return; }
      const dec = new TextDecoder();
      const out = [];
      for (const path in files) {
        const base = path.split('/').pop().replace(/\.igc$/i, '');
        out.push({ name: base, text: dec.decode(files[path]) });
      }
      resolve(out);
    });
  });
}
async function collectIgcTexts(fileList) {
  const out = [];
  for (const f of [...fileList]) {
    try {
      if (/\.igc$/i.test(f.name)) {
        out.push({ name: f.name.replace(/\.igc$/i, ''), text: await f.text() });
      } else if (/\.zip$/i.test(f.name)) {
        const entries = await unzipIgc(new Uint8Array(await f.arrayBuffer()));
        out.push(...entries);
      }
    } catch (e) {}
  }
  return out;
}
async function ingestFiles(fileList, fresh) {
  if (![...fileList].some(f => /\.(igc|zip)$/i.test(f.name))) return;
  hideWelcome();
  veil(true, 'Reading files…');
  const texts = await collectIgcTexts(fileList);
  const parsed = [];
  for (const t of texts) {
    try { const p = CT.parseIGC(t.text, t.name); if (p) parsed.push(p); } catch (e) {}
  }
  if (!parsed.length) {                       // nothing readable — keep current view intact
    if (flights.length) { veil(true, 'No readable IGC tracks in those files.'); await sleep(2200); veil(false); }
    else { veil(false); showWelcome(); }
    return;
  }
  if (fresh) flights = [];                     // replace demo/empty; otherwise append
  for (const p of parsed) { p.id = flights.length; flights.push(p); }
  isDemo = false;
  history.replaceState(null, '', location.pathname + location.search);  // drop stale demo #@hash
  await rebuild(false);
  fitWorld();
  updateBadge();
}

document.getElementById('w-demo').addEventListener('click', () => loadDemo(false));
document.getElementById('w-upload').addEventListener('click', () => document.getElementById('upload').click());
document.getElementById('restart').addEventListener('click', e => { e.preventDefault(); showWelcome(); });
document.getElementById('upload').addEventListener('change', e => {
  ingestFiles(e.target.files, freshMode());
  e.target.value = '';  // let the same file be re-selected later
});

const dropEl = document.getElementById('drop');
let dragDepth = 0;
window.addEventListener('dragenter', e => { e.preventDefault(); if (dragDepth++ === 0) dropEl.classList.remove('hidden'); });
window.addEventListener('dragover', e => e.preventDefault());
window.addEventListener('dragleave', e => { e.preventDefault(); if (--dragDepth <= 0) { dragDepth = 0; dropEl.classList.add('hidden'); } });
window.addEventListener('drop', e => {
  e.preventDefault(); dragDepth = 0; dropEl.classList.add('hidden');
  if (e.dataTransfer && e.dataTransfer.files.length) ingestFiles(e.dataTransfer.files, freshMode());
});

/* persist the current view in the URL while exploring the demo (shareable links) */
map.on('moveend', () => {
  if (!isDemo) return;
  const c = map.getCenter();
  history.replaceState(null, '', `#@${c.lat.toFixed(5)},${c.lng.toFixed(5)},${map.getZoom()}`);
});

/* ============================================================ BOOT */
// A shared deep-link (#@lat,lng,zoom) jumps straight into the demo at that view;
// otherwise greet the user with the upload-first welcome screen.
if (HASH_RE.test(location.hash)) loadDemo(true);
else showWelcome();
