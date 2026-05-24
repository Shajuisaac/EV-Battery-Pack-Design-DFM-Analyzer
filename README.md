# ⚡ Parametric EV Battery Pack Design Tool
### Layout, Thermal Management & DFM Analysis

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Shajuisaac/EV-Battery-Pack-Layout-Generator/blob/main/EV_Battery_Pack_Generator.ipynb)

A Python tool for rapid EV battery pack layout generation and energy density estimation — inspired by real engineering problems at Tesla, Rivian, and BorgWarner.

---

## What It Does

You define:
- Cell type (18650 / 21700 / 4680 / Prismatic / Pouch)
- Total number of cells
- Series / parallel configuration
- Cooling gap (mm)

Then it generates:
- Scaled 2-D cell layout diagram
- Pack voltage, capacity & energy (kWh)
- Mass estimation with 30% BMS/housing overhead
- Gravimetric & volumetric energy density

---

## Cell Types Supported

| Cell | Diameter | Capacity | Used In |
|---|---|---|---|
| 18650 | 18 mm | 3.0 Ah | Tesla Model S classic |
| 21700 | 21 mm | 5.0 Ah | Tesla Model 3 / Y |
| 4680 | 46 mm | 23.0 Ah | Tesla tabless |
| Prismatic LFP 100Ah | 71 mm | 100.0 Ah | BYD Blade |
| Pouch 60Ah | 50 mm | 60.0 Ah | Nissan Leaf / GM Bolt |

---

## How to Use

**Option 1 — Google Colab (recommended):**

Click the badge above or open directly:
[Precision_Engineering_Analysis_Tool_Suite.ipynb](./EV_Battery_Pack_Generator.ipynb)

**Option 2 — Run locally:**

```bash
git clone https://github.com/Shajuisaac/EV-Battery-Pack-Layout-Generator.git
cd EV-Battery-Pack-Layout-Generator
pip install numpy matplotlib ipywidgets
python ev_battery_pack_generator.py
```

---

## Tech Stack

- Python 3
- NumPy for calculations
- Matplotlib for dark-theme layout visualisation
- ipywidgets for interactive sliders
- Google Colab compatible (.ipynb included)

---

## Skills Demonstrated

- EV Battery Systems (cell chemistry, pack architecture, S/P configuration)
- Mechanical Design (layout geometry, cell pitch, pack dimensions)
- Thermal Engineering (cooling gap analysis, thermal channel modelling)
- DFM Analysis (mass overhead, volumetric/gravimetric density)
- Python & Data Visualisation (matplotlib dark dashboard, ipywidgets)
