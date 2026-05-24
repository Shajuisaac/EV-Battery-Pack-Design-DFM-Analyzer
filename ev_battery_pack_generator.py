"""
╔══════════════════════════════════════════════════════════════════╗
║         EV BATTERY PACK LAYOUT GENERATOR                        ║
║         Google Colab  |  Python + Matplotlib                    ║
╚══════════════════════════════════════════════════════════════════╝

Paste this entire file into a Google Colab notebook cell and run it.
Or run section by section using the cell markers (# ── CELL N ──).
"""

# ── CELL 1 ──  Install / imports  ────────────────────────────────
# (All libraries below ship with Colab — no pip install needed)

import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Circle, FancyArrowPatch
from matplotlib.gridspec import GridSpec
import ipywidgets as widgets
from IPython.display import display, clear_output

# ── CELL 2 ──  Cell database  ────────────────────────────────────

CELL_DB = {
    "18650": {
        "diameter_mm": 18.0,
        "height_mm":   65.0,
        "capacity_ah": 3.0,
        "voltage_v":   3.6,
        "mass_g":      45.0,
        "color":       "#00C8FF",
        "desc":        "Cylindrical 18 × 65 mm  —  laptop / Model S classic",
    },
    "21700": {
        "diameter_mm": 21.0,
        "height_mm":   70.0,
        "capacity_ah": 5.0,
        "voltage_v":   3.6,
        "mass_g":      70.0,
        "color":       "#00FFAA",
        "desc":        "Cylindrical 21 × 70 mm  —  Model 3 / Y standard",
    },
    "4680": {
        "diameter_mm": 46.0,
        "height_mm":   80.0,
        "capacity_ah": 23.0,
        "voltage_v":   3.6,
        "mass_g":      355.0,
        "color":       "#FFD700",
        "desc":        "Cylindrical 46 × 80 mm  —  Tesla 4680 tabless",
    },
    "Prismatic (LFP 100Ah)": {
        "diameter_mm": 71.0,   # treat 'diameter' as width for layout circle radius
        "height_mm":   148.0,
        "capacity_ah": 100.0,
        "voltage_v":   3.2,
        "mass_g":      2100.0,
        "color":       "#FF6B6B",
        "desc":        "Prismatic LFP 100 Ah  —  BYD Blade style",
    },
    "Pouch (60Ah)": {
        "diameter_mm": 50.0,   # effective circle radius for viz
        "height_mm":   100.0,
        "capacity_ah": 60.0,
        "voltage_v":   3.7,
        "mass_g":      900.0,
        "color":       "#C084FC",
        "desc":        "Soft pouch 60 Ah  —  Nissan Leaf / GM Bolt style",
    },
}

# ── CELL 3 ──  Core calculation engine  ──────────────────────────

def calculate_pack(cell_type: str,
                   num_cells: int,
                   series_cells: int,
                   cooling_gap_mm: float) -> dict:
    """
    Returns a dict with all pack metrics and layout geometry.

    Parameters
    ----------
    cell_type      : key in CELL_DB
    num_cells      : total cell count
    series_cells   : cells wired in series per string
                     (parallel strings = num_cells // series_cells)
    cooling_gap_mm : gap between cell rows (mm)
    """
    c = CELL_DB[cell_type]
    d  = c["diameter_mm"]       # mm — used as layout circle diameter
    r  = d / 2.0                 # mm

    parallel_strings = max(1, num_cells // series_cells)
    actual_cells     = series_cells * parallel_strings

    # ── Electrical ──────────────────────────────────────────────
    pack_voltage_v   = series_cells  * c["voltage_v"]
    pack_capacity_ah = parallel_strings * c["capacity_ah"]
    pack_energy_kwh  = (pack_voltage_v * pack_capacity_ah) / 1000.0

    # ── Mass ────────────────────────────────────────────────────
    cell_mass_kg     = (actual_cells * c["mass_g"]) / 1000.0
    overhead_factor  = 1.30     # ~30 % for housing, BMS, cooling, wiring
    total_mass_kg    = cell_mass_kg * overhead_factor

    # ── Layout geometry  (rectangular grid of circles) ──────────
    # Determine cols × rows for a ~square aspect ratio
    cols = max(1, round(math.sqrt(actual_cells * 1.2)))
    rows = math.ceil(actual_cells / cols)

    cell_pitch_x = d + cooling_gap_mm   # center-to-center, horizontal
    cell_pitch_y = d + cooling_gap_mm   # center-to-center, vertical

    pack_width_mm  = cols * cell_pitch_x + 2 * cooling_gap_mm
    pack_height_mm = rows * cell_pitch_y + 2 * cooling_gap_mm
    pack_length_mm = c["height_mm"] + 20  # longitudinal axis = cell height + lid

    pack_volume_l  = (pack_width_mm * pack_height_mm * pack_length_mm) / 1e6

    # ── Density metrics ─────────────────────────────────────────
    gravimetric_wh_kg = (pack_energy_kwh * 1000) / total_mass_kg
    volumetric_wh_l   = (pack_energy_kwh * 1000) / pack_volume_l

    # ── Cell centre positions for plotting ──────────────────────
    positions = []
    for i in range(actual_cells):
        row = i // cols
        col = i %  cols
        cx  = cooling_gap_mm + r + col * cell_pitch_x
        cy  = cooling_gap_mm + r + row * cell_pitch_y
        positions.append((cx, cy))

    return {
        "cell":               c,
        "cell_type":          cell_type,
        "actual_cells":       actual_cells,
        "series_cells":       series_cells,
        "parallel_strings":   parallel_strings,
        "cols":               cols,
        "rows":               rows,
        "r_mm":               r,
        "cooling_gap_mm":     cooling_gap_mm,
        "pack_voltage_v":     pack_voltage_v,
        "pack_capacity_ah":   pack_capacity_ah,
        "pack_energy_kwh":    pack_energy_kwh,
        "cell_mass_kg":       cell_mass_kg,
        "total_mass_kg":      total_mass_kg,
        "pack_width_mm":      pack_width_mm,
        "pack_height_mm":     pack_height_mm,
        "pack_length_mm":     pack_length_mm,
        "pack_volume_l":      pack_volume_l,
        "gravimetric_wh_kg":  gravimetric_wh_kg,
        "volumetric_wh_l":    volumetric_wh_l,
        "positions":          positions,
    }

# ── CELL 4 ──  Visualisation  ────────────────────────────────────

def plot_pack(p: dict, ax_layout, ax_bar):
    """Draw cell layout + energy-density bar chart on provided axes."""

    # ── Layout axes ─────────────────────────────────────────────
    ax = ax_layout
    ax.set_facecolor("#0A0F1E")

    W = p["pack_width_mm"]
    H = p["pack_height_mm"]
    r = p["r_mm"]
    color = p["cell"]["color"]

    # Pack outline
    outline = plt.Rectangle((0, 0), W, H,
                             linewidth=2, edgecolor="#4AF0FF",
                             facecolor="#0D1530", zorder=0)
    ax.add_patch(outline)

    # Cooling channel bands (horizontal stripes)
    gap = p["cooling_gap_mm"]
    pitch = 2 * r + gap
    y = gap / 2
    while y < H:
        band = plt.Rectangle((0, y), W, gap,
                              facecolor="#162040", alpha=0.6, zorder=1)
        ax.add_patch(band)
        y += pitch

    # Cells
    for idx, (cx, cy) in enumerate(p["positions"]):
        # Outer ring (highlight)
        ring = Circle((cx, cy), r + 0.5,
                      facecolor="none", edgecolor=color,
                      linewidth=0.8, alpha=0.5, zorder=2)
        ax.add_patch(ring)
        # Cell body
        cell = Circle((cx, cy), r,
                      facecolor=color, edgecolor="white",
                      linewidth=0.3, alpha=0.85, zorder=3)
        ax.add_patch(cell)
        # Positive terminal dot
        dot = Circle((cx, cy), r * 0.18,
                     facecolor="white", alpha=0.9, zorder=4)
        ax.add_patch(dot)

    # Dimension annotations
    arrow_kw = dict(arrowstyle="<->", color="#4AF0FF", lw=1.2)
    ax.annotate("", xy=(W, -gap * 3), xytext=(0, -gap * 3),
                arrowprops=arrow_kw)
    ax.text(W / 2, -gap * 3 - 1.5, f"{W:.0f} mm",
            ha="center", va="top", color="#4AF0FF", fontsize=7,
            fontfamily="monospace")

    ax.annotate("", xy=(-gap * 3, H), xytext=(-gap * 3, 0),
                arrowprops=arrow_kw)
    ax.text(-gap * 3 - 1.5, H / 2, f"{H:.0f} mm",
            ha="right", va="center", color="#4AF0FF", fontsize=7,
            fontfamily="monospace", rotation=90)

    ax.set_xlim(-gap * 10, W + gap * 5)
    ax.set_ylim(-gap * 10, H + gap * 5)
    ax.set_aspect("equal")
    ax.axis("off")

    title_str = (f"{p['cell_type']}  ·  "
                 f"{p['actual_cells']} cells  ·  "
                 f"{p['series_cells']}S{p['parallel_strings']}P")
    ax.set_title(title_str, color="white", fontsize=9,
                 fontfamily="monospace", pad=6)

    # ── Bar chart axes ───────────────────────────────────────────
    ax2 = ax_bar
    ax2.set_facecolor("#0A0F1E")

    metrics = {
        "Energy\n(kWh)":        p["pack_energy_kwh"],
        "Voltage\n(V)":         p["pack_voltage_v"],
        "Mass\n(kg)":           p["total_mass_kg"],
        "Wh/kg\n(grav.)":       p["gravimetric_wh_kg"],
        "Wh/L\n(vol.)":         p["volumetric_wh_l"],
    }

    bar_colors = ["#00C8FF", "#00FFAA", "#FF6B6B", "#FFD700", "#C084FC"]
    keys   = list(metrics.keys())
    values = list(metrics.values())

    bars = ax2.bar(keys, values, color=bar_colors, width=0.55,
                   edgecolor="white", linewidth=0.4, zorder=3)

    for bar, val in zip(bars, values):
        ax2.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height() + max(values) * 0.01,
                 f"{val:.1f}",
                 ha="center", va="bottom", color="white",
                 fontsize=8, fontfamily="monospace")

    ax2.tick_params(colors="white", labelsize=8)
    ax2.yaxis.label.set_color("white")
    ax2.spines[:].set_color("#1E2A45")
    for spine in ["top", "right"]:
        ax2.spines[spine].set_visible(False)
    ax2.set_facecolor("#0A0F1E")
    ax2.yaxis.set_tick_params(labelcolor="white")
    ax2.xaxis.set_tick_params(labelcolor="white")
    ax2.set_title("Pack Metrics", color="white",
                  fontsize=9, fontfamily="monospace", pad=6)
    ax2.grid(axis="y", color="#1E2A45", linewidth=0.8, zorder=0)


def render(cell_type, num_cells, series_cells, cooling_gap_mm):
    """Full render: calculate + plot + print summary."""
    clear_output(wait=True)

    if series_cells > num_cells:
        print("⚠  Series cells cannot exceed total cell count.")
        return
    if series_cells < 1:
        print("⚠  Need at least 1 cell in series.")
        return

    p = calculate_pack(cell_type, num_cells, series_cells, cooling_gap_mm)

    # ── Figure ───────────────────────────────────────────────────
    fig = plt.figure(figsize=(14, 7), facecolor="#060C1A")
    gs  = GridSpec(1, 2, figure=fig, width_ratios=[2, 1],
                   wspace=0.08, left=0.03, right=0.97,
                   top=0.88, bottom=0.10)

    ax_layout = fig.add_subplot(gs[0])
    ax_bar    = fig.add_subplot(gs[1])

    plot_pack(p, ax_layout, ax_bar)

    fig.suptitle("⚡  EV BATTERY PACK LAYOUT GENERATOR",
                 color="#4AF0FF", fontsize=13,
                 fontfamily="monospace", fontweight="bold", y=0.97)
    plt.show()

    # ── Text summary ─────────────────────────────────────────────
    print("─" * 58)
    print(f"  Cell type          : {p['cell_type']}")
    print(f"  Cell description   : {p['cell']['desc']}")
    print(f"  Total cells used   : {p['actual_cells']}")
    print(f"  Configuration      : {p['series_cells']}S × {p['parallel_strings']}P")
    print(f"  Cooling gap        : {p['cooling_gap_mm']} mm")
    print("─" * 58)
    print(f"  Pack voltage       : {p['pack_voltage_v']:.1f} V")
    print(f"  Pack capacity      : {p['pack_capacity_ah']:.1f} Ah")
    print(f"  Pack energy        : {p['pack_energy_kwh']:.2f} kWh")
    print("─" * 58)
    print(f"  Cell mass only     : {p['cell_mass_kg']:.2f} kg")
    print(f"  Total pack mass    : {p['total_mass_kg']:.2f} kg  (incl. 30% overhead)")
    print("─" * 58)
    print(f"  Layout dims (W×H)  : {p['pack_width_mm']:.0f} × {p['pack_height_mm']:.0f} mm")
    print(f"  Pack length        : {p['pack_length_mm']:.0f} mm")
    print(f"  Pack volume        : {p['pack_volume_l']:.2f} L")
    print("─" * 58)
    print(f"  Gravimetric density: {p['gravimetric_wh_kg']:.1f} Wh/kg")
    print(f"  Volumetric density : {p['volumetric_wh_l']:.1f} Wh/L")
    print("─" * 58)


# ── CELL 5 ──  Interactive widget UI  ────────────────────────────

style   = {"description_width": "160px"}
layout  = widgets.Layout(width="420px")

w_cell_type = widgets.Dropdown(
    options=list(CELL_DB.keys()),
    value="21700",
    description="Cell Type:",
    style=style, layout=layout,
)
w_num_cells = widgets.IntSlider(
    value=96, min=4, max=1000, step=4,
    description="Total Cells:",
    style=style, layout=layout,
    continuous_update=False,
)
w_series = widgets.IntSlider(
    value=96, min=1, max=500, step=1,
    description="Cells in Series:",
    style=style, layout=layout,
    continuous_update=False,
)
w_gap = widgets.FloatSlider(
    value=2.0, min=0.5, max=15.0, step=0.5,
    description="Cooling Gap (mm):",
    style=style, layout=layout,
    continuous_update=False,
    readout_format=".1f",
)

btn = widgets.Button(
    description="⚡  Generate Layout",
    button_style="",
    layout=widgets.Layout(width="200px", height="36px"),
)

out = widgets.Output()

def on_generate(_):
    with out:
        render(
            cell_type     = w_cell_type.value,
            num_cells     = w_num_cells.value,
            series_cells  = w_series.value,
            cooling_gap_mm= w_gap.value,
        )

btn.on_click(on_generate)

header = widgets.HTML(
    "<h3 style='color:#4AF0FF;font-family:monospace;margin-bottom:6px'>"
    "⚡ EV Battery Pack Layout Generator</h3>"
    "<p style='color:#aaa;font-family:monospace;font-size:12px;margin:0'>"
    "Adjust parameters then click Generate.</p>"
)

ui = widgets.VBox([
    header,
    w_cell_type,
    w_num_cells,
    w_series,
    w_gap,
    btn,
    out,
])

display(ui)

# ── Run once with defaults ────────────────────────────────────────
with out:
    render(
        cell_type      = w_cell_type.value,
        num_cells      = w_num_cells.value,
        series_cells   = w_series.value,
        cooling_gap_mm = w_gap.value,
    )
