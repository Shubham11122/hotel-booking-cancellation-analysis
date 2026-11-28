"""
Shared code for every page: settings, theme, data loading, header filters and chart helpers.
Every page in views/ imports from here, so a change made here shows up everywhere.
"""

import inspect
from contextlib import contextmanager

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ============================================================================
# SETTINGS YOU MAY WANT TO EDIT
# ============================================================================
PROJECT_NAME = "Hotel Booking Cancellation Analysis"
PROJECT_TAGLINE = "Investigating the hotel business with data visualization"
AUTHOR = "Shubham"
GITHUB_URL = "https://github.com/Shubham11122"

DATA_FILE = "hotel_data_clean.csv"
CURRENCY = "€"          # symbol for nightly rates and revenue estimates
MIN_N = 40              # a rate is only drawn when at least this many bookings stand behind it
MAX_VALID_ADR = 1000    # nightly rates of 0, or above this, are treated as bad data
RAW_ROWS_PER_BRIEF = 119_000   # raw size quoted in the project brief (used on the cleaning page)

# ============================================================================
# DESIGN TOKENS
# ============================================================================
C = {
    "bg": "#f3f5f9", "surface": "#ffffff", "line": "#e2e7ef",
    "ink": "#0f1b33", "mute": "#566179", "faint": "#8792a8",
    "navy": "#0f1b33", "navy2": "#1b2a4a",
    "city": "#2563a8",       # City Hotel
    "resort": "#f0a53a",     # Resort Hotel
    "cancel": "#e4572e",     # cancelled
    "stay": "#2a9d8f",       # became a stay
    "lamp": "#f6c86a",       # lit window
}
HOTEL_COLORS = {"City Hotel": C["city"], "Resort Hotel": C["resort"]}
HOTEL_ORDER = ["City Hotel", "Resort Hotel"]
HEAT = [[0, "#fff6e8"], [0.35, "#f9c784"], [0.7, "#ee8a5b"], [1, "#b83a22"]]

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
MONTH_SHORT = [m[:3] for m in MONTHS]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

LEAD_BINS = [-1, 7, 30, 90, 180, 365, np.inf]
LEAD_LABELS = ["0–7 days", "8–30 days", "31–90 days", "91–180 days", "181–365 days", "Over 365 days"]
STAY_BINS = [-1, 0, 1, 2, 3, 5, 7, 14, np.inf]
STAY_LABELS = ["0 nights", "1 night", "2 nights", "3 nights", "4–5 nights", "6–7 nights", "8–14 nights", "15+ nights"]
ADR_BINS = [0, 50, 75, 100, 125, 150, 200, np.inf]
ADR_LABELS = ["Up to 50", "51–75", "76–100", "101–125", "126–150", "151–200", "Over 200"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&display=swap');
:root{
  --bg:#f3f5f9; --surface:#fff; --line:#e2e7ef; --ink:#0f1b33; --mute:#566179; --faint:#8792a8;
  --navy:#0f1b33; --navy2:#1b2a4a; --city:#2563a8; --resort:#f0a53a; --cancel:#e4572e; --stay:#2a9d8f; --lamp:#f6c86a;
}
html, body, .stApp{ font-family:'Instrument Sans', system-ui, sans-serif; }
.stApp{ background:var(--bg); color:var(--ink); }
.block-container{ max-width:1280px; padding-top:5.2rem; padding-bottom:4rem; }
header[data-testid="stHeader"]{ background:rgba(255,255,255,.92); border-bottom:1px solid var(--line); }
footer, #MainMenu{ visibility:hidden; }
h1,h2,h3{ font-family:'Newsreader', serif; color:var(--ink); }

/* page banner */
.banner{ background:var(--navy); border-radius:18px; padding:1.7rem 2.1rem 1.8rem; margin:0 0 .85rem; }
.banner-title{ font-family:'Newsreader', serif; font-size:clamp(1.9rem, 3.6vw, 2.6rem); font-weight:500; color:#fff; line-height:1.1; letter-spacing:-.01em; }
.banner-lead{ color:#b9c4dc; max-width:74ch; margin-top:.6rem; font-size:1.02rem; line-height:1.65; }

/* header filter bar */
.st-key-filterbar{ background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:.85rem 1.1rem .4rem; margin-bottom:.4rem; }
.st-key-filterbar label p{ font-size:.82rem; color:var(--mute); font-weight:500; }
.fcount{ color:var(--mute); font-size:.9rem; margin:.1rem 0 1.2rem .15rem; }
.fcount b{ color:var(--ink); font-weight:600; }

/* KPI tiles */
.kpis{ display:grid; grid-template-columns:repeat(auto-fit, minmax(185px, 1fr)); gap:.9rem; margin:.5rem 0 1.4rem; }
.kpi{ background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:1.05rem 1.2rem 1.1rem; }
.kpi-val{ font-family:'Newsreader', serif; font-size:2.15rem; line-height:1.1; font-weight:500; color:var(--ink); font-variant-numeric:tabular-nums; }
.kpi-lab{ color:var(--ink); font-size:.93rem; font-weight:600; margin-top:.4rem; }
.kpi-note{ color:var(--faint); font-size:.82rem; line-height:1.4; margin-top:.15rem; }
.kpi.dark{ background:var(--navy); border-color:var(--navy); }
.kpi.dark .kpi-val{ color:#fff; } .kpi.dark .kpi-lab{ color:#dbe3f4; } .kpi.dark .kpi-note{ color:#93a1c0; }
.kpi.warn .kpi-val{ color:var(--cancel); }
.kpi.good .kpi-val{ color:var(--stay); }

/* cards */
[class*="st-key-card_"]{ background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:1.1rem 1.25rem 1rem; box-shadow:0 1px 2px rgba(15,27,51,.04); }
.card-title{ font-family:'Newsreader', serif; font-size:1.25rem; font-weight:500; color:var(--ink); line-height:1.3; }
.card-hint{ color:var(--faint); font-size:.88rem; margin:.15rem 0 .35rem; line-height:1.45; }
.takeaway{ border-top:1px solid var(--line); margin-top:.35rem; padding-top:.7rem; color:var(--mute); font-size:.94rem; line-height:1.6; }
.takeaway b{ color:var(--ink); font-weight:600; }

/* sections */
.sec-title{ font-family:'Newsreader', serif; font-size:1.75rem; font-weight:500; color:var(--ink); margin:1.8rem 0 .3rem; letter-spacing:-.005em; }
.sec-lead{ color:var(--mute); font-size:1.02rem; line-height:1.65; max-width:78ch; margin:0 0 1rem; }
.body{ color:var(--mute); font-size:1rem; line-height:1.7; max-width:82ch; }
.body b{ color:var(--ink); font-weight:600; }
.body ul{ padding-left:1.15rem; margin:.4rem 0; } .body li{ margin-bottom:.35rem; }
.small{ color:var(--faint); font-size:.86rem; line-height:1.55; max-width:84ch; }
.small b{ color:var(--mute); font-weight:600; }

.callout{ background:#fff7e8; border:1px solid #f3dcae; border-radius:12px; padding:.9rem 1.15rem; color:#6b4b12; font-size:.94rem; line-height:1.65; margin:.6rem 0 1rem; }
.callout.blue{ background:#eef4fc; border-color:#cfe0f5; color:#1d4673; }
.callout b{ font-weight:600; }

.pill{ display:inline-block; padding:.12rem .6rem; border-radius:999px; font-size:.78rem; font-weight:600; background:#e8f0fb; color:#1d4f87; }
.pill.ok{ background:#e3f4f1; color:#19695f; } .pill.warn{ background:#fdebe5; color:#b13d1d; } .pill.amber{ background:#fff0d6; color:#8a5a0c; }

/* approach steps */
.steps{ display:grid; grid-template-columns:repeat(auto-fit, minmax(175px, 1fr)); gap:.9rem; margin:.4rem 0 1rem; }
.step{ background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:1.05rem 1.15rem; }
.step-n{ font-family:'Newsreader', serif; font-size:1.7rem; color:var(--city); line-height:1; }
.step-t{ font-weight:600; color:var(--ink); margin:.5rem 0 .25rem; font-size:.98rem; }
.step-d{ color:var(--mute); font-size:.9rem; line-height:1.55; }

/* simple tables */
table.tbl{ width:100%; border-collapse:collapse; font-size:.93rem; background:var(--surface); border:1px solid var(--line); border-radius:12px; overflow:hidden; }
table.tbl th{ text-align:left; background:#f0f3f9; color:var(--mute); font-weight:600; padding:.65rem .9rem; font-size:.85rem; }
table.tbl td{ padding:.65rem .9rem; border-top:1px solid var(--line); color:var(--ink); vertical-align:top; line-height:1.5; }
table.tbl td.m{ color:var(--mute); }

/* insight and recommendation blocks */
.ins{ background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:1.15rem 1.3rem 1.2rem; height:100%; }
.ins-num{ font-family:'Newsreader', serif; font-size:2.4rem; line-height:1; color:var(--cancel); font-weight:500; font-variant-numeric:tabular-nums; }
.ins-t{ font-family:'Newsreader', serif; font-size:1.2rem; line-height:1.3; color:var(--ink); margin:.55rem 0 .4rem; font-weight:500; }
.ins-d{ color:var(--mute); font-size:.93rem; line-height:1.6; }
.ins-d b{ color:var(--ink); font-weight:600; }
.rec{ background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:1.2rem 1.4rem; margin-bottom:.9rem;
  display:grid; grid-template-columns:minmax(200px,1fr) 1.5fr 1.5fr; gap:1.8rem; }
.rec-t{ font-family:'Newsreader', serif; font-size:1.25rem; line-height:1.3; color:var(--ink); font-weight:500; }
.rec h5{ margin:0 0 .3rem; font-size:.9rem; font-weight:600; color:var(--ink); }
.rec p{ margin:0; color:var(--mute); font-size:.94rem; line-height:1.65; }
.rec p b{ color:var(--ink); font-weight:600; }
@media (max-width:900px){ .rec{ grid-template-columns:1fr; gap:.8rem; } }

/* hero facade (overview page) */
.hero{ display:flex; gap:2.6rem; align-items:center; flex-wrap:wrap; background:var(--navy); border-radius:20px; padding:2.2rem 2.4rem; margin-bottom:1rem; }
.hero-text{ flex:1 1 380px; min-width:0; }
.hero-name{ font-family:'Newsreader', serif; font-size:clamp(2.3rem, 4.8vw, 3.5rem); font-weight:500; color:#fff; line-height:1.04; letter-spacing:-.015em; }
.hero-tag{ color:var(--lamp); font-family:'Newsreader', serif; font-size:1.25rem; margin:.7rem 0 1rem; }
.hero-sub{ color:#b9c4dc; font-size:1.03rem; line-height:1.7; max-width:56ch; }
.facade{ flex:0 0 auto; width:250px; }
.facade-body{ border:1px solid #2a3a5f; border-bottom:0; border-radius:12px 12px 0 0; background:#0a1326; padding:16px 16px 14px; }
.facade-grid{ display:grid; grid-template-columns:repeat(10, 1fr); gap:5px; }
.win{ aspect-ratio:3/4; border-radius:2px; }
.win.lit{ background:var(--lamp); box-shadow:0 0 8px rgba(246,200,106,.45); animation:lightup .55s ease-out both; }
.win.dark{ background:#070d1b; border:1px solid #1d2b4d; }
@keyframes lightup{ from{ background:#070d1b; box-shadow:none; opacity:.35; } to{ opacity:1; } }
.facade-ground{ border-top:3px solid #2a3a5f; }
.facade-cap{ color:#93a1c0; font-size:.84rem; line-height:1.55; margin-top:.7rem; }
.facade-cap b{ color:#fff; font-weight:500; }
@media (prefers-reduced-motion: reduce){ .win.lit{ animation:none; } }

/* tabs */
button[data-baseweb="tab"] p{ font-size:.98rem; font-weight:500; color:var(--mute); }
button[data-baseweb="tab"][aria-selected="true"] p{ color:var(--city); font-weight:600; }
div[data-baseweb="tab-highlight"]{ background-color:var(--city) !important; }
div[data-baseweb="tab-border"]{ background-color:var(--line) !important; }

/* risk gauge */
.risk-num{ font-family:'Newsreader', serif; font-size:4.4rem; line-height:1; font-weight:500; font-variant-numeric:tabular-nums; }
.risk-word{ font-family:'Newsreader', serif; font-size:1.35rem; margin:.3rem 0 .8rem; color:var(--ink); }
.riskbar{ position:relative; height:8px; border-radius:4px; background:linear-gradient(90deg, #2a9d8f 0%, #f0a53a 50%, #e4572e 100%); margin:1.4rem 0 .4rem; }
.mark{ position:absolute; top:-7px; width:3px; height:22px; border-radius:2px; background:var(--ink); }
.mark.avg{ background:var(--faint); height:16px; top:-4px; }
.riskscale{ display:flex; justify-content:space-between; color:var(--faint); font-size:.78rem; }

.foot{ color:var(--faint); font-size:.84rem; padding:2rem 0 0; border-top:1px solid var(--line); margin-top:3rem; line-height:1.6; }
.foot a{ color:var(--city); text-decoration:none; }
</style>
"""

_PLOT_HAS_WIDTH = "width" in inspect.signature(st.plotly_chart).parameters
_DF_HAS_WIDTH = "width" in inspect.signature(st.dataframe).parameters
PLOT_CONFIG = {"displayModeBar": False}


# ============================================================================
# SMALL HELPERS
# ============================================================================
def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def html(s: str) -> None:
    """Render HTML. Lines are collapsed so Markdown never mistakes indented HTML for code."""
    s = " ".join(line.strip() for line in s.strip().splitlines())
    s = s.replace("$", "&#36;")
    st.markdown(s, unsafe_allow_html=True)


def pct(x: float, digits: int = 0) -> str:
    return "n/a" if pd.isna(x) else f"{x * 100:.{digits}f}%"


def money(x: float) -> str:
    if pd.isna(x):
        return "n/a"
    if abs(x) >= 1e6:
        return f"{CURRENCY}{x / 1e6:.1f}M"
    if abs(x) >= 1e3:
        return f"{CURRENCY}{x / 1e3:.0f}K"
    return f"{CURRENCY}{x:.0f}"


def show(fig: go.Figure, key: str) -> None:
    kw = {"width": "stretch"} if _PLOT_HAS_WIDTH else {"use_container_width": True}
    st.plotly_chart(fig, key=key, config=PLOT_CONFIG, **kw)


def show_table(data, **kwargs) -> None:
    kw = {"width": "stretch"} if _DF_HAS_WIDTH else {"use_container_width": True}
    st.dataframe(data, hide_index=True, **kw, **kwargs)


def section(title: str, lead: str = "") -> None:
    out = f'<div class="sec-title">{title}</div>'
    if lead:
        out += f'<div class="sec-lead">{lead}</div>'
    html(out)


def callout(text: str, kind: str = "") -> None:
    html(f'<div class="callout {kind}">{text}</div>')


def kpi_row(items) -> None:
    """items: list of (value, label, note, variant) where variant is '', 'dark', 'warn' or 'good'."""
    out = '<div class="kpis">'
    for value, label, note, variant in items:
        out += (f'<div class="kpi {variant}"><div class="kpi-val">{value}</div>'
                f'<div class="kpi-lab">{label}</div><div class="kpi-note">{note}</div></div>')
    html(out + "</div>")


@contextmanager
def card(key: str):
    with st.container(key=f"card_{key}"):
        yield


def chart_card(key: str, title: str, fig: go.Figure, takeaway: str = "", hint: str = "", height: int = 360, legend: bool = True) -> None:
    """A white card with a title, one chart and a plain-language takeaway underneath."""
    with card(key):
        head = f'<div class="card-title">{title}</div>'
        if hint:
            head += f'<div class="card-hint">{hint}</div>'
        html(head)
        show(style(fig, height, legend), f"plot_{key}")
        if takeaway:
            html(f'<div class="takeaway">{takeaway}</div>')


def style(fig: go.Figure, height: int = 360, legend: bool = True) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Instrument Sans, sans-serif", color=C["mute"], size=13),
        margin=dict(l=4, r=8, t=28, b=4),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor=C["line"], font=dict(color=C["ink"], family="Instrument Sans, sans-serif")),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=C["line"], tickfont=dict(color=C["mute"]))
    fig.update_yaxes(showgrid=True, gridcolor="#edf0f6", zeroline=False, linecolor="rgba(0,0,0,0)", tickfont=dict(color=C["mute"]))
    return fig


def rate_table(d: pd.DataFrame, by) -> pd.DataFrame:
    """Cancellation rate per group, with the booking count behind it. Tiny groups get no rate."""
    g = (d.groupby(by, observed=True)
          .agg(n=("is_canceled", "size"), cancelled=("is_canceled", "sum"))
          .reset_index())
    g["rate"] = g["cancelled"] / g["n"]
    g.loc[g["n"] < MIN_N, "rate"] = np.nan
    return g


def hotel_lines(fig, g, x, row=None, col=None, y="rate", n="n", mode="lines+markers", yfmt=".1%"):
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


def rate_bar(d: pd.DataFrame, col: str, order=None, split: bool = False, horizontal: bool = False,
             top: int = None, show_avg: bool = True) -> go.Figure:
    """Cancellation rate by one category, optionally split by hotel, with a dotted average line."""
    avg = d["is_canceled"].mean()
    fig = go.Figure()
    if split:
        g = rate_table(d, ["hotel", col])
        g[col] = g[col].astype(str)
        cats = list(order) if order else g.groupby(col)["n"].sum().sort_values(ascending=False).index.tolist()
        if top:
            cats = cats[:top]
        for h in HOTEL_ORDER:
            s = g[(g["hotel"] == h) & g[col].isin(cats)]
            if s.empty:
                continue
            fig.add_bar(**{("y" if horizontal else "x"): s[col], ("x" if horizontal else "y"): s["rate"]},
                        orientation="h" if horizontal else "v", name=h, marker_color=HOTEL_COLORS[h], customdata=s["n"],
                        hovertemplate="%{" + ("y" if horizontal else "x") + "}<br>" + h + ": %{" + ("x" if horizontal else "y") + ":.1%}<br>%{customdata:,} bookings<extra></extra>")
        fig.update_layout(barmode="group", bargap=0.3)
    else:
        g = rate_table(d, col)
        g[col] = g[col].astype(str)
        g = g[g["rate"].notna()]
        if order:
            g = g.set_index(col).reindex([o for o in order if o in set(g[col])]).reset_index()
        else:
            g = g.sort_values("n", ascending=False)
            if top:
                g = g.head(top)
        vals = g["rate"]
        fig.add_bar(**{("y" if horizontal else "x"): g[col], ("x" if horizontal else "y"): vals},
                    orientation="h" if horizontal else "v", marker_color=C["cancel"], customdata=g["n"],
                    text=[pct(v) for v in vals], textposition="outside", textfont=dict(color=C["ink"], size=12),
                    hovertemplate="%{" + ("y" if horizontal else "x") + "}<br>%{" + ("x" if horizontal else "y") + ":.1%} cancelled<br>%{customdata:,} bookings<extra></extra>")
        fig.update_layout(bargap=0.35)
        cats = g[col].tolist()
    if show_avg and not np.isnan(avg):
        if horizontal:
            fig.add_vline(x=avg, line_dash="dot", line_color=C["faint"], annotation_text=f"Average {pct(avg)}", annotation_position="top", annotation_font_color=C["faint"])
        else:
            fig.add_hline(y=avg, line_dash="dot", line_color=C["faint"], annotation_text=f"Average {pct(avg)}", annotation_position="top left", annotation_font_color=C["faint"])
    if horizontal:
        fig.update_yaxes(categoryorder="array", categoryarray=cats[::-1], showgrid=False)
        fig.update_xaxes(tickformat=".0%", showgrid=True, gridcolor="#edf0f6", rangemode="tozero")
    else:
        fig.update_xaxes(categoryorder="array", categoryarray=cats)
        fig.update_yaxes(tickformat=".0%", rangemode="tozero", title="Cancelled")
    return fig


def spread_text(g: pd.DataFrame, col: str, suffix: str = "") -> str:
    """One-sentence takeaway: which group cancels most and least."""
    s = g[g["rate"].notna()].sort_values("rate")
    if len(s) < 2:
        return "There are too few bookings in the current filters to compare groups."
    lo, hi = s.iloc[0], s.iloc[-1]
    return (f"<b>{hi[col]}</b>{suffix} cancels most at {pct(hi['rate'])}; <b>{lo[col]}</b>{suffix} cancels least at {pct(lo['rate'])}. "
            f"That is a gap of {(hi['rate'] - lo['rate']) * 100:.0f} percentage points.")


def bucket_of(value, bins, labels):
    return labels[int(np.searchsorted(bins, value, side="left")) - 1]


def cramers_v(x: pd.Series, y: pd.Series) -> float:
    """Bias-corrected Cramér's V: 0 means no link between the two columns, 1 means a perfect link."""
    ct = pd.crosstab(x, y).values.astype(float)
    n = ct.sum()
    if n == 0 or min(ct.shape) < 2:
        return 0.0
    exp = ct.sum(1, keepdims=True) @ ct.sum(0, keepdims=True) / n
    mask = exp > 0
    chi2 = (((ct - exp) ** 2)[mask] / exp[mask]).sum()
    r, k = ct.shape
    phi2 = chi2 / n
    phi2c = max(0.0, phi2 - (k - 1) * (r - 1) / (n - 1))
    rc = r - (r - 1) ** 2 / (n - 1)
    kc = k - (k - 1) ** 2 / (n - 1)
    denom = min(kc - 1, rc - 1)
    return float(np.sqrt(phi2c / denom)) if denom > 0 else 0.0


def facade_html(rate: float, label: str, dark_text: str = "") -> str:
    dark_count = int(round(rate * 100))
    order = np.random.default_rng(11).permutation(100)
    dark_idx = set(order[:dark_count].tolist())
    windows = "".join(
        f'<div class="win {"dark" if i in dark_idx else "lit"}" style="animation-delay:{((i * 7) % 100) * 0.008:.2f}s"></div>'
        for i in range(100))
    return (f'<div class="facade"><div class="facade-body"><div class="facade-grid">{windows}</div></div>'
            f'<div class="facade-ground"></div>'
            f'<div class="facade-cap">{label} Each window is one booking out of every 100. '
            f'<b>{100 - dark_count} became a stay.</b> {dark_count} were cancelled, and those rooms stayed dark.</div></div>')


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
    df["weekday"] = pd.Categorical(df["arrival_dt"].dt.day_name(), categories=WEEKDAYS, ordered=True)

    df["nights"] = df["stays_in_weekend_nights"] + df["stays_in_weekdays_nights"]
    df["lead_bucket"] = pd.cut(df["lead_time"], LEAD_BINS, labels=LEAD_LABELS)
    df["stay_bucket"] = pd.cut(df["nights"], STAY_BINS, labels=STAY_LABELS)
    df["stay_type"] = np.select(
        [(df["stays_in_weekend_nights"] > 0) & (df["stays_in_weekdays_nights"] > 0), df["stays_in_weekend_nights"] > 0,
         df["stays_in_weekdays_nights"] > 0],
        ["Weekend and weekday", "Weekend only", "Weekday only"], default="No nights recorded")

    # nightly rate: 0 and extreme values are bad data, so they are left out of price and revenue maths
    df["adr_ok"] = df["adr"].where((df["adr"] > 0) & (df["adr"] <= MAX_VALID_ADR))
    df["adr_bucket"] = pd.cut(df["adr_ok"], ADR_BINS, labels=ADR_LABELS)
    df["room_revenue"] = df["adr_ok"].fillna(0) * df["nights"]

    df["market_segment"] = df["market_segment"].replace({"Undefined": "Other"})
    df["customer_type"] = df["customer_type"].replace({"Bussiness": "Business"})
    df["guest_history"] = np.where(df["is_repeated_guest"] == 1, "Returning guest", "New guest")
    kids = df["children"].fillna(0) + df["babies"]
    df["kids_flag"] = np.where(kids > 0, "With children", "No children")
    party = df["adults"] + kids
    df["party_size"] = pd.cut(party, [-1, 1, 2, 3, np.inf], labels=["1 person", "2 people", "3 people", "4 or more"])
    df["requests_grp"] = pd.cut(df["total_of_special_requests"], [-1, 0, 1, 2, 3, np.inf], labels=["0", "1", "2", "3", "4+"])
    df["changes_grp"] = pd.cut(df["booking_changes"], [-1, 0, 1, 2, np.inf], labels=["0", "1", "2", "3+"])
    df["prev_cancel_grp"] = pd.cut(df["previous_cancellations"], [-1, 0, 1, np.inf], labels=["None", "One", "Two or more"])
    df["waiting_grp"] = pd.cut(df["days_in_waiting_list"], [-1, 0, 30, 100, np.inf],
                               labels=["No wait", "1–30 days", "31–100 days", "Over 100 days"])
    df["parking_flag"] = np.where(df["required_car_parking_spaces"] > 0, "Parking requested", "No parking")
    agent = df["agent"].astype(str).str.replace(r"\.0$", "", regex=True)
    df["agent_label"] = np.where(agent == "No Agent", "No agent", "Agent " + agent)
    return df


@st.cache_data
def csv_column_count() -> int:
    """Number of columns in the cleaned CSV itself (load_data adds helper columns on top)."""
    return pd.read_csv(DATA_FILE, nrows=0).shape[1]


# ============================================================================
# HEADER FILTERS (kept in session_state so they survive page changes)
# ============================================================================
def _defaults(df: pd.DataFrame) -> dict:
    return {
        "hotel": "All hotels", "years": sorted(df["arrival_date_year"].unique().tolist()),
        "channels": [], "customers": [],
        "months": [], "outcome": "All outcomes", "deposits": [], "cities": [], "kids": "All guests",
        "lead": (0, int(df["lead_time"].max())), "nights": (0, int(df["nights"].max())), "adr": (0, MAX_VALID_ADR),
    }


def _pw(fn, key, default, *args, **kw):
    """Create a widget whose value survives page changes (Streamlit drops widget state on pages that don't draw it)."""
    wkey, fkey = "w_" + key, "f_" + key
    if wkey not in st.session_state:
        st.session_state[wkey] = st.session_state.get(fkey, default)
    val = fn(*args, key=wkey, **kw)
    st.session_state[fkey] = val
    return val


def _reset(defaults: dict) -> None:
    for k, v in defaults.items():
        st.session_state["f_" + k] = v
        st.session_state["w_" + k] = v


def apply_filters(df: pd.DataFrame, advanced: bool = False) -> pd.DataFrame:
    s = st.session_state
    dflt = _defaults(df)
    g = lambda k: s.get("f_" + k, dflt[k])
    m = pd.Series(True, index=df.index)
    if g("hotel") != "All hotels":
        m &= df["hotel"] == g("hotel")
    if g("years"):
        m &= df["arrival_date_year"].isin(g("years"))
    if g("channels"):
        m &= df["market_segment"].isin(g("channels"))
    if g("customers"):
        m &= df["customer_type"].isin(g("customers"))
    if advanced:
        if g("months"):
            m &= df["month_name"].isin(g("months"))
        if g("outcome") == "Cancelled":
            m &= df["is_canceled"] == 1
        elif g("outcome") == "Stayed":
            m &= df["is_canceled"] == 0
        if g("deposits"):
            m &= df["deposit_type"].isin(g("deposits"))
        if g("cities"):
            m &= df["city"].isin(g("cities"))
        if g("kids") == "With children":
            m &= df["kids_flag"] == "With children"
        elif g("kids") == "No children":
            m &= df["kids_flag"] == "No children"
        lo, hi = g("lead")
        m &= df["lead_time"].between(lo, hi)
        lo, hi = g("nights")
        m &= df["nights"].between(lo, hi)
        lo, hi = g("adr")
        if (lo, hi) != (0, MAX_VALID_ADR):
            m &= df["adr_ok"].between(max(lo, 0.01), hi)
    return df[m]


def filter_bar(df: pd.DataFrame, advanced: bool = False) -> pd.DataFrame:
    dflt = _defaults(df)
    hotels = [h for h in HOTEL_ORDER if h in df["hotel"].unique()]
    years = dflt["years"]
    channels = df["market_segment"].value_counts().index.tolist()
    customers = df["customer_type"].value_counts().index.tolist()

    with st.container(key="filterbar"):
        c = st.columns([1.05, 1.25, 1.6, 1.3, 0.8], gap="small")
        with c[0]:
            _pw(st.selectbox, "hotel", dflt["hotel"], "Hotel", ["All hotels"] + hotels)
        with c[1]:
            _pw(st.multiselect, "years", dflt["years"], "Arrival year", years)
        with c[2]:
            _pw(st.multiselect, "channels", [], "Booking channel", channels, placeholder="All channels")
        with c[3]:
            _pw(st.multiselect, "customers", [], "Guest type", customers, placeholder="All guest types")
        with c[4]:
            html('<div style="height:1.72rem"></div>')
            st.button("Reset filters", on_click=_reset, args=(dflt,), key="btn_reset")

        if advanced:
            c2 = st.columns([1.2, 1, 1.2, 1.2], gap="small")
            with c2[0]:
                _pw(st.multiselect, "months", [], "Arrival month", MONTHS, placeholder="All months")
            with c2[1]:
                _pw(st.selectbox, "outcome", dflt["outcome"], "Outcome", ["All outcomes", "Cancelled", "Stayed"])
            with c2[2]:
                _pw(st.multiselect, "deposits", [], "Deposit type", df["deposit_type"].value_counts().index.tolist(), placeholder="Any deposit type")
            with c2[3]:
                _pw(st.selectbox, "kids", dflt["kids"], "Children in party", ["All guests", "With children", "No children"])
            c3 = st.columns([1.2, 1.2, 1.2, 1.2], gap="small")
            with c3[0]:
                _pw(st.slider, "lead", dflt["lead"], "Lead time (days)", 0, dflt["lead"][1])
            with c3[1]:
                _pw(st.slider, "nights", dflt["nights"], "Nights stayed", 0, dflt["nights"][1])
            with c3[2]:
                _pw(st.slider, "adr", dflt["adr"], f"Nightly rate ({CURRENCY})", 0, MAX_VALID_ADR)
            with c3[3]:
                top_cities = df["city"].value_counts().index.tolist()
                _pw(st.multiselect, "cities", [], "City", top_cities, placeholder="All cities")

    d = apply_filters(df, advanced)
    extra = " The extra filters in this bar apply on this page only." if advanced else ""
    html(f'<div class="fcount">Showing <b>{len(d):,}</b> of {len(df):,} bookings. These filters apply to every chart and number on this page.{extra}</div>')
    return d


def page_header(title: str, lead: str, filters: bool = True, advanced: bool = False) -> pd.DataFrame:
    """Draw the banner and (optionally) the header filter bar. Returns the filtered data."""
    df = load_data()
    html(f'<div class="banner"><div class="banner-title">{title}</div><div class="banner-lead">{lead}</div></div>')
    if not filters:
        return df
    d = filter_bar(df, advanced)
    if d.empty:
        st.info("No bookings match these filters. Choose Reset filters above, or widen your selection.")
        st.stop()
    return d


def page_footer() -> None:
    html(f'<div class="foot">{PROJECT_NAME}. Built by {AUTHOR} with Streamlit, Plotly and pandas. '
         f'<a href="{GITHUB_URL}" target="_blank">GitHub</a>. Rates drawn on fewer than {MIN_N} bookings are hidden, and revenue figures are estimates.</div>')


def core_numbers(d: pd.DataFrame) -> dict:
    n = len(d)
    canc = int(d["is_canceled"].sum())
    rev_total = d["room_revenue"].sum()
    rev_lost = d.loc[d["is_canceled"] == 1, "room_revenue"].sum()
    return dict(
        n=n, canc=canc, rate=canc / n if n else np.nan,
        noshow=int((d["reservation_status"] == "No-Show").sum()),
        rev_total=rev_total, rev_lost=rev_lost, lost_share=rev_lost / rev_total if rev_total else np.nan,
        med_lead=d["lead_time"].median(), med_adr=d["adr_ok"].median(), avg_nights=d["nights"].mean(),
    )
