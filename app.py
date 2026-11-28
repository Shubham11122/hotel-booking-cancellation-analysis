"""
Why hotel guests cancel: a Streamlit dashboard for the hotel bookings project.

Files this app expects (all in the same repo):
    app.py                      this file
    hotel_data_clean.csv        the cleaned dataset (86,129 bookings, 2017-2019)
    requirements.txt            streamlit, pandas, numpy, plotly
    .streamlit/config.toml      dark theme settings (optional but recommended)

Run locally:  streamlit run app.py
"""

import inspect

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ============================================================================
# SETTINGS YOU MAY WANT TO CHANGE
# ============================================================================
DATA_FILE = "hotel_data_clean.csv"
CURRENCY = "€"          # symbol used for nightly rates and revenue estimates
MIN_N = 40              # a rate is only drawn when it rests on at least this many bookings
MAX_VALID_ADR = 1000    # nightly rates above this (or at 0) are treated as bad data

st.set_page_config(
    page_title="Why hotel guests cancel",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================================
# DESIGN TOKENS
# ============================================================================
C = {
    "night": "#0d1120",
    "panel": "#141a2d",
    "line": "#263050",
    "ivory": "#ece6d8",
    "mute": "#a2aac0",
    "faint": "#6f7893",
    "lamp": "#f3c971",     # Resort Hotel, and the lit windows
    "teal": "#5cc8b8",     # City Hotel
    "coral": "#e8766f",    # cancelled
    "stay": "#7d8fd1",     # booking that became a stay
}
HOTEL_COLORS = {"City Hotel": C["teal"], "Resort Hotel": C["lamp"]}
HOTEL_ORDER = ["City Hotel", "Resort Hotel"]

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
MONTH_SHORT = [m[:3] for m in MONTHS]

LEAD_BINS = [-1, 7, 30, 90, 180, 365, np.inf]
LEAD_LABELS = ["0–7 days", "8–30 days", "31–90 days", "91–180 days", "181–365 days", "Over 365 days"]
STAY_BINS = [-1, 0, 1, 2, 3, 5, 7, 14, np.inf]
STAY_LABELS = ["0 nights", "1 night", "2 nights", "3 nights", "4–5 nights", "6–7 nights", "8–14 nights", "15+ nights"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&display=swap');

:root{
  --night:#0d1120; --panel:#141a2d; --line:#263050;
  --ivory:#ece6d8; --mute:#a2aac0; --faint:#6f7893;
  --lamp:#f3c971; --teal:#5cc8b8; --coral:#e8766f; --stay:#7d8fd1;
}
html, body, .stApp{ font-family:'Instrument Sans', system-ui, sans-serif; }
.stApp{ background:var(--night); color:var(--ivory); }
.block-container{ max-width:1240px; padding-top:2.2rem; padding-bottom:4rem; }
header[data-testid="stHeader"]{ background:transparent; }
footer, #MainMenu{ visibility:hidden; }

/* sidebar */
section[data-testid="stSidebar"]{ background:#0a0d1a; border-right:1px solid var(--line); }
section[data-testid="stSidebar"] label p{ color:var(--mute); font-size:.9rem; }
.side-title{ font-family:'Newsreader', serif; font-size:1.55rem; color:var(--ivory); margin:.2rem 0 .1rem; }
.side-sub{ color:var(--faint); font-size:.86rem; line-height:1.45; margin-bottom:1rem; }
.side-count{ color:var(--mute); font-size:.86rem; margin-top:.8rem; line-height:1.5; }
.side-count b{ color:var(--lamp); font-weight:600; }

/* hero */
.hero{ display:flex; gap:3.2rem; align-items:center; flex-wrap:wrap; padding:.6rem 0 .4rem; }
.hero-text{ flex:1 1 380px; min-width:0; }
.hero-title{ font-family:'Newsreader', serif; font-weight:500; color:var(--ivory);
  font-size:clamp(2.6rem, 5.4vw, 4rem); line-height:1.02; letter-spacing:-.015em; margin:0 0 1rem; }
.hero-sub{ color:var(--mute); font-size:1.05rem; line-height:1.65; max-width:52ch; margin:0 0 1.3rem; }
.hero-qs{ border-left:2px solid var(--line); padding-left:1.1rem; color:var(--mute); font-size:.98rem; line-height:1.85; }
.hero-qs b{ color:var(--ivory); font-weight:500; }

/* the façade: one window per 100 bookings */
.facade{ flex:0 0 auto; width:272px; }
.facade-sign{ font-family:'Newsreader', serif; font-size:1.05rem; color:var(--lamp); margin:0 0 .55rem; }
.facade-body{ border:1px solid var(--line); border-bottom:0; border-radius:12px 12px 0 0; background:#10152a; padding:18px 18px 16px; }
.facade-grid{ display:grid; grid-template-columns:repeat(10, 1fr); gap:6px; }
.win{ aspect-ratio:3/4; border-radius:2px; }
.win.lit{ background:var(--lamp); box-shadow:0 0 9px rgba(243,201,113,.42); animation:lightup .55s ease-out both; }
.win.dark{ background:#0a0e1d; border:1px solid #1e2646; }
@keyframes lightup{ from{ background:#0a0e1d; box-shadow:none; opacity:.35; } to{ opacity:1; } }
.facade-ground{ border-top:3px solid var(--line); }
.facade-cap{ color:var(--faint); font-size:.84rem; line-height:1.55; margin-top:.75rem; }
.facade-cap b{ color:var(--ivory); font-weight:500; }
@media (prefers-reduced-motion: reduce){ .win.lit{ animation:none; } }

/* stat strip */
.stats{ display:grid; grid-template-columns:repeat(auto-fit, minmax(190px, 1fr));
  border-top:1px solid var(--line); border-bottom:1px solid var(--line); margin:1.6rem 0 1.4rem; }
.stat{ padding:1.05rem 1.3rem 1.1rem; border-left:1px solid var(--line); }
.stat:first-child{ border-left:0; padding-left:0; }
.stat-val{ font-family:'Newsreader', serif; font-size:2.15rem; line-height:1.1; color:var(--ivory); font-weight:500; font-variant-numeric:tabular-nums; }
.stat-val.coral{ color:var(--coral); }
.stat-lab{ color:var(--ivory); font-size:.92rem; font-weight:500; margin-top:.35rem; }
.stat-note{ color:var(--faint); font-size:.82rem; line-height:1.4; margin-top:.15rem; }

/* tabs */
button[data-baseweb="tab"] p{ font-size:1rem; font-weight:500; color:var(--mute); }
button[data-baseweb="tab"][aria-selected="true"] p{ color:var(--lamp); }
div[data-baseweb="tab-highlight"]{ background-color:var(--lamp) !important; }
div[data-baseweb="tab-border"]{ background-color:var(--line) !important; }

/* sections and notes */
.sec-title{ font-family:'Newsreader', serif; font-size:1.85rem; font-weight:500; color:var(--ivory); margin:1.1rem 0 .35rem; letter-spacing:-.005em; }
.sec-lead{ color:var(--mute); font-size:1.02rem; line-height:1.65; max-width:68ch; margin:0 0 1.2rem; }
.sub-title{ font-family:'Newsreader', serif; font-size:1.25rem; font-weight:500; color:var(--ivory); margin:1.6rem 0 .3rem; }
.note{ border-left:2px solid var(--lamp); padding:.15rem 0 .15rem 1.1rem; margin:1.1rem 0 1.7rem;
  font-family:'Newsreader', serif; font-size:1.18rem; line-height:1.6; color:var(--ivory); max-width:74ch; }
.note b{ color:var(--lamp); font-weight:600; }
.small{ color:var(--faint); font-size:.86rem; line-height:1.55; max-width:78ch; }
.small b{ color:var(--mute); font-weight:500; }
.two-col h4{ font-family:'Newsreader', serif; font-size:1.12rem; font-weight:500; color:var(--ivory); margin:0 0 .45rem; }
.two-col ul{ margin:0; padding-left:1.1rem; color:var(--mute); font-size:.97rem; line-height:1.65; }
.two-col li{ margin-bottom:.35rem; }

/* risk check */
.risk-wrap{ padding:.4rem 0 .6rem; }
.risk-num{ font-family:'Newsreader', serif; font-size:4.6rem; line-height:1; font-weight:500; font-variant-numeric:tabular-nums; }
.risk-word{ font-family:'Newsreader', serif; font-size:1.4rem; margin:.3rem 0 1.1rem; color:var(--ivory); }
.riskbar{ position:relative; height:8px; border-radius:4px; background:linear-gradient(90deg, #5cc8b8 0%, #f3c971 50%, #e8766f 100%); margin:1.5rem 0 .4rem; }
.mark{ position:absolute; top:-7px; width:3px; height:22px; border-radius:2px; background:var(--ivory); }
.mark.avg{ background:var(--faint); height:16px; top:-4px; }
.riskscale{ display:flex; justify-content:space-between; color:var(--faint); font-size:.78rem; }

/* recommendations */
.rec{ display:grid; grid-template-columns:minmax(190px, .9fr) 1.5fr 1.5fr; gap:2.2rem; border-top:1px solid var(--line); padding:1.3rem 0 1.4rem; }
.rec-title{ font-family:'Newsreader', serif; font-size:1.3rem; line-height:1.3; color:var(--ivory); font-weight:500; }
.rec h5{ color:var(--ivory); font-size:.92rem; font-weight:600; margin:0 0 .3rem; }
.rec p{ color:var(--mute); font-size:.96rem; line-height:1.65; margin:0; }
.rec p b{ color:var(--ivory); font-weight:500; }
@media (max-width:860px){ .rec{ grid-template-columns:1fr; gap:.9rem; } }

hr{ border-color:var(--line) !important; }
.foot{ color:var(--faint); font-size:.82rem; text-align:left; padding:2.2rem 0 0; border-top:1px solid var(--line); margin-top:3rem; line-height:1.6; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ============================================================================
# SMALL HELPERS
# ============================================================================
_PLOT_HAS_WIDTH = "width" in inspect.signature(st.plotly_chart).parameters
_DF_HAS_WIDTH = "width" in inspect.signature(st.dataframe).parameters
PLOT_CONFIG = {"displayModeBar": False}


def html(s: str) -> None:
    """Render an HTML snippet. Lines are collapsed so Markdown never mistakes indented HTML for code."""
    s = " ".join(line.strip() for line in s.strip().splitlines())
    s = s.replace("$", "&#36;")
    st.markdown(s, unsafe_allow_html=True)


def show(fig: go.Figure, key: str) -> None:
    kw = {"width": "stretch"} if _PLOT_HAS_WIDTH else {"use_container_width": True}
    st.plotly_chart(fig, key=key, config=PLOT_CONFIG, **kw)


def section(title: str, lead: str = "") -> None:
    out = f'<div class="sec-title">{title}</div>'
    if lead:
        out += f'<div class="sec-lead">{lead}</div>'
    html(out)


def note(text: str) -> None:
    html(f'<div class="note">{text}</div>')


def small(text: str) -> None:
    html(f'<div class="small">{text}</div>')


def pct(x: float, digits: int = 0) -> str:
    return f"{x * 100:.{digits}f}%"


def money(x: float) -> str:
    if x >= 1e6:
        return f"{CURRENCY}{x / 1e6:.1f}M"
    if x >= 1e3:
        return f"{CURRENCY}{x / 1e3:.0f}K"
    return f"{CURRENCY}{x:.0f}"


def style(fig: go.Figure, height: int = 380, legend: bool = True) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Instrument Sans, sans-serif", color=C["mute"], size=13),
        margin=dict(l=4, r=4, t=36, b=4),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=C["panel"], bordercolor=C["line"], font=dict(color=C["ivory"], family="Instrument Sans, sans-serif")),
        title=dict(font=dict(family="Newsreader, serif", size=17, color=C["ivory"]), x=0, xanchor="left"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=C["line"], tickfont=dict(color=C["mute"]))
    fig.update_yaxes(showgrid=True, gridcolor=C["line"], zeroline=False, linecolor="rgba(0,0,0,0)", tickfont=dict(color=C["mute"]))
    return fig


def rate_table(d: pd.DataFrame, by) -> pd.DataFrame:
    """Cancellation rate per group, with the booking count behind it. Rates on tiny groups are blanked."""
    g = (d.groupby(by, observed=True)
          .agg(n=("is_canceled", "size"), cancelled=("is_canceled", "sum"))
          .reset_index())
    g["rate"] = g["cancelled"] / g["n"]
    g.loc[g["n"] < MIN_N, "rate"] = np.nan
    return g


def hotel_lines(fig, g, x, row=None, col=None, y="rate", n="n", mode="lines+markers", yfmt=".1%"):
    """One line per hotel, coloured consistently across the whole dashboard."""
    for h in HOTEL_ORDER:
        s = g[g["hotel"] == h]
        if s.empty:
            continue
        fig.add_trace(go.Scatter(
            x=s[x], y=s[y], name=h, mode=mode, legendgroup=h, connectgaps=False,
            line=dict(color=HOTEL_COLORS[h], width=3), marker=dict(size=8),
            customdata=s[n],
            hovertemplate="%{x}<br>" + h + ": %{y:" + yfmt + "}<br>%{customdata:,} bookings<extra></extra>",
        ), row=row, col=col)


def bucket_of(value, bins, labels):
    return labels[int(np.searchsorted(bins, value, side="left")) - 1]


# ============================================================================
# DATA
# ============================================================================
@st.cache_data(show_spinner="Loading bookings…")
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_FILE)

    month_no = {m: i + 1 for i, m in enumerate(MONTHS)}
    df["arrival_dt"] = pd.to_datetime(dict(
        year=df["arrival_date_year"],
        month=df["arrival_date_month"].map(month_no),
        day=df["arrival_date_day_of_month"],
    ), errors="coerce")
    df["arrival_month"] = df["arrival_dt"].dt.to_period("M").dt.to_timestamp()
    df["month_name"] = pd.Categorical(df["arrival_date_month"], categories=MONTHS, ordered=True)

    df["nights"] = df["stays_in_weekend_nights"] + df["stays_in_weekdays_nights"]
    df["lead_bucket"] = pd.cut(df["lead_time"], LEAD_BINS, labels=LEAD_LABELS)
    df["stay_bucket"] = pd.cut(df["nights"], STAY_BINS, labels=STAY_LABELS)

    # Nightly rate: 0 and extreme values are bad data, so they are left out of rate and revenue maths.
    df["adr_ok"] = df["adr"].where((df["adr"] > 0) & (df["adr"] <= MAX_VALID_ADR))
    df["room_revenue"] = df["adr_ok"].fillna(0) * df["nights"]

    df["market_segment"] = df["market_segment"].replace({"Undefined": "Other"})
    df["customer_type"] = df["customer_type"].replace({"Bussiness": "Business"})
    df["guest_history"] = np.where(df["is_repeated_guest"] == 1, "Returning guest", "New guest")
    df["requests_grp"] = pd.cut(df["total_of_special_requests"], [-1, 0, 1, 2, 3, np.inf],
                                labels=["0", "1", "2", "3", "4+"])
    df["changes_grp"] = pd.cut(df["booking_changes"], [-1, 0, 1, 2, np.inf], labels=["0", "1", "2", "3+"])
    return df


try:
    df = load_data()
except FileNotFoundError:
    st.error(f"Couldn’t find **{DATA_FILE}**. Put it in the same folder as app.py and rerun.")
    st.stop()

HOTELS = [h for h in HOTEL_ORDER if h in df["hotel"].unique()]
YEARS = sorted(df["arrival_date_year"].unique().tolist())
CHANNELS = df["market_segment"].value_counts().index.tolist()
CUSTOMERS = df["customer_type"].value_counts().index.tolist()
DEPOSITS = df["deposit_type"].value_counts().index.tolist()

# ============================================================================
# SIDEBAR FILTERS
# ============================================================================
DEFAULTS = {"f_hotel": "All hotels", "f_years": YEARS, "f_channels": [], "f_customers": [], "f_deposits": []}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)


def reset_filters():
    for k, v in DEFAULTS.items():
        st.session_state[k] = v


with st.sidebar:
    html('<div class="side-title">Filters</div><div class="side-sub">Every chart and number on the page follows these choices.</div>')
    st.selectbox("Hotel", ["All hotels"] + HOTELS, key="f_hotel")
    st.multiselect("Arrival year", YEARS, key="f_years", help="2019 runs only to October.")
    st.multiselect("Booking channel", CHANNELS, key="f_channels", placeholder="All channels")
    with st.expander("More filters"):
        st.multiselect("Guest type", CUSTOMERS, key="f_customers", placeholder="All guest types")
        st.multiselect("Deposit type", DEPOSITS, key="f_deposits", placeholder="Any deposit type")
    st.button("Reset filters", on_click=reset_filters)

mask = pd.Series(True, index=df.index)
if st.session_state["f_hotel"] != "All hotels":
    mask &= df["hotel"] == st.session_state["f_hotel"]
if st.session_state["f_years"]:
    mask &= df["arrival_date_year"].isin(st.session_state["f_years"])
if st.session_state["f_channels"]:
    mask &= df["market_segment"].isin(st.session_state["f_channels"])
if st.session_state["f_customers"]:
    mask &= df["customer_type"].isin(st.session_state["f_customers"])
if st.session_state["f_deposits"]:
    mask &= df["deposit_type"].isin(st.session_state["f_deposits"])
d = df[mask]

st.sidebar.markdown(
    f'<div class="side-count">Showing <b>{len(d):,}</b> of {len(df):,} bookings.</div>',
    unsafe_allow_html=True,
)

if d.empty:
    st.info("No bookings match these filters. Choose Reset filters in the sidebar, or widen your selection.")
    st.stop()

# ============================================================================
# HEADLINE NUMBERS
# ============================================================================
n_book = len(d)
n_canc = int(d["is_canceled"].sum())
n_noshow = int((d["reservation_status"] == "No-Show").sum())
rate = n_canc / n_book
rev_total = d["room_revenue"].sum()
rev_lost = d.loc[d["is_canceled"] == 1, "room_revenue"].sum()
lost_share = rev_lost / rev_total if rev_total else 0
med_lead = d["lead_time"].median()
med_adr = d["adr_ok"].median()
avg_nights = d["nights"].mean()

first_dt = d["arrival_dt"].min()
last_dt = d["arrival_dt"].max()
span = f"{first_dt:%B %Y} to {last_dt:%B %Y}" if pd.notna(first_dt) else "2017 to 2019"
hotel_label = st.session_state["f_hotel"] if st.session_state["f_hotel"] != "All hotels" else "City Hotel and Resort Hotel"

# ============================================================================
# HERO: a hotel façade where each window is one booking out of every hundred
# ============================================================================
dark_count = int(round(rate * 100))
order = np.random.default_rng(11).permutation(100)
dark_idx = set(order[:dark_count].tolist())
windows = "".join(
    f'<div class="win {"dark" if i in dark_idx else "lit"}" style="animation-delay:{((i * 7) % 100) * 0.008:.2f}s"></div>'
    for i in range(100)
)

html(f"""
<div class="hero">
  <div class="hero-text">
    <div class="hero-title">Why hotel guests cancel</div>
    <div class="hero-sub">{n_book:,} bookings at {hotel_label}, with arrivals from {span}.
    A cancelled booking is an empty room that nobody else was offered. This page looks for the
    patterns behind them, so a manager can act on them.</div>
    <div class="hero-qs">
      <b>Which hotel do guests book, and when?</b><br>
      <b>Does a longer stay change the odds of cancelling?</b><br>
      <b>Does booking far ahead change them?</b><br>
      <b>Who cancels, and what should we do about it?</b>
    </div>
  </div>
  <div class="facade">
    <div class="facade-sign">{hotel_label}</div>
    <div class="facade-body"><div class="facade-grid">{windows}</div></div>
    <div class="facade-ground"></div>
    <div class="facade-cap">Each window is one booking out of every 100.
    <b>{100 - dark_count} became a stay.</b> {dark_count} were cancelled, and those rooms stayed dark.</div>
  </div>
</div>
""")

html(f"""
<div class="stats">
  <div class="stat"><div class="stat-val">{n_book:,}</div><div class="stat-lab">Bookings</div>
    <div class="stat-note">{pct(n_book / len(df))} of the full dataset</div></div>
  <div class="stat"><div class="stat-val coral">{pct(rate, 1)}</div><div class="stat-lab">Cancelled</div>
    <div class="stat-note">{n_canc:,} bookings, including {n_noshow:,} no-shows</div></div>
  <div class="stat"><div class="stat-val">{money(rev_lost)}</div><div class="stat-lab">Room revenue lost (estimate)</div>
    <div class="stat-note">{pct(lost_share)} of room revenue that was booked</div></div>
  <div class="stat"><div class="stat-val">{med_lead:.0f} days</div><div class="stat-lab">Typical lead time</div>
    <div class="stat-note">median gap from booking to arrival</div></div>
  <div class="stat"><div class="stat-val">{money(med_adr)}</div><div class="stat-lab">Typical nightly rate</div>
    <div class="stat-note">median; average stay is {avg_nights:.1f} nights</div></div>
</div>
""")

tabs = st.tabs(["Hotels and seasons", "Length of stay", "Lead time", "Who cancels", "Booking risk check", "What to do"])

# ============================================================================
# TAB 1: HOTELS AND SEASONS
# ============================================================================
with tabs[0]:
    section("Which hotel do guests book, and when?",
            "Volume tells you where the demand is. The cancellation rate tells you how much of that demand is real.")

    left, right = st.columns([1, 1.55], gap="large")

    with left:
        out = d.groupby("hotel").agg(bookings=("is_canceled", "size"), cancelled=("is_canceled", "sum")).reindex(HOTEL_ORDER).dropna().reset_index()
        out["stayed"] = out["bookings"] - out["cancelled"]
        out["rate"] = out["cancelled"] / out["bookings"]
        fig = go.Figure()
        fig.add_bar(x=out["hotel"], y=out["stayed"], name="Became a stay", marker_color=C["stay"],
                    hovertemplate="%{x}<br>Became a stay: %{y:,}<extra></extra>")
        fig.add_bar(x=out["hotel"], y=out["cancelled"], name="Cancelled", marker_color=C["coral"],
                    hovertemplate="%{x}<br>Cancelled: %{y:,}<extra></extra>")
        for _, r in out.iterrows():
            fig.add_annotation(x=r["hotel"], y=r["bookings"], text=f"<b>{pct(r['rate'])}</b> cancelled",
                               showarrow=False, yshift=16, font=dict(color=C["ivory"], size=13))
        fig.update_layout(barmode="stack", title="Bookings by hotel and outcome", bargap=0.42)
        fig.update_yaxes(title="Bookings")
        show(style(fig, 400), "t1_outcome")

    with right:
        view = st.radio("Show bookings as", ["Average per year in the data", "Total across all years"],
                        horizontal=True, key="t1_view")
        mon = d.groupby(["month_name", "hotel"], observed=True).size().reset_index(name="bookings")
        cover = d.groupby("month_name", observed=True)["arrival_date_year"].nunique().rename("years").reset_index()
        mon = mon.merge(cover, on="month_name")
        if view.startswith("Average"):
            mon["value"] = mon["bookings"] / mon["years"]
            ytitle = "Bookings per year"
        else:
            mon["value"] = mon["bookings"]
            ytitle = "Bookings (all years)"
        mon["month"] = mon["month_name"].astype(str).str[:3]
        mon["n"] = mon["bookings"]
        fig = go.Figure()
        hotel_lines(fig, mon, "month", y="value", yfmt=",.0f")
        fig.update_layout(title="Bookings by arrival month")
        fig.update_xaxes(categoryorder="array", categoryarray=MONTH_SHORT)
        fig.update_yaxes(title=ytitle, rangemode="tozero")
        show(style(fig, 360), "t1_monthly")

    small("<b>Reading the monthly chart.</b> The data does not cover every month equally: March to August appear in two arrival years, "
          "September and October in three, and the rest in two. Totals therefore favour September and October. "
          "The per-year average corrects for that, and is the fairer view of seasonality.")

    # seasonal facts for the insight
    per_year = d.groupby("month_name", observed=True).size() / d.groupby("month_name", observed=True)["arrival_date_year"].nunique()
    per_year = per_year.dropna()
    peak_m, low_m = str(per_year.idxmax()), str(per_year.idxmin())
    month_rate = d.groupby("month_name", observed=True)["is_canceled"].mean().dropna()
    hi_rate_m, lo_rate_m = str(month_rate.idxmax()), str(month_rate.idxmin())

    share = d["hotel"].value_counts(normalize=True)
    hotel_rates = d.groupby("hotel")["is_canceled"].mean()
    if len(share) == 2:
        top = share.idxmax()
        other = [h for h in share.index if h != top][0]
        opening = (f"<b>{top}</b> takes {pct(share[top])} of bookings but cancels more often than {other}: "
                   f"{pct(hotel_rates[top])} against {pct(hotel_rates[other])}. ")
        if hotel_rates[top] < hotel_rates[other]:
            opening = (f"<b>{top}</b> takes {pct(share[top])} of bookings and cancels less often than {other}: "
                       f"{pct(hotel_rates[top])} against {pct(hotel_rates[other])}. ")
    else:
        h = share.index[0]
        opening = f"<b>{h}</b> is the only hotel selected, with a cancellation rate of {pct(hotel_rates[h])}. "
    note(opening +
         f"Demand is strongest in <b>{peak_m}</b> and weakest in <b>{low_m}</b>. "
         f"Cancellations peak in <b>{hi_rate_m}</b> ({pct(month_rate[hi_rate_m])}) and are lowest in <b>{lo_rate_m}</b> ({pct(month_rate[lo_rate_m])}).")

    st.markdown('<div class="sub-title">How the cancellation rate moves through the year</div>', unsafe_allow_html=True)
    cm = rate_table(d, ["hotel", "month_name"])
    cm["month"] = cm["month_name"].astype(str).str[:3]
    c1, c2 = st.columns([1.55, 1], gap="large")
    with c1:
        fig = go.Figure()
        hotel_lines(fig, cm, "month")
        fig.update_layout(title="Cancellation rate by arrival month")
        fig.update_xaxes(categoryorder="array", categoryarray=MONTH_SHORT)
        fig.update_yaxes(tickformat=".0%", title="Cancelled", rangemode="tozero")
        show(style(fig, 340), "t1_monthrate")
    with c2:
        cy = rate_table(d, ["hotel", "arrival_date_year"])
        cy["year"] = cy["arrival_date_year"].astype(str)
        fig = go.Figure()
        for h in HOTEL_ORDER:
            s = cy[cy["hotel"] == h]
            if s.empty:
                continue
            fig.add_bar(x=s["year"], y=s["rate"], name=h, marker_color=HOTEL_COLORS[h],
                        text=[pct(v) if pd.notna(v) else "" for v in s["rate"]], textposition="outside",
                        textfont=dict(color=C["mute"], size=12), customdata=s["n"],
                        hovertemplate="%{x}<br>" + h + ": %{y:.1%}<br>%{customdata:,} bookings<extra></extra>")
        fig.update_layout(title="Cancellation rate by arrival year", barmode="group", bargap=0.35)
        fig.update_yaxes(tickformat=".0%", rangemode="tozero")
        show(style(fig, 340), "t1_yearrate")

    st.markdown('<div class="sub-title">Bookings and cancellations over time</div>', unsafe_allow_html=True)
    tl = d.dropna(subset=["arrival_month"])
    vol = tl.groupby(["arrival_month", "hotel"]).size().reset_index(name="bookings")
    rt = tl.groupby("arrival_month")["is_canceled"].mean().reset_index(name="rate")
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    for h in HOTEL_ORDER:
        s = vol[vol["hotel"] == h]
        if s.empty:
            continue
        fig.add_trace(go.Bar(x=s["arrival_month"], y=s["bookings"], name=f"{h} bookings",
                             marker=dict(color=HOTEL_COLORS[h], opacity=0.55),
                             hovertemplate="%{x|%b %Y}<br>" + h + ": %{y:,} bookings<extra></extra>"), secondary_y=False)
    fig.add_trace(go.Scatter(x=rt["arrival_month"], y=rt["rate"], name="Cancellation rate (both hotels)", mode="lines+markers",
                             line=dict(color=C["coral"], width=3), marker=dict(size=6),
                             hovertemplate="%{x|%b %Y}<br>Cancelled: %{y:.1%}<extra></extra>"), secondary_y=True)
    fig.update_layout(barmode="stack", title="Monthly bookings (bars) and cancellation rate (line)")
    fig.update_yaxes(title="Bookings", secondary_y=False)
    fig.update_yaxes(title="Cancelled", tickformat=".0%", secondary_y=True, showgrid=False, rangemode="tozero")
    show(style(fig, 380), "t1_timeline")
    small(f"{int(d['arrival_dt'].isna().sum()):,} bookings have an impossible calendar date (for example 31 April) and are left out of this one chart only.")

    st.markdown('<div class="sub-title">Why the pattern might look like this</div>', unsafe_allow_html=True)
    html("""
    <div class="two-col" style="display:grid;grid-template-columns:1fr 1fr;gap:2.2rem;">
      <div><h4>Possible drivers</h4><ul>
        <li>Leisure travel clusters in holiday periods, and leisure bookings are easier to change than business trips.</li>
        <li>A city hotel keeps a higher baseline through the year, which fits steadier business and agency demand.</li>
        <li>Busy months attract more bookings made speculatively, with several options held open at once.</li></ul></div>
      <div><h4>What a manager can do with it</h4><ul>
        <li>Plan staffing and overbooking for each hotel on its own curve, not a blended forecast.</li>
        <li>Price up in the strongest months and run offers in the weakest to even out demand.</li>
        <li>Use a hotel’s own high-cancellation months to decide when overbooking is safest.</li></ul></div>
    </div>
    """)

# ============================================================================
# TAB 2: LENGTH OF STAY
# ============================================================================
with tabs[1]:
    section("Does a longer stay change the odds of cancelling?",
            "Longer stays are worth more per booking, so a cancellation costs more. They are also where the rates behave most differently between the two hotels.")

    mode = st.radio("Group stays", ["In ranges", "Night by night (up to 21)"], horizontal=True, key="t2_mode")
    if mode == "In ranges":
        g = rate_table(d, ["hotel", "stay_bucket"])
        xcol, xorder = "stay_bucket", STAY_LABELS
        g["x"] = g["stay_bucket"].astype(str)
    else:
        sub = d[d["nights"] <= 21]
        g = rate_table(sub, ["hotel", "nights"])
        g["x"] = g["nights"].astype(int)
        xcol, xorder = "x", None

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.72, 0.28], vertical_spacing=0.06)
    hotel_lines(fig, g, "x", row=1, col=1)
    for h in HOTEL_ORDER:
        s = g[g["hotel"] == h]
        if s.empty:
            continue
        fig.add_trace(go.Bar(x=s["x"], y=s["n"], name=h, legendgroup=h, showlegend=False,
                             marker=dict(color=HOTEL_COLORS[h], opacity=0.5),
                             hovertemplate="%{x}<br>" + h + ": %{y:,} bookings<extra></extra>"), row=2, col=1)
    fig.update_layout(title="Cancellation rate by length of stay (top) and how many bookings sit behind it (bottom)", barmode="group")
    fig.update_yaxes(tickformat=".0%", title="Cancelled", rangemode="tozero", row=1, col=1)
    fig.update_yaxes(title="Bookings", row=2, col=1)
    if xorder:
        fig.update_xaxes(categoryorder="array", categoryarray=xorder)
    else:
        fig.update_xaxes(title="Nights", dtick=1, row=2, col=1)
    show(style(fig, 560), "t2_stay")
    small(f"Points are only drawn where at least {MIN_N} bookings stand behind them. "
          "“0 nights” are bookings with no overnight stay recorded.")

    # dynamic insight
    gb = rate_table(d, ["hotel", "stay_bucket"])
    parts = []
    for h in HOTEL_ORDER:
        s = gb[gb["hotel"] == h].set_index("stay_bucket")["rate"]
        a, b = s.get("1 night", np.nan), s.get("8–14 nights", np.nan)
        if pd.notna(a) and pd.notna(b):
            parts.append(f"at <b>{h}</b> the rate climbs from {pct(a)} for one-night stays to {pct(b)} for 8 to 14 nights")
    if parts:
        note("Yes, longer stays cancel more: " + ", and ".join(parts) + ". "
             "Short stays are the most dependable bookings a hotel has.")
    else:
        note("There are too few bookings in these filters to compare short and long stays. Widen the filters to see the pattern.")

    st.markdown('<div class="sub-title">Does a longer stay cost more when it falls through?</div>', unsafe_allow_html=True)
    rev = (d[d["is_canceled"] == 1].groupby("stay_bucket", observed=True)
           .agg(cancelled=("is_canceled", "size"), revenue=("room_revenue", "sum")).reset_index())
    rev["share"] = rev["revenue"] / rev["revenue"].sum() if rev["revenue"].sum() else 0
    fig = go.Figure(go.Bar(
        x=rev["stay_bucket"].astype(str), y=rev["revenue"], marker_color=C["coral"],
        text=[money(v) for v in rev["revenue"]], textposition="outside", textfont=dict(color=C["mute"], size=12),
        customdata=np.stack([rev["cancelled"], rev["share"]], axis=-1),
        hovertemplate="%{x}<br>%{customdata[0]:,} cancelled bookings<br>Est. revenue lost: %{y:,.0f}<br>%{customdata[1]:.0%} of all revenue lost<extra></extra>"))
    fig.update_layout(title=f"Estimated room revenue lost to cancellations, by length of stay ({CURRENCY})", bargap=0.35)
    fig.update_xaxes(categoryorder="array", categoryarray=STAY_LABELS)
    fig.update_yaxes(title=f"Revenue lost ({CURRENCY})")
    show(style(fig, 340, legend=False), "t2_rev")
    small("Revenue is estimated as nightly rate × nights for each cancelled booking, using only bookings with a believable rate. "
          "It is an indication of scale, not an accounting figure.")

    html("""
    <div class="two-col" style="display:grid;grid-template-columns:1fr 1fr;gap:2.2rem;margin-top:1.2rem;">
      <div><h4>Why longer stays may cancel more</h4><ul>
        <li>A long stay is a bigger commitment, so any change in plans, budget or a better offer is more likely to break it.</li>
        <li>Longer bookings tend to be made earlier, which adds exposure (see the lead time tab).</li>
        <li>Guests comparing prices often hold a long booking as a placeholder.</li></ul></div>
      <div><h4>Policies worth testing</h4><ul>
        <li>Stricter or part-refundable terms for stays of six nights and longer.</li>
        <li>A short-window refundable deposit on long stays.</li>
        <li>A small discount for guests who accept firmer terms, instead of free cancellation for everyone.</li></ul></div>
    </div>
    """)

# ============================================================================
# TAB 3: LEAD TIME
# ============================================================================
with tabs[2]:
    section("Does booking far ahead change the odds?",
            "Lead time is the gap between the day someone books and the day they arrive. The further away the arrival, the more can change.")

    gl = rate_table(d, ["hotel", "lead_bucket"])
    gl["x"] = gl["lead_bucket"].astype(str)
    fig = go.Figure()
    for h in HOTEL_ORDER:
        s = gl[gl["hotel"] == h]
        if s.empty:
            continue
        fig.add_bar(x=s["x"], y=s["rate"], name=h, marker_color=HOTEL_COLORS[h],
                    text=[pct(v) if pd.notna(v) else "" for v in s["rate"]], textposition="outside",
                    textfont=dict(color=C["mute"], size=12), customdata=s["n"],
                    hovertemplate="%{x}<br>" + h + ": %{y:.1%}<br>%{customdata:,} bookings<extra></extra>")
    fig.update_layout(title="Cancellation rate by lead time", barmode="group", bargap=0.3)
    fig.update_xaxes(categoryorder="array", categoryarray=LEAD_LABELS)
    fig.update_yaxes(tickformat=".0%", title="Cancelled", rangemode="tozero")
    show(style(fig, 400), "t3_bucket")

    allb = rate_table(d, ["lead_bucket"]).set_index("lead_bucket")
    valid = allb["rate"].dropna()
    if len(valid) >= 2:
        lo_b, hi_b = str(valid.idxmin()), str(valid.idxmax())
        steady = bool(valid.is_monotonic_increasing)
        text = (f"Bookings made <b>{lo_b.lower()}</b> ahead cancel {pct(valid.min())} of the time. "
                f"For those made <b>{hi_b.lower()}</b> ahead, it is {pct(valid.max())}. ")
        text += ("Risk rises with every step further out. " if steady else "Risk generally rises with distance, though not in a perfectly straight line here. ")
        rises = {}
        for h in HOTEL_ORDER:
            s_h = gl[gl["hotel"] == h].set_index("x")["rate"]
            a_, b_ = s_h.get("0–7 days", np.nan), s_h.get("181–365 days", np.nan)
            if pd.notna(a_) and pd.notna(b_):
                rises[h] = b_ - a_
        if len(rises) == 2:
            steeper = max(rises, key=rises.get)
            text += f"The <b>{steeper}</b> climbs more steeply, adding {rises[steeper] * 100:.0f} points between the shortest and the longer lead times."
        note(text)
    else:
        note("There are too few bookings in these filters to compare lead times.")

    c1, c2 = st.columns(2, gap="large")
    with c1:
        sub = d[d["lead_time"] < 360].copy()
        sub["lead_bin"] = (sub["lead_time"] // 15) * 15
        gt = rate_table(sub, ["hotel", "lead_bin"])
        fig = go.Figure()
        hotel_lines(fig, gt, "lead_bin", mode="lines")
        fig.update_layout(title="The same curve, in 15-day steps")
        fig.update_xaxes(title="Lead time (days)")
        fig.update_yaxes(tickformat=".0%", title="Cancelled", rangemode="tozero")
        show(style(fig, 360), "t3_curve")
    with c2:
        clip = d[d["lead_time"] <= 365]
        fig = go.Figure()
        fig.add_trace(go.Histogram(x=clip.loc[clip["is_canceled"] == 0, "lead_time"], name="Became a stay",
                                   histnorm="percent", xbins=dict(start=0, end=365, size=15),
                                   marker_color=C["stay"], opacity=0.75,
                                   hovertemplate="%{x} days: %{y:.1f}% of bookings<extra>Became a stay</extra>"))
        fig.add_trace(go.Histogram(x=clip.loc[clip["is_canceled"] == 1, "lead_time"], name="Cancelled",
                                   histnorm="percent", xbins=dict(start=0, end=365, size=15),
                                   marker_color=C["coral"], opacity=0.7,
                                   hovertemplate="%{x} days: %{y:.1f}% of bookings<extra>Cancelled</extra>"))
        fig.update_layout(title="How far ahead each group booked", barmode="overlay")
        fig.update_xaxes(title="Lead time (days)")
        fig.update_yaxes(title="Share of group (%)")
        show(style(fig, 360), "t3_hist")
    small("Right-hand chart: each group sums to 100%. Cancelled bookings lean further to the right, so they were booked earlier. Bookings over 365 days ahead are left out of both lower charts.")

    html("""
    <div class="sub-title">Ways to cut cancellations on far-ahead bookings</div>
    <div class="two-col" style="display:grid;grid-template-columns:1fr 1fr;gap:2.2rem;">
      <div><ul>
        <li><b>Reminders.</b> Message guests about 30, 14 and 3 days before arrival, with an easy way to confirm or change dates.</li>
        <li><b>Rescheduling instead of cancelling.</b> Let a guest move dates for a small fee so the revenue stays.</li></ul></div>
      <div><ul>
        <li><b>Terms that tighten with distance.</b> Test a deposit or a shorter free-cancellation window for bookings made 90+ days out.</li>
        <li><b>Rate for short notice.</b> Offer slightly better prices inside 30 days to pull demand closer to arrival, where it is more reliable.</li></ul></div>
    </div>
    """)

# ============================================================================
# TAB 4: WHO CANCELS
# ============================================================================
with tabs[3]:
    section("Who cancels?",
            "Cancellation is not spread evenly. A few booking channels and guest types account for most of it.")

    seg = (d.groupby("market_segment")
            .agg(n=("is_canceled", "size"), cancelled=("is_canceled", "sum")).reset_index())
    seg["rate"] = seg["cancelled"] / seg["n"]
    seg["share_book"] = seg["n"] / seg["n"].sum()
    seg["share_canc"] = seg["cancelled"] / seg["cancelled"].sum() if seg["cancelled"].sum() else 0
    seg = seg[seg["n"] >= MIN_N].sort_values("n", ascending=True)

    c1, c2 = st.columns(2, gap="large")
    with c1:
        fig = go.Figure()
        fig.add_bar(y=seg["market_segment"], x=seg["share_book"], orientation="h", name="Share of bookings",
                    marker_color=C["stay"], hovertemplate="%{y}<br>%{x:.1%} of bookings<extra></extra>")
        fig.add_bar(y=seg["market_segment"], x=seg["share_canc"], orientation="h", name="Share of cancellations",
                    marker_color=C["coral"], hovertemplate="%{y}<br>%{x:.1%} of cancellations<extra></extra>")
        fig.update_layout(title="Share of bookings against share of cancellations", barmode="group", bargap=0.3)
        fig.update_xaxes(tickformat=".0%", showgrid=True, gridcolor=C["line"])
        fig.update_yaxes(showgrid=False)
        show(style(fig, 420), "t4_share")
    with c2:
        gs = rate_table(d, ["hotel", "market_segment"])
        order_seg = seg.sort_values("n", ascending=False)["market_segment"].tolist()
        fig = go.Figure()
        for h in HOTEL_ORDER:
            s = gs[gs["hotel"] == h]
            s = s[s["market_segment"].isin(order_seg)]
            if s.empty:
                continue
            fig.add_bar(x=s["market_segment"], y=s["rate"], name=h, marker_color=HOTEL_COLORS[h], customdata=s["n"],
                        hovertemplate="%{x}<br>" + h + ": %{y:.1%}<br>%{customdata:,} bookings<extra></extra>")
        fig.update_layout(title="Cancellation rate by booking channel", barmode="group", bargap=0.3)
        fig.update_xaxes(categoryorder="array", categoryarray=order_seg, tickangle=-30)
        fig.update_yaxes(tickformat=".0%", title="Cancelled", rangemode="tozero")
        show(style(fig, 420), "t4_rate")

    if not seg.empty and seg["cancelled"].sum() > 0:
        worst = seg.sort_values("share_canc", ascending=False).iloc[0]
        note(f"<b>{worst['market_segment']}</b> brings {pct(worst['share_book'])} of bookings but {pct(worst['share_canc'])} of cancellations, "
             f"with {pct(worst['rate'])} of its bookings cancelled. Fixing the biggest, leakiest channel does more than polishing the small ones.")
    small(f"Channels with fewer than {MIN_N} bookings are hidden. The “Other” channel (two bookings, both cancelled) is too small to read anything into.")

    st.markdown('<div class="sub-title">Signs that a booking is likely to hold</div>', unsafe_allow_html=True)
    sig = make_subplots(rows=2, cols=2, subplot_titles=("Special requests made", "Guest history", "Guest type", "Changes made to the booking"),
                        vertical_spacing=0.2, horizontal_spacing=0.08)
    panels = [("requests_grp", 1, 1), ("guest_history", 1, 2), ("customer_type", 2, 1), ("changes_grp", 2, 2)]
    for colname, r, c in panels:
        g = rate_table(d, colname)
        g = g[g["rate"].notna()]
        if colname == "customer_type":
            g = g.sort_values("n", ascending=False)
        sig.add_trace(go.Bar(
            x=g[colname].astype(str), y=g["rate"], marker_color=C["coral"], showlegend=False, customdata=g["n"],
            text=[pct(v) for v in g["rate"]], textposition="outside", textfont=dict(color=C["mute"], size=12),
            hovertemplate="%{x}<br>%{y:.1%} cancelled<br>%{customdata:,} bookings<extra></extra>"), row=r, col=c)
        sig.update_yaxes(tickformat=".0%", rangemode="tozero", row=r, col=c)
    sig.update_annotations(font=dict(family="Newsreader, serif", size=15, color=C["ivory"]))
    sig.update_layout(bargap=0.4)
    show(style(sig, 560, legend=False), "t4_signals")
    small("In this data, guests who ask for something, come back, or change their booking cancel less often. "
          "<b>Two fields are left out on purpose:</b> every booking with a parking space was honoured, which looks like a record-keeping effect rather than a cause, and “non-refundable” bookings are covered below.")

    st.markdown('<div class="sub-title">Deposits: read with care</div>', unsafe_allow_html=True)
    dep = rate_table(d, "deposit_type")
    dep = dep.sort_values("n", ascending=False)
    cc1, cc2 = st.columns([1, 1.2], gap="large")
    with cc1:
        fig = go.Figure(go.Bar(
            x=dep["deposit_type"], y=dep["rate"], marker_color=C["coral"], customdata=dep["n"],
            text=[pct(v) if pd.notna(v) else "" for v in dep["rate"]], textposition="outside",
            textfont=dict(color=C["mute"], size=12),
            hovertemplate="%{x}<br>%{y:.1%} cancelled<br>%{customdata:,} bookings<extra></extra>"))
        fig.update_layout(title="Cancellation rate by deposit type", bargap=0.45)
        fig.update_yaxes(tickformat=".0%", rangemode="tozero")
        show(style(fig, 330, legend=False), "t4_deposit")
    with cc2:
        html("""
        <div class="small" style="font-size:.97rem;color:#a2aac0;line-height:1.7;margin-top:1.4rem;">
        Bookings marked <b>non-refundable</b> cancel far more often than anything else. That does <b>not</b> mean deposits cause cancellations.
        A likely reason is that non-refundable rates are sold at a discount to price-hunting guests, who often hold several options at once, but this data cannot confirm that.
        It also means this dataset cannot tell you whether a deposit would reduce cancellations at your hotels.
        Treat deposits as something to <b>test</b> with a trial on a segment, not as a proven fix.</div>
        """)

# ============================================================================
# TAB 5: BOOKING RISK CHECK
# ============================================================================
with tabs[4]:
    section("Check the risk on a booking",
            "Describe a booking and see how similar bookings turned out in the past. This uses the full dataset, not your sidebar filters.")

    a, b = st.columns([1, 1.15], gap="large")
    with a:
        r_hotel = st.selectbox("Hotel", HOTELS, key="r_hotel")
        r_chan = st.selectbox("Booking channel", [c for c in CHANNELS if c != "Other"], key="r_chan")
        r_lead = st.slider("Days between booking and arrival", 0, 400, 60, key="r_lead")
        r_nights = st.slider("Nights", 1, 21, 3, key="r_nights")

    lb = bucket_of(r_lead, LEAD_BINS, LEAD_LABELS)
    sb = bucket_of(r_nights, STAY_BINS, STAY_LABELS)
    steps = [
        (f"{r_hotel}, {lb} lead time, {sb}, via {r_chan}", (df["hotel"] == r_hotel) & (df["lead_bucket"] == lb) & (df["stay_bucket"] == sb) & (df["market_segment"] == r_chan)),
        (f"{r_hotel}, {lb} lead time and {sb} (any channel)", (df["hotel"] == r_hotel) & (df["lead_bucket"] == lb) & (df["stay_bucket"] == sb)),
        (f"{r_hotel} with a {lb} lead time (any stay length or channel)", (df["hotel"] == r_hotel) & (df["lead_bucket"] == lb)),
        (f"{r_hotel} (all bookings)", (df["hotel"] == r_hotel)),
    ]
    chosen = None
    for label, m in steps:
        if m.sum() >= MIN_N:
            chosen = (label, df[m])
            break
    label, sel = chosen
    r_rate = sel["is_canceled"].mean()
    base = df["is_canceled"].mean()
    ratio = r_rate / base if base else 1
    band = ("Low risk", C["teal"]) if r_rate < 0.15 else ("Moderate risk", C["lamp"]) if r_rate < 0.30 else \
           ("High risk", "#f0a070") if r_rate < 0.45 else ("Very high risk", C["coral"])
    pos = min(r_rate / 0.7, 1) * 100
    avg_pos = min(base / 0.7, 1) * 100
    exact = label.startswith(f"{r_hotel}, {lb} lead time, {sb}, via")

    with b:
        html(f"""
        <div class="risk-wrap">
          <div class="risk-num" style="color:{band[1]}">{pct(r_rate)}</div>
          <div class="risk-word">{band[0]}: {ratio:.1f}× the average booking</div>
          <div class="riskbar"><div class="mark avg" style="left:{avg_pos:.1f}%"></div><div class="mark" style="left:{pos:.1f}%"></div></div>
          <div class="riskscale"><span>0%</span><span>35%</span><span>70%+</span></div>
          <div class="small" style="margin-top:1rem;">The grey tick is the dataset average ({pct(base, 1)}). This estimate rests on <b>{len(sel):,} similar bookings</b>:
          {label}.{"" if exact else " There were too few exact matches, so the match was widened."}</div>
        </div>
        """)

    st.markdown('<div class="sub-title">Where the risk sits: lead time against length of stay</div>', unsafe_allow_html=True)
    hm = rate_table(d, ["lead_bucket", "stay_bucket"])
    piv = hm.pivot(index="stay_bucket", columns="lead_bucket", values="rate").reindex(index=STAY_LABELS, columns=LEAD_LABELS)
    cnt = hm.pivot(index="stay_bucket", columns="lead_bucket", values="n").reindex(index=STAY_LABELS, columns=LEAD_LABELS)
    text = np.where(piv.isna(), "", (piv * 100).round(0).astype("Int64").astype(str) + "%")
    fig = go.Figure(go.Heatmap(
        z=piv.values, x=LEAD_LABELS, y=STAY_LABELS, text=text, texttemplate="%{text}", customdata=cnt.values,
        colorscale=[[0, "#1a2240"], [0.35, "#3d3a6b"], [0.65, "#b5576b"], [1, "#f3a07a"]],
        colorbar=dict(title="Cancelled", tickformat=".0%", outlinewidth=0, thickness=12),
        hovertemplate="Lead time: %{x}<br>Stay: %{y}<br>Cancelled: %{z:.1%}<br>%{customdata:,} bookings<extra></extra>",
        xgap=3, ygap=3, hoverongaps=False))
    fig.update_layout(title="Cancellation rate for every combination (blank = too few bookings)")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    show(style(fig, 460, legend=False), "t5_heat")
    small("This chart follows your sidebar filters. The bottom-right corner (far-ahead, long stays) is where cancellations concentrate.")

# ============================================================================
# TAB 6: WHAT TO DO
# ============================================================================
with tabs[5]:
    section("What to do about it",
            "Each recommendation comes with the evidence from the filtered data. They start with where cancellations concentrate most.")

    # evidence for recommendations
    pocket = d[(d["market_segment"] == "Online TA") & (d["lead_time"] > 90)]
    pocket_share_book = len(pocket) / len(d) if len(d) else 0
    pocket_share_canc = pocket["is_canceled"].sum() / n_canc if n_canc else 0
    pocket_rate = pocket["is_canceled"].mean() if len(pocket) else np.nan

    leadr = rate_table(d, "lead_bucket").set_index("lead_bucket")["rate"]
    early = leadr.get("0–7 days", np.nan)
    late = leadr.get("181–365 days", np.nan)

    city_long = rate_table(d[d["hotel"] == "City Hotel"], "stay_bucket").set_index("stay_bucket")["rate"]
    cl = city_long.get("8–14 nights", np.nan)
    cs = city_long.get("1 night", np.nan)

    req = rate_table(d, "requests_grp").set_index("requests_grp")["rate"]
    r0, r3 = req.get("0", np.nan), req.get("3", np.nan)
    gh = rate_table(d, "guest_history").set_index("guest_history")["rate"]
    g_new, g_ret = gh.get("New guest", np.nan), gh.get("Returning guest", np.nan)

    mr = rate_table(d, ["hotel", "month_name"])
    month_facts = []
    for h in HOTEL_ORDER:
        s = mr[(mr["hotel"] == h) & mr["rate"].notna()]
        if len(s):
            top_row = s.sort_values("rate", ascending=False).iloc[0]
            month_facts.append(f"{h}: {top_row['month_name']} ({pct(top_row['rate'])})")

    def have(*xs):
        return all(pd.notna(x) for x in xs)

    recs = []
    if len(pocket) >= MIN_N:
        recs.append((
            "Start with online agency bookings made far ahead",
            f"Online agency bookings made more than 90 days out are <b>{pct(pocket_share_book)}</b> of all bookings but <b>{pct(pocket_share_canc)}</b> of cancellations, "
            f"and <b>{pct(pocket_rate)}</b> of them are cancelled.",
            "Pilot tighter terms or a deposit on this group only, and compare against an untouched control group. Offer guests an incentive to book direct, where guests cancel far less often in this data."))
    if have(early, late):
        recs.append((
            "Reconfirm bookings as arrival gets closer",
            f"Bookings made within a week cancel <b>{pct(early)}</b> of the time; those made 181 to 365 days ahead cancel <b>{pct(late)}</b>.",
            "Send reminders at about 30, 14 and 3 days, with a one-tap confirm or change-dates link. Offer date changes for a small fee instead of cancellation."))
    if have(cl, cs):
        recs.append((
            "Tier cancellation terms by length of stay",
            f"At the City Hotel, one-night stays cancel <b>{pct(cs)}</b> and 8 to 14 night stays cancel <b>{pct(cl)}</b>.",
            "Use stricter or part-refundable terms from six nights up, balanced by a small rate discount for guests who accept them."))
    if have(r0, r3, g_new, g_ret):
        recs.append((
            "Turn uncommitted bookings into committed ones",
            f"Guests with no special requests cancel <b>{pct(r0)}</b>, against <b>{pct(r3)}</b> for those with three. Returning guests cancel {pct(g_ret)}, new guests {pct(g_new)}.",
            "Invite guests to add requests (room, late check-in, transfers) after booking, and reward returning guests. Each request makes a booking stickier."))
    if month_facts:
        recs.append((
            "Plan overbooking and pricing for each hotel separately",
            "The two hotels do not follow the same curve. Highest cancellation months: " + "; ".join(month_facts) + ".",
            "Set overbooking buffers per hotel and per month from their own history, and price up in strong months knowing how many rooms typically come back."))

    for title, evidence, action in recs:
        html(f"""
        <div class="rec">
          <div class="rec-title">{title}</div>
          <div><h5>What the data shows</h5><p>{evidence}</p></div>
          <div><h5>What to try</h5><p>{action}</p></div>
        </div>
        """)
    if not recs:
        st.info("Too few bookings in these filters to build evidence-backed recommendations. Widen the filters.")

    st.markdown('<div class="sub-title">If cancellations fell, what would you win back?</div>', unsafe_allow_html=True)
    s1, s2 = st.columns([1, 1.6], gap="large")
    with s1:
        thr = st.select_slider("Bookings made at least this many days ahead", options=[0, 30, 60, 90, 120, 180, 270], value=90, key="sc_thr")
        red = st.slider("Cut their cancellations by", 5, 50, 15, step=5, format="%d%%", key="sc_red")
    grp = d[(d["lead_time"] >= thr) & (d["is_canceled"] == 1)]
    kept = len(grp) * red / 100
    nights_back = grp["nights"].sum() * red / 100
    rev_back = grp["room_revenue"].sum() * red / 100
    with s2:
        html(f"""
        <div class="stats" style="margin-top:.2rem;">
          <div class="stat"><div class="stat-val">{kept:,.0f}</div><div class="stat-lab">Bookings kept</div><div class="stat-note">of {len(grp):,} cancelled in this group</div></div>
          <div class="stat"><div class="stat-val">{nights_back:,.0f}</div><div class="stat-lab">Room nights back</div><div class="stat-note">rooms that would be filled</div></div>
          <div class="stat"><div class="stat-val">{money(rev_back)}</div><div class="stat-lab">Revenue won back</div><div class="stat-note">estimate, at the original rates</div></div>
        </div>
        """)
    small("A what-if, not a forecast: it assumes every booking saved is honoured at the rate it was made at, and ignores the cost of whatever policy achieves the cut.")

    with st.expander("Method, definitions and the data"):
        html(f"""
        <div class="small" style="line-height:1.75;">
        <b>Cancelled</b> means the dataset’s <i>is_canceled</i> flag, which includes {int((df['reservation_status'] == 'No-Show').sum()):,} no-shows. <b>Lead time</b> is days from booking to arrival.
        <b>Nights</b> are weekend plus weekday nights. <b>Nightly rate</b> excludes rates of 0 and above {CURRENCY}{MAX_VALID_ADR:,}; <b>room revenue</b> is that rate × nights.
        Rates drawn on fewer than {MIN_N} bookings are hidden. The dataset holds {len(df):,} bookings with arrivals from January 2017 to October 2019.
        Months are not covered equally, so seasonal totals are shown as per-year averages by default. The data shows association, not cause.
        </div>
        """)
        cols = ["hotel", "arrival_dt", "lead_time", "nights", "adr", "market_segment", "customer_type", "deposit_type", "is_canceled"]
        preview = d[cols].head(300)
        dfkw = {"width": "stretch"} if _DF_HAS_WIDTH else {"use_container_width": True}
        st.dataframe(preview, hide_index=True, **dfkw)
        st.download_button("Download filtered bookings (CSV)", d[cols].to_csv(index=False).encode("utf-8"),
                           file_name="filtered_hotel_bookings.csv", mime="text/csv")

html(f"""<div class="foot">Hotel bookings with arrivals from 2017 to 2019. Built with Streamlit, Plotly and pandas.
Rates drawn on fewer than {MIN_N} bookings are hidden. Revenue figures are estimates.</div>""")
