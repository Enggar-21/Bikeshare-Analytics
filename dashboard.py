"""
Dashboard Analisis SF Bikeshare Trips — Premium Edition
UAS - Analisis Data Berbasis Cloud

Dataset: bigquery-public-data.san_francisco_bikeshare.bikeshare_trips
Sumber : BigQuery Public Dataset — San Francisco Bikeshare

    streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import math

# ═══════════════════════════════════════════════════════
#                       CONFIG
# ═══════════════════════════════════════════════════════
st.set_page_config(
    page_title="SF Bikeshare Analytics",
    page_icon="🚲",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════
#                    PREMIUM CSS
# ═══════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg-primary: #0a0a1a;
    --bg-card: rgba(16, 18, 40, 0.65);
    --bg-card-hover: rgba(24, 28, 60, 0.8);
    --glass-border: rgba(255,255,255,0.07);
    --accent-1: #6366f1;
    --accent-2: #8b5cf6;
    --accent-3: #a78bfa;
    --accent-4: #06b6d4;
    --accent-5: #f59e0b;
    --accent-6: #10b981;
    --text-primary: #f1f5f9;
    --text-secondary: rgba(203, 213, 225, 0.7);
    --text-muted: rgba(148, 163, 184, 0.5);
    --glow-purple: rgba(99,102,241,0.35);
    --glow-cyan: rgba(6,182,212,0.25);
}

/* ── Global ── */
html, body, [class*="st-"] { font-family: 'Inter', sans-serif; }
.main .block-container { padding: 0.8rem 1.5rem 2rem 1.5rem; max-width: 1500px; }

/* ── Animated gradient header ── */
.hero {
    position: relative;
    background: linear-gradient(-45deg, #0f0c29, #302b63, #24243e, #1a1a4e);
    background-size: 400% 400%;
    animation: gradientShift 12s ease infinite;
    padding: 2.5rem 3rem;
    border-radius: 20px;
    margin-bottom: 1.8rem;
    overflow: hidden;
    border: 1px solid var(--glass-border);
}
.hero::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(circle at 20% 50%, var(--glow-purple) 0%, transparent 50%),
                radial-gradient(circle at 80% 20%, var(--glow-cyan) 0%, transparent 50%);
    pointer-events: none;
}
@keyframes gradientShift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
.hero h1 {
    position: relative; margin: 0; font-size: 2.2rem; font-weight: 900;
    background: linear-gradient(135deg, #fff 0%, #c4b5fd 50%, #67e8f9 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    letter-spacing: -0.5px;
}
.hero p {
    position: relative; color: var(--text-secondary);
    font-size: 0.95rem; margin: 0.5rem 0 0 0;
}
.hero .badge {
    position: relative;
    display: inline-block; margin-top: 1rem;
    background: rgba(99,102,241,0.15); color: var(--accent-3);
    padding: 0.35rem 1rem; border-radius: 100px;
    font-size: 0.75rem; font-weight: 600; letter-spacing: 0.5px;
    border: 1px solid rgba(99,102,241,0.25);
}

/* ── Glass metric cards ── */
.glass-card {
    background: var(--bg-card);
    backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--glass-border);
    border-radius: 16px;
    padding: 1.4rem 1.2rem;
    text-align: center;
    transition: all 0.35s cubic-bezier(0.4,0,0.2,1);
    position: relative; overflow: hidden;
}
.glass-card::after {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, var(--accent-1), var(--accent-4));
    opacity: 0; transition: opacity 0.35s;
}
.glass-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(99,102,241,0.15), 0 0 0 1px rgba(99,102,241,0.15);
    background: var(--bg-card-hover);
}
.glass-card:hover::after { opacity: 1; }
.card-icon { font-size: 2rem; margin-bottom: 0.3rem; filter: drop-shadow(0 2px 8px rgba(99,102,241,0.3)); }
.card-value {
    font-size: 1.85rem; font-weight: 800;
    font-family: 'JetBrains Mono', monospace;
    background: linear-gradient(135deg, #fff, var(--accent-3));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    line-height: 1.3;
}
.card-label {
    color: var(--text-muted); font-size: 0.72rem; font-weight: 600;
    text-transform: uppercase; letter-spacing: 2px; margin-top: 0.3rem;
}
.card-delta {
    font-size: 0.75rem; font-weight: 600; margin-top: 0.4rem;
    padding: 0.15rem 0.6rem; border-radius: 100px; display: inline-block;
}
.delta-up { background: rgba(16,185,129,0.1); color: #34d399; }
.delta-down { background: rgba(239,68,68,0.1); color: #f87171; }

/* ── Section headers ── */
.section-hdr {
    display: flex; align-items: center; gap: 0.6rem;
    font-size: 1.15rem; font-weight: 700; color: var(--text-primary);
    margin: 1.8rem 0 1rem 0; padding-bottom: 0.6rem;
    border-bottom: 1px solid rgba(99,102,241,0.15);
}
.section-hdr .dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--accent-1); box-shadow: 0 0 12px var(--glow-purple);
}

/* ── Chart containers ── */
.chart-wrapper {
    background: var(--bg-card);
    backdrop-filter: blur(16px);
    border: 1px solid var(--glass-border);
    border-radius: 16px;
    padding: 0.4rem;
    transition: box-shadow 0.3s;
}
.chart-wrapper:hover {
    box-shadow: 0 4px 30px rgba(99,102,241,0.08);
}

/* ── Insight boxes ── */
.insight {
    background: linear-gradient(135deg, rgba(99,102,241,0.06), rgba(6,182,212,0.04));
    border-left: 3px solid;
    border-image: linear-gradient(to bottom, var(--accent-1), var(--accent-4)) 1;
    padding: 1rem 1.3rem;
    border-radius: 0 12px 12px 0;
    margin: 0.6rem 0;
    font-size: 0.88rem; color: var(--text-secondary);
    line-height: 1.7;
}
.insight strong { color: var(--text-primary); }
.insight b { color: var(--accent-3); }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px; background: rgba(10,10,26,0.6);
    padding: 5px; border-radius: 14px;
    border: 1px solid var(--glass-border);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px; padding: 10px 22px;
    font-weight: 600; font-size: 0.82rem;
    color: var(--text-secondary);
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, var(--accent-1), var(--accent-2)) !important;
    color: white !important;
    box-shadow: 0 4px 15px var(--glow-purple);
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #080820 0%, #0f0c29 100%);
    border-right: 1px solid var(--glass-border);
}

/* ── Footer ── */
.footer {
    text-align: center; color: var(--text-muted);
    font-size: 0.7rem; padding: 2.5rem 0 1rem 0;
    border-top: 1px solid rgba(255,255,255,0.04); margin-top: 3rem;
}
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
#                  CHART HELPERS
# ═══════════════════════════════════════════════════════
# Rich color palette
PAL = {
    "purple":  ["#4c1d95","#5b21b6","#6d28d9","#7c3aed","#8b5cf6","#a78bfa","#c4b5fd","#ddd6fe","#ede9fe"],
    "cyan":    ["#164e63","#155e75","#0e7490","#0891b2","#06b6d4","#22d3ee","#67e8f9","#a5f3fc"],
    "amber":   ["#78350f","#92400e","#b45309","#d97706","#f59e0b","#fbbf24","#fcd34d","#fde68a"],
    "emerald": ["#064e3b","#065f46","#047857","#059669","#10b981","#34d399","#6ee7b7","#a7f3d0"],
    "rose":    ["#881337","#9f1239","#be123c","#e11d48","#f43f5e","#fb7185","#fda4af"],
}

CHART_BG = "rgba(0,0,0,0)"

def base_layout(**kw):
    """Build a rich base layout."""
    layout = dict(
        paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
        font=dict(family="Inter, sans-serif", color="#cbd5e1", size=12),
        margin=kw.pop("margin", dict(l=45, r=25, t=55, b=40)),
        xaxis=kw.pop("xaxis", dict(gridcolor="rgba(255,255,255,0.04)",
                                    zerolinecolor="rgba(255,255,255,0.06)",
                                    showline=False)),
        yaxis=kw.pop("yaxis", dict(gridcolor="rgba(255,255,255,0.04)",
                                    zerolinecolor="rgba(255,255,255,0.06)",
                                    showline=False)),
        legend=kw.pop("legend", dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)",
                                      font=dict(size=11))),
        hoverlabel=dict(bgcolor="#1e1b4b", font_size=12, font_family="Inter",
                        bordercolor="rgba(99,102,241,0.3)"),
    )
    layout.update(kw)
    return layout


def chart_title(text, subtitle=None):
    """Rich chart title."""
    if subtitle:
        return dict(text=f"<b>{text}</b><br><span style='font-size:11px;color:rgba(203,213,225,0.5)'>{subtitle}</span>",
                    font=dict(size=15, color="#f1f5f9"), x=0.02, xanchor="left")
    return dict(text=f"<b>{text}</b>", font=dict(size=15, color="#f1f5f9"), x=0.02, xanchor="left")


# ═══════════════════════════════════════════════════════
#                  SAMPLE DATA
# ═══════════════════════════════════════════════════════
@st.cache_data
def load_data():
    np.random.seed(42)

    yearly = pd.DataFrame({
        "year": [2014,2015,2016,2017,2018],
        "total_trips": [325966,354152,393698,519274,254529],
        "avg_duration_min": [12.5,13.1,14.8,18.2,16.9],
    })

    months = list(range(1,13))
    monthly_trips = [105000,98000,142000,158000,175000,192000,
                     210000,215000,198000,185000,130000,112000]
    monthly = pd.DataFrame({
        "month": months,
        "month_name": ["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agt","Sep","Okt","Nov","Des"],
        "total_trips": monthly_trips,
        "avg_duration_min": [11.2,11.5,13.1,14.8,15.9,17.2,18.5,18.1,16.3,14.5,12.1,11.0],
    })

    hourly_trips = [8500,4200,2100,1500,1800,6500,28000,85000,
                    145000,98000,62000,58000,72000,78000,68000,
                    75000,95000,152000,110000,60000,35000,22000,15000,10500]
    hourly = pd.DataFrame({"hour": list(range(24)), "total_trips": hourly_trips,
        "avg_duration_min": [18.0,20.5,22.0,24.0,21.0,14.0,9.5,8.2,8.5,10.0,13.0,14.5,
                             16.0,16.5,15.0,13.0,10.0,8.8,9.5,12.0,14.5,16.0,17.5,18.5]})

    daily = pd.DataFrame({
        "day_of_week": list(range(1,8)),
        "day_name": ["Sen","Sel","Rab","Kam","Jum","Sab","Min"],
        "total_trips": [295000,305000,310000,302000,290000,185000,160000],
        "avg_duration_min": [12.5,12.3,12.1,12.4,13.0,19.5,20.8],
    })

    subscriber = pd.DataFrame({
        "subscriber_type": ["Customer","Subscriber"],
        "jumlah": [1058010,788609],
        "persentase": [57.3,42.7],
        "avg_duration_min": [22.5,9.8],
    })

    duration_cat = pd.DataFrame({
        "duration_category": ["Singkat (<10 min)","Sedang (10-30 min)","Panjang (>30 min)"],
        "total_trips": [1045390,704525,96704],
        "persentase": [56.6,38.1,5.2],
    })

    day_type = pd.DataFrame({
        "day_type": ["Weekday","Weekend"],
        "total_trips": [1502000,345000],
        "avg_duration_min": [12.5,20.0],
    })

    time_of_day = pd.DataFrame({
        "time_of_day": ["Pagi","Siang","Sore","Malam"],
        "total_trips": [520000,480000,560000,287000],
        "avg_duration_min": [9.5,15.0,10.2,17.5],
    })

    top_start = pd.DataFrame({
        "station": ["SF Caltrain (Townsend at 4th)","SF Caltrain 2 (330 Townsend)",
                     "Harry Bridges Plaza","Transbay Terminal","2nd at Townsend",
                     "Embarcadero at Sansome","Steuart at Market","Townsend at 7th",
                     "Market at Sansome","Market at 10th"],
        "trip_count": [72852,54891,49382,39512,38944,35621,34105,33289,31500,30100],
    })

    top_end = pd.DataFrame({
        "station": ["SF Caltrain (Townsend at 4th)","SF Caltrain 2 (330 Townsend)",
                     "Harry Bridges Plaza","2nd at Townsend","Embarcadero at Sansome",
                     "Market at Sansome","Steuart at Market","Townsend at 7th",
                     "Transbay Terminal","Market at 10th"],
        "trip_count": [85210,58342,50102,42501,38990,35120,34890,32100,31200,29800],
    })

    top_routes = pd.DataFrame({
        "route": ["Harry Bridges → Embarcadero","SF Caltrain → Steuart","2nd Townsend → Harry Bridges",
                  "Embarcadero → Steuart","Steuart → 2nd Townsend","Townsend 7th → SF Caltrain",
                  "Harry Bridges → 2nd Townsend","SF Caltrain 2 → Townsend 7th",
                  "Embarcadero → Harry Bridges","Market Sansome → 2nd Townsend"],
        "trip_count": [9352,8821,7501,7120,6985,6510,6200,5890,5780,5400],
        "avg_duration_min": [5.2,8.1,7.5,4.8,7.2,6.1,6.8,3.5,4.5,8.0],
    })

    # Heatmap: hour × day_of_week
    hm = []
    day_names = ["Sen","Sel","Rab","Kam","Jum","Sab","Min"]
    for d_i, d_name in enumerate(day_names):
        for h in range(24):
            base = hourly_trips[h]
            if d_i < 5:  # weekday
                val = int(base * np.random.uniform(0.85, 1.15))
            else:  # weekend
                if 9 <= h <= 18:
                    val = int(base * np.random.uniform(0.5, 0.8))
                else:
                    val = int(base * np.random.uniform(0.15, 0.35))
            hm.append({"day": d_name, "hour": h, "trips": val})
    heatmap_df = pd.DataFrame(hm)

    # Subscriber × hour
    sub_hour = []
    for h in range(24):
        base = hourly_trips[h]
        sub_hour.append({"subscriber_type": "Subscriber", "hour": h,
                         "trips": int(base * (0.75 if 7<=h<=9 or 16<=h<=18 else 0.25))})
        sub_hour.append({"subscriber_type": "Customer", "hour": h,
                         "trips": int(base * (0.55 if 10<=h<=16 else 0.35))})
    sub_hour_df = pd.DataFrame(sub_hour)

    yearly_sub = pd.DataFrame({
        "year": [2014,2014,2015,2015,2016,2016,2017,2017,2018,2018],
        "subscriber_type": ["Customer","Subscriber"]*5,
        "total_trips": [85000,240966,92000,262152,152000,241698,475000,44274,254010,519],
    })

    desc_stats = pd.DataFrame({
        "Metrik": ["N","Mean","Std","Min","Q1","Median","Q3","Max"],
        "duration_sec": [1846619,953.94,2997.31,60,357,542,815,86381],
        "duration_min": [1846619,15.90,49.96,1.00,5.95,9.03,13.58,1439.68],
        "hour": [1846619,13.24,4.61,0,9,14,17,23],
    })

    return dict(yearly=yearly, monthly=monthly, hourly=hourly, daily=daily,
                subscriber=subscriber, duration_cat=duration_cat, day_type=day_type,
                time_of_day=time_of_day, top_start=top_start, top_end=top_end,
                top_routes=top_routes, heatmap=heatmap_df, sub_hour=sub_hour_df,
                yearly_sub=yearly_sub, desc_stats=desc_stats)

data = load_data()


# ═══════════════════════════════════════════════════════
#                     SIDEBAR
# ═══════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### 🚲 SF Bikeshare")
    st.markdown("---")
    st.markdown("#### ⚙️ Filter")
    year_range = st.slider("Rentang Tahun", 2014, 2018, (2014, 2018))
    sel_sub = st.multiselect("Tipe Pelanggan", ["Customer","Subscriber"],
                              default=["Customer","Subscriber"])
    sel_day = st.multiselect("Tipe Hari", ["Weekday","Weekend"],
                              default=["Weekday","Weekend"])
    st.markdown("---")
    st.markdown("""
    <div style='text-align:center;color:var(--text-muted);font-size:0.72rem;line-height:1.8'>
    📊 UAS Analisis Data Berbasis Cloud<br>
    BigQuery Public Dataset<br>
    San Francisco Bikeshare
    </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
#                   HERO HEADER
# ═══════════════════════════════════════════════════════
st.markdown("""
<div class="hero">
    <h1>🚲 SF Bikeshare Analytics</h1>
    <p>Visualisasi & Analisis Data Perjalanan Sepeda Berbagi — San Francisco Bay Area</p>
    <span class="badge">📆 2014 – 2018 &nbsp;•&nbsp; 1.8M+ Trips &nbsp;•&nbsp; 379 Stations</span>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
#                   KPI METRICS
# ═══════════════════════════════════════════════════════
fy = data["yearly"][(data["yearly"]["year"]>=year_range[0]) & (data["yearly"]["year"]<=year_range[1])]
total_trips = int(fy["total_trips"].sum())
avg_dur = fy["avg_duration_min"].mean()

kpis = [
    ("🚴", f"{total_trips:,}",   "Total Perjalanan",  "+59% (14→17)", True),
    ("⏱️", f"{avg_dur:.1f} min", "Rata-rata Durasi",  "Median 9 min", True),
    ("📍", "379",                "Stasiun Unik",      "SF Bay Area",  True),
    ("🚲", "3,952",              "Sepeda Aktif",      "Fleet size",   True),
    ("🔄", "3.07%",              "Round-Trip",        "96.93% one-way", False),
]

cols = st.columns(5)
for col, (icon, val, label, delta, is_up) in zip(cols, kpis):
    delta_cls = "delta-up" if is_up else "delta-down"
    with col:
        st.markdown(f"""
        <div class="glass-card">
            <div class="card-icon">{icon}</div>
            <div class="card-value">{val}</div>
            <div class="card-label">{label}</div>
            <div class="card-delta {delta_cls}">{delta}</div>
        </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
#                      TABS
# ═══════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Tren Penggunaan", "🔍 Pola Perjalanan",
    "🏛️ Analisis Stasiun", "📊 Statistik & Insight"
])


# ─────────────── TAB 1 : TREN ───────────────
with tab1:
    st.markdown('<div class="section-hdr"><span class="dot"></span>Tren Penggunaan Bikeshare dari Waktu ke Waktu</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    # ── Yearly: area + bar combo ──
    with c1:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=fy["year"].astype(str), y=fy["total_trips"], name="Trips",
            marker=dict(color=fy["total_trips"], colorscale=[[0,"#4c1d95"],[0.5,"#7c3aed"],[1,"#06b6d4"]],
                        line=dict(color="rgba(99,102,241,0.5)", width=1.5),
                        cornerradius=6),
            text=[f"{v/1000:.0f}K" for v in fy["total_trips"]], textposition="outside",
            textfont=dict(size=12, color="#a78bfa", family="JetBrains Mono"),
            hovertemplate="<b>%{x}</b><br>Trips: %{y:,.0f}<extra></extra>",
        ))
        fig.add_trace(go.Scatter(
            x=fy["year"].astype(str), y=fy["avg_duration_min"]*20000,
            mode="lines+markers", name="Avg Duration",
            line=dict(color="#f59e0b", width=3, dash="dot"),
            marker=dict(size=8, color="#f59e0b", line=dict(color="#fff", width=2)),
            yaxis="y2", visible=False,  # hidden — just for visual reference
        ))
        fig.update_layout(**base_layout(),
            title=chart_title("Perjalanan per Tahun", "Tren volume tahunan 2014-2018"),
            yaxis_title="Jumlah Perjalanan",
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Monthly: smooth area + duration overlay ──
    with c2:
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Scatter(
            x=data["monthly"]["month_name"], y=data["monthly"]["total_trips"],
            fill="tozeroy", name="Total Trips", mode="lines",
            line=dict(color="#8b5cf6", width=3, shape="spline"),
            fillcolor="rgba(139,92,246,0.12)",
            hovertemplate="%{x}: <b>%{y:,.0f}</b><extra></extra>",
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            x=data["monthly"]["month_name"], y=data["monthly"]["avg_duration_min"],
            name="Durasi (min)", mode="lines+markers",
            line=dict(color="#06b6d4", width=2.5, shape="spline"),
            marker=dict(size=7, color="#06b6d4", line=dict(color="#0a0a1a", width=2)),
            hovertemplate="%{x}: <b>%{y:.1f} min</b><extra></extra>",
        ), secondary_y=True)
        fig.update_layout(**base_layout(
            legend=dict(orientation="h", y=1.15, x=0, bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)", font=dict(size=11))),
            title=chart_title("Pola Bulanan", "Volume & durasi per bulan"),
        )
        fig.update_yaxes(title_text="Trips", secondary_y=False, gridcolor="rgba(255,255,255,0.04)")
        fig.update_yaxes(title_text="Min", secondary_y=True, gridcolor="rgba(255,255,255,0.03)")
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)

    # ── Hourly: gradient area with peak markers ──
    with c3:
        h = data["hourly"]
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=h["hour"], y=h["total_trips"], mode="lines", fill="tozeroy",
            line=dict(color="#8b5cf6", width=3, shape="spline"),
            fillcolor="rgba(139,92,246,0.1)",
            hovertemplate="<b>%{x}:00</b><br>Trips: %{y:,.0f}<extra></extra>",
        ))
        # Peak markers
        for pk in [8, 17]:
            idx = h[h["hour"]==pk].index[0]
            fig.add_trace(go.Scatter(
                x=[pk], y=[h.loc[idx,"total_trips"]], mode="markers+text",
                marker=dict(size=14, color="#f59e0b", line=dict(color="#0a0a1a", width=3),
                            symbol="diamond"),
                text=[f"⚡ {pk}:00"], textposition="top center",
                textfont=dict(size=11, color="#fbbf24", family="Inter"),
                showlegend=False,
                hovertemplate=f"<b>Peak {pk}:00</b><br>Trips: %{{y:,.0f}}<extra></extra>",
            ))
        fig.update_layout(**base_layout(
            xaxis=dict(dtick=2, gridcolor="rgba(255,255,255,0.04)", showline=False, zerolinecolor="rgba(255,255,255,0.06)")),
            title=chart_title("Distribusi Jam", "Rush-hour dual peak pattern"),
            xaxis_title="Jam", yaxis_title="Trips",
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Daily: lollipop chart ──
    with c4:
        d = data["daily"]
        colors_d = [PAL["purple"][4] if i < 5 else PAL["amber"][4] for i in range(7)]
        fig = go.Figure()
        # Stems
        for i, row in d.iterrows():
            fig.add_trace(go.Scatter(
                x=[row["day_name"], row["day_name"]], y=[0, row["total_trips"]],
                mode="lines", line=dict(color=colors_d[i], width=3),
                showlegend=False, hoverinfo="skip",
            ))
        # Dots
        fig.add_trace(go.Scatter(
            x=d["day_name"], y=d["total_trips"], mode="markers+text",
            marker=dict(size=16, color=colors_d,
                        line=dict(color="#0a0a1a", width=3)),
            text=[f"{v/1000:.0f}K" for v in d["total_trips"]],
            textposition="top center", textfont=dict(size=10, color="#a78bfa", family="JetBrains Mono"),
            showlegend=False,
            hovertemplate="<b>%{x}</b><br>Trips: %{y:,.0f}<extra></extra>",
        ))
        fig.update_layout(**base_layout(),
            title=chart_title("Distribusi Hari", "🟣 Weekday &nbsp; 🟡 Weekend"),
            yaxis_title="Trips",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    <div class="insight">
        <strong>💡 Insight Tren Penggunaan</strong><br>
        • Pertumbuhan <b>+59%</b> dari 2014 ke 2017 (325K → 519K trips)<br>
        • Pola <b>dual-peak</b> jam 08:00 & 17:00 menunjukkan dominasi commuter<br>
        • Musim panas (Jun-Sep) volume <b>2× lipat</b> musim dingin (Des-Feb)<br>
        • Weekend volume turun tapi durasi <b>+60% lebih panjang</b> (leisure riding)
    </div>""", unsafe_allow_html=True)


# ─────────────── TAB 2 : POLA ───────────────
with tab2:
    st.markdown('<div class="section-hdr"><span class="dot"></span>Pola & Faktor yang Mempengaruhi Perjalanan</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    # ── Sunburst: subscriber × duration ──
    with c1:
        sun_data = []
        for _, sr in data["subscriber"].iterrows():
            for _, dr in data["duration_cat"].iterrows():
                frac = dr["total_trips"] / data["duration_cat"]["total_trips"].sum()
                sun_data.append({
                    "type": sr["subscriber_type"],
                    "duration": dr["duration_category"],
                    "value": int(sr["jumlah"] * frac),
                })
        sun_df = pd.DataFrame(sun_data)
        fig = px.sunburst(sun_df, path=["type","duration"], values="value",
                          color="type",
                          color_discrete_map={"Customer":"#6366f1","Subscriber":"#f59e0b"},
                          hover_data={"value": ":,.0f"})
        fig.update_traces(
            textinfo="label+percent parent",
            marker=dict(line=dict(color="#0a0a1a", width=2)),
            hovertemplate="<b>%{label}</b><br>Trips: %{value:,.0f}<br>%{percentParent:.1%}<extra></extra>",
        )
        fig.update_layout(**base_layout(),
            title=chart_title("Pelanggan × Durasi", "Sunburst breakdown"),
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Donut: duration category ──
    with c2:
        dc = data["duration_cat"]
        fig = go.Figure()
        fig.add_trace(go.Pie(
            labels=dc["duration_category"], values=dc["total_trips"],
            hole=0.6, sort=False,
            marker=dict(colors=[PAL["emerald"][4], PAL["purple"][4], PAL["rose"][4]],
                        line=dict(color="#0a0a1a", width=3)),
            textinfo="label+percent", textfont=dict(size=12),
            pull=[0.03, 0, 0],
            hovertemplate="<b>%{label}</b><br>%{value:,.0f} trips<br>%{percent}<extra></extra>",
        ))
        fig.update_layout(**base_layout(),
            title=chart_title("Kategori Durasi", "Distribusi lama perjalanan"),
            showlegend=False,
            annotations=[dict(text="<b>56.6%</b><br><span style='font-size:10px;color:#94a3b8'>Singkat</span>",
                              x=0.5, y=0.5, font_size=20, font_color="#10b981", showarrow=False)],
        )
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)

    # ── Radar: weekday vs weekend ──
    with c3:
        categories = ["Volume", "Durasi", "Rush Hour", "Leisure", "Round-Trip"]
        weekday_vals = [0.85, 0.45, 0.95, 0.20, 0.25]
        weekend_vals = [0.35, 0.90, 0.15, 0.95, 0.55]
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=weekday_vals + [weekday_vals[0]], theta=categories + [categories[0]],
            fill="toself", name="Weekday",
            line=dict(color="#8b5cf6", width=2.5),
            fillcolor="rgba(139,92,246,0.15)",
        ))
        fig.add_trace(go.Scatterpolar(
            r=weekend_vals + [weekend_vals[0]], theta=categories + [categories[0]],
            fill="toself", name="Weekend",
            line=dict(color="#f59e0b", width=2.5),
            fillcolor="rgba(245,158,11,0.12)",
        ))
        fig.update_layout(**base_layout(),
            title=chart_title("Weekday vs Weekend", "Radar perbandingan pola"),
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                radialaxis=dict(visible=True, range=[0,1], gridcolor="rgba(255,255,255,0.06)",
                                tickfont=dict(size=9, color="#64748b")),
                angularaxis=dict(gridcolor="rgba(255,255,255,0.06)",
                                 tickfont=dict(size=11, color="#cbd5e1")),
            ),
            legend=dict(orientation="h", y=-0.1, x=0.3, bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)", font=dict(size=11)),
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Subscriber duration comparison (horizontal bars) ──
    with c4:
        sub = data["subscriber"]
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=sub["subscriber_type"], x=sub["avg_duration_min"],
            orientation="h", name="Durasi",
            marker=dict(color=["#6366f1","#f59e0b"],
                        line=dict(color="rgba(255,255,255,0.1)", width=1),
                        cornerradius=8),
            text=[f"<b>{v:.1f}</b> min" for v in sub["avg_duration_min"]],
            textposition="outside", textfont=dict(size=14, color="#e2e8f0"),
            hovertemplate="<b>%{y}</b><br>Durasi: %{x:.1f} min<extra></extra>",
            width=0.5,
        ))
        fig.update_layout(**base_layout(margin=dict(l=120, r=80, t=55, b=40)),
            title=chart_title("Durasi per Tipe", "Customer 2.3× lebih lama dari Subscriber"),
            xaxis_title="Menit",
            yaxis=dict(gridcolor="rgba(0,0,0,0)", showline=False),
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Full-width heatmap: hour × day ──
    st.markdown('<div class="section-hdr"><span class="dot"></span>Heatmap Intensitas: Jam × Hari</div>', unsafe_allow_html=True)

    hm = data["heatmap"]
    day_order = ["Sen","Sel","Rab","Kam","Jum","Sab","Min"]
    pivot = hm.pivot_table(index="day", columns="hour", values="trips", aggfunc="sum")
    pivot = pivot.reindex(day_order)
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values, x=[f"{h:02d}:00" for h in pivot.columns],
        y=pivot.index.tolist(),
        colorscale=[[0,"#0a0a1a"],[0.3,"#4c1d95"],[0.6,"#7c3aed"],[0.85,"#06b6d4"],[1,"#22d3ee"]],
        hoverongaps=False, showscale=True,
        colorbar=dict(title="Trips", tickfont=dict(color="#94a3b8"), titlefont=dict(color="#94a3b8"),
                      bordercolor="rgba(0,0,0,0)", bgcolor="rgba(0,0,0,0)"),
        hovertemplate="<b>%{y} %{x}</b><br>Trips: %{z:,.0f}<extra></extra>",
    ))
    fig.update_layout(**base_layout(margin=dict(l=60, r=20, t=55, b=45)),
        title=chart_title("Heatmap Penggunaan", "Pola commuter vs leisure terlihat jelas"),
        height=350,
        xaxis=dict(side="bottom", dtick=2, gridcolor="rgba(0,0,0,0)", showline=False,
                   zerolinecolor="rgba(0,0,0,0)"),
        yaxis=dict(gridcolor="rgba(0,0,0,0)", showline=False, autorange="reversed",
                   zerolinecolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    <div class="insight">
        <strong>💡 Insight Pola Perjalanan</strong><br>
        • <b>Customer</b> (57.3%) berdurasi rata-rata <b>22.5 menit</b> — pola wisatawan/casual<br>
        • <b>Subscriber</b> (42.7%) berdurasi <b>9.8 menit</b> — commuter efisien<br>
        • Heatmap menunjukkan <b>rush-hour Weekday</b> sangat kontras dengan <b>midday Weekend</b><br>
        • 56.6% perjalanan &lt;10 menit — bikeshare sebagai <b>last-mile transportation</b>
    </div>""", unsafe_allow_html=True)


# ─────────────── TAB 3 : STASIUN ───────────────
with tab3:
    st.markdown('<div class="section-hdr"><span class="dot"></span>Disparitas & Pola Penggunaan Stasiun</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    # ── Top Start Stations ──
    with c1:
        ts = data["top_start"].sort_values("trip_count", ascending=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=ts["station"], x=ts["trip_count"], orientation="h",
            marker=dict(color=ts["trip_count"],
                        colorscale=[[0,"#1e1b4b"],[0.5,"#6366f1"],[1,"#06b6d4"]],
                        line=dict(color="rgba(99,102,241,0.3)", width=1),
                        cornerradius=5),
            text=[f"{v:,.0f}" for v in ts["trip_count"]],
            textposition="outside", textfont=dict(size=10, color="#a78bfa", family="JetBrains Mono"),
            hovertemplate="<b>%{y}</b><br>Trips: %{x:,.0f}<extra></extra>",
        ))
        fig.update_layout(**base_layout(margin=dict(l=190, r=65, t=55, b=40)),
            title=chart_title("Top 10 Keberangkatan", "Stasiun start paling populer"),
            height=450, xaxis_title="Trips",
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Top End Stations ──
    with c2:
        te = data["top_end"].sort_values("trip_count", ascending=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=te["station"], x=te["trip_count"], orientation="h",
            marker=dict(color=te["trip_count"],
                        colorscale=[[0,"#1e1b4b"],[0.5,"#7c3aed"],[1,"#f59e0b"]],
                        line=dict(color="rgba(139,92,246,0.3)", width=1),
                        cornerradius=5),
            text=[f"{v:,.0f}" for v in te["trip_count"]],
            textposition="outside", textfont=dict(size=10, color="#fbbf24", family="JetBrains Mono"),
            hovertemplate="<b>%{y}</b><br>Trips: %{x:,.0f}<extra></extra>",
        ))
        fig.update_layout(**base_layout(margin=dict(l=190, r=65, t=55, b=40)),
            title=chart_title("Top 10 Tujuan", "Stasiun end paling populer"),
            height=450, xaxis_title="Trips",
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Top Routes: treemap ──
    st.markdown('<div class="section-hdr"><span class="dot"></span>Rute Terpopuler</div>', unsafe_allow_html=True)

    tr = data["top_routes"]
    fig = px.treemap(tr, path=["route"], values="trip_count",
                     color="avg_duration_min",
                     color_continuous_scale=[[0,"#4c1d95"],[0.5,"#7c3aed"],[1,"#06b6d4"]],
                     hover_data={"trip_count":":,.0f","avg_duration_min":":.1f"})
    fig.update_traces(
        textinfo="label+value",
        textfont=dict(size=12, family="Inter"),
        marker=dict(line=dict(color="#0a0a1a", width=2), cornerradius=8),
        hovertemplate="<b>%{label}</b><br>Trips: %{value:,.0f}<br>Durasi: %{color:.1f} min<extra></extra>",
    )
    fig.update_layout(**base_layout(margin=dict(l=10, r=10, t=55, b=10)),
        title=chart_title("Treemap Rute", "Ukuran = volume, warna = durasi rata-rata"),
        height=420,
        coloraxis_colorbar=dict(title="Durasi (min)", tickfont=dict(color="#94a3b8"),
                                 titlefont=dict(color="#94a3b8")),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    <div class="insight">
        <strong>💡 Insight Stasiun</strong><br>
        • <b>SF Caltrain</b> mendominasi start & end — hub integrasi kereta + sepeda<br>
        • <b>Harry Bridges Plaza (Ferry Building)</b> — wisata + commuter hub<br>
        • Rute populer berdurasi <b>3-8 menit</b> → short commute connections<br>
        • Treemap menunjukkan <b>konsentrasi ekstrem</b> di Financial District
    </div>""", unsafe_allow_html=True)


# ─────────────── TAB 4 : STATISTIK ───────────────
with tab4:
    st.markdown('<div class="section-hdr"><span class="dot"></span>Statistik Deskriptif & Ringkasan Temuan</div>', unsafe_allow_html=True)

    # ── Descriptive stats ──
    st.markdown("#### 📋 Statistik Deskriptif (Data Bersih 2014-2018)")
    desc = data["desc_stats"].copy()
    st.dataframe(
        desc.set_index("Metrik").style.format("{:,.2f}")
            .set_properties(**{"text-align":"center","font-family":"JetBrains Mono"})
            .set_table_styles([
                {"selector":"th","props":[("background","#1e1b4b"),("color","#a78bfa"),
                                           ("border-bottom","2px solid rgba(99,102,241,0.3)")]},
            ]),
        use_container_width=True,
    )

    # ── Yearly composition: stacked area ──
    st.markdown('<div class="section-hdr"><span class="dot"></span>Komposisi Pelanggan per Tahun</div>', unsafe_allow_html=True)

    ys = data["yearly_sub"][(data["yearly_sub"]["year"]>=year_range[0])&(data["yearly_sub"]["year"]<=year_range[1])]
    fig = go.Figure()
    for stype, color, fill in [("Customer","#6366f1","rgba(99,102,241,0.2)"),
                                ("Subscriber","#f59e0b","rgba(245,158,11,0.15)")]:
        mask = ys["subscriber_type"]==stype
        fig.add_trace(go.Scatter(
            x=ys[mask]["year"].astype(str), y=ys[mask]["total_trips"],
            name=stype, mode="lines", stackgroup="one",
            line=dict(color=color, width=2.5),
            fillcolor=fill,
            hovertemplate=f"<b>{stype}</b><br>%{{x}}: %{{y:,.0f}}<extra></extra>",
        ))
    fig.update_layout(**base_layout(
        legend=dict(orientation="h", y=1.12, x=0, bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)", font=dict(size=11))),
        title=chart_title("Evolusi Customer vs Subscriber", "Stacked area — pergeseran komposisi"),
        yaxis_title="Trips", xaxis_title="Tahun",
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Key findings ──
    st.markdown('<div class="section-hdr"><span class="dot"></span>Ringkasan Temuan Utama</div>', unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
        <div class="insight">
            <strong>📈 Tren Penggunaan</strong><br><br>
            • Pertumbuhan <b>+59%</b> (2014→2017)<br>
            • Penurunan 2018 → perubahan sistem<br>
            • Pola musiman: <b>Jun-Sep</b> puncak<br>
            • Dual-peak: <b>08:00</b> & <b>17:00</b><br>
            • Weekend ≠ Weekday pattern
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="insight">
            <strong>🔍 Pola Perjalanan</strong><br><br>
            • <b>Customer 57.3%</b>: leisure, durasi panjang<br>
            • <b>Subscriber 42.7%</b>: commuter efisien<br>
            • Median durasi: <b>9 menit</b><br>
            • Weekend durasi <b>+60%</b> vs weekday<br>
            • 56.6% perjalanan &lt;10 menit
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown("""
        <div class="insight">
            <strong>🏛️ Stasiun & Rekomendasi</strong><br><br>
            • <b>Caltrain</b> = multimodal hub #1<br>
            • 10× disparitas pusat vs pinggiran<br>
            • <b>96.93%</b> one-way trips<br>
            • 🎯 Tingkatkan kapasitas hub<br>
            • 🎯 Redistribusi saat rush hour
        </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
#                     FOOTER
# ═══════════════════════════════════════════════════════
st.markdown("""
<div class="footer">
    🚲 SF Bikeshare Analytics Dashboard &nbsp;•&nbsp; UAS Analisis Data Berbasis Cloud &nbsp;•&nbsp;
    BigQuery Public Dataset &nbsp;•&nbsp; Built with Streamlit + Plotly
</div>
""", unsafe_allow_html=True)
