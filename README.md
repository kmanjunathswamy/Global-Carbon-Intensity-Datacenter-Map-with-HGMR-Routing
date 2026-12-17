# 🌍 Global Carbon Intensity & Datacenter Map

### Mapping the Carbon Cost of Computing — Across Every Grid, Every Region, Every Hour.

<p align="center">
  <strong>WHERE you compute matters. WHEN you compute matters.</strong>
  <br/>
  An interactive carbon intelligence dashboard for exploring electricity-grid emissions, datacenter locations and carbon-aware computing opportunities.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/Plotly-Visualization-3F4F75?logo=plotly&logoColor=white" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" />
</p>

---

## 🌐 The Big Picture

Cloud computing has a geographical footprint that is easy to overlook.

A workload running in a hydro-powered region does not have the same electricity-related carbon footprint as an identical workload running on a coal-intensive grid.

The difference isn't necessarily the application, the server or the cloud provider.

**It's the electricity behind the infrastructure.**

This project explores that relationship through an interactive global map that connects electricity-grid carbon intensity with datacenter geography and time-dependent carbon estimates.

The goal is simple:

**Make the environmental cost of computing visible, comparable and easier to understand.**

---

## ⚡ At a Glance

| Dimension | What the system provides |
|---|---|
| 🌍 Global Coverage | Country-level carbon intensity visualization |
| 🏢 Infrastructure | 1,000+ mapped datacenter locations |
| ⏱️ Time Intelligence | Interactive UTC time exploration |
| 🌱 Carbon Analysis | Renewable-energy-informed intensity estimation |
| 🗺️ Geospatial Insights | Interactive choropleth and datacenter overlay |
| 📊 Analytics | Greenest grids, highest-emission grids and global averages |
| 📥 Data Portability | Downloadable CSV datasets |

---

## 🧭 Explore the Dashboard

The dashboard brings together three perspectives: geography, infrastructure and time.

### 01 — Global Carbon Intelligence

An interactive world map displays countries according to their estimated electricity-grid carbon intensity.

- Green regions indicate relatively low-carbon electricity.
- Yellow and orange indicate increasing carbon intensity.
- Red highlights carbon-intensive electricity grids.

Hover over a country to inspect its name, renewable-energy percentage and estimated carbon intensity.

### 02 — Datacenter Geography

Explore a global layer of 1,000+ datacenter locations.

Each marker represents a datacenter or aggregated hyperscale campus and is associated with its host country's estimated carbon intensity.

Provider filters allow users to explore infrastructure associated with different cloud ecosystems.

### 03 — Time-Based Carbon Exploration

Electricity generation changes throughout the day.

The UTC time slider allows users to explore how the estimated carbon intensity changes across different hours.

This introduces an important concept:

**Carbon-aware computing is not only about choosing the right location. It is also about choosing the right time.**

---

## 🖥️ Dashboard Preview

```text
┌──────────────────────────────────────────────────────────────┐
│                                                              │
│       🌍 GLOBAL CARBON INTENSITY & DATACENTER MAP             │
│                                                              │
│  UTC TIME   ─────────●──────────── 14:00                     │
│                                                              │
│  PROVIDERS  ☑ HyperScale  ☑ AWS  ☑ Azure  ☑ Google           │
│                                                              │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│                   INTERACTIVE WORLD MAP                      │
│                                                              │
│             🟢 LOW CARBON       🔴 HIGH CARBON                │
│                                                              │
│       ⭐ Hyperscale   ☁ AWS   🔷 Azure   🔵 Google            │
│                                                              │
├────────────────────────────┬─────────────────────────────────┤
│  🌱 GREENEST GRIDS         │  ⚡ HIGHEST INTENSITY GRIDS     │
│                            │                                 │
│  Sweden          42        │  India              480         │
│  Norway          38        │  South Africa       455         │
│  France          55        │  Poland             430         │
│  Brazil          61        │  Australia           410         │
│                            │                                 │
├────────────────────────────┴─────────────────────────────────┤
│                                                              │
│  💡 BEST WINDOW: 11:00–15:00 UTC                              │
│  Lowest estimated global average in the selected daily model │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

*Conceptual dashboard layout for illustrating the application's functionality.*

---

## 🧮 The Carbon Intelligence Engine

### How is carbon intensity estimated?

The system uses a lightweight mathematical model to estimate electricity-grid carbon intensity based on renewable-energy share and time of day.

Rather than relying on a black-box prediction, the calculation is deliberately transparent and easy to inspect.

**Core relationship:**

\[
I = (100-R)\times 5\times F
\]

Where:

- \(I\) = Estimated carbon intensity (gCO₂/kWh)
- \(R\) = Country renewable-energy percentage
- \(F\) = Time-dependent solar factor

The final value is constrained to a predefined range:

\[
I_{\text{final}}=\min(500,\max(30,I))
\]

### Implementation

```python
def carbon_intensity(country, utc_hour):

    renewable = country.renewable_pct

    hour = local_hour(utc_hour, country.timezone)

    factor = solar_factor(hour)

    intensity = (100 - renewable) * 5 * factor

    return max(30, min(500, intensity))
```

### ☀️ Time-Dependent Solar Factor

| Local Time | Factor | Interpretation |
|---|---:|---|
| 10:00–16:00 | 0.6× | Peak solar adjustment |
| Dawn / Dusk | 1.0× | Baseline adjustment |
| Night | 1.4× | Higher estimated intensity |

### Why this approach?

The model captures a simplified relationship between renewable-energy share and time-dependent electricity carbon intensity.

Its purpose is to demonstrate the impact of geographical and temporal variation through an interpretable estimation model.

**Model limitation:** This is a heuristic estimate, not measured grid carbon intensity. Renewable share alone does not capture generation mix, imports, storage, curtailment or hourly demand. The solar factor is a simplified time-of-day adjustment, not actual solar-generation telemetry.

---

## 🎨 Carbon Intensity Classification

The dashboard uses a fixed color scale to make geographical comparisons consistent across different time selections.

| Color | Intensity (gCO₂/kWh) | Classification |
|---|---:|---|
| 🟢 | Below 80 | Excellent Green |
| 🟩 | 80–120 | Good |
| 🟡 | 120–180 | Moderate |
| 🟠 | 180–260 | High |
| 🔴 | Above 260 | Very High |

**Why a fixed scale?**

A fixed classification prevents misleading visual comparisons.

For example, a country should not appear greener simply because the other countries currently displayed have higher carbon intensity.

---

## 🏢 Datacenter Intelligence Layer

### Infrastructure meets environmental data.

The application overlays 1,000+ datacenter locations on the global carbon intensity map.

Each location is associated with its host country's estimated carbon intensity.

| Provider / Category | Map Marker |
|---|---|
| HyperScale | ⭐ |
| Amazon Web Services | ☁️ |
| Microsoft Azure | 🔷 |
| Google Cloud | 🔵 |

### What makes this useful?

Cloud providers operate infrastructure across multiple electricity grids.

A datacenter's geographical location can therefore be an important factor when assessing the potential electricity-related emissions of computing workloads.

Instead of comparing cloud providers only by name, this visualization encourages a more geographically informed perspective.

*Datacenter marker colors represent estimated host-country grid intensity, not the actual electricity consumption or measured emissions of an individual facility.*

---

## 📊 The Intelligence Panel

The dashboard translates the map into actionable comparisons.

### 🌱 Greenest Countries
Identifies the ten countries with the lowest estimated carbon intensity at the selected time.

### 🔴 Highest-Carbon Countries
Highlights the ten countries with the highest estimated carbon intensity.

### 🌍 Global Average
Calculates the average estimated carbon intensity across the country dataset.

### ⏰ Best Time Window
Identifies the four-hour period with the lowest modeled global average for the selected day.

All insights update when the UTC time selection changes.

---

## 📥 Export & Data Accessibility

The dashboard supports exporting the currently selected view into CSV format.

**Countries Dataset**

Includes:
- Country name
- Renewable-energy percentage
- Estimated carbon intensity
- Carbon classification

**Datacenter Dataset**

Includes:
- Provider
- Latitude and longitude
- Host country
- Estimated carbon intensity

These datasets can be used for further analysis, reporting and integration into external carbon-aware computing experiments.

---

## 💡 Real-World Applications

| Application | Potential Value |
|---|---|
| 🌱 Sustainable Cloud Computing | Compare geographical electricity carbon intensity before selecting a cloud region |
| 🏢 Datacenter Analysis | Explore the relationship between infrastructure location and grid emissions |
| ⏰ Carbon-Aware Scheduling | Investigate lower-carbon time windows for flexible computing workloads |
| 📊 Environmental Research | Analyze geographical differences in electricity carbon intensity |
| 🌍 Sustainability Reporting | Export country-level and datacenter-level information for further analysis |

**Example scenario:**

A company needs to schedule a non-urgent machine-learning training workload.

Instead of automatically running it at the current time, the team can explore alternative regions and time windows to identify potentially lower-carbon electricity conditions.

Actual workload optimization would additionally require energy consumption, hardware efficiency, latency, cost and regional availability data.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.x
- pip package manager
- Git

### 1. Clone the repository

```bash
git clone <your-repository-url>
```

### 2. Navigate to the project

```bash
cd <your-project-directory>
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

### 5. Open the dashboard

```text
http://localhost:8501
```

---

## 🎮 Dashboard Controls

| Control | Function |
|---|---|
| UTC Time Slider | Explore time-dependent intensity estimates |
| Provider Filters | Show or hide datacenter categories |
| Country Hover | Inspect geographical carbon information |
| Datacenter Hover | Inspect provider and host-country information |
| Zoom & Pan | Explore individual geographical locations |
| CSV Export | Download the currently selected datasets |

---

## 📁 Project Structure

```text
GLOBAL-CARBON-INTENSITY/
│
├── app.py
│
├── requirements.txt
│
└── README.md
```

The project currently follows a lightweight, single-file application architecture, keeping the dashboard, visualization and estimation logic together for straightforward execution and modification.

---

## 🛠️ Technology Stack

| Technology | Role |
|---|---|
| Python | Core programming and calculation logic |
| Streamlit | Interactive dashboard and application interface |
| Plotly | Interactive maps and geographical visualization |
| Pandas | Country and datacenter data management |
| NumPy | Numerical calculations and intensity processing |

### Architecture Philosophy

- Lightweight application architecture.
- Transparent and interpretable calculations.
- Interactive geographical visualization.
- No mandatory backend or database.
- No API keys required for the current bundled-data implementation.

---

## 🔭 Future Roadmap

The current model establishes a foundation for more accurate and intelligent carbon-aware computing.

| Priority | Enhancement | Expected Improvement |
|---|---|---|
| P0 | Live carbon-intensity APIs | Replace heuristic estimates with real grid data |
| P1 | Historical carbon trends | Analyze changes in electricity-grid emissions |
| P1 | Cost + Carbon Optimization | Balance operating expenses and emissions |
| P2 | Workload Carbon Estimator | Estimate emissions from energy consumption |
| P2 | Intelligent Workload Scheduler | Recommend lower-carbon execution windows |
| P3 | Predictive Carbon Analytics | Forecast potential changes in grid intensity |

**Long-term vision:** Move from visualizing carbon intensity to helping computing workloads make more environmentally informed scheduling decisions.

---

## 🤝 Contributing

Contributions, suggestions and improvements are welcome.

Potential contribution areas include:

- Additional datacenter datasets.
- Improved electricity carbon-intensity models.
- New geographical visualizations.
- Historical grid data integration.
- Carbon-aware workload optimization.

If you find an issue or have an idea, feel free to open an issue or submit a pull request.

---

## 📜 License

This project is distributed under the MIT License.

---

<p align="center">

### 🌱 Computing has a carbon footprint. Make it visible.

**Global Carbon Intensity & Datacenter Map**

*Explore the grid. Understand the impact. Compute more consciously.*

</p>
