"""
PrithviNet v2 – Smart Environmental Monitoring Platform
Full 5-role Flask backend
Roles: superadmin | regional | monitoring | industry | citizen
"""

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, jsonify, Response
)
import sqlite3, os, csv, io, random
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "prithvinet_v2_secret_2024"
DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")

# ══════════════════════════════════════════════════════════════════
# ENVIRONMENTAL LIMITS
# ══════════════════════════════════════════════════════════════════
LIMITS = {
    "aqi":            150,
    "no2_ppm":        0.10,
    "so2_ppm":        0.075,
    "co_ppm":         9.0,
    "o3_ppm":         0.070,
    "bod":            30,
    "water_no2":      10,
    "ph_low":         6.5,
    "ph_high":        8.5,
    "noise_day_db":   75,
    "noise_night_db": 65,
}

UNITS = {
    "aqi":"AQI","no2_ppm":"ppm","so2_ppm":"ppm",
    "co_ppm":"ppm","o3_ppm":"ppm",
    "bod":"mg/L","water_no2":"mg/L","ph":"pH",
    "noise_day_db":"dB","noise_night_db":"dB",
}

# ══════════════════════════════════════════════════════════════════
# DATABASE
# ══════════════════════════════════════════════════════════════════

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db(); c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        full_name TEXT,
        region TEXT
    );
    CREATE TABLE IF NOT EXISTS industries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        location TEXT NOT NULL,
        sector TEXT NOT NULL,
        region TEXT,
        lat REAL,
        lng REAL
    );
    CREATE TABLE IF NOT EXISTS monitoring_stations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        location TEXT NOT NULL,
        region TEXT,
        lat REAL,
        lng REAL
    );
    CREATE TABLE IF NOT EXISTS environmental_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        industry_id INTEGER,
        station_id  INTEGER,
        location    TEXT,
        submitted_by TEXT,
        aqi         REAL,
        no2_ppm     REAL,
        so2_ppm     REAL,
        co_ppm      REAL,
        o3_ppm      REAL,
        bod         REAL,
        water_no2   REAL,
        ph          REAL,
        noise_day_db   REAL,
        noise_night_db REAL,
        timestamp   TEXT NOT NULL,
        FOREIGN KEY (industry_id) REFERENCES industries(id)
    );
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        industry_id  INTEGER,
        station_id   INTEGER,
        pollution_type TEXT NOT NULL,
        parameter    TEXT NOT NULL,
        value        REAL NOT NULL,
        limit_value  REAL NOT NULL,
        status       TEXT DEFAULT 'Active',
        severity     TEXT DEFAULT 'Warning',
        timestamp    TEXT NOT NULL,
        FOREIGN KEY (industry_id) REFERENCES industries(id)
    );
    """)
    conn.commit()

    # ── Seed users ──────────────────────────────────────────────
    for u in [
        ("superadmin",    "admin123",    "superadmin",  "Super Administrator", "National"),
        ("regional_user", "regional123", "regional",    "Regional Officer",    "Maharashtra"),
        ("monitor_user",  "monitor123",  "monitoring",  "Monitoring Engineer", "Maharashtra"),
        ("industry_user", "industry123", "industry",    "Industry Manager",    "Maharashtra"),
        ("citizen_user",  "citizen123",  "citizen",     "Public Citizen",      "Mumbai"),
    ]:
        try: c.execute("INSERT INTO users (username,password,role,full_name,region) VALUES (?,?,?,?,?)", u)
        except sqlite3.IntegrityError: pass

    # ── Seed industries ─────────────────────────────────────────
    for ind in [
        ("Steel Plant Alpha",    "Mumbai Industrial Zone", "Steel",    "Maharashtra", 19.076, 72.877),
        ("Cement Factory Beta",  "Pune Industrial Area",   "Cement",   "Maharashtra", 18.520, 73.856),
        ("Power Plant Gamma",    "Nashik Power Corridor",  "Energy",   "Maharashtra", 19.997, 73.789),
        ("Chemical Works Delta", "Thane Chemical Hub",     "Chemical", "Maharashtra", 19.218, 72.978),
        ("Textile Mill Epsilon", "Aurangabad MIDC",        "Textile",  "Maharashtra", 19.877, 75.343),
    ]:
        try: c.execute("INSERT INTO industries (name,location,sector,region,lat,lng) VALUES (?,?,?,?,?,?)", ind)
        except Exception: pass

    # ── Seed monitoring stations ────────────────────────────────
    for s in [
        ("MPCB Station Mumbai", "Bandra, Mumbai",      "Maharashtra", 19.054, 72.842),
        ("MPCB Station Pune",   "Shivajinagar, Pune",  "Maharashtra", 18.530, 73.847),
        ("MPCB Station Nashik", "College Road, Nashik","Maharashtra", 20.011, 73.770),
    ]:
        try: c.execute("INSERT INTO monitoring_stations (name,location,region,lat,lng) VALUES (?,?,?,?,?)", s)
        except Exception: pass

    conn.commit()

    # ── Seed historical data ────────────────────────────────────
    if c.execute("SELECT COUNT(*) FROM environmental_data").fetchone()[0] == 0:
        now = datetime.now()
        industry_ids = [r[0] for r in c.execute("SELECT id FROM industries").fetchall()]
        for day in range(14):
            ts = (now - timedelta(days=13-day)).strftime("%Y-%m-%d %H:%M:%S")
            for ind_id in industry_ids:
                b = ind_id * 4
                row = {
                    "industry_id": ind_id, "station_id": None,
                    "location": "auto", "submitted_by": "system",
                    "aqi":            round(random.uniform(80+b,  185+b),  1),
                    "no2_ppm":        round(random.uniform(0.04, 0.14),    3),
                    "so2_ppm":        round(random.uniform(0.02, 0.10),    3),
                    "co_ppm":         round(random.uniform(3,    12),      2),
                    "o3_ppm":         round(random.uniform(0.03, 0.09),    3),
                    "bod":            round(random.uniform(10,   55),      1),
                    "water_no2":      round(random.uniform(2,    18),      1),
                    "ph":             round(random.uniform(5.8,  9.2),     2),
                    "noise_day_db":   round(random.uniform(55,   92),      1),
                    "noise_night_db": round(random.uniform(45,   75),      1),
                    "timestamp":      ts,
                }
                c.execute("""INSERT INTO environmental_data
                    (industry_id,station_id,location,submitted_by,
                     aqi,no2_ppm,so2_ppm,co_ppm,o3_ppm,
                     bod,water_no2,ph,noise_day_db,noise_night_db,timestamp)
                    VALUES (:industry_id,:station_id,:location,:submitted_by,
                     :aqi,:no2_ppm,:so2_ppm,:co_ppm,:o3_ppm,
                     :bod,:water_no2,:ph,:noise_day_db,:noise_night_db,:timestamp)""", row)
                _seed_alerts(c, ind_id, None, row, ts)

    conn.commit(); conn.close()
    print("✅ PrithviNet v2 DB initialized")


def _seed_alerts(c, ind_id, sta_id, row, ts):
    checks = [
        ("Air",   "aqi",            row.get("aqi"),            LIMITS["aqi"]),
        ("Air",   "no2_ppm",        row.get("no2_ppm"),        LIMITS["no2_ppm"]),
        ("Air",   "so2_ppm",        row.get("so2_ppm"),        LIMITS["so2_ppm"]),
        ("Air",   "co_ppm",         row.get("co_ppm"),         LIMITS["co_ppm"]),
        ("Air",   "o3_ppm",         row.get("o3_ppm"),         LIMITS["o3_ppm"]),
        ("Water", "bod",            row.get("bod"),            LIMITS["bod"]),
        ("Water", "water_no2",      row.get("water_no2"),      LIMITS["water_no2"]),
        ("Noise", "noise_day_db",   row.get("noise_day_db"),   LIMITS["noise_day_db"]),
        ("Noise", "noise_night_db", row.get("noise_night_db"), LIMITS["noise_night_db"]),
    ]
    for ptype, param, val, lim in checks:
        if val is not None and val > lim:
            sev = "Critical" if val > lim * 1.3 else "Warning"
            c.execute("""INSERT INTO alerts
                (industry_id,station_id,pollution_type,parameter,value,limit_value,status,severity,timestamp)
                VALUES (?,?,?,?,?,?,'Active',?,?)""",
                (ind_id, sta_id, ptype, param, round(val,3), lim, sev, ts))
    ph = row.get("ph")
    if ph is not None and (ph < LIMITS["ph_low"] or ph > LIMITS["ph_high"]):
        lim = LIMITS["ph_low"] if ph < LIMITS["ph_low"] else LIMITS["ph_high"]
        sev = "Critical" if (ph < 5.5 or ph > 9.5) else "Warning"
        c.execute("""INSERT INTO alerts
            (industry_id,station_id,pollution_type,parameter,value,limit_value,status,severity,timestamp)
            VALUES (?,?,?,?,?,?,'Active',?,?)""",
            (ind_id, sta_id, "Water", "ph", round(ph,2), lim, sev, ts))


def create_alerts_for_submission(conn, ind_id, sta_id, row):
    c = conn.cursor()
    _seed_alerts(c, ind_id, sta_id, row, row["timestamp"])
    conn.commit()


# ══════════════════════════════════════════════════════════════════
# AUTH
# ══════════════════════════════════════════════════════════════════

ROLE_ROUTES = {
    "superadmin": "superadmin_dashboard",
    "regional":   "regional_dashboard",
    "monitoring": "monitoring_dashboard",
    "industry":   "industry_dashboard",
    "citizen":    "citizen_dashboard",
}

@app.route("/")
def index(): return render_template("index.html")

@app.route("/login", methods=["GET","POST"])
def login():
    error = None
    if request.method == "POST":
        u = request.form.get("username","").strip()
        p = request.form.get("password","").strip()
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username=? AND password=?",(u,p)).fetchone()
        conn.close()
        if user:
            session.update({"uid":user["id"],"username":user["username"],
                            "role":user["role"],"full_name":user["full_name"],
                            "region":user["region"]})
            return redirect(url_for(ROLE_ROUTES[user["role"]]))
        error = "Invalid username or password."
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("index"))

def guard(*roles):
    if session.get("role") not in roles:
        return redirect(url_for("login"))


# ══════════════════════════════════════════════════════════════════
# DASHBOARDS
# ══════════════════════════════════════════════════════════════════

@app.route("/superadmin/dashboard")
def superadmin_dashboard():
    if guard("superadmin"): return guard("superadmin")
    conn = get_db()
    stats      = _national_stats(conn)
    industries = conn.execute("SELECT * FROM industries").fetchall()
    alerts     = conn.execute("""SELECT a.*,i.name as industry_name,i.region
        FROM alerts a LEFT JOIN industries i ON a.industry_id=i.id
        WHERE a.status='Active' ORDER BY a.timestamp DESC LIMIT 20""").fetchall()
    users      = conn.execute("SELECT id,username,role,full_name,region FROM users").fetchall()
    conn.close()
    return render_template("superadmin_dashboard.html",
        stats=stats,industries=industries,alerts=alerts,users=users)


@app.route("/regional/dashboard")
def regional_dashboard():
    if session.get("role") not in ("regional","superadmin"):
        return redirect(url_for("login"))
    region = session.get("region","Maharashtra")
    conn = get_db()
    industries = conn.execute("SELECT * FROM industries WHERE region=?",(region,)).fetchall()
    alerts     = conn.execute("""SELECT a.*,i.name as industry_name
        FROM alerts a JOIN industries i ON a.industry_id=i.id
        WHERE i.region=? AND a.status='Active'
        ORDER BY a.timestamp DESC LIMIT 15""",(region,)).fetchall()
    stats = _region_stats(conn, region)
    conn.close()
    return render_template("regional_dashboard.html",
        region=region,industries=industries,alerts=alerts,stats=stats)


@app.route("/monitoring/dashboard")
def monitoring_dashboard():
    if session.get("role") not in ("monitoring","superadmin","regional"):
        return redirect(url_for("login"))
    conn = get_db()
    stations   = conn.execute("SELECT * FROM monitoring_stations").fetchall()
    industries = conn.execute("SELECT * FROM industries").fetchall()
    recent     = conn.execute("""SELECT e.*,i.name as industry_name
        FROM environmental_data e LEFT JOIN industries i ON e.industry_id=i.id
        ORDER BY e.timestamp DESC LIMIT 20""").fetchall()
    conn.close()
    return render_template("monitoring_dashboard.html",
        stations=stations,industries=industries,recent=recent)


@app.route("/industry/dashboard")
def industry_dashboard():
    if session.get("role") not in ("industry","superadmin"):
        return redirect(url_for("login"))
    conn = get_db()
    industries = conn.execute("SELECT * FROM industries").fetchall()
    recent     = conn.execute("""SELECT e.*,i.name as industry_name
        FROM environmental_data e LEFT JOIN industries i ON e.industry_id=i.id
        ORDER BY e.timestamp DESC LIMIT 15""").fetchall()
    alerts     = conn.execute("""SELECT a.*,i.name as industry_name
        FROM alerts a JOIN industries i ON a.industry_id=i.id
        WHERE a.status='Active' ORDER BY a.timestamp DESC LIMIT 10""").fetchall()
    conn.close()
    return render_template("industry_dashboard.html",
        industries=industries,recent=recent,alerts=alerts)


@app.route("/citizen/dashboard")
def citizen_dashboard():
    conn = get_db()
    stats  = _national_stats(conn)
    alerts = conn.execute("""SELECT a.*,i.name as industry_name,i.location
        FROM alerts a JOIN industries i ON a.industry_id=i.id
        ORDER BY a.timestamp DESC LIMIT 20""").fetchall()
    conn.close()
    return render_template("citizen_dashboard.html",stats=stats,alerts=alerts)


# ══════════════════════════════════════════════════════════════════
# DATA SUBMISSION & ALERT MANAGEMENT
# ══════════════════════════════════════════════════════════════════

@app.route("/submit_environmental_data", methods=["POST"])
def submit_environmental_data():
    if session.get("role") not in ("industry","monitoring","superadmin"):
        return jsonify({"error":"Unauthorized"}),403
    d  = request.get_json()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    def fv(k): return float(d[k]) if d.get(k) not in (None,"") else None
    row = {
        "industry_id":d.get("industry_id"),"station_id":d.get("station_id"),
        "location":d.get("location",""),"submitted_by":session.get("username"),
        "aqi":fv("aqi"),"no2_ppm":fv("no2_ppm"),"so2_ppm":fv("so2_ppm"),
        "co_ppm":fv("co_ppm"),"o3_ppm":fv("o3_ppm"),
        "bod":fv("bod"),"water_no2":fv("water_no2"),"ph":fv("ph"),
        "noise_day_db":fv("noise_day_db"),"noise_night_db":fv("noise_night_db"),
        "timestamp":ts,
    }
    conn = get_db()
    conn.execute("""INSERT INTO environmental_data
        (industry_id,station_id,location,submitted_by,
         aqi,no2_ppm,so2_ppm,co_ppm,o3_ppm,
         bod,water_no2,ph,noise_day_db,noise_night_db,timestamp)
        VALUES (:industry_id,:station_id,:location,:submitted_by,
         :aqi,:no2_ppm,:so2_ppm,:co_ppm,:o3_ppm,
         :bod,:water_no2,:ph,:noise_day_db,:noise_night_db,:timestamp)""",row)
    conn.commit()
    create_alerts_for_submission(conn,row["industry_id"],row["station_id"],row)
    conn.close()
    return jsonify({"success":True,"message":"✅ Data submitted.","timestamp":ts})


@app.route("/alerts/resolve/<int:aid>", methods=["POST"])
def resolve_alert(aid):
    if session.get("role") not in ("superadmin","regional","monitoring"):
        return jsonify({"error":"Unauthorized"}),403
    conn = get_db()
    conn.execute("UPDATE alerts SET status='Resolved' WHERE id=?",(aid,))
    conn.commit(); conn.close()
    return jsonify({"success":True})


@app.route("/alerts")
def alerts_page():
    conn = get_db()
    alerts = conn.execute("""SELECT a.*,i.name as industry_name,i.location,i.sector,i.region
        FROM alerts a LEFT JOIN industries i ON a.industry_id=i.id
        ORDER BY a.timestamp DESC""").fetchall()
    conn.close()
    return render_template("alerts.html",alerts=alerts)


# ══════════════════════════════════════════════════════════════════
# API ROUTES
# ══════════════════════════════════════════════════════════════════

@app.route("/api/environmental-data")
def api_env_data():
    conn = get_db()
    rows = conn.execute("""SELECT DATE(timestamp) as date,
        ROUND(AVG(aqi),1) as aqi, ROUND(AVG(no2_ppm),3) as no2_ppm,
        ROUND(AVG(so2_ppm),3) as so2_ppm, ROUND(AVG(co_ppm),2) as co_ppm,
        ROUND(AVG(o3_ppm),3) as o3_ppm, ROUND(AVG(bod),1) as bod,
        ROUND(AVG(water_no2),1) as water_no2, ROUND(AVG(ph),2) as ph,
        ROUND(AVG(noise_day_db),1) as noise_day_db,
        ROUND(AVG(noise_night_db),1) as noise_night_db
        FROM environmental_data GROUP BY DATE(timestamp) ORDER BY date ASC
    """).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/alerts")
def api_alerts_json():
    conn = get_db()
    rows = conn.execute("""SELECT a.*,i.name as industry_name,i.lat,i.lng,i.region
        FROM alerts a LEFT JOIN industries i ON a.industry_id=i.id
        WHERE a.status='Active' ORDER BY a.timestamp DESC LIMIT 30""").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/industries")
def api_industries():
    conn = get_db()
    rows = conn.execute("""SELECT i.*,
        (SELECT e.aqi FROM environmental_data e WHERE e.industry_id=i.id ORDER BY e.timestamp DESC LIMIT 1) as latest_aqi,
        (SELECT e.bod FROM environmental_data e WHERE e.industry_id=i.id ORDER BY e.timestamp DESC LIMIT 1) as latest_bod,
        (SELECT e.noise_day_db FROM environmental_data e WHERE e.industry_id=i.id ORDER BY e.timestamp DESC LIMIT 1) as latest_noise,
        (SELECT COUNT(*) FROM alerts a WHERE a.industry_id=i.id AND a.status='Active') as active_alerts
        FROM industries i""").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/summary")
def api_summary():
    conn = get_db()
    def avg(col):
        v = conn.execute(f"SELECT ROUND(AVG({col}),1) as v FROM environmental_data").fetchone()["v"]
        return v or 0
    data = {k: avg(k) for k in
            ("aqi","no2_ppm","so2_ppm","co_ppm","o3_ppm",
             "bod","water_no2","ph","noise_day_db","noise_night_db")}
    data["active_alerts"]   = conn.execute("SELECT COUNT(*) as c FROM alerts WHERE status='Active'").fetchone()["c"]
    data["critical_alerts"] = conn.execute("SELECT COUNT(*) as c FROM alerts WHERE status='Active' AND severity='Critical'").fetchone()["c"]
    conn.close()
    return jsonify(data)


@app.route("/api/industry-comparison")
def api_industry_comparison():
    conn = get_db()
    rows = conn.execute("""SELECT i.name,
        ROUND(AVG(e.aqi),1) as aqi,
        ROUND(AVG(e.bod),1) as bod,
        ROUND(AVG(e.noise_day_db),1) as noise_day
        FROM environmental_data e JOIN industries i ON e.industry_id=i.id GROUP BY i.id
    """).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/predict")
def api_predict():
    conn = get_db()
    rows = conn.execute("""SELECT DATE(timestamp) as date,
        ROUND(AVG(aqi),1) as aqi, ROUND(AVG(bod),1) as bod,
        ROUND(AVG(noise_day_db),1) as noise_day_db
        FROM environmental_data GROUP BY DATE(timestamp) ORDER BY date ASC""").fetchall()
    conn.close()
    if not rows: return jsonify({})

    def forecast(vals, n=3):
        if len(vals) < 2: return []
        xs = list(range(len(vals))); ys = vals
        xm,ym = sum(xs)/len(xs), sum(ys)/len(ys)
        m = sum((xs[i]-xm)*(ys[i]-ym) for i in range(len(xs))) / (sum((x-xm)**2 for x in xs) or 1)
        b = ym - m*xm
        return [round(max(0, b+m*(len(vals)+i)), 1) for i in range(n)]

    labels = [r["date"] for r in rows]
    last   = datetime.strptime(labels[-1],"%Y-%m-%d")
    future = [(last+timedelta(days=i+1)).strftime("%Y-%m-%d") for i in range(3)]
    result = {}
    for key, lim in [("aqi",LIMITS["aqi"]),("bod",LIMITS["bod"]),("noise_day_db",LIMITS["noise_day_db"])]:
        vals = [r[key] for r in rows]
        fc   = forecast(vals)
        slope = (vals[-1]-vals[0])/(len(vals)-1) if len(vals)>1 else 0
        result[key] = {"labels":labels,"historical":vals,
                       "future_labels":future,"forecast":fc,"limit":lim,
                       "trend":"rising" if slope>0.5 else "falling" if slope<-0.5 else "stable"}
    return jsonify(result)


@app.route("/api/heatmap")
def api_heatmap():
    conn = get_db()
    rows = conn.execute("""SELECT i.lat,i.lng,i.name,
        (SELECT e.aqi FROM environmental_data e WHERE e.industry_id=i.id ORDER BY e.timestamp DESC LIMIT 1) as aqi
        FROM industries i""").fetchall()
    conn.close()
    return jsonify([[r["lat"],r["lng"],min((r["aqi"] or 0)/200.0,1.0)]
                    for r in rows if r["lat"] and r["aqi"]])


@app.route("/api/export-csv")
def api_export_csv():
    if session.get("role") not in ("superadmin","regional"):
        return jsonify({"error":"Unauthorized"}),403
    conn = get_db()
    rows = conn.execute("""SELECT e.id,i.name,i.location,i.sector,
        e.aqi,e.no2_ppm,e.so2_ppm,e.co_ppm,e.o3_ppm,
        e.bod,e.water_no2,e.ph,e.noise_day_db,e.noise_night_db,e.timestamp
        FROM environmental_data e LEFT JOIN industries i ON e.industry_id=i.id
        ORDER BY e.timestamp DESC""").fetchall()
    conn.close()
    out = io.StringIO(); w = csv.writer(out)
    w.writerow(["ID","Industry","Location","Sector",
                "AQI","NO2(ppm)","SO2(ppm)","CO(ppm)","O3(ppm)",
                "BOD","Water-NO2","pH","Noise-Day(dB)","Noise-Night(dB)","Timestamp"])
    for r in rows: w.writerow(list(r))
    return Response(out.getvalue(), mimetype="text/csv",
        headers={"Content-Disposition":"attachment; filename=prithvinet_export.csv"})


# ══════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════

def _national_stats(conn):
    def avg(col):
        v = conn.execute(f"SELECT ROUND(AVG({col}),1) as v FROM environmental_data").fetchone()["v"]
        return v or 0
    return {
        "avg_aqi":   avg("aqi"),   "avg_bod":   avg("bod"),
        "avg_noise": avg("noise_day_db"), "avg_ph": avg("ph"),
        "active_alerts":   conn.execute("SELECT COUNT(*) as c FROM alerts WHERE status='Active'").fetchone()["c"],
        "critical_alerts": conn.execute("SELECT COUNT(*) as c FROM alerts WHERE status='Active' AND severity='Critical'").fetchone()["c"],
        "total_industries":conn.execute("SELECT COUNT(*) as c FROM industries").fetchone()["c"],
        "total_readings":  conn.execute("SELECT COUNT(*) as c FROM environmental_data").fetchone()["c"],
    }

def _region_stats(conn, region):
    def avg(col):
        v = conn.execute(
            f"SELECT ROUND(AVG(e.{col}),1) as v FROM environmental_data e "
            f"JOIN industries i ON e.industry_id=i.id WHERE i.region=?",(region,)
        ).fetchone()["v"]
        return v or 0
    return {
        "avg_aqi":avg("aqi"),"avg_bod":avg("bod"),"avg_noise":avg("noise_day_db"),
        "active_alerts":conn.execute(
            "SELECT COUNT(*) as c FROM alerts a JOIN industries i ON a.industry_id=i.id "
            "WHERE i.region=? AND a.status='Active'",(region,)).fetchone()["c"],
    }


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)


# ══════════════════════════════════════════════════════════════════
# ANALYTICS PAGE
# ══════════════════════════════════════════════════════════════════

@app.route("/analytics")
def analytics_page():
    if session.get("role") not in ("superadmin","regional","monitoring"):
        return redirect(url_for("login"))
    conn = get_db()
    industries  = conn.execute("SELECT * FROM industries").fetchall()
    total_reads = conn.execute("SELECT COUNT(*) as c FROM environmental_data").fetchone()["c"]
    viol = conn.execute("""
        SELECT ROUND(100.0 * SUM(CASE WHEN
            (aqi IS NOT NULL AND aqi>150) OR (no2_ppm IS NOT NULL AND no2_ppm>0.10) OR
            (so2_ppm IS NOT NULL AND so2_ppm>0.075) OR (co_ppm IS NOT NULL AND co_ppm>9.0) OR
            (bod IS NOT NULL AND bod>30) OR (water_no2 IS NOT NULL AND water_no2>10) OR
            (ph IS NOT NULL AND (ph<6.5 OR ph>8.5)) OR
            (noise_day_db IS NOT NULL AND noise_day_db>75)
        THEN 1 ELSE 0 END) / COUNT(*), 1) as rate FROM environmental_data
    """).fetchone()["rate"] or 0
    top_violators = conn.execute("""
        SELECT i.name, COUNT(*) as cnt FROM alerts a
        JOIN industries i ON a.industry_id=i.id WHERE a.status='Active'
        GROUP BY i.id ORDER BY cnt DESC LIMIT 5
    """).fetchall()
    conn.close()
    return render_template("analytics.html",
        industries=industries, total_reads=total_reads,
        viol_rate=viol, top_violators=top_violators)


# ══════════════════════════════════════════════════════════════════
# REPORT PAGE
# ══════════════════════════════════════════════════════════════════

@app.route("/report")
def report_page():
    if session.get("role") not in ("superadmin","regional"):
        return redirect(url_for("login"))
    conn = get_db()
    ind_id = request.args.get("industry_id", type=int)
    industries = conn.execute("SELECT * FROM industries").fetchall()
    where_parts, params = [], []
    if ind_id:
        where_parts.append("e.industry_id=?"); params.append(ind_id)
    where_clause = ("WHERE " + " AND ".join(where_parts)) if where_parts else ""
    readings = conn.execute(f"""
        SELECT e.*, i.name as industry_name, i.sector, i.location
        FROM environmental_data e LEFT JOIN industries i ON e.industry_id=i.id
        {where_clause} ORDER BY e.timestamp DESC LIMIT 100
    """, params).fetchall()
    param_stats = conn.execute("""
        SELECT ROUND(AVG(aqi),1) as avg_aqi, ROUND(MAX(aqi),1) as max_aqi,
          ROUND(AVG(no2_ppm),3) as avg_no2, ROUND(MAX(no2_ppm),3) as max_no2,
          ROUND(AVG(so2_ppm),3) as avg_so2, ROUND(MAX(so2_ppm),3) as max_so2,
          ROUND(AVG(co_ppm),2) as avg_co,   ROUND(MAX(co_ppm),2) as max_co,
          ROUND(AVG(o3_ppm),3) as avg_o3,   ROUND(MAX(o3_ppm),3) as max_o3,
          ROUND(AVG(bod),1) as avg_bod,      ROUND(MAX(bod),1) as max_bod,
          ROUND(AVG(water_no2),1) as avg_wno2, ROUND(MAX(water_no2),1) as max_wno2,
          ROUND(AVG(ph),2) as avg_ph, ROUND(MIN(ph),2) as min_ph, ROUND(MAX(ph),2) as max_ph,
          ROUND(AVG(noise_day_db),1) as avg_nd, ROUND(MAX(noise_day_db),1) as max_nd,
          ROUND(AVG(noise_night_db),1) as avg_nn, ROUND(MAX(noise_night_db),1) as max_nn
        FROM environmental_data
    """).fetchone()
    conn.close()
    return render_template("report.html",
        industries=industries, readings=readings, param_stats=param_stats,
        sel_industry=ind_id, limits=LIMITS, units=UNITS)


# ══════════════════════════════════════════════════════════════════
# USER MANAGEMENT (superadmin only)
# ══════════════════════════════════════════════════════════════════

@app.route("/users")
def users_page():
    if session.get("role") != "superadmin":
        return redirect(url_for("login"))
    conn  = get_db()
    users = conn.execute("SELECT id,username,role,full_name,region FROM users").fetchall()
    conn.close()
    return render_template("users.html", users=users)


@app.route("/users/add", methods=["POST"])
def user_add():
    if session.get("role") != "superadmin":
        return jsonify({"error":"Unauthorized"}), 403
    d = request.get_json()
    try:
        conn = get_db()
        conn.execute(
            "INSERT INTO users (username,password,role,full_name,region) VALUES (?,?,?,?,?)",
            (d["username"], d["password"], d["role"], d.get("full_name",""), d.get("region",""))
        )
        conn.commit(); conn.close()
        return jsonify({"success":True, "message":f"User '{d['username']}' created."})
    except sqlite3.IntegrityError:
        return jsonify({"error":"Username already exists."}), 400


@app.route("/users/delete/<int:uid>", methods=["POST"])
def user_delete(uid):
    if session.get("role") != "superadmin":
        return jsonify({"error":"Unauthorized"}), 403
    if uid == session.get("uid"):
        return jsonify({"error":"Cannot delete yourself."}), 400
    conn = get_db()
    conn.execute("DELETE FROM users WHERE id=?", (uid,))
    conn.commit(); conn.close()
    return jsonify({"success":True})


# ══════════════════════════════════════════════════════════════════
# ADDITIONAL API ROUTES
# ══════════════════════════════════════════════════════════════════

@app.route("/api/industry-history/<int:ind_id>")
def api_industry_history(ind_id):
    conn = get_db()
    rows = conn.execute("""
        SELECT DATE(timestamp) as date,
            ROUND(AVG(aqi),1) as aqi, ROUND(AVG(no2_ppm),3) as no2_ppm,
            ROUND(AVG(so2_ppm),3) as so2_ppm, ROUND(AVG(bod),1) as bod,
            ROUND(AVG(ph),2) as ph, ROUND(AVG(noise_day_db),1) as noise_day_db
        FROM environmental_data WHERE industry_id=?
        GROUP BY DATE(timestamp) ORDER BY date ASC
    """, (ind_id,)).fetchall()
    conn.close()
    labels = [r["date"] for r in rows]
    result = {}
    for p in ("aqi","no2_ppm","so2_ppm","bod","ph","noise_day_db"):
        result[p] = {"labels":labels, "values":[r[p] for r in rows]}
    return jsonify(result)


@app.route("/api/compliance-matrix")
def api_compliance_matrix():
    conn = get_db()
    industries = conn.execute("SELECT * FROM industries").fetchall()
    result = []
    for ind in industries:
        r = conn.execute("""
            SELECT ROUND(AVG(aqi),1) as aqi, ROUND(AVG(no2_ppm),3) as no2,
                   ROUND(AVG(so2_ppm),3) as so2, ROUND(AVG(co_ppm),2) as co,
                   ROUND(AVG(bod),1) as bod, ROUND(AVG(water_no2),1) as wno2,
                   ROUND(AVG(ph),2) as ph, ROUND(AVG(noise_day_db),1) as nd,
                   ROUND(AVG(noise_night_db),1) as nn
            FROM environmental_data WHERE industry_id=?
        """, (ind["id"],)).fetchone()
        if not r: continue
        def ok(val, key): return (val or 0) <= LIMITS.get(key, 9999)
        result.append({
            "name":ind["name"], "sector":ind["sector"],
            "aqi": {"val":r["aqi"],  "ok": ok(r["aqi"],"aqi")},
            "no2": {"val":r["no2"],  "ok": ok(r["no2"],"no2_ppm")},
            "so2": {"val":r["so2"],  "ok": ok(r["so2"],"so2_ppm")},
            "co":  {"val":r["co"],   "ok": ok(r["co"], "co_ppm")},
            "bod": {"val":r["bod"],  "ok": ok(r["bod"],"bod")},
            "wno2":{"val":r["wno2"], "ok": ok(r["wno2"],"water_no2")},
            "ph":  {"val":r["ph"],   "ok": LIMITS["ph_low"] <= (r["ph"] or 7) <= LIMITS["ph_high"]},
            "nd":  {"val":r["nd"],   "ok": ok(r["nd"],"noise_day_db")},
            "nn":  {"val":r["nn"],   "ok": ok(r["nn"],"noise_night_db")},
        })
    conn.close()
    return jsonify(result)
