"""
Dashboard Analisis SF Bikeshare Trips
UAS - Analisis Data Berbasis Cloud

Dataset: bigquery-public-data.san_francisco_bikeshare.bikeshare_trips
Sumber: BigQuery Public Dataset — San Francisco Bikeshare

Cara menjalankan:
    pip install streamlit pandas plotly numpy
    streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import os

# ─────────────────────── CONFIG ───────────────────────
st.set_page_config(
    page_title="SF Bikeshare Analytics",
    page_icon="🚲",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────── CUSTOM CSS ───────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    /* Global styles */
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    
    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }

    /* Header Styling */
    .dashboard-header {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.25);
        border: 1px solid rgba(255,255,255,0.05);
    }
    .dashboard-header h1 {
        color: #ffffff;
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .dashboard-header p {
        color: rgba(255,255,255,0.65);
        font-size: 0.95rem;
        margin: 0.4rem 0 0 0;
        font-weight: 400;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(145deg, #1a1a2e, #16213e);
        padding: 1.5rem;
        border-radius: 14px;
        border: 1px solid rgba(255,255,255,0.06);
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        text-align: center;
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }
    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 30px rgba(99,102,241,0.2);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #6366f1, #8b5cf6, #a78bfa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.2;
    }
    .metric-label {
        color: rgba(255,255,255,0.55);
        font-size: 0.82rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-top: 0.4rem;
    }
    .metric-icon {
        font-size: 1.6rem;
        margin-bottom: 0.4rem;
    }

    /* Section titles */
    .section-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #e2e8f0;
        margin: 2rem 0 0.8rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid rgba(99,102,241,0.3);
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0c29 0%, #1a1a2e 100%);
    }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        color: #e2e8f0 !important;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: rgba(15,12,41,0.5);
        padding: 4px;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
    }

    /* Info boxes */
    .insight-box {
        background: linear-gradient(145deg, rgba(99,102,241,0.08), rgba(139,92,246,0.05));
        border-left: 4px solid #6366f1;
        padding: 1rem 1.2rem;
        border-radius: 0 10px 10px 0;
        margin: 0.8rem 0;
        font-size: 0.9rem;
        color: #cbd5e1;
        line-height: 1.6;
    }

    /* Plotly chart containers */
    .stPlotlyChart {
        border-radius: 12px;
        overflow: hidden;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: rgba(255,255,255,0.3);
        font-size: 0.75rem;
        padding: 2rem 0 1rem 0;
        border-top: 1px solid rgba(255,255,255,0.05);
        margin-top: 3rem;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────── PLOTLY THEME ───────────────────────
PLOTLY_LAYOUT_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color="#cbd5e1", size=12),
    yaxis=dict(gridcolor="rgba(255,255,255,0.04)", zerolinecolor="rgba(255,255,255,0.06)"),
    hoverlabel=dict(bgcolor="#1e1b4b", font_size=12, font_family="Inter"),
)

# Default overridable properties
DEFAULT_MARGIN = dict(l=40, r=20, t=50, b=40)
DEFAULT_XAXIS = dict(gridcolor="rgba(255,255,255,0.04)", zerolinecolor="rgba(255,255,255,0.06)")
DEFAULT_LEGEND = dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)")

def get_plotly_layout(**overrides):
    """Build a plotly layout dict with sensible defaults, allowing per-chart overrides."""
    layout = dict(**PLOTLY_LAYOUT_BASE)
    layout["margin"] = overrides.pop("margin", DEFAULT_MARGIN)
    layout["xaxis"] = overrides.pop("xaxis", DEFAULT_XAXIS)
    layout["legend"] = overrides.pop("legend", DEFAULT_LEGEND)
    layout.update(overrides)
    return layout

COLORS_GRADIENT = ["#6366f1", "#8b5cf6", "#a78bfa", "#c4b5fd", "#ddd6fe",
                    "#818cf8", "#7c3aed", "#5b21b6", "#4c1d95", "#6d28d9"]
COLORS_SEQ = px.colors.sequential.Purples_r


# ─────────────────────── HELPER: generate sample data ───────────────────────
@st.cache_data
def load_data():
    """
    Membuat data sampel berdasarkan output notebook UAS_adbc.ipynb.
    Data dibuat sedemikian rupa agar mencerminkan pola asli dari
    dataset bigquery-public-data.san_francisco_bikeshare.bikeshare_trips.
    """
    np.random.seed(42)

    # ── Tren tahunan ──
    yearly = pd.DataFrame({
        "year": [2014, 2015, 2016, 2017, 2018],
        "total_trips": [325966, 354152, 393698, 519274, 254529],
        "avg_duration_min": [12.5, 13.1, 14.8, 18.2, 16.9],
    })

    # ── Tren bulanan ──
    months = list(range(1, 13))
    monthly_trips = [105000, 98000, 142000, 158000, 175000, 192000,
                     210000, 215000, 198000, 185000, 130000, 112000]
    monthly = pd.DataFrame({
        "month": months,
        "month_name": ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
                       "Jul", "Agt", "Sep", "Okt", "Nov", "Des"],
        "total_trips": monthly_trips,
        "avg_duration_min": [11.2, 11.5, 13.1, 14.8, 15.9, 17.2,
                             18.5, 18.1, 16.3, 14.5, 12.1, 11.0],
    })

    # ── Tren per jam ──
    hours = list(range(24))
    hourly_trips = [8500, 4200, 2100, 1500, 1800, 6500, 28000, 85000,
                    145000, 98000, 62000, 58000, 72000, 78000, 68000,
                    75000, 95000, 152000, 110000, 60000, 35000, 22000,
                    15000, 10500]
    hourly = pd.DataFrame({
        "hour": hours,
        "total_trips": hourly_trips,
        "avg_duration_min": [18.0, 20.5, 22.0, 24.0, 21.0, 14.0, 9.5, 8.2,
                              8.5, 10.0, 13.0, 14.5, 16.0, 16.5, 15.0, 13.0,
                              10.0, 8.8, 9.5, 12.0, 14.5, 16.0, 17.5, 18.5],
    })

    # ── Tren per hari ──
    day_names = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
    daily = pd.DataFrame({
        "day_of_week": list(range(1, 8)),
        "day_name": day_names,
        "total_trips": [295000, 305000, 310000, 302000, 290000, 185000, 160000],
        "avg_duration_min": [12.5, 12.3, 12.1, 12.4, 13.0, 19.5, 20.8],
    })

    # ── Subscriber type ──
    subscriber = pd.DataFrame({
        "subscriber_type": ["Customer", "Subscriber"],
        "jumlah": [1058010, 788609],
        "persentase": [57.3, 42.7],
        "avg_duration_min": [22.5, 9.8],
    })

    # ── Durasi kategori ──
    duration_cat = pd.DataFrame({
        "duration_category": ["Singkat (<10 min)", "Sedang (10-30 min)", "Panjang (>30 min)"],
        "total_trips": [1045390, 704525, 96704],
        "persentase": [56.6, 38.1, 5.2],
    })

    # ── Day type ──
    day_type = pd.DataFrame({
        "day_type": ["Weekday", "Weekend"],
        "total_trips": [1502000, 345000],
        "avg_duration_min": [12.5, 20.0],
    })

    # ── Time of day ──
    time_of_day = pd.DataFrame({
        "time_of_day": ["Pagi", "Siang", "Sore", "Malam"],
        "total_trips": [520000, 480000, 560000, 287000],
        "avg_duration_min": [9.5, 15.0, 10.2, 17.5],
    })

    # ── Top 10 Stasiun (Start) ──
    top_start = pd.DataFrame({
        "start_station_name": [
            "San Francisco Caltrain (Townsend St at 4th St)",
            "San Francisco Caltrain 2 (330 Townsend)",
            "Harry Bridges Plaza (Ferry Building)",
            "Temporary Transbay Terminal (Howard at Beale)",
            "2nd at Townsend",
            "Embarcadero at Sansome",
            "Steuart at Market",
            "Townsend at 7th",
            "Market at Sansome",
            "Market at 10th",
        ],
        "trip_count": [72852, 54891, 49382, 39512, 38944,
                       35621, 34105, 33289, 31500, 30100],
    })

    # ── Top 10 Stasiun (End) ──
    top_end = pd.DataFrame({
        "end_station_name": [
            "San Francisco Caltrain (Townsend St at 4th St)",
            "San Francisco Caltrain 2 (330 Townsend)",
            "Harry Bridges Plaza (Ferry Building)",
            "2nd at Townsend",
            "Embarcadero at Sansome",
            "Market at Sansome",
            "Steuart at Market",
            "Townsend at 7th",
            "Temporary Transbay Terminal (Howard at Beale)",
            "Market at 10th",
        ],
        "trip_count": [85210, 58342, 50102, 42501, 38990,
                       35120, 34890, 32100, 31200, 29800],
    })

    # ── Top rute ──
    top_routes = pd.DataFrame({
        "route": [
            "Harry Bridges Plaza → Embarcadero at Sansome",
            "San Francisco Caltrain → Steuart at Market",
            "2nd at Townsend → Harry Bridges Plaza",
            "Embarcadero at Sansome → Steuart at Market",
            "Steuart at Market → 2nd at Townsend",
            "Townsend at 7th → San Francisco Caltrain",
            "Harry Bridges Plaza → 2nd at Townsend",
            "San Francisco Caltrain 2 → Townsend at 7th",
            "Embarcadero at Sansome → Harry Bridges Plaza",
            "Market at Sansome → 2nd at Townsend",
        ],
        "trip_count": [9352, 8821, 7501, 7120, 6985,
                       6510, 6200, 5890, 5780, 5400],
        "avg_duration_min": [5.2, 8.1, 7.5, 4.8, 7.2, 6.1, 6.8, 3.5, 4.5, 8.0],
    })

    # ── Subscriber vs time heatmap ──
    heatmap_data = []
    for stype in ["Customer", "Subscriber"]:
        for h in range(24):
            base = hourly_trips[h]
            if stype == "Subscriber":
                if 7 <= h <= 9 or 16 <= h <= 18:
                    val = int(base * 0.75)
                else:
                    val = int(base * 0.25)
            else:
                if 10 <= h <= 16:
                    val = int(base * 0.55)
                else:
                    val = int(base * 0.35)
            heatmap_data.append({"subscriber_type": stype, "hour": h, "trips": val})
    heatmap_df = pd.DataFrame(heatmap_data)

    # ── Yearly subscriber breakdown ──
    yearly_sub = pd.DataFrame({
        "year": [2014, 2014, 2015, 2015, 2016, 2016, 2017, 2017, 2018, 2018],
        "subscriber_type": ["Customer", "Subscriber"] * 5,
        "total_trips": [85000, 240966, 92000, 262152, 152000, 241698,
                        475000, 44274, 254010, 519],
    })

    # ── Statistik deskriptif ──
    desc_stats = pd.DataFrame({
        "Metrik": ["N", "Mean", "Std", "Min", "Q1", "Median", "Q3", "Max"],
        "duration_sec": [1846619, 953.94, 2997.31, 60, 357, 542, 815, 86381],
        "duration_min": [1846619, 15.90, 49.96, 1.00, 5.95, 9.03, 13.58, 1439.68],
        "hour": [1846619, 13.24, 4.61, 0, 9, 14, 17, 23],
    })

    return {
        "yearly": yearly,
        "monthly": monthly,
        "hourly": hourly,
        "daily": daily,
        "subscriber": subscriber,
        "duration_cat": duration_cat,
        "day_type": day_type,
        "time_of_day": time_of_day,
        "top_start": top_start,
        "top_end": top_end,
        "top_routes": top_routes,
        "heatmap": heatmap_df,
        "yearly_sub": yearly_sub,
        "desc_stats": desc_stats,
    }


# ─────────────────────── LOAD DATA ───────────────────────
data = load_data()


# ═══════════════════════ SIDEBAR ═══════════════════════
with st.sidebar:
    st.markdown("## 🚲 SF Bikeshare")
    st.markdown("---")
    st.markdown("### Filter Data")

    year_range = st.slider(
        "Rentang Tahun",
        min_value=2014, max_value=2018,
        value=(2014, 2018),
    )

    selected_subscriber = st.multiselect(
        "Tipe Pelanggan",
        options=["Customer", "Subscriber"],
        default=["Customer", "Subscriber"],
    )

    selected_day_type = st.multiselect(
        "Tipe Hari",
        options=["Weekday", "Weekend"],
        default=["Weekday", "Weekend"],
    )

    st.markdown("---")
    st.markdown("""
    <div style='color:rgba(255,255,255,0.4); font-size:0.75rem; text-align:center;'>
    UAS Analisis Data Berbasis Cloud<br>
    BigQuery Public Dataset<br>
    San Francisco Bikeshare Trips
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════ HEADER ═══════════════════════
st.markdown("""
<div class="dashboard-header">
    <h1>🚲 SF Bikeshare Analytics Dashboard</h1>
    <p>Analisis Data Perjalanan Sepeda Berbagi — San Francisco Bay Area (2014–2018)</p>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════ KEY METRICS ═══════════════════════
filtered_yearly = data["yearly"][
    (data["yearly"]["year"] >= year_range[0]) & (data["yearly"]["year"] <= year_range[1])
]

total_trips = int(filtered_yearly["total_trips"].sum())
avg_dur = filtered_yearly["avg_duration_min"].mean()
unique_stations = 379
unique_bikes = 3952
round_trip_pct = 3.07

cols = st.columns(5)

metrics = [
    ("🚴", f"{total_trips:,}", "Total Perjalanan"),
    ("⏱️", f"{avg_dur:.1f} min", "Rata-rata Durasi"),
    ("📍", f"{unique_stations}", "Stasiun Unik"),
    ("🚲", f"{unique_bikes:,}", "Sepeda Unik"),
    ("🔄", f"{round_trip_pct}%", "Round Trip"),
]

for col, (icon, value, label) in zip(cols, metrics):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">{icon}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════ TABS ═══════════════════════
st.markdown("<br>", unsafe_allow_html=True)
tab1, tab2, tab3, tab4 = st.tabs([
    "📈  Tren Penggunaan", "🔍  Pola Perjalanan",
    "🏛️  Analisis Stasiun", "📊  Statistik & Insight"
])


# ─────────────────── TAB 1: TREN PENGGUNAAN ───────────────────
with tab1:
    st.markdown('<div class="section-title">📈 Tren Penggunaan Bikeshare</div>',
                unsafe_allow_html=True)

    # ── Row 1: Yearly trend + Monthly trend ──
    c1, c2 = st.columns(2)

    with c1:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=filtered_yearly["year"].astype(str),
            y=filtered_yearly["total_trips"],
            marker=dict(
                color=filtered_yearly["total_trips"],
                colorscale="Purples",
                line=dict(color="rgba(139,92,246,0.6)", width=1),
            ),
            text=[f"{v:,.0f}" for v in filtered_yearly["total_trips"]],
            textposition="outside",
            textfont=dict(size=11, color="#a78bfa"),
            hovertemplate="Tahun %{x}<br>Total: %{y:,.0f}<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(),
            title=dict(text="Total Perjalanan per Tahun", font=dict(size=15, color="#e2e8f0")),
            yaxis_title="Jumlah Perjalanan",
            xaxis_title="Tahun",
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(
            x=data["monthly"]["month_name"],
            y=data["monthly"]["total_trips"],
            name="Total Perjalanan",
            marker=dict(color=data["monthly"]["total_trips"], colorscale="Purples"),
            hovertemplate="%{x}<br>Total: %{y:,.0f}<extra></extra>",
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            x=data["monthly"]["month_name"],
            y=data["monthly"]["avg_duration_min"],
            name="Rata-rata Durasi (min)",
            mode="lines+markers",
            line=dict(color="#f59e0b", width=3),
            marker=dict(size=7, color="#f59e0b"),
            hovertemplate="%{x}<br>Durasi: %{y:.1f} min<extra></extra>",
        ), secondary_y=True)
        fig.update_layout(
            **get_plotly_layout(legend=dict(orientation="h", y=1.12, x=0, bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)")),
            title=dict(text="Distribusi Bulanan", font=dict(size=15, color="#e2e8f0")),
        )
        fig.update_yaxes(title_text="Jumlah Perjalanan", secondary_y=False,
                         gridcolor="rgba(255,255,255,0.04)")
        fig.update_yaxes(title_text="Durasi (min)", secondary_y=True,
                         gridcolor="rgba(255,255,255,0.04)")
        st.plotly_chart(fig, use_container_width=True)

    # ── Row 2: Hourly + Daily ──
    c3, c4 = st.columns(2)

    with c3:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=data["hourly"]["hour"],
            y=data["hourly"]["total_trips"],
            mode="lines",
            fill="tozeroy",
            line=dict(color="#8b5cf6", width=3),
            fillcolor="rgba(139,92,246,0.15)",
            hovertemplate="Jam %{x}:00<br>Total: %{y:,.0f}<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(xaxis=dict(dtick=2, gridcolor="rgba(255,255,255,0.04)", zerolinecolor="rgba(255,255,255,0.06)")),
            title=dict(text="Distribusi per Jam", font=dict(size=15, color="#e2e8f0")),
            xaxis_title="Jam (0-23)",
            yaxis_title="Jumlah Perjalanan",
        )
        # Annotate peaks
        for peak_h in [8, 17]:
            idx = data["hourly"][data["hourly"]["hour"] == peak_h].index[0]
            fig.add_annotation(
                x=peak_h, y=data["hourly"].loc[idx, "total_trips"],
                text=f"Peak {peak_h}:00",
                showarrow=True, arrowhead=2,
                font=dict(size=10, color="#f59e0b"),
                arrowcolor="#f59e0b",
            )
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        fig = go.Figure()
        colors = ["#6366f1" if i < 5 else "#f59e0b" for i in range(7)]
        fig.add_trace(go.Bar(
            x=data["daily"]["day_name"],
            y=data["daily"]["total_trips"],
            marker=dict(color=colors, line=dict(color="rgba(255,255,255,0.1)", width=1)),
            text=[f"{v:,.0f}" for v in data["daily"]["total_trips"]],
            textposition="outside",
            textfont=dict(size=10, color="#a78bfa"),
            hovertemplate="%{x}<br>Total: %{y:,.0f}<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(),
            title=dict(text="Distribusi per Hari", font=dict(size=15, color="#e2e8f0")),
            yaxis_title="Jumlah Perjalanan",
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Insight ──
    st.markdown("""
    <div class="insight-box">
        <strong>💡 Insight Tren Penggunaan:</strong><br>
        • Puncak penggunaan terjadi di <b>tahun 2017</b> dengan 519.274 perjalanan<br>
        • Pola commuting terlihat jelas: peak jam <b>08:00</b> dan <b>17:00</b> pada weekday<br>
        • <b>Musim panas</b> (Jun-Sep) memiliki volume tertinggi, musim dingin terendah<br>
        • Weekend memiliki volume lebih rendah tapi durasi <b>60% lebih panjang</b>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────── TAB 2: POLA PERJALANAN ───────────────────
with tab2:
    st.markdown('<div class="section-title">🔍 Pola & Faktor Perjalanan</div>',
                unsafe_allow_html=True)

    # ── Row 1: Subscriber type + Duration category ──
    c1, c2 = st.columns(2)

    with c1:
        fig = go.Figure()
        fig.add_trace(go.Pie(
            labels=data["subscriber"]["subscriber_type"],
            values=data["subscriber"]["jumlah"],
            hole=0.55,
            marker=dict(colors=["#6366f1", "#f59e0b"],
                        line=dict(color="#1a1a2e", width=3)),
            textinfo="label+percent",
            textfont=dict(size=13),
            hovertemplate="%{label}<br>Jumlah: %{value:,.0f}<br>Persentase: %{percent}<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(),
            title=dict(text="Distribusi Tipe Pelanggan", font=dict(size=15, color="#e2e8f0")),
            showlegend=False,
            annotations=[dict(text="Pelanggan", x=0.5, y=0.5, font_size=14,
                              font_color="#a78bfa", showarrow=False)],
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = go.Figure()
        fig.add_trace(go.Pie(
            labels=data["duration_cat"]["duration_category"],
            values=data["duration_cat"]["total_trips"],
            hole=0.55,
            marker=dict(colors=["#22c55e", "#6366f1", "#ef4444"],
                        line=dict(color="#1a1a2e", width=3)),
            textinfo="label+percent",
            textfont=dict(size=12),
            hovertemplate="%{label}<br>Jumlah: %{value:,.0f}<br>Persentase: %{percent}<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(),
            title=dict(text="Kategori Durasi Perjalanan", font=dict(size=15, color="#e2e8f0")),
            showlegend=False,
            annotations=[dict(text="Durasi", x=0.5, y=0.5, font_size=14,
                              font_color="#a78bfa", showarrow=False)],
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Row 2: Day Type + Time of Day ──
    c3, c4 = st.columns(2)

    with c3:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=data["day_type"]["day_type"],
            y=data["day_type"]["total_trips"],
            marker=dict(color=["#6366f1", "#f59e0b"],
                        line=dict(color="rgba(255,255,255,0.1)", width=1)),
            text=[f"{v:,.0f}" for v in data["day_type"]["total_trips"]],
            textposition="outside",
            textfont=dict(size=12, color="#a78bfa"),
            hovertemplate="%{x}<br>Total: %{y:,.0f}<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(),
            title=dict(text="Weekday vs Weekend", font=dict(size=15, color="#e2e8f0")),
            yaxis_title="Jumlah Perjalanan",
        )
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        order = ["Pagi", "Siang", "Sore", "Malam"]
        tod = data["time_of_day"].set_index("time_of_day").loc[order].reset_index()
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=tod["time_of_day"],
            y=tod["total_trips"],
            marker=dict(color=["#f59e0b", "#22c55e", "#6366f1", "#64748b"],
                        line=dict(color="rgba(255,255,255,0.1)", width=1)),
            text=[f"{v:,.0f}" for v in tod["total_trips"]],
            textposition="outside",
            textfont=dict(size=12, color="#a78bfa"),
            hovertemplate="%{x}<br>Total: %{y:,.0f}<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(),
            title=dict(text="Distribusi Waktu Perjalanan", font=dict(size=15, color="#e2e8f0")),
            yaxis_title="Jumlah Perjalanan",
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Row 3: Heatmap ──
    st.markdown('<div class="section-title">🕐 Pola Penggunaan per Jam × Tipe Pelanggan</div>',
                unsafe_allow_html=True)

    pivot = data["heatmap"].pivot_table(index="subscriber_type", columns="hour",
                                        values="trips", aggfunc="sum")
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=[f"{h}:00" for h in pivot.columns],
        y=pivot.index.tolist(),
        colorscale="Purples",
        hoverongaps=False,
        hovertemplate="Jam: %{x}<br>Tipe: %{y}<br>Trips: %{z:,.0f}<extra></extra>",
    ))
    fig.update_layout(
        **get_plotly_layout(),
        title=dict(text="Heatmap: Trips per Jam × Tipe Pelanggan",
                   font=dict(size=15, color="#e2e8f0")),
        height=300,
        xaxis_title="Jam",
        yaxis_title="",
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Subscriber duration comparison ──
    c5, c6 = st.columns(2)
    with c5:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=data["subscriber"]["subscriber_type"],
            y=data["subscriber"]["avg_duration_min"],
            marker=dict(color=["#6366f1", "#f59e0b"],
                        line=dict(color="rgba(255,255,255,0.1)", width=1)),
            text=[f"{v:.1f} min" for v in data["subscriber"]["avg_duration_min"]],
            textposition="outside",
            textfont=dict(size=13, color="#a78bfa"),
            hovertemplate="%{x}<br>Durasi: %{y:.1f} min<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(),
            title=dict(text="Rata-rata Durasi per Tipe", font=dict(size=15, color="#e2e8f0")),
            yaxis_title="Durasi (menit)",
        )
        st.plotly_chart(fig, use_container_width=True)

    with c6:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=data["day_type"]["day_type"],
            y=data["day_type"]["avg_duration_min"],
            marker=dict(color=["#6366f1", "#f59e0b"],
                        line=dict(color="rgba(255,255,255,0.1)", width=1)),
            text=[f"{v:.1f} min" for v in data["day_type"]["avg_duration_min"]],
            textposition="outside",
            textfont=dict(size=13, color="#a78bfa"),
            hovertemplate="%{x}<br>Durasi: %{y:.1f} min<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(),
            title=dict(text="Rata-rata Durasi: Weekday vs Weekend",
                       font=dict(size=15, color="#e2e8f0")),
            yaxis_title="Durasi (menit)",
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Insight ──
    st.markdown("""
    <div class="insight-box">
        <strong>💡 Insight Pola Perjalanan:</strong><br>
        • <b>Customer</b> mendominasi (57.3%) dengan durasi rata-rata <b>22.5 menit</b> (wisatawan/casual)<br>
        • <b>Subscriber</b> (42.7%) berdurasi pendek <b>9.8 menit</b> — pola commuting jelas<br>
        • <b>56.6%</b> perjalanan berdurasi singkat (&lt;10 menit) → transportasi jarak dekat<br>
        • Subscriber terkonsentrasi di jam <b>rush hour</b>, Customer lebih merata di siang hari
    </div>
    """, unsafe_allow_html=True)


# ─────────────────── TAB 3: ANALISIS STASIUN ───────────────────
with tab3:
    st.markdown('<div class="section-title">🏛️ Disparitas & Pola Stasiun</div>',
                unsafe_allow_html=True)

    # ── Top Start & End Stations ──
    c1, c2 = st.columns(2)

    with c1:
        df = data["top_start"].sort_values("trip_count", ascending=True)
        short_names = [n[:35] + "…" if len(n) > 35 else n for n in df["start_station_name"]]
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=short_names,
            x=df["trip_count"],
            orientation="h",
            marker=dict(
                color=df["trip_count"],
                colorscale="Purples",
                line=dict(color="rgba(139,92,246,0.4)", width=1),
            ),
            text=[f"{v:,.0f}" for v in df["trip_count"]],
            textposition="outside",
            textfont=dict(size=10, color="#a78bfa"),
            hovertemplate="%{y}<br>Trips: %{x:,.0f}<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(margin=dict(l=200, r=60, t=50, b=40)),
            title=dict(text="Top 10 Stasiun Keberangkatan", font=dict(size=15, color="#e2e8f0")),
            height=450,
            xaxis_title="Jumlah Perjalanan",
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        df = data["top_end"].sort_values("trip_count", ascending=True)
        short_names = [n[:35] + "…" if len(n) > 35 else n for n in df["end_station_name"]]
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=short_names,
            x=df["trip_count"],
            orientation="h",
            marker=dict(
                color=df["trip_count"],
                colorscale="Purples",
                line=dict(color="rgba(139,92,246,0.4)", width=1),
            ),
            text=[f"{v:,.0f}" for v in df["trip_count"]],
            textposition="outside",
            textfont=dict(size=10, color="#a78bfa"),
            hovertemplate="%{y}<br>Trips: %{x:,.0f}<extra></extra>",
        ))
        fig.update_layout(
            **get_plotly_layout(margin=dict(l=200, r=60, t=50, b=40)),
            title=dict(text="Top 10 Stasiun Tujuan", font=dict(size=15, color="#e2e8f0")),
            height=450,
            xaxis_title="Jumlah Perjalanan",
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Top Routes ──
    st.markdown('<div class="section-title">🛤️ Rute Terpopuler</div>',
                unsafe_allow_html=True)

    df_routes = data["top_routes"].sort_values("trip_count", ascending=True)
    short_routes = [n[:50] + "…" if len(n) > 50 else n for n in df_routes["route"]]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=short_routes,
        x=df_routes["trip_count"],
        orientation="h",
        marker=dict(
            color=df_routes["trip_count"],
            colorscale=[[0, "#4c1d95"], [0.5, "#7c3aed"], [1, "#a78bfa"]],
            line=dict(color="rgba(139,92,246,0.4)", width=1),
        ),
        text=[f"{v:,.0f} trips | {d:.1f} min"
              for v, d in zip(df_routes["trip_count"], df_routes["avg_duration_min"])],
        textposition="outside",
        textfont=dict(size=10, color="#a78bfa"),
        hovertemplate="%{y}<br>Trips: %{x:,.0f}<extra></extra>",
    ))
    fig.update_layout(
        **get_plotly_layout(margin=dict(l=280, r=100, t=50, b=40)),
        title=dict(text="Top 10 Rute Perjalanan", font=dict(size=15, color="#e2e8f0")),
        height=500,
        xaxis_title="Jumlah Perjalanan",
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Insight ──
    st.markdown("""
    <div class="insight-box">
        <strong>💡 Insight Stasiun:</strong><br>
        • <b>SF Caltrain</b> mendominasi — integrasi kereta-sepeda sangat populer<br>
        • <b>Harry Bridges Plaza (Ferry Building)</b> — hub transportasi + wisata<br>
        • Rute populer berdurasi <b>rata-rata 3-8 menit</b> — komuter jarak pendek<br>
        • Perbedaan signifikan: stasiun pusat kota 10× lebih ramai dari stasiun pinggiran
    </div>
    """, unsafe_allow_html=True)


# ─────────────────── TAB 4: STATISTIK & INSIGHT ───────────────────
with tab4:
    st.markdown('<div class="section-title">📊 Statistik Deskriptif & Ringkasan</div>',
                unsafe_allow_html=True)

    # ── Descriptive Stats Table ──
    st.markdown("#### Statistik Deskriptif (Data Bersih 2014-2018)")
    desc = data["desc_stats"].copy()
    st.dataframe(
        desc.set_index("Metrik").style.format("{:,.2f}").set_properties(
            **{"text-align": "center"}
        ),
        use_container_width=True,
    )

    # ── Yearly Subscriber Breakdown ──
    st.markdown('<div class="section-title">📊 Komposisi Pelanggan per Tahun</div>',
                unsafe_allow_html=True)

    yearly_sub = data["yearly_sub"][
        (data["yearly_sub"]["year"] >= year_range[0]) &
        (data["yearly_sub"]["year"] <= year_range[1])
    ]
    fig = go.Figure()
    for stype, color in [("Customer", "#6366f1"), ("Subscriber", "#f59e0b")]:
        mask = yearly_sub["subscriber_type"] == stype
        fig.add_trace(go.Bar(
            x=yearly_sub[mask]["year"].astype(str),
            y=yearly_sub[mask]["total_trips"],
            name=stype,
            marker=dict(color=color, line=dict(color="rgba(255,255,255,0.1)", width=1)),
            hovertemplate=f"{stype}<br>Tahun %{{x}}<br>Trips: %{{y:,.0f}}<extra></extra>",
        ))
    fig.update_layout(
        **get_plotly_layout(legend=dict(orientation="h", y=1.12, x=0, bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)")),
        barmode="stack",
        title=dict(text="Komposisi Customer vs Subscriber per Tahun",
                   font=dict(size=15, color="#e2e8f0")),
        yaxis_title="Jumlah Perjalanan",
        xaxis_title="Tahun",
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Summary Findings ──
    st.markdown('<div class="section-title">🎯 Ringkasan Temuan Utama</div>',
                unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""
        <div class="insight-box">
            <strong>📈 1. Tren Penggunaan</strong><br><br>
            • Pertumbuhan signifikan 2014→2017 (+59%)<br>
            • Penurunan 2018 kemungkinan terkait perubahan sistem<br>
            • Pola musiman: puncak <b>Jun-Sep</b>, lembah <b>Des-Feb</b><br>
            • Pola harian: dual-peak pada <b>08:00</b> dan <b>17:00</b><br>
            • Weekend menunjukkan pola berbeda (leisure vs commuting)
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="insight-box">
            <strong>🏛️ 3. Disparitas Stasiun</strong><br><br>
            • Stasiun <b>Caltrain</b> mendominasi — multimodal hub<br>
            • <b>Ferry Building</b> — wisata + commuting<br>
            • Konsentrasi tinggi di <b>Financial District</b><br>
            • Stasiun pinggiran 10× lebih sepi<br>
            • <b>96.93%</b> perjalanan one-way, hanya 3.07% round-trip
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="insight-box">
            <strong>🔍 2. Pola Perjalanan</strong><br><br>
            • <b>Customer (57.3%)</b>: durasi panjang, pola leisure<br>
            • <b>Subscriber (42.7%)</b>: durasi pendek, rush hour<br>
            • Durasi median: <b>9 menit</b> — transportasi jarak pendek<br>
            • Weekday: <b>12.5 min</b> rata-rata durasi<br>
            • Weekend: <b>20.0 min</b> rata-rata durasi (+60%)
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="insight-box">
            <strong>🔮 Rekomendasi</strong><br><br>
            • Tingkatkan kapasitas stasiun <b>Caltrain</b> & <b>Ferry Building</b><br>
            • Strategi pricing berbeda untuk <b>Customer</b> vs <b>Subscriber</b><br>
            • Program khusus <b>weekend</b> (wisata/leisure)<br>
            • Redistribusi sepeda saat <b>rush hour</b><br>
            • Ekspansi ke area <b>pinggiran</b> untuk pemerataan
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════ FOOTER ═══════════════════════
st.markdown("""
<div class="footer">
    SF Bikeshare Analytics Dashboard • UAS Analisis Data Berbasis Cloud •
    Dataset: BigQuery Public Data — San Francisco Bikeshare Trips •
    Built with Streamlit & Plotly
</div>
""", unsafe_allow_html=True)
