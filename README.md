# 🌍 Global Carbon Intensity & Datacenter Map

> **A field guide to the world's electricity grid — and the datacenters plugged into it.**

---

## 📌 TL;DR

- **What it is:** An interactive Streamlit dashboard that colors every country by carbon intensity (gCO₂/kWh), overlays 1000+ datacenters, and lets you scrub through UTC time to find the greenest window to run a workload.
- **Why it exists:** The same job can emit **5–10× more CO₂** depending on *where* and *when* it runs. Most teams have no visibility into that.
- **How it works:** `intensity = base_renewable(country) × solar_factor(hour)`, clamped to `30–500 gCO₂/kWh`.
- **Run it:** `pip install -r requirements.txt && streamlit run app.py`

`Streamlit` · `Plotly` · `Pandas` · `NumPy` · `MIT License`

---

## 🧭 Table of Contents

1. [The problem](#-the-problem)
2. [What you see](#-what-you-see)
3. [The carbon model](#-the-carbon-model)
4. [Color scale](#-color-scale)
5. [Datacenter layer](#-datacenter-layer)
6. [Insights panel](#-insights-panel)
7. [Export](#-export)
8. [Run it](#-run-it)
9. [Project structure](#-project-structure)
10. [Tech stack](#-tech-stack)
11. [Use cases](#-use-cases)
12. [Roadmap](#-roadmap)
13. [License](#-license)

---

## 🧩 The Problem

Datacenters consume roughly **1–2% of global electricity**, and that share is climbing with every new model, every new region, every new cluster. But the climate cost of a workload isn't fixed — it's a function of two variables most engineers never look at:

| Variable | Why it matters |
|:---|:---|
| **Where** you run | A grid powered by hydro + nuclear emits a fraction of one powered by coal |
| **When** you run | Solar and wind availability swing intensity by 2–3× across a single day |

The result: two identical training jobs can have wildly different carbon footprints — and nobody notices until the ESG report lands. This dashboard makes the invisible visible.

---

## 🖥️ What You See

```
┌────────────────────────────────────────────────────────────────┐
│  UTC time  [────●──────── 14:00]     Providers [☑ HS ☑ AWS ☑ Az ☑ G] │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│              🌍  WORLD MAP — countries shaded 🟢 → 🔴          │
│                                                                │
│     ⭐ HyperScale   ☁️ AWS   🔷 Azure   🔵 Google              │
│     (marker color = host-country carbon level)                 │
│                                                                │
├──────────────────────────┬─────────────────────────────────────┤
│  🟢 Greenest countries   │  🔴 Highest-carbon countries        │
│  🇸🇪 Sweden      42       │  🇮🇳 India            480            │
│  🇳🇴 Norway      38       │  🇿🇦 South Africa     455            │
│  🇫🇷 France      55       │  🇵🇱 Poland           430            │
│  🇧🇷 Brazil      61       │  🇦🇺 Australia        410            │
├──────────────────────────┴─────────────────────────────────────┤
│  💡 Best window today: 11:00–15:00 UTC — global avg at its low │
└────────────────────────────────────────────────────────────────┘
```

- **Hover** any country → name, renewable %, current intensity
- **Hover** any datacenter → provider, host country, intensity
- **Zoom** into clusters → individual markers separate
- **Toggle** providers from the legend → filter the map live

---

## 🧮 The Carbon Model

The entire calculation fits in six lines — no black box, no external API, no mystery weights:

```python
def carbon_intensity(country, utc_hour):
    base   = country.renewable_pct          # 0–100
    factor = solar_factor(local_hour(utc_hour, country.timezone))
    raw    = (100 - base) * 5 * factor      # rough gCO₂/kWh
    return clamp(raw, 30, 500)              # 30 = hydro/nuclear floor
```

### ☀️ Solar Factor

| Local time | Factor | Grid character |
|:---|:---:|:---|
| 10:00 – 16:00 | **0.6×** | ☀️ Peak solar — cleanest window |
| Dawn / dusk | **1.0×** | 🌤️ Mixed generation |
| Night | **1.4×** | 🌙 Fossil & stored energy dominant |

### Why these numbers?
- **30 gCO₂/kWh floor** ≈ hydro/nuclear-heavy grids (Norway, France, Sweden)
- **500 gCO₂/kWh ceiling** ≈ coal-heavy grids at night
- The **0.6 / 1.0 / 1.4** factors are deliberately simple — they're designed to make the *direction* and *magnitude* of the daily swing obvious, not to be a substitute for live grid telemetry (see [Roadmap](#-roadmap))

---

## 🎨 Color Scale

| Swatch | Range (gCO₂/kWh) | Label | Typical regions |
|:---:|:---:|:---|:---|
| 🟢 | < 80 | **Excellent Green** | Nordics, France, Brazil |
| 🟢 | 80 – 120 | **Good** | Canada, much of Europe |
| 🟡 | 120 – 180 | **Moderate** | US, parts of LatAm |
| 🟠 | 180 – 260 | **High** | China, Middle East |
| 🔴 | > 260 | **Very High** | India, South Africa, Poland |

The scale is **fixed**, not normalized per-view — so the colors mean the same thing regardless of which time you scrub to.

---

## 🏢 Datacenter Layer

1000+ datacenters are plotted with provider-coded markers, colored by their **host country's** intensity — so a clean-grid datacenter *looks* clean, and a coal-grid datacenter stands out immediately.

| Provider | Marker | Notes |
|:---|:---:|:---|
| **HyperScale** | ⭐ | Aggregated hyperscale campuses |
| **AWS** | ☁️ | Amazon regions |
| **Azure** | 🔷 | Microsoft regions |
| **Google** | 🔵 | Google Cloud regions |

**Why color by country instead of provider?** Because two AWS regions in two different grids can differ by 10× in carbon — the grid, not the logo, is what determines the footprint.

---

## 📊 Insights Panel

Under the map, a live panel surfaces:

- **🟢 Top 10 greenest countries** — lowest current intensity
- **🔴 Top 10 highest-carbon countries** — highest current intensity
- **📈 Global average** — single number for the current UTC hour
- **⏰ Best window today** — the 4-hour span with the lowest global average

These recalculate instantly when you move the time slider.

---

## 📥 Export

Two CSV downloads, always reflecting the current view:

- **Countries dataset** — name, renewable %, current intensity, color band
- **Datacenter dataset** — provider, lat/lon, host country, current intensity

Use them for reports, scheduling scripts, or feeding the next version of the model.

---

## 🚀 Run It

```bash
# 1️⃣ Clone & enter
git clone <your-repo-url>
cd <your-repo>

# 2️⃣ Install
pip install -r requirements.txt

# 3️⃣ Launch
streamlit run app.py
```

> Opens at **`http://localhost:8501`**

### 🎮 Controls Cheat Sheet

| Control | Where | What it does |
|:---|:---|:---|
| UTC time slider | Sidebar | Recalculates all intensities for that hour |
| Color legend | Sidebar | Reference for the intensity scale |
| Provider toggles | Map legend | Show/hide datacenter providers |
| Hover | Map | Country / datacenter detail |
| Zoom / pan | Map | Cluster → individual markers |
| Download buttons | Below map | Export countries / datacenters CSV |

---

## 📁 Project Structure

```
project/
├── app.py              # 🎛️ Streamlit dashboard (map + panel + exports)
├── requirements.txt    # 📦 Dependencies
└── README.md
```

> The app is intentionally a **single-file build** — easy to read top to bottom, easy to fork, easy to extend.

---

## 🔧 Tech Stack

| Layer | Technology | Role |
|:---|:---|:---|
| **UI framework** | Streamlit | Sidebar, layout, download buttons |
| **Mapping** | Plotly | Choropleth + scatter overlay, hover & zoom |
| **Data wrangling** | Pandas | Country & datacenter dataframes |
| **Numerics** | NumPy | Intensity math, clamping, aggregation |

No backend, no database, no API keys — everything runs locally from bundled data.

---

## 💡 Use Cases

### 🌿 Sustainable cloud deployment
Before spinning up a region, check its current intensity band. If it's 🟠 or 🔴, consider a 🟢 alternative that still meets your latency budget.

### 🏢 Green datacenter selection
Compare providers **per region**, not in aggregate. A provider's global average hides the fact that its cleanest region can be 8× greener than its dirtiest.

### ⏰ Carbon-aware workload scheduling
Move batch jobs (training runs, backups, ETL) into the **11:00–15:00 UTC** window when the global average is lowest — or into the local solar peak of whichever region you're using.

---

## 🗺️ Roadmap

| Priority | Item | Why it matters |
|:---:|:---|:---|
| 🔴 P0 | **Live carbon APIs** (Electricity Maps, WattTime) | Replace modeled intensity with real grid telemetry |
| 🟠 P1 | **Historical trend lines** | Prove whether a grid is actually getting cleaner |
| 🟠 P1 | **Cost × carbon optimizer** | The real decision metric is dollars *and* grams |
| 🟡 P2 | **Auto-scheduler** | Turn the insight into an action — queue jobs for green windows |
| 🟡 P2 | **Workload carbon estimator** | Feed in kWh + region + hour → get gCO₂ out |

---

## 🤝 Contributing

Issues and PRs welcome. If you're adding a data source or a new metric, please keep the **single-file, no-API-key** spirit of the current build — or clearly document the key it needs.

---

## 📜 License

MIT License — use it, fork it, ship it.

---

<div align="center">

### 🌱 *Built for sustainable computing.*

**If this helped you compute greener, drop a ⭐ — it means a lot.**

</div>
