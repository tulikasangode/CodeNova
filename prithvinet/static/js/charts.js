/**
 * PrithviNet v2 – charts.js
 * Chart.js renderers for all environmental parameters
 */

Chart.defaults.font.family = "'DM Sans', sans-serif";
Chart.defaults.color = "#5e8070";

const C = {
  green:"#22a050", greenT:"rgba(34,160,80,.12)",
  blue:"#2563eb",  blueT:"rgba(37,99,235,.12)",
  amber:"#e8a020", amberT:"rgba(232,160,32,.12)",
  red:"#dc2626",   redT:"rgba(220,38,38,.12)",
  teal:"#0d9488",  tealT:"rgba(13,148,136,.12)",
  purple:"#7c3aed",
};

function destroyChart(canvas) {
  if (canvas._chart) { canvas._chart.destroy(); canvas._chart=null; }
}

// ── AQI + multi-param trend line ──────────────────────────────────
async function renderAQITrend(canvasId) {
  const canvas = document.getElementById(canvasId); if (!canvas) return;
  const rows = await (await fetch("/api/environmental-data")).json();
  const labels = rows.map(r=>r.date);
  destroyChart(canvas);
  canvas._chart = new Chart(canvas, {
    type:"line",
    data:{labels, datasets:[
      {label:"AQI",data:rows.map(r=>r.aqi),borderColor:C.green,backgroundColor:C.greenT,
        borderWidth:2.5,pointRadius:4,fill:true,tension:.35,yAxisID:"y"},
      {label:"Limit (150)",data:labels.map(()=>150),borderColor:C.red,
        borderDash:[6,3],borderWidth:1.5,pointRadius:0,fill:false,yAxisID:"y"},
    ]},
    options:{responsive:true,maintainAspectRatio:false,
      plugins:{legend:{position:"top",labels:{boxWidth:12,padding:14}},
               tooltip:{mode:"index",intersect:false}},
      scales:{x:{grid:{color:"rgba(0,0,0,.04)"}},
              y:{beginAtZero:true,grid:{color:"rgba(0,0,0,.04)"}}}}
  });
}

// ── Air pollutants multi-line ─────────────────────────────────────
async function renderAirPollutants(canvasId) {
  const canvas = document.getElementById(canvasId); if (!canvas) return;
  const rows = await (await fetch("/api/environmental-data")).json();
  const labels = rows.map(r=>r.date);
  const ds = [
    {label:"NO₂ (ppm)",  data:rows.map(r=>r.no2_ppm), borderColor:C.blue,  fill:false},
    {label:"SO₂ (ppm)",  data:rows.map(r=>r.so2_ppm), borderColor:C.amber, fill:false},
    {label:"CO (ppm)",   data:rows.map(r=>r.co_ppm),  borderColor:C.red,   fill:false},
    {label:"O₃ (ppm)",   data:rows.map(r=>r.o3_ppm),  borderColor:C.teal,  fill:false},
  ].map(d=>({...d,borderWidth:2,pointRadius:3,tension:.35}));
  destroyChart(canvas);
  canvas._chart = new Chart(canvas, {
    type:"line", data:{labels,datasets:ds},
    options:{responsive:true,maintainAspectRatio:false,
      plugins:{legend:{position:"top",labels:{boxWidth:12}}},
      scales:{x:{grid:{color:"rgba(0,0,0,.04)"}},
              y:{beginAtZero:true,grid:{color:"rgba(0,0,0,.04)"}}}}
  });
}

// ── Water quality chart ───────────────────────────────────────────
async function renderWaterChart(canvasId) {
  const canvas = document.getElementById(canvasId); if (!canvas) return;
  const rows = await (await fetch("/api/environmental-data")).json();
  const labels = rows.map(r=>r.date);
  destroyChart(canvas);
  canvas._chart = new Chart(canvas, {
    type:"line",
    data:{labels, datasets:[
      {label:"BOD (mg/L)",  data:rows.map(r=>r.bod),      borderColor:C.blue,  backgroundColor:C.blueT, fill:true,  tension:.35, borderWidth:2.5},
      {label:"pH",          data:rows.map(r=>r.ph),       borderColor:C.teal,  fill:false, tension:.35, borderWidth:2, yAxisID:"yph"},
      {label:"Water NO₂",   data:rows.map(r=>r.water_no2),borderColor:C.amber, fill:false, tension:.35, borderWidth:2},
      {label:"BOD Limit(30)",data:labels.map(()=>30),     borderColor:C.red,   borderDash:[5,3], borderWidth:1.5, pointRadius:0, fill:false},
    ]},
    options:{responsive:true,maintainAspectRatio:false,
      plugins:{legend:{position:"top",labels:{boxWidth:12}}},
      scales:{
        x:{grid:{color:"rgba(0,0,0,.04)"}},
        y:{beginAtZero:true,grid:{color:"rgba(0,0,0,.04)"},title:{display:true,text:"mg/L"}},
        yph:{position:"right",min:4,max:10,grid:{display:false},title:{display:true,text:"pH"}},
      }}
  });
}

// ── Noise levels chart ────────────────────────────────────────────
async function renderNoiseChart(canvasId) {
  const canvas = document.getElementById(canvasId); if (!canvas) return;
  const rows = await (await fetch("/api/environmental-data")).json();
  const labels = rows.map(r=>r.date);
  destroyChart(canvas);
  canvas._chart = new Chart(canvas, {
    type:"bar",
    data:{labels, datasets:[
      {label:"Day Noise (dB)",  data:rows.map(r=>r.noise_day_db),  backgroundColor:"rgba(232,160,32,.7)", borderRadius:4},
      {label:"Night Noise (dB)",data:rows.map(r=>r.noise_night_db),backgroundColor:"rgba(37,99,235,.55)",  borderRadius:4},
      {label:"Day Limit (75)",  data:labels.map(()=>75), type:"line",borderColor:C.red,borderDash:[5,3],borderWidth:1.5,pointRadius:0,fill:false},
      {label:"Night Limit (65)",data:labels.map(()=>65), type:"line",borderColor:C.purple,borderDash:[5,3],borderWidth:1.5,pointRadius:0,fill:false},
    ]},
    options:{responsive:true,maintainAspectRatio:false,
      plugins:{legend:{position:"top",labels:{boxWidth:12}}},
      scales:{x:{grid:{display:false}},y:{beginAtZero:true,grid:{color:"rgba(0,0,0,.04)"}}}}
  });
}

// ── Industry comparison bar ───────────────────────────────────────
async function renderIndustryBar(canvasId, metric="aqi") {
  const canvas = document.getElementById(canvasId); if (!canvas) return;
  const rows = await (await fetch("/api/industry-comparison")).json();
  const labels = rows.map(r=>r.name.split(" ").slice(0,2).join(" "));
  const vals   = rows.map(r=>r[metric]||0);
  const lims   = {aqi:150,bod:30,noise_day:75};
  const lim    = lims[metric]||100;
  const bg = vals.map(v=>v>lim?"rgba(220,38,38,.7)":"rgba(34,160,80,.7)");
  destroyChart(canvas);
  canvas._chart = new Chart(canvas, {
    type:"bar",
    data:{labels, datasets:[
      {label:metric.toUpperCase(),data:vals,backgroundColor:bg,borderRadius:5,borderSkipped:false},
      {label:`Limit (${lim})`,data:labels.map(()=>lim),type:"line",
        borderColor:C.red,borderDash:[5,3],borderWidth:1.5,pointRadius:0,fill:false},
    ]},
    options:{responsive:true,maintainAspectRatio:false,
      plugins:{legend:{position:"top",labels:{boxWidth:12}}},
      scales:{x:{grid:{display:false}},y:{beginAtZero:true,grid:{color:"rgba(0,0,0,.04)"}}}}
  });
}

// ── Pollution distribution doughnut ──────────────────────────────
async function renderPieDist(canvasId) {
  const canvas = document.getElementById(canvasId); if (!canvas) return;
  const d = await (await fetch("/api/summary")).json();
  const normAir   = Math.min(d.aqi/200, 1);
  const normWater = Math.min(d.bod/60,  1);
  const normNoise = Math.min(d.noise_day_db/100,1);
  destroyChart(canvas);
  canvas._chart = new Chart(canvas, {
    type:"doughnut",
    data:{
      labels:["Air Pollution","Water Pollution","Noise Pollution"],
      datasets:[{data:[normAir,normWater,normNoise],
        backgroundColor:[C.green,C.blue,C.amber],
        borderWidth:2,borderColor:"#fff",hoverOffset:8}]
    },
    options:{responsive:true,maintainAspectRatio:false,cutout:"62%",
      plugins:{legend:{position:"bottom",labels:{padding:18}}}}
  });
}

// ── Forecast / prediction charts ─────────────────────────────────
async function renderForecast(canvasId, param="aqi") {
  const canvas = document.getElementById(canvasId); if (!canvas) return;
  const data   = await (await fetch("/api/predict")).json();
  const d = data[param]; if (!d) return;

  const col = param==="aqi" ? C.green : param==="bod" ? C.blue : C.amber;
  const allLabels = [...d.labels, ...d.future_labels];

  destroyChart(canvas);
  canvas._chart = new Chart(canvas, {
    type:"line",
    data:{labels:allLabels, datasets:[
      {label:"Historical",
       data:[...d.historical,...d.future_labels.map(()=>null)],
       borderColor:col,backgroundColor:col.replace("rgb","rgba").replace(")",",0.1)"),
       borderWidth:2.5,pointRadius:3,fill:true,tension:.35,spanGaps:false},
      {label:"Forecast",
       data:[...d.labels.map(()=>null),d.historical[d.historical.length-1],...d.forecast],
       borderColor:col,borderDash:[6,4],borderWidth:2,pointRadius:5,
       pointStyle:"star",backgroundColor:"transparent",fill:false,spanGaps:true},
      {label:`Limit (${d.limit})`,
       data:allLabels.map(()=>d.limit),
       borderColor:C.red,borderDash:[4,3],borderWidth:1.5,pointRadius:0,fill:false},
    ]},
    options:{responsive:true,maintainAspectRatio:false,
      plugins:{legend:{position:"top",labels:{boxWidth:12}},
               tooltip:{mode:"index",intersect:false}},
      scales:{x:{grid:{color:"rgba(0,0,0,.04)"},ticks:{maxTicksLimit:8}},
              y:{beginAtZero:true,grid:{color:"rgba(0,0,0,.04)"}}}}
  });

  // Update trend badge
  const badge = document.getElementById(`trend-${param}`);
  if (badge) {
    const icons={rising:"📈 Rising",falling:"📉 Falling",stable:"➡ Stable"};
    badge.textContent = icons[d.trend]||d.trend;
    badge.className = `badge ${d.trend==="rising"?"badge-red":d.trend==="falling"?"badge-green":"badge-amber"}`;
  }
}
