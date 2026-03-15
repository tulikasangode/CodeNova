# 🌿 PrithviNet v2 – Smart Environmental Monitoring Platform

A complete full-stack environmental monitoring platform with 5 user roles,
10-parameter pollution tracking, auto-alerts, forecasting, compliance matrix,
and user management. Built for hackathons with Flask + SQLite.

---

## 🚀 Quick Start

```bash
pip install flask
python app.py
# Open http://localhost:5000
```

Database auto-initializes with 5 industries, 3 monitoring stations, and
14 days of seeded historical data on first run.

---

## 🔑 Login Credentials

| Role           | Username        | Password      |
|----------------|----------------|---------------|
| ⚡ Super Admin  | `superadmin`   | `admin123`    |
| 🏛️ Regional    | `regional_user`| `regional123` |
| 🔬 Monitoring  | `monitor_user` | `monitor123`  |
| 🏭 Industry    | `industry_user`| `industry123` |
| 👤 Citizen     | `citizen_user` | `citizen123`  |

---

## 📁 Project Structure

```
prithvinet/
├── app.py                          # Flask backend – all routes, DB, alert logic
├── database.db                     # SQLite database (auto-created)
├── templates/
│   ├── index.html                  # Landing page
│   ├── login.html                  # Login – all 5 roles
│   ├── superadmin_dashboard.html   # National overview + user/industry tables
│   ├── regional_dashboard.html     # Regional monitoring panel
│   ├── monitoring_dashboard.html   # Data upload form + stations
│   ├── industry_dashboard.html     # 10-param submission + compliance
│   ├── citizen_dashboard.html      # Public environmental transparency
│   ├── alerts.html                 # All alerts with filter + resolve
│   ├── analytics.html              # Forecasts + heatmap + compliance matrix
│   ├── report.html                 # Full parameter stats + readings table
│   └── users.html                  # User management (superadmin)
└── static/
    ├── css/style.css               # Full design system (Syne + DM Sans)
    └── js/
        ├── dashboard.js            # Map, toast, hamburger, back-to-top
        └── charts.js               # All Chart.js renderers
```

---

## 🌡️ Environmental Parameters Monitored

### Air Pollution
| Parameter | Limit    |
|-----------|----------|
| AQI       | ≤ 150    |
| NO₂       | ≤ 0.10 ppm |
| SO₂       | ≤ 0.075 ppm |
| CO        | ≤ 9.0 ppm |
| O₃        | ≤ 0.070 ppm |

### Water Quality
| Parameter | Limit    |
|-----------|----------|
| BOD       | ≤ 30 mg/L |
| NO₂       | ≤ 10 mg/L |
| pH        | 6.5–8.5  |

### Noise Pollution
| Parameter   | Limit   |
|-------------|---------|
| Day Level   | ≤ 75 dB |
| Night Level | ≤ 65 dB |

---

## 🌐 All Routes

| Route                           | Description                              |
|---------------------------------|------------------------------------------|
| `/`                             | Landing page                             |
| `/login`                        | Login (GET/POST)                         |
| `/logout`                       | Session clear + redirect                 |
| `/superadmin/dashboard`         | National overview                        |
| `/regional/dashboard`           | Regional monitoring                      |
| `/monitoring/dashboard`         | Data upload + station management         |
| `/industry/dashboard`           | 10-param submission + compliance         |
| `/citizen/dashboard`            | Public transparency dashboard            |
| `/alerts`                       | All alerts with filter + resolve         |
| `/analytics`                    | Forecasts, heatmap, compliance matrix    |
| `/report`                       | Full parameter report + stats            |
| `/users`                        | User management (superadmin)             |
| `/submit_environmental_data`    | POST – submit pollution reading          |
| `/alerts/resolve/<id>`          | POST – resolve alert                     |
| `/users/add`                    | POST – create user                       |
| `/users/delete/<id>`            | POST – delete user                       |
| `/api/environmental-data`       | Daily averages of all parameters         |
| `/api/alerts`                   | Active alerts JSON                       |
| `/api/industries`               | Industries + latest readings             |
| `/api/summary`                  | Live snapshot stats                      |
| `/api/industry-comparison`      | Industry vs industry bar chart data      |
| `/api/predict`                  | 3-day linear regression forecast         |
| `/api/heatmap`                  | Lat/lng/intensity for Leaflet heatmap    |
| `/api/industry-history/<id>`    | Per-industry daily history               |
| `/api/compliance-matrix`        | All industries × all parameters          |
| `/api/export-csv`               | Download all data as CSV                 |

---

## ✨ Features

- **5 Role Hierarchy**: Citizen → Industry → Monitoring → Regional → Super Admin
- **10 Environmental Parameters**: AQI, NO₂, SO₂, CO, O₃, BOD, Water-NO₂, pH, Noise Day/Night
- **Auto-alert generation** with severity classification (Warning / Critical)
- **3-day linear regression forecasting** for AQI, BOD, and Noise
- **Leaflet.js map** with colour-coded industry markers
- **Leaflet Heatmap** showing AQI intensity across the region
- **Per-industry drill-down** charts in analytics
- **Compliance matrix** — all industries × all parameters at a glance
- **User management** — add/delete users (superadmin only)
- **CSV export** of all 14-day environmental readings
- **Mobile-responsive** with hamburger nav
- **Back-to-top** button, toast notifications
- **Refined design**: Syne + DM Sans typography, government dashboard aesthetic

---

## 🛠️ Tech Stack

- **Backend**: Python Flask + SQLite
- **Frontend**: HTML, CSS, Vanilla JavaScript
- **Charts**: Chart.js (line, bar, doughnut, stacked)
- **Maps**: Leaflet.js + Leaflet.heat + OpenStreetMap
- **Fonts**: Google Fonts — Syne (headings) + DM Sans (body)

---

Built with ❤️ for Hackathon 2024 — PrithviNet v2
