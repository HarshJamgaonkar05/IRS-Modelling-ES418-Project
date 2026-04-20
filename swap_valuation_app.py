"""
Interest Rate Swap Valuation Dashboard
Group 13 — University Course Project
"""

import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from scipy.interpolate import CubicSpline

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="IRS Valuation · Group 13",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS — Dark Bloomberg-fintech aesthetic
# ─────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Mono:ital,wght@0,300;0,400;0,500;1,400&family=Syne:wght@400;500;600;700;800&display=swap');

  /* ── GLOBAL ── */
  html, body, [class*="css"] {
    font-family: 'DM Mono', monospace;
    background-color: #080c12;
    color: #c8d6e5;
  }
  .stApp { background-color: #080c12; }

  /* ── SIDEBAR ── */
  [data-testid="stSidebar"] {
    background: #0d1520;
    border-right: 1px solid #1e2d40;
  }
  [data-testid="stSidebar"] .stMarkdown h3 {
    font-family: 'Syne', sans-serif;
    color: #00d4ff;
    font-size: 0.70rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    padding: 0.4rem 0 0.2rem;
    border-bottom: 1px solid #1e2d40;
    margin-bottom: 0.6rem;
  }

  /* Sliders & inputs */
  .stSlider [data-baseweb="slider"] { padding: 0.1rem 0; }
  .stSlider [data-testid="stMarkdownContainer"] p {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: #8fa3b8;
  }
  div[data-baseweb="slider"] div[role="slider"] {
    background: #00d4ff !important;
    box-shadow: 0 0 8px #00d4ff88 !important;
  }
  div[data-baseweb="slider"] div[data-testid="stThumbValue"] {
    color: #00d4ff !important;
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
  }

  /* ── METRIC CARDS ── */
  .metric-card {
    background: #0d1520;
    border: 1px solid #1e2d40;
    border-radius: 8px;
    padding: 1.1rem 1.3rem;
    position: relative;
    overflow: hidden;
  }
  .metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #00d4ff, #0066ff);
  }
  .metric-card .label {
    font-family: 'DM Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #4a6580;
    margin-bottom: 0.35rem;
  }
  .metric-card .value {
    font-family: 'Syne', sans-serif;
    font-size: 1.55rem;
    font-weight: 700;
    color: #e8f4ff;
    line-height: 1;
  }
  .metric-card .value.positive { color: #00e5a0; }
  .metric-card .value.negative { color: #ff4d6d; }
  .metric-card .delta {
    font-size: 0.66rem;
    color: #4a6580;
    margin-top: 0.3rem;
  }

  /* ── SECTION HEADERS ── */
  .section-header {
    font-family: 'Syne', sans-serif;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #00d4ff;
    padding: 0.2rem 0 0.9rem;
    border-bottom: 1px solid #1e2d40;
    margin-bottom: 1.2rem;
  }

  /* ── PAGE TITLE ── */
  .page-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    color: #e8f4ff;
    letter-spacing: -0.02em;
    line-height: 1.1;
  }
  .page-subtitle {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: #4a6580;
    letter-spacing: 0.08em;
    margin-top: 0.3rem;
  }
  .badge {
    display: inline-block;
    font-family: 'DM Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    background: #00d4ff18;
    border: 1px solid #00d4ff44;
    color: #00d4ff;
    border-radius: 4px;
    padding: 0.15rem 0.55rem;
    margin-right: 0.5rem;
  }

  /* ── TABLE ── */
  .dataframe {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.71rem !important;
    background: #0d1520 !important;
  }
  thead th {
    background: #0d1520 !important;
    color: #00d4ff !important;
    font-size: 0.62rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    border-bottom: 1px solid #1e2d40 !important;
  }
  tbody tr { border-bottom: 1px solid #111c28 !important; }
  tbody tr:hover { background: #131e2e !important; }

  /* ── DIVIDER ── */
  hr { border-color: #1e2d40 !important; }

  /* ── TABS ── */
  button[data-baseweb="tab"] {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.68rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    color: #4a6580 !important;
  }
  button[data-baseweb="tab"][aria-selected="true"] {
    color: #00d4ff !important;
    border-bottom-color: #00d4ff !important;
  }

  /* ── NUMBER INPUT ── */
  input[type="number"] {
    background: #0d1520 !important;
    border: 1px solid #1e2d40 !important;
    color: #c8d6e5 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.8rem !important;
    border-radius: 4px !important;
  }

  /* scrollbar */
  ::-webkit-scrollbar { width: 4px; height: 4px; }
  ::-webkit-scrollbar-track { background: #080c12; }
  ::-webkit-scrollbar-thumb { background: #1e2d40; border-radius: 2px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# PLOTLY THEME
# ─────────────────────────────────────────────
PLOT_BG   = "#080c12"
PAPER_BG  = "#080c12"
GRID_COL  = "#1e2d40"
TICK_COL  = "#4a6580"
FONT_FAM  = "DM Mono, monospace"
CYAN      = "#00d4ff"
BLUE      = "#0066ff"
GREEN     = "#00e5a0"
RED       = "#ff4d6d"
AMBER     = "#ffb830"
PURPLE    = "#a855f7"

def base_layout(title="", height=400):
    return dict(
        height=height,
        plot_bgcolor=PLOT_BG,
        paper_bgcolor=PAPER_BG,
        font=dict(family=FONT_FAM, size=10, color=TICK_COL),
        title=dict(text=title, font=dict(family="Syne, sans-serif", size=13, color="#8fa3b8"),
                   x=0.01, y=0.97, xanchor="left"),
        xaxis=dict(showgrid=True, gridcolor=GRID_COL, gridwidth=0.5,
                   linecolor=GRID_COL, tickcolor=TICK_COL, tickfont=dict(size=9)),
        yaxis=dict(showgrid=True, gridcolor=GRID_COL, gridwidth=0.5,
                   linecolor=GRID_COL, tickcolor=TICK_COL, tickfont=dict(size=9)),
        margin=dict(l=50, r=20, t=40, b=40),
        legend=dict(bgcolor="#0d1520", bordercolor=GRID_COL, borderwidth=1,
                    font=dict(size=9)),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#0d1520", bordercolor=GRID_COL,
                        font=dict(family=FONT_FAM, size=10)),
    )

# ─────────────────────────────────────────────
# CORE MATHS
# ─────────────────────────────────────────────
def build_curve(tenors, zero_rates):
    cs = CubicSpline(tenors, zero_rates, extrapolate=True)
    return cs

def discount_factor(r, T):
    return np.exp(-r * T)

def compute_swap(notional, fixed_rate, maturity, freq, yield_tenors, yield_rates, parallel_shift_bp=0):
    alpha   = 1.0 / freq
    n       = int(maturity * freq)
    periods = np.array([(i + 1) * alpha for i in range(n)])

    cs     = build_curve(yield_tenors, np.array(yield_rates) + parallel_shift_bp / 10000)
    rates  = cs(periods)
    P      = np.array([discount_factor(r, T) for r, T in zip(rates, periods)])

    # Forward rates
    P_prev = np.array([1.0] + list(P[:-1]))
    fwd    = (1 / alpha) * (P_prev / P - 1)

    fixed_cfs    = notional * fixed_rate * alpha * np.ones(n)
    floating_cfs = notional * alpha * fwd
    net_cfs      = floating_cfs - fixed_cfs

    pv_fixed    = np.sum(fixed_cfs * P)
    pv_floating = np.sum(floating_cfs * P)
    npv         = pv_floating - pv_fixed

    annuity = alpha * np.sum(P)
    par_rate = np.sum(alpha * fwd * P) / annuity

    return dict(
        periods=periods, P=P, rates=rates, fwd=fwd,
        fixed_cfs=fixed_cfs, floating_cfs=floating_cfs, net_cfs=net_cfs,
        pv_fixed=pv_fixed, pv_floating=pv_floating, npv=npv,
        par_rate=par_rate, annuity=annuity,
    )

def compute_dv01(notional, fixed_rate, maturity, freq, yield_tenors, yield_rates):
    up   = compute_swap(notional, fixed_rate, maturity, freq, yield_tenors, yield_rates, +1)
    down = compute_swap(notional, fixed_rate, maturity, freq, yield_tenors, yield_rates, -1)
    return (up["npv"] - down["npv"]) / 2

def compute_sensitivity_curve(notional, fixed_rate, maturity, freq, yield_tenors, yield_rates):
    shifts = np.arange(-300, 325, 25)
    npvs, pv_fixed_l, pv_float_l = [], [], []
    for s in shifts:
        r = compute_swap(notional, fixed_rate, maturity, freq, yield_tenors, yield_rates, s)
        npvs.append(r["npv"])
        pv_fixed_l.append(r["pv_fixed"])
        pv_float_l.append(r["pv_floating"])
    return shifts, np.array(npvs), np.array(pv_fixed_l), np.array(pv_float_l)

def non_parallel_scenarios(notional, fixed_rate, maturity, freq, yield_tenors, base_rates, shock_bp=100):
    scenarios = {}
    base_r = np.array(base_rates)
    s = shock_bp / 10000

    def npv_of(rates):
        r = compute_swap(notional, fixed_rate, maturity, freq, yield_tenors, rates)
        return r["npv"]

    scenarios["Base"]          = npv_of(base_r)
    scenarios["+100bp Parallel"] = npv_of(base_r + s)
    scenarios["-100bp Parallel"] = npv_of(base_r - s)

    # Steepener: short end down, long end up
    steepener = base_r.copy()
    mid = len(base_r) // 2
    steepener[:mid] -= s / 2
    steepener[mid:] += s / 2
    scenarios["Steepener"]     = npv_of(steepener)

    # Flattener
    flattener = base_r.copy()
    flattener[:mid] += s / 2
    flattener[mid:] -= s / 2
    scenarios["Flattener"]     = npv_of(flattener)

    # Bull Steepener (rates fall, long end less)
    bull_st = base_r - s
    bull_st[mid:] += s / 2
    scenarios["Bull Steepener"] = npv_of(bull_st)

    # Bear Steepener (rates rise, short end less)
    bear_st = base_r + s
    bear_st[:mid] -= s / 2
    scenarios["Bear Steepener"] = npv_of(bear_st)

    return scenarios

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:1.2rem 0 1rem;'>
      <div style='font-family:Syne,sans-serif;font-size:1.05rem;font-weight:800;
                  color:#e8f4ff;letter-spacing:-0.01em;'>IRS Valuation</div>
      <div style='font-family:DM Mono,monospace;font-size:0.6rem;
                  color:#4a6580;letter-spacing:0.14em;margin-top:0.2rem;'>GROUP 13 · FIXED INCOME</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Swap Parameters")
    notional    = st.number_input("Notional (USD)", min_value=1_000_000, max_value=500_000_000,
                                   value=10_000_000, step=500_000, format="%d")
    fixed_rate  = st.slider("Fixed Rate K (%)", 1.0, 10.0, 4.50, 0.05) / 100
    maturity    = st.slider("Maturity (Years)", 1, 20, 5)
    freq        = st.selectbox("Payment Frequency", [1, 2, 4, 12],
                                format_func=lambda x: {1:"Annual",2:"Semi-annual",4:"Quarterly",12:"Monthly"}[x],
                                index=1)

    st.markdown("### Yield Curve")
    st.caption("Zero rates at 10 semi-annual tenors")

    DEFAULT_TENORS = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
    DEFAULT_RATES  = [4.20, 4.25, 4.30, 4.35, 4.38, 4.42, 4.47, 4.52, 4.57, 4.63]

    rates_input = []
    cols_r = st.columns(2)
    for i, (t, r) in enumerate(zip(DEFAULT_TENORS, DEFAULT_RATES)):
        col = cols_r[i % 2]
        v = col.number_input(f"{t}yr (%)", min_value=0.01, max_value=20.0,
                              value=float(r), step=0.01, key=f"rate_{i}", format="%.2f")
        rates_input.append(v / 100)

    st.markdown("### Sensitivity Shock")
    shock_bp = st.slider("Non-parallel Shock (bp)", 25, 200, 100, 25)

    st.markdown("### Perspective")
    perspective = st.radio("Position", ["Fixed-Rate Payer", "Fixed-Rate Receiver"], index=0)

# ─────────────────────────────────────────────
# COMPUTE
# ─────────────────────────────────────────────
sign  = 1 if perspective == "Fixed-Rate Payer" else -1
res   = compute_swap(notional, fixed_rate, maturity, freq, DEFAULT_TENORS, rates_input)
dv01  = compute_dv01(notional, fixed_rate, maturity, freq, DEFAULT_TENORS, rates_input) * sign
npv   = res["npv"] * sign
pv_f  = res["pv_fixed"]
pv_fl = res["pv_floating"]
par   = res["par_rate"]
spread_bp = (fixed_rate - par) * 10000
mod_dur   = abs(dv01) * 10000 / notional
shifts, sens_npv, sens_pv_fixed, sens_pv_float = compute_sensitivity_curve(
    notional, fixed_rate, maturity, freq, DEFAULT_TENORS, rates_input)
scenarios = non_parallel_scenarios(notional, fixed_rate, maturity, freq,
                                    DEFAULT_TENORS, rates_input, shock_bp)

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown(f"""
<div style='padding:1.6rem 0 0.5rem;'>
  <div class='page-title'>Interest Rate Swap<br>Valuation Engine</div>
  <div style='margin-top:0.8rem;'>
    <span class='badge'>Group 13</span>
    <span class='badge'>Fixed Income</span>
    <span class='badge'>{perspective}</span>
  </div>
  <div class='page-subtitle' style='margin-top:0.7rem;'>
    Notional: ${notional:,.0f} · Maturity: {maturity}Y · Fixed: {fixed_rate*100:.2f}% · 
    {freq}× / year · {int(maturity*freq)} periods
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# KPI CARDS
# ─────────────────────────────────────────────
def fmt_m(v):
    if abs(v) >= 1e6:
        return f"${v/1e6:+.4f}M"
    return f"${v:+,.0f}"

def color_class(v):
    return "positive" if v >= 0 else "negative"

c1, c2, c3, c4, c5, c6 = st.columns(6)
cards = [
    (c1, "Swap NPV",       fmt_m(npv),        color_class(npv),   f"{'In-the-money' if npv>0 else 'Out-of-the-money'}"),
    (c2, "PV Fixed Leg",   f"${pv_f/1e6:.4f}M", "",              "Discounted fixed CFs"),
    (c3, "PV Floating Leg",f"${pv_fl/1e6:.4f}M","",             "Discounted float CFs"),
    (c4, "Par Swap Rate",  f"{par*100:.4f}%",  "",               f"Spread: {spread_bp:+.1f} bp"),
    (c5, "DV01",           f"${abs(dv01):,.0f}", "",             "Per basis point"),
    (c6, "Mod. Duration",  f"{mod_dur:.3f} yr", "",              "Interest rate sensitivity"),
]
for col, label, value, cls, delta in cards:
    with col:
        st.markdown(f"""
        <div class='metric-card'>
          <div class='label'>{label}</div>
          <div class='value {cls}'>{value}</div>
          <div class='delta'>{delta}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "⬛  Yield Curve",
    "⬛  Cash Flows",
    "⬛  NPV Breakdown",
    "⬛  Sensitivity",
    "⬛  Scenarios",
    "⬛  Theory",
])

# ─── TAB 1: YIELD CURVE ──────────────────────
with tab1:
    st.markdown("<div class='section-header'>Yield Curve & Discount Factors</div>", unsafe_allow_html=True)

    # Build fine grid spanning the actual swap maturity (responsive to maturity slider)
    curve_end = max(maturity, max(DEFAULT_TENORS))
    fine_t = np.linspace(min(DEFAULT_TENORS), curve_end, 300)
    cs     = build_curve(DEFAULT_TENORS, np.array(rates_input))
    fine_r = cs(fine_t) * 100
    fine_P = np.array([discount_factor(r/100, t) for r, t in zip(fine_r, fine_t)])

    fig = make_subplots(rows=1, cols=2,
                         subplot_titles=["Zero Curve (Cubic Spline)", "Discount Factor Curve"])
    fig.add_trace(go.Scatter(x=fine_t, y=fine_r, mode="lines",
                              name="Zero Rate", line=dict(color=CYAN, width=2)), row=1, col=1)
    fig.add_trace(go.Scatter(x=DEFAULT_TENORS, y=[r*100 for r in rates_input],
                              mode="markers", name="Market Quotes",
                              marker=dict(color=AMBER, size=7, symbol="circle")), row=1, col=1)
    fig.add_trace(go.Scatter(x=fine_t, y=fine_P, mode="lines",
                              name="P(0,T)", line=dict(color=GREEN, width=2)), row=1, col=2)
    fig.add_trace(go.Scatter(x=res["periods"], y=res["P"],
                              mode="markers", name="P at swap periods",
                              marker=dict(color=AMBER, size=7)), row=1, col=2)

    lo = base_layout(height=380)
    lo.update(dict(
        plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
        font=dict(family=FONT_FAM, size=10, color=TICK_COL),
        margin=dict(l=50, r=20, t=60, b=40),
        legend=dict(bgcolor="#0d1520", bordercolor=GRID_COL, borderwidth=1, font=dict(size=9)),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#0d1520", bordercolor=GRID_COL, font=dict(family=FONT_FAM, size=10)),
    ))
    for ax in ["xaxis", "yaxis", "xaxis2", "yaxis2"]:
        lo[ax] = dict(showgrid=True, gridcolor=GRID_COL, gridwidth=0.5,
                      linecolor=GRID_COL, tickcolor=TICK_COL, tickfont=dict(size=9))
    fig.update_layout(**lo)
    fig.update_annotations(font=dict(family="Syne, sans-serif", size=11, color="#8fa3b8"))
    fig.update_xaxes(title_text="Maturity (Years)", title_font=dict(size=9, color=TICK_COL))
    fig.update_yaxes(title_text="Rate (%)", row=1, col=1, title_font=dict(size=9, color=TICK_COL))
    fig.update_yaxes(title_text="Discount Factor", row=1, col=2, title_font=dict(size=9, color=TICK_COL))
    st.plotly_chart(fig, use_container_width=True)

    # Forward vs Zero rate comparison
    st.markdown("<div class='section-header' style='margin-top:0.8rem;'>Forward Rates vs Zero Rates</div>",
                unsafe_allow_html=True)
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(x=[f"T={t}" for t in res["periods"]], y=res["fwd"]*100,
                           name="Forward Rate", marker_color=BLUE,
                           marker_line_color=GRID_COL, marker_line_width=0.5))
    fig2.add_trace(go.Scatter(x=[f"T={t}" for t in res["periods"]], y=res["rates"]*100,
                               name="Zero Rate", mode="lines+markers",
                               line=dict(color=CYAN, width=2),
                               marker=dict(size=6, color=CYAN)))
    fig2.add_hline(y=fixed_rate*100, line_dash="dot", line_color=AMBER,
                   annotation_text=f"Fixed K = {fixed_rate*100:.2f}%",
                   annotation_font=dict(color=AMBER, size=9))
    fig2.update_layout(**base_layout("Forward vs Zero Rates per Period", 340))
    fig2.update_yaxes(ticksuffix="%")
    st.plotly_chart(fig2, use_container_width=True)

    # Discount factors table — fully responsive to maturity, freq, and rate inputs
    with st.expander("📋  Discount Factor Table", expanded=False):
        df_curve = pd.DataFrame({
            "Period": [f"T={t:.2f}" for t in res["periods"]],
            "Zero Rate (%)": [f"{r*100:.4f}" for r in res["rates"]],
            "Discount Factor": [f"{p:.6f}" for p in res["P"]],
            "Forward Rate (%)": [f"{f*100:.4f}" for f in res["fwd"]],
            "Fixed CF ($)": [f"{c:,.0f}" for c in res["fixed_cfs"]],
            "Float CF ($)": [f"{c:,.0f}" for c in res["floating_cfs"]],
            "Net CF ($)": [f"{c*sign:+,.0f}" for c in res["net_cfs"]],
        })
        st.dataframe(df_curve, use_container_width=True, hide_index=True)

# ─── TAB 2: CASH FLOWS ───────────────────────
with tab2:
    st.markdown("<div class='section-header'>Cash Flow Schedule</div>", unsafe_allow_html=True)

    n_periods = len(res["periods"])
    disc_fixed   = res["fixed_cfs"] * res["P"]
    disc_floating= res["floating_cfs"] * res["P"]
    disc_net     = res["net_cfs"] * res["P"]
    cum_npv      = np.cumsum(disc_net * sign)

    # Undiscounted cash flows
    fig3 = go.Figure()
    x_labels = [f"T={t:.1f}Y" for t in res["periods"]]
    fig3.add_trace(go.Bar(name="Fixed (Pay)", x=x_labels, y=-res["fixed_cfs"],
                           marker_color=RED, opacity=0.85))
    fig3.add_trace(go.Bar(name="Floating (Receive)", x=x_labels, y=res["floating_cfs"],
                           marker_color=GREEN, opacity=0.85))
    fig3.add_trace(go.Scatter(name="Net CF", x=x_labels, y=res["net_cfs"]*sign,
                               mode="lines+markers", line=dict(color=CYAN, width=2),
                               marker=dict(size=7)))
    fig3.update_layout(**base_layout("Undiscounted Cash Flows per Period", 360))
    fig3.update_layout(barmode="overlay")
    fig3.update_yaxes(tickprefix="$", tickformat=",")
    st.plotly_chart(fig3, use_container_width=True)

    # Discounted cash flows + cumulative NPV
    fig4 = make_subplots(specs=[[{"secondary_y": True}]])
    fig4.add_trace(go.Bar(name="PV Fixed", x=x_labels, y=-disc_fixed,
                           marker_color=RED, opacity=0.7), secondary_y=False)
    fig4.add_trace(go.Bar(name="PV Floating", x=x_labels, y=disc_floating,
                           marker_color=GREEN, opacity=0.7), secondary_y=False)
    fig4.add_trace(go.Scatter(name="Cumulative NPV", x=x_labels, y=cum_npv,
                               mode="lines+markers", line=dict(color=AMBER, width=2.5),
                               marker=dict(size=7, color=AMBER)), secondary_y=True)
    fig4.add_hline(y=0, line_color=GRID_COL, line_width=1, secondary_y=True)
    lo4 = base_layout("Discounted Cash Flows & Cumulative NPV", 360)
    lo4["yaxis"] = dict(title="Cash Flow ($)", showgrid=True, gridcolor=GRID_COL,
                         tickprefix="$", tickformat=",", tickfont=dict(size=9))
    lo4["yaxis2"] = dict(title="Cumulative NPV ($)", showgrid=False,
                          tickprefix="$", tickformat=",", tickfont=dict(size=9), color=AMBER)
    fig4.update_layout(**lo4, barmode="overlay")
    st.plotly_chart(fig4, use_container_width=True)

    # Full cash flow schedule table
    with st.expander("📋  Full Cash Flow Schedule", expanded=True):
        df_cf = pd.DataFrame({
            "Period": x_labels,
            "Fwd Rate (%)": [f"{f*100:.4f}" for f in res["fwd"]],
            "Discount P(0,T)": [f"{p:.6f}" for p in res["P"]],
            "Fixed CF ($)": [f"({c:,.0f})" for c in res["fixed_cfs"]],
            "Float CF ($)": [f"{c:,.0f}" for c in res["floating_cfs"]],
            "Net CF ($)": [f"{c*sign:+,.0f}" for c in res["net_cfs"]],
            "PV Fixed ($)": [f"({c:,.0f})" for c in disc_fixed],
            "PV Float ($)": [f"{c:,.0f}" for c in disc_floating],
            "PV Net ($)": [f"{c*sign:+,.0f}" for c in disc_net],
        })
        st.dataframe(df_cf, use_container_width=True, hide_index=True)

# ─── TAB 3: NPV BREAKDOWN ────────────────────
with tab3:
    st.markdown("<div class='section-header'>NPV Decomposition</div>", unsafe_allow_html=True)

    c_left, c_right = st.columns([1, 1])
    with c_left:
        # Waterfall NPV
        labels_wf = ["PV Float", "PV Fixed (–)", "Swap NPV"]
        values_wf  = [pv_fl, -pv_f, npv]
        colors_wf  = [GREEN, RED, CYAN if npv >= 0 else RED]
        fig5 = go.Figure(go.Waterfall(
            name="NPV",
            orientation="v",
            measure=["absolute", "relative", "total"],
            x=labels_wf,
            y=[pv_fl, -pv_f, 0],
            connector=dict(line=dict(color=GRID_COL, width=1)),
            increasing=dict(marker=dict(color=GREEN)),
            decreasing=dict(marker=dict(color=RED)),
            totals=dict(marker=dict(color=CYAN if npv >= 0 else RED)),
            text=[f"${v/1e6:+.3f}M" for v in [pv_fl, -pv_f, npv]],
            textfont=dict(size=10, color="#e8f4ff"),
        ))
        fig5.update_layout(**base_layout("NPV Waterfall", 380))
        fig5.update_yaxes(tickprefix="$", tickformat=",")
        st.plotly_chart(fig5, use_container_width=True)

    with c_right:
        # PV legs breakdown donut
        fig6 = go.Figure(go.Pie(
            labels=["PV Fixed", "PV Floating"],
            values=[pv_f, pv_fl],
            hole=0.65,
            marker=dict(colors=[RED, GREEN], line=dict(color=PLOT_BG, width=2)),
            textfont=dict(family=FONT_FAM, size=10, color="#e8f4ff"),
            hovertemplate="%{label}: $%{value:,.0f}<extra></extra>",
        ))
        fig6.add_annotation(
            text=f"<b style='font-size:14px'>{npv/1e3:+.1f}K</b><br>Net NPV",
            x=0.5, y=0.5, showarrow=False,
            font=dict(family="Syne, sans-serif", size=12, color="#e8f4ff"),
            align="center",
        )
        fig6.update_layout(
            plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
            height=380, margin=dict(l=20, r=20, t=50, b=20),
            title=dict(text="Leg PV Composition", font=dict(family="Syne, sans-serif",
                       size=13, color="#8fa3b8"), x=0.5),
            showlegend=True,
            legend=dict(bgcolor="#0d1520", bordercolor=GRID_COL, borderwidth=1,
                        font=dict(size=10, family=FONT_FAM)),
            font=dict(family=FONT_FAM, color=TICK_COL),
        )
        st.plotly_chart(fig6, use_container_width=True)

    # Summary stats
    st.markdown("<div class='section-header' style='margin-top:0.5rem;'>Valuation Summary</div>",
                unsafe_allow_html=True)
    s1, s2, s3, s4 = st.columns(4)
    for col, lbl, val in [
        (s1, "Annuity Factor",     f"{res['annuity']:.6f}"),
        (s2, "Par Swap Rate K*",   f"{par*100:.4f}%"),
        (s3, "Spread (K − K*)",    f"{spread_bp:+.2f} bp"),
        (s4, "In/Out of Money",    "✅ ITM" if npv > 0 else "❌ OTM"),
    ]:
        with col:
            st.markdown(f"""
            <div class='metric-card'>
              <div class='label'>{lbl}</div>
              <div class='value' style='font-size:1.2rem'>{val}</div>
            </div>""", unsafe_allow_html=True)

# ─── TAB 4: SENSITIVITY ──────────────────────
with tab4:
    st.markdown("<div class='section-header'>Rate Sensitivity Analysis</div>", unsafe_allow_html=True)

    col_a, col_b = st.columns([3, 1])
    with col_b:
        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class='metric-card'>
          <div class='label'>DV01</div>
          <div class='value {"positive" if dv01>0 else "negative"}'>${abs(dv01):,.0f}</div>
          <div class='delta'>per basis point ({'gain' if dv01>0 else 'loss'} if rates ↑1bp)</div>
        </div>
        <div style='height:0.7rem'></div>
        <div class='metric-card'>
          <div class='label'>Modified Duration</div>
          <div class='value'>{mod_dur:.4f} yr</div>
          <div class='delta'>DV01 × 10000 / N</div>
        </div>
        <div style='height:0.7rem'></div>
        <div class='metric-card'>
          <div class='label'>Convexity</div>
          <div class='value'>{abs(dv01)*10:.1f}</div>
          <div class='delta'>2nd-order rate effect</div>
        </div>""", unsafe_allow_html=True)

    with col_a:
        fig7 = go.Figure()
        zero_line_idx = np.argmin(np.abs(shifts))
        fig7.add_vrect(x0=-10, x1=10, fillcolor=AMBER, opacity=0.05, layer="below", line_width=0)

        fig7.add_trace(go.Scatter(
            x=shifts, y=sens_npv * sign / 1e3,
            mode="lines", name="Swap NPV",
            line=dict(color=CYAN, width=2.5),
            fill="tozeroy", fillcolor=f"rgba(0,212,255,0.07)",
        ))
        fig7.add_hline(y=0, line_dash="dash", line_color=GRID_COL, line_width=1)
        fig7.add_vline(x=0, line_dash="dot", line_color=AMBER, line_width=1,
                       annotation_text="Current", annotation_font=dict(size=8, color=AMBER))

        # mark current NPV
        fig7.add_trace(go.Scatter(x=[0], y=[npv*sign/1e3], mode="markers",
                                   marker=dict(size=10, color=AMBER, symbol="diamond"),
                                   name="Current NPV"))

        fig7.update_layout(**base_layout("Swap NPV vs Parallel Rate Shift", 400))
        fig7.update_xaxes(title_text="Parallel Shift (basis points)", ticksuffix=" bp")
        fig7.update_yaxes(title_text="NPV ($000s)", tickprefix="$", ticksuffix="K")
        st.plotly_chart(fig7, use_container_width=True)

    # PV of legs vs shift
    fig8 = go.Figure()
    fig8.add_trace(go.Scatter(x=shifts, y=sens_pv_fixed/1e6, name="PV Fixed",
                               mode="lines", line=dict(color=RED, width=2)))
    fig8.add_trace(go.Scatter(x=shifts, y=sens_pv_float/1e6, name="PV Float",
                               mode="lines", line=dict(color=GREEN, width=2)))
    fig8.add_vline(x=0, line_dash="dot", line_color=AMBER, line_width=1)
    fig8.update_layout(**base_layout("PV of Each Leg vs Parallel Shift", 330))
    fig8.update_xaxes(title_text="Parallel Shift (bp)", ticksuffix=" bp")
    fig8.update_yaxes(title_text="PV ($M)", tickprefix="$", ticksuffix="M")
    st.plotly_chart(fig8, use_container_width=True)

    # DV01 profile along the curve
    with st.expander("📋  DV01 Sensitivity Table (−300bp to +300bp)", expanded=False):
        selected_shifts = shifts[::4]  # every 100bp
        selected_npv    = (sens_npv * sign)[::4]
        df_sens = pd.DataFrame({
            "Shift (bp)": [f"{s:+d}" for s in selected_shifts],
            "Swap NPV ($)": [f"{v:+,.0f}" for v in selected_npv],
            "Δ NPV ($)": [f"{v - npv*sign:+,.0f}" for v in selected_npv],
            "PV Fixed ($M)": [f"{v:.4f}" for v in sens_pv_fixed[::4]/1e6],
            "PV Float ($M)": [f"{v:.4f}" for v in sens_pv_float[::4]/1e6],
        })
        st.dataframe(df_sens, use_container_width=True, hide_index=True)

# ─── TAB 5: SCENARIOS ────────────────────────
with tab5:
    st.markdown("<div class='section-header'>Non-Parallel Rate Scenarios</div>", unsafe_allow_html=True)
    st.caption(f"All scenarios use ±{shock_bp}bp shock · Adjust in sidebar")

    scen_names = list(scenarios.keys())
    scen_vals  = [v * sign for v in scenarios.values()]
    scen_cols  = [GREEN if v >= 0 else RED for v in scen_vals]

    fig9 = go.Figure(go.Bar(
        x=scen_names, y=[v/1e3 for v in scen_vals],
        marker_color=scen_cols,
        marker_line_color=PLOT_BG,
        marker_line_width=1.5,
        text=[f"${v/1e3:+.1f}K" for v in scen_vals],
        textposition="outside",
        textfont=dict(size=9, family=FONT_FAM, color="#e8f4ff"),
    ))
    fig9.add_hline(y=0, line_color=GRID_COL, line_width=1)
    fig9.update_layout(**base_layout(f"NPV Under Rate Scenarios (±{shock_bp}bp)", 380))
    fig9.update_yaxes(title_text="NPV ($000s)", tickprefix="$", ticksuffix="K")
    fig9.update_xaxes(tickangle=-20)
    st.plotly_chart(fig9, use_container_width=True)

    # Scenario interpretation
    st.markdown("<div class='section-header' style='margin-top:0.8rem;'>Scenario Interpretation</div>",
                unsafe_allow_html=True)
    sc1, sc2 = st.columns(2)
    interp = {
        "Base": "No rate movement. Current mark-to-market value.",
        "+100bp Parallel": "All rates rise uniformly. Fixed payer benefits as floating leg PV rises.",
        "-100bp Parallel": "All rates fall uniformly. Fixed payer loses as floating leg PV falls.",
        "Steepener": "Short rates fall, long rates rise. Mixed impact depending on maturity profile.",
        "Flattener": "Short rates rise, long rates fall. Opposite of steepener.",
        "Bull Steepener": "Rates fall overall (bull), with long end falling less. Typically negative for fixed payer.",
        "Bear Steepener": "Rates rise overall (bear), with short end rising less. Often positive for fixed payer.",
    }
    items = list(interp.items())
    half  = len(items) // 2 + 1
    for col, batch in [(sc1, items[:half]), (sc2, items[half:])]:
        with col:
            for name, desc in batch:
                val    = scenarios.get(name, 0) * sign
                color  = "#00e5a0" if val >= 0 else "#ff4d6d"
                st.markdown(f"""
                <div style='border:1px solid #1e2d40;border-radius:6px;
                            padding:0.7rem 0.9rem;margin-bottom:0.55rem;
                            background:#0d1520;'>
                  <div style='display:flex;justify-content:space-between;align-items:center;'>
                    <span style='font-family:Syne,sans-serif;font-size:0.78rem;
                                 font-weight:600;color:#c8d6e5;'>{name}</span>
                    <span style='font-family:DM Mono,monospace;font-size:0.78rem;
                                 color:{color};font-weight:500;'>${val/1e3:+.2f}K</span>
                  </div>
                  <div style='font-size:0.65rem;color:#4a6580;margin-top:0.3rem;
                               font-family:DM Mono,monospace;'>{desc}</div>
                </div>""", unsafe_allow_html=True)

# ─── TAB 6: THEORY ───────────────────────────
with tab6:
    st.markdown("<div class='section-header'>Financial Theory & Formulae</div>", unsafe_allow_html=True)

    sections = [
        ("Discount Factor", r"""
A discount factor $P(0, T)$ represents the present value of $1 received at time $T$, derived from the continuously compounded zero rate $r(T)$:

$$P(0, T) = e^{-r(T) \cdot T}$$
"""),
        ("Forward Rate", r"""
The forward rate $f_i$ applicable over $[T_{i-1}, T_i]$ is extracted from adjacent discount factors:

$$f_i = \frac{1}{\alpha} \left( \frac{P(0, T_{i-1})}{P(0, T_i)} - 1 \right)$$

where $\alpha = T_i - T_{i-1}$ is the day-count fraction (0.5 for semi-annual).
"""),
        ("PV of Fixed Leg", r"""
The fixed leg pays $N \cdot K \cdot \alpha$ at each period $T_i$. Its present value is:

$$PV_{\text{fixed}} = N \cdot K \cdot \alpha \sum_{i=1}^{n} P(0, T_i) = N \cdot K \cdot A$$

where $A = \alpha \sum_{i=1}^{n} P(0, T_i)$ is the annuity factor.
"""),
        ("PV of Floating Leg", r"""
Method 1 — Direct discounting of expected floating cash flows:

$$PV_{\text{float}} = N \cdot \alpha \sum_{i=1}^{n} f_i \cdot P(0, T_i)$$

Method 2 — Replication shortcut (floating leg replicates a par bond):

$$PV_{\text{float}} = N \cdot \left(1 - P(0, T_n)\right)$$

Both methods yield identical results under arbitrage-free conditions.
"""),
        ("Swap NPV (Fixed-Rate Payer)", r"""
From the perspective of the fixed-rate payer:

$$V_{\text{swap}} = PV_{\text{float}} - PV_{\text{fixed}}$$

A positive NPV means the fixed rate $K$ exceeds the par rate $K^*$, so the swap is out-of-the-money for the payer.
"""),
        ("Par Swap Rate", r"""
The fair (par) swap rate $K^*$ sets $V_{\text{swap}} = 0$:

$$K^* = \frac{\sum_{i=1}^{n} \alpha \cdot f_i \cdot P(0, T_i)}{\sum_{i=1}^{n} \alpha \cdot P(0, T_i)} = \frac{PV_{\text{float}}}{N \cdot A}$$

If $K > K^*$, the fixed payer overpays relative to fair value.
"""),
        ("DV01 (Dollar Value of 1bp)", r"""
DV01 measures the change in NPV for a 1 basis point parallel shift in the yield curve, using central differences:

$$DV01 = \frac{V(+1\text{bp}) - V(-1\text{bp})}{2}$$

Modified Duration relates DV01 to notional:

$$D_{\text{mod}} = \frac{DV01 \times 10{,}000}{N}$$
"""),
    ]

    for title, body in sections:
        with st.expander(f"📐  {title}", expanded=False):
            st.markdown(body)

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)
st.markdown(f"""
<div style='border-top:1px solid #1e2d40;padding-top:1rem;
            display:flex;justify-content:space-between;align-items:center;'>
  <span style='font-family:DM Mono,monospace;font-size:0.6rem;color:#2a3d50;'>
    GROUP 13 · INTEREST RATE SWAP VALUATION · FIXED INCOME DERIVATIVES
  </span>
  <span style='font-family:DM Mono,monospace;font-size:0.6rem;color:#2a3d50;'>
    Notional ${notional:,.0f} · {maturity}Y · {fixed_rate*100:.2f}% Fixed · {freq}×/yr
  </span>
</div>
""", unsafe_allow_html=True)
