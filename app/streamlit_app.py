"""Aegis — configurable card-fraud analysis dashboard."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
RAW = ROOT / "data" / "raw"
OUTPUTS = ROOT / "outputs"

st.set_page_config(page_title="Aegis | Fraud Intelligence", page_icon="🛡️", layout="wide", initial_sidebar_state="expanded")

THEMES = {
    "Ink & marigold": {
        "mode": "dark", "bg": "#17151c", "sidebar": "#211d25", "surface": "#24212a", "surface2": "#2a2630",
        "text": "#f4eee5", "muted": "#b5a9aa", "line": "rgba(222,205,190,.16)", "accent": "#e8b84d",
        "accent2": "#9dc6a0", "danger": "#f18472", "purple": "#b8a5d8", "plot": "#201d25", "grid": "rgba(226,209,190,.13)",
    },
    "Chalk & persimmon": {
        "mode": "light", "bg": "#f4efe5", "sidebar": "#e9e1d4", "surface": "#fffaf1", "surface2": "#f7f0e4",
        "text": "#30252a", "muted": "#74676a", "line": "rgba(75,57,55,.16)", "accent": "#bd4f37",
        "accent2": "#276e63", "danger": "#b43f53", "purple": "#65518a", "plot": "#fffaf1", "grid": "rgba(67,49,47,.12)",
    },
}
PALETTE = THEMES["Ink & marigold"]


def apply_theme(theme_name: str) -> None:
    global PALETTE
    PALETTE = THEMES[theme_name]
    p = PALETTE
    light, dark = THEMES["Chalk & persimmon"], THEMES["Ink & marigold"]
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');
    [data-testid="stApp"] {{
      --bg:light-dark({light['bg']},{dark['bg']});--side:light-dark({light['sidebar']},{dark['sidebar']});
      --surface:light-dark({light['surface']},{dark['surface']});--surface2:light-dark({light['surface2']},{dark['surface2']});
      --ink:light-dark({light['text']},{dark['text']});--muted:light-dark({light['muted']},{dark['muted']});
      --line:light-dark({light['line']},{dark['line']});--accent:light-dark({light['accent']},{dark['accent']});
      --accent2:light-dark({light['accent2']},{dark['accent2']});--danger:light-dark({light['danger']},{dark['danger']});
      --purple:light-dark({light['purple']},{dark['purple']});--chart-muted:light-dark({light['muted']},{dark['muted']});
      --chart-ink:light-dark({light['text']},{dark['text']});--chart-grid:light-dark({light['grid']},{dark['grid']});
    }}
    html,body,#root {{background:transparent!important;color:inherit!important;}}
    html,body,#root,[data-testid="stApp"],[data-testid="stAppViewContainer"],[class*="css"],button,input,textarea {{font-family:'DM Sans',sans-serif!important;}}
    [data-testid="stApp"] {{color:var(--ink)!important;}}
    h1,h2,h3,h4 {{font-family:'Space Grotesk',sans-serif!important;letter-spacing:-.045em!important;color:var(--ink)!important;}}
    .stApp,[data-testid="stAppViewContainer"],.main {{background:var(--bg)!important;color:var(--ink)!important;}}
    [data-testid="stHeader"] {{background:transparent!important;}}
    section[data-testid="stSidebar"] {{background:var(--side)!important;border-right:1px solid var(--line);}}
    section[data-testid="stSidebar"] .block-container {{padding:1.1rem 1rem 2rem;}}
    .block-container {{max-width:1540px;padding-top:1.6rem;padding-bottom:3rem;}}
    p,label,span,small {{color:var(--ink);}}
    [data-testid="stCaptionContainer"],.stCaption {{color:var(--muted)!important;}}
    [data-testid="stTextInput"] input,[data-testid="stDateInput"] input,[data-testid="stNumberInput"] input,
    [data-testid="stSelectbox"] div[data-baseweb="select"],[data-testid="stMultiSelect"] div[data-baseweb="select"],
    input[role="combobox"],.react-aria-ComboBox [role="group"] ,
    [data-baseweb="popover"],[role="listbox"],[data-baseweb="menu"] {{background:var(--surface)!important;color:var(--ink)!important;border-color:var(--line)!important;}}
    .react-aria-ComboBox input {{background:transparent!important;color:var(--ink)!important;border:0!important;}}
    .react-aria-ComboBox button {{background:transparent!important;color:var(--ink)!important;border:0!important;}}
    [data-testid="stDateInputField"],[data-testid="stDateInputField"] [role="group"] {{background:var(--surface)!important;color:var(--ink)!important;border-color:var(--line)!important;}}
    [data-testid="stDateInputField"] [role="spinbutton"] {{color:var(--ink)!important;}}
    [role="option"] {{color:var(--ink)!important;}}
    [role="option"]:hover {{background:color-mix(in srgb,var(--accent) 18%,var(--surface))!important;}}
    [data-testid="stMultiSelect"] [data-baseweb="tag"] {{background:var(--accent)!important;color:var(--bg)!important;border-radius:7px!important;}}
    [data-testid="stMultiSelect"] [data-baseweb="tag"] * {{color:var(--bg)!important;}}
    [data-testid="stSlider"] [data-rac][style*="position: absolute"] {{background:var(--accent)!important;}}
    [data-testid="stSlider"] [data-testid="stSliderThumbValue"] {{background:var(--surface2)!important;color:var(--ink)!important;border:1px solid var(--line);}}
    [data-testid="stSlider"] [data-testid="stSliderThumbValue"] p {{color:var(--ink)!important;}}
    .stApp,[data-testid="stAppViewContainer"] {{--primary-color:var(--accent);--st-primary-color:var(--accent);}}
    [data-testid="stDataFrame"],[data-testid="stTable"] {{border:1px solid var(--line);border-radius:13px;overflow:hidden;background:var(--surface)!important;}}
    [data-testid="stMetric"] {{background:var(--surface)!important;border:1px solid var(--line);padding:13px;border-radius:14px;}}
    [data-testid="stMetricLabel"],[data-testid="stMetricValue"],[data-testid="stMetricDelta"] {{color:var(--ink)!important;}}
    [data-testid="stPlotlyChart"] .xtick text,[data-testid="stPlotlyChart"] .ytick text,
    [data-testid="stPlotlyChart"] .legend text,[data-testid="stPlotlyChart"] .gtitle,
    [data-testid="stPlotlyChart"] .g-xtitle,[data-testid="stPlotlyChart"] .g-ytitle {{fill:var(--chart-muted)!important;}}
    [data-testid="stPlotlyChart"] .annotation-text {{fill:var(--chart-ink)!important;}}
    [data-testid="stPlotlyChart"] .gridlayer path {{stroke:var(--chart-grid)!important;}}
    div.stButton>button,.stDownloadButton>button {{border-radius:10px;border:1px solid var(--accent)!important;background:color-mix(in srgb,var(--accent) 13%,var(--surface))!important;color:var(--ink)!important;transition:transform .18s ease,box-shadow .18s ease;}}
    div.stButton>button:hover,.stDownloadButton>button:hover {{transform:translateY(-2px);box-shadow:0 8px 20px color-mix(in srgb,var(--accent) 24%,transparent);}}
    [data-testid="stExpander"] {{background:var(--surface)!important;border:1px solid var(--line)!important;border-radius:13px!important;}}
    [data-testid="stRadio"] > div {{gap:6px;}}
    [data-testid="stRadio"] label {{background:var(--surface)!important;border:1px solid var(--line);padding:9px 11px!important;border-radius:10px;transition:all .18s ease;}}
    [data-testid="stRadio"] label:has(input:checked) {{border-color:var(--accent)!important;background:color-mix(in srgb,var(--accent) 14%,var(--surface))!important;box-shadow:inset 3px 0 var(--accent);}}
    [data-testid="stRadio"] label p {{font-weight:600!important;}}
    hr {{border-color:var(--line)!important;}}
    .brand {{display:flex;align-items:center;gap:12px;padding:2px 3px 15px;}}
    .brand-mark {{width:45px;height:45px;border-radius:14px 14px 18px 18px;display:grid;place-items:center;background:var(--accent2);color:var(--bg);box-shadow:4px 5px 0 color-mix(in srgb,var(--accent) 48%,transparent);}}
    .brand-mark svg {{width:30px;height:30px;stroke:currentColor;fill:none;stroke-width:2.7;stroke-linecap:round;stroke-linejoin:round;}}
    .brand-name {{color:var(--ink);font:700 19px 'Space Grotesk',sans-serif;letter-spacing:.08em;}}
    .brand-sub {{color:var(--muted);font:10px 'DM Sans',sans-serif;letter-spacing:.18em;margin-top:2px;text-transform:uppercase;}}
    .side-label,.eyebrow {{color:var(--accent)!important;letter-spacing:.14em;text-transform:uppercase;font:700 10px 'DM Sans',sans-serif;}}
    .side-footer {{border-top:1px solid var(--line);padding-top:12px;color:var(--muted);font-size:10px;line-height:1.6;}}
    .hero {{position:relative;overflow:hidden;border:1px solid var(--line);border-radius:5px 24px 5px 24px;padding:28px 32px;margin:0 0 22px;background:linear-gradient(112deg,color-mix(in srgb,var(--accent) 12%,var(--surface)),var(--surface) 57%,color-mix(in srgb,var(--purple) 10%,var(--surface)));animation:arrive .52s cubic-bezier(.2,.8,.2,1) both;}}
    .hero:after {{content:'';position:absolute;right:4%;top:-132px;width:300px;height:300px;border:1px solid color-mix(in srgb,var(--accent2) 25%,transparent);border-radius:50%;background:repeating-radial-gradient(circle,transparent 0 33px,color-mix(in srgb,var(--accent2) 13%,transparent) 34px 35px,transparent 36px 57px);opacity:.58;transform:rotate(-13deg);animation:slow-turn 35s linear infinite;pointer-events:none;}}
    .hero h1 {{margin:9px 0 5px;font-size:clamp(30px,3.3vw,46px);font-weight:700;}}
    .hero p {{color:var(--muted)!important;margin:0;max-width:720px;font-size:14px;}}
    .hero-meta {{display:flex;flex-wrap:wrap;gap:8px;margin-top:19px;position:relative;z-index:1;}}
    .pill {{border:1px solid var(--line);padding:6px 10px;border-radius:999px;color:var(--ink)!important;background:color-mix(in srgb,var(--surface2) 84%,transparent);font:600 10px 'DM Sans',sans-serif;letter-spacing:.04em;}}
    .pill-hot {{color:var(--accent)!important;border-color:var(--accent);}}
    .metric {{min-height:119px;border:1px solid var(--line);border-radius:5px 18px 5px 18px;padding:16px 16px;background:var(--surface);position:relative;overflow:hidden;animation:arrive .5s both;}}
    .metric:after {{content:'';position:absolute;right:-25px;top:-34px;width:100px;height:100px;border-radius:50%;background:var(--glow,var(--accent));filter:blur(42px);opacity:.22;}}
    .metric-label {{position:relative;z-index:1;color:var(--muted)!important;text-transform:uppercase;letter-spacing:.075em;font:700 9px 'DM Sans',sans-serif;white-space:nowrap;}}
    .metric-value {{position:relative;z-index:1;color:var(--ink)!important;font:700 25px 'Space Grotesk',sans-serif;letter-spacing:-.045em;margin-top:13px;white-space:nowrap;}}
    .metric-note {{position:relative;z-index:1;color:var(--muted)!important;font-size:10px;margin-top:3px;}}
    .section-head {{display:flex;align-items:end;justify-content:space-between;margin:25px 1px 12px;}}
    .section-head h3 {{margin:0;color:var(--ink)!important;font-size:19px;}}
    .section-head span {{color:var(--muted)!important;font:600 10px 'DM Sans',sans-serif;letter-spacing:.09em;}}
    .panel {{background:var(--surface);border:1px solid var(--line);border-radius:5px 18px 5px 18px;padding:17px 18px;}}
    .insight {{border-left:3px solid var(--accent);padding:8px 0 8px 13px;margin:7px 0;color:var(--muted)!important;font-size:12px;}}
    .insight b {{color:var(--ink)!important;}}
    .tiny {{color:var(--muted)!important;font:600 10px 'DM Sans',sans-serif;letter-spacing:.08em;}}
    @keyframes arrive {{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}
    @keyframes slow-turn {{to{{transform:rotate(347deg)}}}}
    @media (prefers-reduced-motion:reduce) {{*,*:before,*:after{{animation:none!important;transition:none!important;scroll-behavior:auto!important}}}}
    </style>
    """, unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading the portfolio…")
def load_data():
    names = ["transactions", "cards", "cardholders", "merchants"]
    data = {name: pd.read_csv(CLEAN / f"{name}.csv") for name in names}
    tx = data["transactions"]
    tx["transaction_ts"] = pd.to_datetime(tx["transaction_ts"], utc=True)
    tx["amount_inr"] = pd.to_numeric(tx["amount_inr"])
    for col in ["is_fraud", "is_international", "device_trusted"]:
        tx[col] = pd.to_numeric(tx[col]).astype(int)
    tx["response_time_ms"] = pd.to_numeric(tx["response_time_ms"])
    df = (tx.merge(data["cards"], on="card_id", validate="many_to_one")
            .merge(data["cardholders"], on="cardholder_id", validate="many_to_one")
            .merge(data["merchants"], on="merchant_id", validate="many_to_one"))
    return data, df


def money(value: float) -> str:
    if abs(value) >= 10_000_000:
        return f"₹{value/10_000_000:.2f} Cr"
    if abs(value) >= 100_000:
        return f"₹{value/100_000:.2f} L"
    if abs(value) >= 10_000:
        return f"₹{value/1_000:.1f}K"
    return f"₹{value:,.0f}"


def metric(label: str, value: str, note: str, glow: str | None = None):
    glow = glow or PALETTE["accent"]
    st.markdown(f'<div class="metric" style="--glow:{glow}"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>', unsafe_allow_html=True)


def chart_style(fig, height=340):
    p = PALETTE
    fig.update_layout(template="plotly", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="DM Sans, sans-serif", color=p["muted"], size=11),
                      title_font=dict(family="Space Grotesk, sans-serif", color=p["text"], size=14),
                      margin=dict(l=10, r=12, t=82, b=12), height=height,
                      legend=dict(orientation="h", yanchor="bottom", y=1.24, x=0, font=dict(size=10, color=p["text"])),
                      hoverlabel=dict(bgcolor=p["surface2"], bordercolor=p["accent"], font_color=p["text"]))
    fig.update_annotations(font_color=p["text"])
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=p["line"], tickfont_color=p["muted"], title_font_color=p["muted"])
    fig.update_yaxes(gridcolor=p["grid"], zeroline=False, tickfont_color=p["muted"], title_font_color=p["muted"])
    return fig


def head(eyebrow: str, title: str, subtitle: str):
    st.markdown(f'<div class="section-head"><div><div class="eyebrow">{eyebrow}</div><h3>{title}</h3></div><span>{subtitle}</span></div>', unsafe_allow_html=True)


def run_dashboard():
    required = [CLEAN / f"{n}.csv" for n in ["transactions", "cards", "cardholders", "merchants"]]
    if not all(p.exists() for p in required):
        st.error("The clean data files are missing. Run `python src/01_generate_data.py` followed by `python src/02_clean_data.py` from the project folder.")
        st.stop()
    data, base = load_data()
    try:
        theme_mode = st.context.theme.type
    except Exception:
        theme_mode = st.get_option("theme.base") or "dark"
    theme_mode = "light" if str(theme_mode).lower() == "light" else "dark"
    theme_name = "Chalk & persimmon" if theme_mode == "light" else "Ink & marigold"
    apply_theme(theme_name)

    with st.sidebar:
        st.markdown('<div class="brand"><div class="brand-mark"><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 4 40 10v12c0 10-6 17-16 22C14 39 8 32 8 22V10z"/><path d="M14 25h6l4-9 6 17 4-8h4"/></svg></div><div><div class="brand-name">AEGIS</div><div class="brand-sub">CARD SIGNAL STUDIO</div></div></div>', unsafe_allow_html=True)
        st.markdown('<div class="side-label">01 / Navigate</div>', unsafe_allow_html=True)
        page = st.radio("Navigate", ["01  Overview", "02  Fraud patterns", "03  Transaction search", "04  Data quality", "05  Velocity & cohorts", "06  Signal sandbox"], label_visibility="collapsed")
        st.markdown('<div class="side-label" style="margin:16px 0 8px">02 / Portfolio lens</div>', unsafe_allow_html=True)
        min_date, max_date = base.transaction_ts.min().date(), base.transaction_ts.max().date()
        date_range = st.date_input("Activity window", value=(min_date, max_date), min_value=min_date, max_value=max_date)
        with st.expander("Geography & merchant", expanded=False):
            regions = st.multiselect("Cardholder region", sorted(base.home_region.unique()), default=sorted(base.home_region.unique()))
            categories = st.multiselect("Merchant category", sorted(base.merchant_category.unique()), default=sorted(base.merchant_category.unique()))
        with st.expander("Payment behavior", expanded=False):
            channels = st.multiselect("Payment channel", sorted(base.channel.unique()), default=sorted(base.channel.unique()))
            statuses = st.multiselect("Authorization", sorted(base.authorization_status.unique()), default=sorted(base.authorization_status.unique()))
        lo, hi = float(base.amount_inr.min()), float(base.amount_inr.max())
        amount_range = st.slider("Amount band · INR", min_value=0.0, max_value=float(np.ceil(hi / 500) * 500), value=(0.0, float(np.ceil(hi / 500) * 500)), step=500.0)
        fraud_only = st.toggle("Only confirmed fraud", value=False)
        st.markdown('<div class="side-footer">LIVE PORTFOLIO VIEW<br>Filters sync across every workspace.</div>', unsafe_allow_html=True)

    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date
    mask = base.transaction_ts.dt.date.between(start_date, end_date)
    mask &= base.home_region.isin(regions) if regions else False
    mask &= base.merchant_category.isin(categories) if categories else False
    mask &= base.channel.isin(channels) if channels else False
    mask &= base.authorization_status.isin(statuses) if statuses else False
    mask &= base.amount_inr.between(amount_range[0], amount_range[1])
    if fraud_only:
        mask &= base.is_fraud.eq(1)
    df = base.loc[mask].copy()
    df["hour_utc"] = df.transaction_ts.dt.hour
    df["weekday"] = df.transaction_ts.dt.day_name()
    df["month"] = df.transaction_ts.dt.tz_convert(None).dt.to_period("M").astype(str)
    fraud = df[df.is_fraud == 1]
    fraud_rate = (fraud.shape[0] / len(df) * 100) if len(df) else 0
    exposure = fraud.loc[fraud.authorization_status == "approved", "amount_inr"].sum()

    approval_rate = df.authorization_status.eq("approved").mean()
    st.markdown(f'''<div class="hero"><div class="eyebrow">AEGIS / PAYMENTS RISK</div><h1>{page.split('  ', 1)[-1]}</h1><p>Read the shape of activity across time, place, payment behavior, and merchant networks.</p><div class="hero-meta"><span class="pill pill-hot">{len(df):,} EVENTS IN VIEW</span><span class="pill">{start_date:%d %b %Y} — {end_date:%d %b %Y}</span><span class="pill">INDIA · INR</span><span class="pill">{approval_rate:.1%} APPROVAL</span></div></div>''', unsafe_allow_html=True)
    if df.empty:
        st.info("No transactions match the current filter combination. Widen the date, geography, category, or amount selections.")
        st.stop()

    if page.startswith("01"):
        c = st.columns(4, gap="small")
        with c[0]: metric("Events", f"{len(df):,}", f"{df.card_id.nunique():,} active cards", PALETTE["accent2"])
        with c[1]: metric("Purchase volume", money(df.amount_inr.sum()), "Transaction value · INR", PALETTE["accent2"])
        with c[2]: metric("Fraud rate", f"{fraud_rate:.2f}%", f"{len(fraud):,} labeled events", PALETTE["accent"])
        with c[3]: metric("Approved exposure", money(exposure), "Approved fraud · INR", PALETTE["danger"])

        head("Portfolio pulse", "Activity and exposure", "MONTHLY PERFORMANCE · UTC")
        left, right = st.columns([1.65, 1], gap="medium")
        with left:
            mon = df.groupby("month", as_index=False).agg(transactions=("transaction_id", "count"), spend=("amount_inr", "sum"), frauds=("is_fraud", "sum"))
            mon["fraud_rate"] = 100 * mon.frauds / mon.transactions
            fig = go.Figure()
            fig.add_trace(go.Bar(x=mon.month, y=mon.transactions, name="Transactions", marker_color=PALETTE["purple"], yaxis="y"))
            fig.add_trace(go.Scatter(x=mon.month, y=mon.fraud_rate, name="Fraud rate", mode="lines+markers", line=dict(color=PALETTE["accent"], width=3), marker=dict(size=7), yaxis="y2"))
            fig.update_layout(title="Transaction flow with fraud-rate overlay", yaxis=dict(title="Events", gridcolor="rgba(130,160,180,.12)"), yaxis2=dict(title="Fraud %", overlaying="y", side="right", showgrid=False), bargap=.35)
            st.plotly_chart(chart_style(fig, 350), width="stretch")
        with right:
            ch = df.groupby("channel", as_index=False).agg(count=("transaction_id", "count"), frauds=("is_fraud", "sum"))
            ch["fraud_rate"] = ch.frauds / ch["count"] * 100
            fig = px.bar(ch.sort_values("fraud_rate"), x="fraud_rate", y="channel", orientation="h", color="fraud_rate", color_continuous_scale=[PALETTE["surface2"], PALETTE["accent2"], PALETTE["accent"]], text=ch.sort_values("fraud_rate").fraud_rate.map(lambda x: f"{x:.2f}%"), hover_data={"count": True, "frauds": True})
            fig.update_layout(title="Fraud rate by payment channel", coloraxis_showscale=False, xaxis_title="Fraud rate (%)", yaxis_title="")
            st.plotly_chart(chart_style(fig, 350), width="stretch")

        lower1, lower2 = st.columns([1, 1], gap="medium")
        with lower1:
            head("Where patterns emerge", "Category risk map", "SORTED BY FRAUD RATE")
            cat = df.groupby("merchant_category", as_index=False).agg(transactions=("transaction_id", "count"), frauds=("is_fraud", "sum"))
            cat["fraud_rate"] = 100 * cat.frauds / cat.transactions
            fig = px.bar(cat.sort_values("fraud_rate"), x="fraud_rate", y="merchant_category", orientation="h", color="fraud_rate", color_continuous_scale=[PALETTE["surface2"], PALETTE["purple"], PALETTE["danger"]], hover_data=["transactions", "frauds"])
            fig.update_layout(coloraxis_showscale=False, xaxis_title="Fraud rate (%)", yaxis_title="")
            st.plotly_chart(chart_style(fig, 400), width="stretch")
        with lower2:
            head("Signal quality", "Fraud amount distribution", "LEGITIMATE VS FLAGGED")
            sample = df.copy()
            sample["label"] = np.where(sample.is_fraud.eq(1), "Confirmed fraud", "Other transactions")
            fig = px.box(sample, x="label", y="amount_inr", color="label", color_discrete_map={"Other transactions": PALETTE["accent2"], "Confirmed fraud": PALETTE["danger"]}, points=False, log_y=True)
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Transaction value · INR (log scale)")
            st.plotly_chart(chart_style(fig, 400), width="stretch")

        head("Quick read", "Signals in the selected slice", "FILTER-AWARE OBSERVATIONS")
        top_channel = df.groupby("channel").is_fraud.mean().mul(100).sort_values(ascending=False)
        top_region = df.groupby("home_region").is_fraud.mean().mul(100).sort_values(ascending=False)
        a, b, c = st.columns(3)
        a.markdown(f'<div class="panel"><div class="eyebrow">CHANNEL SIGNAL</div><div class="insight">Highest observed rate: <b>{top_channel.index[0]}</b> at <b>{top_channel.iloc[0]:.2f}%</b>.</div></div>', unsafe_allow_html=True)
        b.markdown(f'<div class="panel"><div class="eyebrow">REGIONAL SIGNAL</div><div class="insight">Highest observed rate: <b>{top_region.index[0]}</b> at <b>{top_region.iloc[0]:.2f}%</b>.</div></div>', unsafe_allow_html=True)
        c.markdown(f'<div class="panel"><div class="eyebrow">VALUE AT RISK</div><div class="insight"><b>{money(exposure)}</b> in approved fraud amount for this view.</div></div>', unsafe_allow_html=True)

    elif page.startswith("02"):
        head("Pattern lab", "How fraud patterns differ", "TEMPORAL · GEOGRAPHIC · TYPOLOGY")
        c1, c2, c3, c4 = st.columns(4)
        with c1: metric("Fraud events", f"{len(fraud):,}", "Within current selection", PALETTE["danger"])
        with c2: metric("Fraud rate", f"{fraud_rate:.2f}%", "Fraud / all in-scope events", PALETTE["accent"])
        with c3: metric("Median fraud ticket", money(fraud.amount_inr.median() if len(fraud) else 0), "INR · labeled transactions", PALETTE["purple"])
        with c4: metric("Cross-border share", f"{fraud.is_international.mean():.1%}" if len(fraud) else "0.0%", "Among labeled fraud events", PALETTE["accent2"])
        p1, p2 = st.columns([1.12, 1], gap="medium")
        with p1:
            typ = fraud.fraud_type.replace("", "unspecified").value_counts().rename_axis("typology").reset_index(name="events")
            if len(typ):
                fig = px.pie(typ, names="typology", values="events", hole=.69, color_discrete_sequence=[PALETTE["accent"], PALETTE["purple"], PALETTE["accent2"], PALETTE["danger"], "#6699c8"])
                fig.update_traces(textposition="outside", textinfo="label+percent", marker=dict(line=dict(color=PALETTE["bg"], width=3)))
                fig.add_annotation(text=f"{len(fraud):,}<br><span style='font-size:11px'>events</span>", x=.5, y=.5, showarrow=False, font=dict(size=21, color=PALETTE["text"]))
                fig.update_layout(title="Fraud typology mix", showlegend=False)
                st.plotly_chart(chart_style(fig, 360), width="stretch")
            else:
                st.info("No fraud events in the current slice.")
        with p2:
            if len(fraud):
                hours = fraud.pivot_table(index="weekday", columns="hour_utc", values="transaction_id", aggfunc="count", fill_value=0)
                days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                hours = hours.reindex([d for d in days_order if d in hours.index])
                fig = px.imshow(hours, aspect="auto", color_continuous_scale=[[0, PALETTE["surface2"]], [.5, PALETTE["purple"]], [1, PALETTE["accent"]]], labels=dict(x="Hour (UTC)", y="Weekday", color="Fraud events"))
                fig.update_layout(title="Fraud timing · weekday × hour (UTC)")
                st.plotly_chart(chart_style(fig, 360), width="stretch")
        p3, p4 = st.columns(2, gap="medium")
        with p3:
            risk = df.groupby("merchant_category", as_index=False).agg(events=("transaction_id", "count"), frauds=("is_fraud", "sum"))
            risk["fraud_rate"] = risk.frauds / risk.events * 100
            fig = px.scatter(risk, x="events", y="fraud_rate", size="frauds", color="fraud_rate", text="merchant_category", color_continuous_scale="Tealrose", hover_data=["frauds"])
            fig.update_traces(textposition="top center", textfont_size=9)
            fig.update_layout(title="Category exposure · volume vs fraud rate", xaxis_title="Transaction count", yaxis_title="Fraud rate (%)", coloraxis_showscale=False)
            st.plotly_chart(chart_style(fig, 390), width="stretch")
        with p4:
            f = df.groupby("authorization_status", as_index=False).agg(events=("transaction_id", "count"), frauds=("is_fraud", "sum"))
            f["share"] = 100 * f.frauds / f.events
            fig = px.bar(f, x="authorization_status", y="share", color="authorization_status", text=f.share.map(lambda x: f"{x:.2f}%"), color_discrete_sequence=[PALETTE["accent2"], PALETTE["purple"], PALETTE["danger"], PALETTE["accent"]])
            fig.update_layout(title="Fraud share by authorization outcome", xaxis_title="", yaxis_title="Fraud rate within outcome (%)", showlegend=False)
            st.plotly_chart(chart_style(fig, 390), width="stretch")
        st.caption("Rates are descriptive of the selected records. Review event counts alongside percentages.")

    elif page.startswith("03"):
        head("Event search", "Transaction explorer", "FILTERED RECORDS · TOKENIZED IDENTIFIERS")
        query = st.text_input("Search transaction, card, or merchant ID", placeholder="e.g. TX000000123, CD000123, ME00012")
        view = df.copy()
        if query.strip():
            q = query.strip().upper()
            view = view[view.transaction_id.str.upper().str.contains(q, regex=False) | view.card_id.str.upper().str.contains(q, regex=False) | view.merchant_id.str.upper().str.contains(q, regex=False)]
        sort_col, sort_dir, limit = st.columns([1.2, 1, 1])
        with sort_col: sort_by = st.selectbox("Order rows by", ["transaction_ts", "amount_inr", "response_time_ms", "is_fraud"])
        with sort_dir: descending = st.toggle("Descending", value=True)
        with limit: row_limit = st.selectbox("Rows per page", [25, 50, 100, 250], index=1)
        view = view.sort_values(sort_by, ascending=not descending).head(row_limit)
        st.markdown(f'<div class="tiny">SHOWING {len(view):,} OF {len(df):,} MATCHING EVENTS · NO CARD NUMBERS STORED</div>', unsafe_allow_html=True)
        st.dataframe(view[["transaction_id", "transaction_ts", "card_id", "merchant_id", "merchant_category", "home_region", "channel", "amount_inr", "authorization_status", "is_fraud", "fraud_type", "is_international"]], width="stretch", hide_index=True, height=580,
                     column_config={"transaction_ts": st.column_config.DatetimeColumn("Timestamp (UTC)", format="YYYY-MM-DD HH:mm:ss"), "amount_inr": st.column_config.NumberColumn("Amount · INR", format="₹%.2f"), "is_fraud": st.column_config.CheckboxColumn("Fraud label"), "is_international": st.column_config.CheckboxColumn("International")})
        st.download_button("↓  Export current filtered slice", df.to_csv(index=False).encode("utf-8"), file_name="aegis_filtered_transactions.csv", mime="text/csv")

    elif page.startswith("04"):
        head("Trust & traceability", "Data quality control room", "RAW → CLEAN · AUDITABLE TRANSFORMATIONS")
        dq_path = CLEAN / "data_quality_log.csv"
        issue_path = CLEAN / "issues_register.csv"
        if not dq_path.exists() or not issue_path.exists():
            st.info("Quality logs are missing. Run `python src/02_clean_data.py`.")
            st.stop()
        dq = pd.read_csv(dq_path)
        issue_df = pd.read_csv(issue_path)
        raw_counts, clean_counts = {}, {}
        for name in ["cardholders", "cards", "merchants", "transactions"]:
            raw_counts[name] = len(pd.read_csv(RAW / f"{name}.csv"))
            clean_counts[name] = len(data[name])
        a,b,c,d = st.columns(4)
        with a: metric("Raw events", f"{raw_counts['transactions']:,}", "Before quality rules", PALETTE["purple"])
        with b: metric("Clean events", f"{clean_counts['transactions']:,}", "Unique, valid transaction rows", PALETTE["accent2"])
        with c: metric("Audit events", f"{len(issue_df):,}", "Row-level recorded actions", PALETTE["accent"])
        with d: metric("Issue rules", f"{len(dq):,}", "Distinct issue and action groups", PALETTE["danger"])
        l,r = st.columns([1,1], gap="medium")
        with l:
            counts = pd.DataFrame({"table": list(raw_counts), "Raw source": list(raw_counts.values()), "Clean output": list(clean_counts.values())})
            fig = px.bar(counts.melt(id_vars="table", var_name="stage", value_name="rows"), x="table", y="rows", color="stage", barmode="group", color_discrete_map={"Raw source":PALETTE["purple"],"Clean output":PALETTE["accent2"]})
            fig.update_layout(title="Record count reconciliation", xaxis_title="", yaxis_title="Rows")
            st.plotly_chart(chart_style(fig, 330), width="stretch")
        with r:
            if len(dq):
                fig = px.bar(dq.sort_values("rows_affected"), x="rows_affected", y="issue", orientation="h", color="rows_affected", color_continuous_scale=[PALETTE["surface2"], PALETTE["purple"], PALETTE["accent"]])
                fig.update_layout(title="Logged quality actions", xaxis_title="Rows affected", yaxis_title="", coloraxis_showscale=False)
                st.plotly_chart(chart_style(fig, 330), width="stretch")
        st.markdown("#### Cleaning rule ledger")
        st.dataframe(dq, width="stretch", hide_index=True, height=260)
        with st.expander("Inspect row-level issue register"):
            st.dataframe(issue_df, width="stretch", hide_index=True, height=330)
            st.download_button("Download issue register", issue_df.to_csv(index=False).encode("utf-8"), file_name="aegis_issues_register.csv", mime="text/csv")
        st.markdown("#### Label composition")
        label_count = df.is_fraud.value_counts().rename(index={0:"Other transactions",1:"Confirmed fraud"}).rename_axis("label").reset_index(name="events")
        fig = px.pie(label_count, names="label", values="events", hole=.65, color="label", color_discrete_map={"Other transactions":PALETTE["accent2"],"Confirmed fraud":PALETTE["danger"]})
        fig.update_traces(textinfo="label+percent", marker=dict(line=dict(color=PALETTE["bg"], width=3)))
        st.plotly_chart(chart_style(fig, 300), width="content")
        st.caption("The audit logs record row-level actions and grouped cleaning rules; cleaned data feeds the other dashboard views.")

    elif page.startswith("05"):
        head("Repeat activity", "Velocity & customer cohorts", "CARD BEHAVIOR · 15-MINUTE REPEATS")
        ordered = df.sort_values(["card_id", "transaction_ts"]).copy()
        ordered["gap_minutes"] = ordered.groupby("card_id").transaction_ts.diff().dt.total_seconds().div(60)
        ordered["rapid_repeat"] = ordered.gap_minutes.between(0, 15, inclusive="both")
        rapid = ordered[ordered.rapid_repeat]
        segment = df.groupby("customer_segment", as_index=False).agg(events=("transaction_id", "count"), frauds=("is_fraud", "sum"), avg_ticket=("amount_inr", "mean"), cards=("card_id", "nunique"))
        segment["fraud_rate"] = 100 * segment.frauds / segment.events
        a,b,c,d = st.columns(4)
        with a: metric("Rapid repeats", f"{len(rapid):,}", "Same card · within 15 minutes", PALETTE["accent"])
        with b: metric("Cards with repeats", f"{rapid.card_id.nunique():,}", "Cards with at least one repeat", PALETTE["purple"])
        with c: metric("Repeat fraud rate", f"{rapid.is_fraud.mean():.2f}%" if len(rapid) else "0.00%", "Among rapid repeat events", PALETTE["danger"])
        with d: metric("Repeat amount", money(rapid.amount_inr.sum()), "Value of rapid repeat events", PALETTE["accent2"])
        l,r = st.columns(2, gap="medium")
        with l:
            fig = px.scatter(segment, x="events", y="fraud_rate", size="cards", color="customer_segment", text="customer_segment", hover_data={"avg_ticket":":.0f","frauds":True}, color_discrete_sequence=[PALETTE["accent"],PALETTE["accent2"],PALETTE["purple"],PALETTE["danger"]])
            fig.update_traces(textposition="top center")
            fig.update_layout(title="Customer cohorts · scale vs fraud rate", xaxis_title="Transaction events", yaxis_title="Fraud rate (%)")
            st.plotly_chart(chart_style(fig, 380), width="stretch")
        with r:
            gaps = rapid.assign(hour=rapid.transaction_ts.dt.hour).groupby("hour", as_index=False).agg(repeats=("transaction_id","count"), frauds=("is_fraud","sum"))
            fig = go.Figure()
            fig.add_trace(go.Bar(x=gaps.hour, y=gaps.repeats, name="Rapid repeats", marker_color=PALETTE["purple"]))
            fig.add_trace(go.Scatter(x=gaps.hour, y=gaps.frauds, name="Fraud labels", mode="lines+markers", line=dict(color=PALETTE["accent"],width=3), yaxis="y2"))
            fig.update_layout(title="Repeat activity by UTC hour", xaxis_title="Hour of day", yaxis=dict(title="Events"), yaxis2=dict(title="Fraud events",overlaying="y",side="right",showgrid=False))
            st.plotly_chart(chart_style(fig, 380), width="stretch")
        segment_view = segment.sort_values("fraud_rate", ascending=False).copy()
        segment_view["avg_ticket"] = segment_view.avg_ticket.map(money)
        st.markdown("#### Cohort scorecard")
        st.dataframe(segment_view[["customer_segment","cards","events","frauds","fraud_rate","avg_ticket"]], width="stretch", hide_index=True, column_config={"fraud_rate":st.column_config.NumberColumn("Fraud rate (%)",format="%.2f%%")})
        st.markdown("#### Most active repeat cards")
        top = rapid.groupby("card_id",as_index=False).agg(rapid_events=("transaction_id","count"), fraud_events=("is_fraud","sum"), amount_inr=("amount_inr","sum")).sort_values(["rapid_events","fraud_events"],ascending=False).head(12)
        if len(top):
            top["amount_inr"] = top.amount_inr.map(money)
            st.dataframe(top,width="stretch",hide_index=True)
        else:
            st.info("No rapid repeat events in this filter slice.")

    elif page.startswith("06"):
        head("Transparent rules", "Signal sandbox", "RULE WEIGHTS · THRESHOLD TRADE-OFFS")
        st.markdown('<div class="panel"><div class="insight">Adjust a clear, rule-based review score and inspect how alert volume, precision, recall, and captured amount move together.</div></div>', unsafe_allow_html=True)
        work = df.copy()
        work["odd_hour"] = (work.transaction_ts.dt.hour < 6) | (work.transaction_ts.dt.hour >= 23)
        work["card_not_present"] = work.channel.isin(["e_commerce","manual_entry"])
        amount_cut = work.amount_inr.quantile(.95)
        work["large_ticket"] = work.amount_inr >= amount_cut
        work["review_score"] = (24*work.is_international + 24*(1-work.device_trusted) + 22*work.card_not_present.astype(int) + 14*work.odd_hour.astype(int) + 16*work.large_ticket.astype(int))
        threshold = st.slider("Review score threshold", 0, 100, 48, 2, help="A record is sent to the review queue at or above this score.")
        work["alert"] = work.review_score >= threshold
        actual, predicted = work.is_fraud.eq(1), work.alert
        tp = int((actual & predicted).sum()); fp = int((~actual & predicted).sum()); fn = int((actual & ~predicted).sum()); tn = int((~actual & ~predicted).sum())
        precision = tp/(tp+fp) if tp+fp else 0
        recall = tp/(tp+fn) if tp+fn else 0
        captured = work.loc[predicted & actual & work.authorization_status.eq("approved"),"amount_inr"].sum()
        a,b,c,d = st.columns(4)
        with a: metric("Precision", f"{precision:.1%}", f"{tp:,} fraud / {tp+fp:,} alerts", PALETTE["accent"])
        with b: metric("Recall", f"{recall:.1%}", f"{tp:,} of {tp+fn:,} fraud events", PALETTE["danger"])
        with c: metric("Queue share", f"{predicted.mean():.1%}", f"{tp+fp:,} records routed", PALETTE["purple"])
        with d: metric("Approved value caught", money(captured), "Fraud amount in alert queue", PALETTE["accent2"])
        l,r = st.columns(2,gap="medium")
        with l:
            mat = pd.DataFrame([[tn,fp],[fn,tp]],index=["Other","Fraud"],columns=["Not alerted","Alerted"])
            fig = px.imshow(mat,text_auto=True,aspect="auto",color_continuous_scale=[PALETTE["surface2"],PALETTE["purple"],PALETTE["accent"]],labels=dict(x="Decision",y="Known label",color="Events"))
            fig.update_layout(title="Alert outcome matrix")
            st.plotly_chart(chart_style(fig,350),width="stretch")
        with r:
            rows=[]
            for t in range(0,101,2):
                pred=work.review_score>=t
                p=(actual&pred).sum()/pred.sum() if pred.sum() else 0
                rcl=(actual&pred).sum()/actual.sum() if actual.sum() else 0
                rows.extend([{"threshold":t,"metric":"Precision","value":p*100},{"threshold":t,"metric":"Recall","value":rcl*100}])
            curve=pd.DataFrame(rows)
            fig=px.line(curve,x="threshold",y="value",color="metric",color_discrete_map={"Precision":PALETTE["accent"],"Recall":PALETTE["purple"]})
            fig.add_vline(x=threshold,line_dash="dot",line_color=PALETTE["danger"])
            fig.update_layout(title="Threshold sensitivity",xaxis_title="Review score",yaxis_title="Rate (%)",yaxis_range=[0,100])
            st.plotly_chart(chart_style(fig,350),width="stretch")
        st.markdown("#### Highest-scoring review candidates")
        candidate_cols=["transaction_id","transaction_ts","card_id","merchant_category","channel","amount_inr","review_score","is_fraud"]
        candidates=work[work.alert].sort_values(["review_score","amount_inr"],ascending=False).head(25)
        st.dataframe(candidates[candidate_cols],width="stretch",hide_index=True,column_config={"amount_inr":st.column_config.NumberColumn("Amount · INR",format="₹%.2f"),"review_score":st.column_config.ProgressColumn("Rule score",min_value=0,max_value=100,format="%d")})
        st.caption("This transparent rule exercise compares its output with the available labels. It is not a trained fraud model or a production decision rule.")

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="tiny">AEGIS · CARD TRANSACTION & FRAUD PATTERN ANALYSIS</div>', unsafe_allow_html=True)


run_dashboard()
