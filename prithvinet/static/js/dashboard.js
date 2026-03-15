/**
 * PrithviNet v2 – dashboard.js
 * Shared: toast, Leaflet map, back-to-top, hamburger, live summary
 */

// ── Toast ─────────────────────────────────────────────────────────
function showToast(msg, type="success") {
  let wrap = document.getElementById("toast-wrap");
  if (!wrap) {
    wrap = document.createElement("div");
    wrap.id = "toast-wrap"; wrap.className = "toast-wrap";
    document.body.appendChild(wrap);
  }
  const icons = {success:"✅",error:"❌",warning:"⚠️",info:"ℹ️"};
  const t = document.createElement("div");
  t.className = `toast ${type}`;
  t.innerHTML = `<span>${icons[type]||"ℹ️"}</span><span>${msg}</span>`;
  wrap.appendChild(t);
  setTimeout(() => t.remove(), 4500);
}

// ── AQI / value classification ────────────────────────────────────
const LIMITS_JS = {
  aqi:150, no2_ppm:0.10, so2_ppm:0.075, co_ppm:9.0, o3_ppm:0.070,
  bod:30, water_no2:10, noise_day_db:75, noise_night_db:65,
};
function valClass(val, key) {
  const lim = LIMITS_JS[key];
  if (!lim) return "";
  if (val <= lim * 0.6) return "val-good";
  if (val <= lim)       return "val-moderate";
  return "val-bad";
}

// ── Load live summary stats ───────────────────────────────────────
async function loadSummary() {
  try {
    const d = await (await fetch("/api/summary")).json();
    const set = (id, val) => { const e=document.getElementById(id); if(e) e.textContent=val; };
    set("snap-aqi",   d.aqi);   set("snap-no2",   d.no2_ppm);
    set("snap-bod",   d.bod);   set("snap-ph",    d.ph);
    set("snap-noise", d.noise_day_db);
    set("snap-alerts", d.active_alerts);
    set("snap-critical", d.critical_alerts);
  } catch(e) { console.warn("Summary load:", e); }
}

// ── Leaflet map with station + industry markers ───────────────────
async function initMap(containerId, opts={}) {
  const el = document.getElementById(containerId);
  if (!el) return null;

  const map = L.map(containerId, {zoomControl:true}).setView([19.2,73.2], 8);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
    {attribution:"© OpenStreetMap",maxZoom:18}).addTo(map);

  // Industry markers
  try {
    const industries = await (await fetch("/api/industries")).json();
    industries.forEach(s => {
      if (!s.lat||!s.lng) return;
      const aqi = s.latest_aqi||0;
      const col = aqi>150 ? "#dc2626" : aqi>100 ? "#e8a020" : "#22a050";
      const icon = L.divIcon({
        className:"", iconSize:[16,16], iconAnchor:[8,8],
        html:`<div style="width:16px;height:16px;background:${col};
          border:3px solid #fff;border-radius:50%;
          box-shadow:0 2px 8px rgba(0,0,0,.35)"></div>`
      });
      const alerts = s.active_alerts>0 ? `<span style="color:#dc2626;font-weight:700">⚠️ ${s.active_alerts} active alerts</span>` : `<span style="color:#22a050">✅ Compliant</span>`;
      L.marker([s.lat,s.lng],{icon}).addTo(map).bindPopup(`
        <div class="map-popup-inner">
          <h4>🏭 ${s.name}</h4>
          <div class="map-popup-row">📍 Location <span>${s.location}</span></div>
          <div class="map-popup-row">🏷️ Sector <span>${s.sector}</span></div>
          <div class="map-popup-row">💨 AQI <span>${s.latest_aqi??'–'}</span></div>
          <div class="map-popup-row">💧 BOD <span>${s.latest_bod??'–'} mg/L</span></div>
          <div class="map-popup-row">🔊 Noise <span>${s.latest_noise??'–'} dB</span></div>
          <div style="margin-top:8px">${alerts}</div>
        </div>`);
    });
  } catch(e) { console.warn("Map industries:", e); }

  // Heatmap layer if plugin loaded
  if (opts.heatmap && typeof L.heatLayer !== "undefined") {
    try {
      const pts = await (await fetch("/api/heatmap")).json();
      L.heatLayer(pts, {radius:55,blur:35,maxZoom:12,
        gradient:{0.2:"#22a050",0.55:"#e8a020",0.85:"#dc2626"}
      }).addTo(map);
    } catch(e) { console.warn("Heatmap:", e); }
  }

  return map;
}

// ── Hamburger nav ─────────────────────────────────────────────────
function initHamburger() {
  const btn = document.getElementById("hamburger");
  const nav = document.querySelector(".nav-links");
  if (!btn||!nav) return;
  btn.addEventListener("click",()=>{btn.classList.toggle("open");nav.classList.toggle("open")});
}

// ── Back to top ───────────────────────────────────────────────────
function initBTT() {
  const btn = document.createElement("button");
  btn.className="btt"; btn.innerHTML="↑"; btn.title="Back to top";
  btn.onclick=()=>window.scrollTo({top:0,behavior:"smooth"});
  document.body.appendChild(btn);
  window.addEventListener("scroll",()=>btn.classList.toggle("show",scrollY>280));
}

// ── Highlight active sidebar link ─────────────────────────────────
function highlightNav() {
  document.querySelectorAll(".sb-nav a,.nav-links a").forEach(a=>{
    if (a.getAttribute("href")===location.pathname) a.classList.add("active");
  });
}

// ── Format date ───────────────────────────────────────────────────
function fmtDate(ts) {
  if (!ts) return "–";
  const d = new Date(ts);
  return d.toLocaleDateString("en-IN",{day:"2-digit",month:"short",year:"numeric"})
    +" "+d.toLocaleTimeString("en-IN",{hour:"2-digit",minute:"2-digit"});
}

// ── DOM ready ─────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded",()=>{
  if (document.getElementById("snap-aqi")) loadSummary();
  initHamburger(); initBTT(); highlightNav();
});
