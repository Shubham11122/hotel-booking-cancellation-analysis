import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# ----------------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Hotel Business Intelligence",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# CUSTOM CSS — light high-contrast theme
# ----------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, .stApp, h1, h2, h3, h4, h5, p, li, label { font-family:'Manrope',sans-serif !important; }
.stApp { background:#F5F7FA; color:#14213D; }
header[data-testid="stHeader"] { background:#F5F7FA; }
.block-container { max-width:1320px; }
section[data-testid="stSidebar"] { background:#FFFFFF; border-right:1px solid #D8DEE9; }
h1,h2,h3,h4,h5 { color:#14213D !important; }
.hero { background:#14213D; border-radius:16px; padding:2rem 2.4rem; margin-bottom:1.2rem; }
.hero .hero-eyebrow { color:#7FDBCB; font-weight:700; margin-bottom:.4rem; }
.hero .hero-title { color:#FFFFFF; font-size:2.2rem; font-weight:800; line-height:1.2; }
.hero .hero-sub { color:#E3E9F3; max-width:720px; margin-top:.5rem; line-height:1.6; }
.kpi-card { background:#FFFFFF; border:1px solid #D8DEE9; border-top:4px solid #14213D; border-radius:10px; padding:1rem 1.1rem; min-height:128px; }
.kpi-label { color:#4A5568; font-size:.85rem; font-weight:600; }
.kpi-value { color:#14213D; font-size:1.8rem; font-weight:800; }
.kpi-delta { color:#4A5568; font-size:.8rem; }
.section-tag { color:#0F766E; font-weight:700; font-size:.9rem; }
.insight-box { background:#E6F4F1; border-left:5px solid #0F766E; border-radius:8px; padding:1rem 1.2rem; margin:.8rem 0 1.4rem; color:#14213D; line-height:1.6; }
.rec-card { background:#FFFFFF; border:1px solid #D8DEE9; border-radius:10px; padding:1.1rem 1.3rem; margin-bottom:.8rem; }
.rec-num { color:#0F766E; font-weight:800; margin-right:.6rem; }
.rec-title { color:#14213D; font-weight:700; }
.rec-body { color:#2D3748; margin-top:.35rem; line-height:1.6; }
div[data-baseweb="tab-list"] { gap:.5rem; }
button[data-baseweb="tab"] { background:#FFFFFF; border:1px solid #D8DEE9; border-radius:8px; padding:0 1rem; }
button[data-baseweb="tab"] p { color:#14213D !important; font-weight:700; }
button[data-baseweb="tab"][aria-selected="true"] { background:#14213D; border-color:#14213D; }
button[data-baseweb="tab"][aria-selected="true"] p { color:#FFFFFF !important; }
div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"] { display:none; }
div[data-testid="stPlotlyChart"] { background:#FFFFFF; outline:1px solid #D8DEE9; border-radius:8px; }
.footnote { color:#4A5568; font-size:.8rem; text-align:center; padding:1.5rem 0; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# PLOTLY THEME HELPERS
# ----------------------------------------------------------------------------
PALETTE = {"text": "#14213D", "grid": "#E2E8F0", "bg": "#FFFFFF"}
HOTEL_COLORS = {"City Hotel": "#0F766E", "Resort Hotel": "#D9660B"}
CANCEL_COLORS = {"Canceled": "#B42318", "Checked Out": "#0F766E"}

def style_fig(fig, height=440, legend=True):
    fig.update_layout(
        paper_bgcolor=PALETTE["bg"],
        plot_bgcolor=PALETTE["bg"],
        font=dict(family="Manrope, sans-serif", color=PALETTE["text"], size=13),
        title_font=dict(family="Manrope, sans-serif", size=17, color="#14213D"),
        height=height,
        margin=dict(l=60, r=24, t=95, b=65),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title_text="",
            bgcolor="rgba(0,0,0,0)"
        ) if legend else dict(),
        hoverlabel=dict(bgcolor="#14213D", font_color="#FFFFFF"),
    )
    fig.update_layout(title_x=0.02)
    fig.update_xaxes(automargin=True, showgrid=False, gridcolor=PALETTE["grid"], zeroline=False, linecolor=PALETTE["grid"])
    fig.update_yaxes(automargin=True, rangemode="tozero", showgrid=True, gridcolor=PALETTE["grid"], zeroline=False, linecolor=PALETTE["grid"])
    return fig

def kpi(label, value, delta=None, delta_neg=False):
    delta_html = ""
    if delta:
        cls = "kpi-delta neg" if delta_neg else "kpi-delta"
        delta_html = f'<div class="{cls}">{delta}</div>'
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """

def section_tag(text):
    st.markdown(f'<span class="section-tag">{text}</span>', unsafe_allow_html=True)

def insight(html_text):
    st.markdown(f'<div class="insight-box">💡 {html_text}</div>', unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# DATA LOADING
# ----------------------------------------------------------------------------
MONTH_ORDER = ["January","February","March","April","May","June","July",
               "August","September","October","November","December"]

@st.cache_data
def load_data():
    df = pd.read_csv("hotel_data_clean.csv")
    df["total_stay_nights"] = df["stays_in_weekend_nights"] + df["stays_in_weekdays_nights"]
    df["status_label"] = np.where(df["is_canceled"] == 1, "Canceled", "Checked Out")
    df["arrival_date_month"] = pd.Categorical(df["arrival_date_month"], categories=MONTH_ORDER, ordered=True)

    # lead time buckets
    bins = [-1, 7, 30, 90, 180, 365, np.inf]
    labels = ["0-7 days", "8-30 days", "31-90 days", "91-180 days", "181-365 days", "365+ days"]
    df["lead_time_bucket"] = pd.cut(df["lead_time"], bins=bins, labels=labels)

    # stay length buckets
    stay_bins = [-1, 1, 2, 3, 5, 7, 14, np.inf]
    stay_labels = ["0-1 night", "2 nights", "3 nights", "4-5 nights", "6-7 nights", "8-14 nights", "15+ nights"]
    df["stay_bucket"] = pd.cut(df["total_stay_nights"], bins=stay_bins, labels=stay_labels)

    return df

df = load_data()

# ----------------------------------------------------------------------------
# SIDEBAR FILTERS
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🏨 Filters")
    st.caption("Slice the 2017–2019 booking dataset")

    hotel_options = ["All Hotels"] + sorted(df["hotel"].unique().tolist())
    hotel_choice = st.selectbox("Hotel type", hotel_options)

    year_options = sorted(df["arrival_date_year"].unique().tolist())
    year_choice = st.multiselect("Arrival year", year_options, default=year_options)

    st.markdown("---")
    st.markdown("### 📁 About this data")
    st.caption(
        f"**{len(df):,}** bookings across **{df['city'].nunique()}** cities, "
        f"spanning **{df['arrival_date_year'].min()}–{df['arrival_date_year'].max()}**."
    )
    st.markdown("---")
    st.caption("Built with Streamlit · Plotly · Pandas")

fdf = df.copy()
if hotel_choice != "All Hotels":
    fdf = fdf[fdf["hotel"] == hotel_choice]
if year_choice:
    fdf = fdf[fdf["arrival_date_year"].isin(year_choice)]

if fdf.empty:
    st.warning("No data matches the selected filters. Please broaden your selection.")
    st.stop()

# ----------------------------------------------------------------------------
# HERO
# ----------------------------------------------------------------------------
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Data Visualization · Booking & Cancellation Intelligence</div>
    <div class="hero-title">Investigating the Hotel Business</div>
    <div class="hero-sub">
        A guided look at what drives guests to book — and what drives them to cancel — across
        nearly 86,000 reservations from 2017 to 2019. Explore hotel-type demand, how stay length shapes
        cancellation risk, and how far in advance guests book before changing their minds.
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# KPI ROW
# ----------------------------------------------------------------------------
total_bookings = len(fdf)
cancel_rate = fdf["is_canceled"].mean() * 100
avg_lead = fdf["lead_time"].mean()
avg_stay = fdf["total_stay_nights"].mean()
avg_adr = fdf["adr"].mean()

c1, c2, c3, c4, c5 = st.columns(5)
c1.markdown(kpi("Total Bookings", f"{total_bookings:,}"), unsafe_allow_html=True)
c2.markdown(kpi("Cancellation Rate", f"{cancel_rate:.1f}%", "of all bookings", delta_neg=True), unsafe_allow_html=True)
c3.markdown(kpi("Avg. Lead Time", f"{avg_lead:.0f} days", "booking → arrival"), unsafe_allow_html=True)
c4.markdown(kpi("Avg. Stay Length", f"{avg_stay:.1f} nights"), unsafe_allow_html=True)
c5.markdown(kpi("Avg. Daily Rate", f"€{avg_adr:.0f}", "per night"), unsafe_allow_html=True)

st.write("")

# ----------------------------------------------------------------------------
# TABS
# ----------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "🏙️ Hotel Type & Seasonality",
    "🛏️ Stay Duration Impact",
    "⏳ Lead Time Impact",
    "📋 Summary & Recommendations",
])

# ============================================================================
# TAB 1 — HOTEL TYPE & SEASONALITY
# ============================================================================
with tab1:
    section_tag("Business Question 1")
    st.caption("Charts follow the sidebar filters. Written findings describe the full dataset.")
    st.markdown("#### Which hotel type do customers book most often, and when?")

    left, right = st.columns([0.9, 1.6], gap="large")

    with left:
        share = fdf["hotel"].value_counts().reset_index()
        share.columns = ["hotel", "count"]
        fig_pie = px.pie(
            share, names="hotel", values="count", hole=0.58,
            color="hotel", color_discrete_map=HOTEL_COLORS,
        )
        fig_pie.update_traces(
            textinfo="percent+label", textfont_size=13,
            marker=dict(line=dict(color="#FFFFFF", width=2))
        )
        fig_pie.update_layout(title="Share of Bookings by Hotel Type", showlegend=False)
        st.plotly_chart(style_fig(fig_pie, height=380), use_container_width=True, theme=None)

    with right:
        monthly = (
            fdf.groupby(["arrival_date_year", "arrival_date_month", "hotel"], observed=True)
            .size().groupby(["arrival_date_month", "hotel"], observed=True)
            .mean().reset_index(name="bookings")
        )
        fig_month = px.line(
            monthly, x="arrival_date_month", y="bookings", color="hotel",
            markers=True, color_discrete_map=HOTEL_COLORS,
            category_orders={"arrival_date_month": MONTH_ORDER},
        )
        fig_month.update_layout(title="Average Monthly Bookings by Hotel Type", xaxis_title="", yaxis_title="Bookings")
        fig_month.update_traces(line=dict(width=3), marker=dict(size=7))
        st.plotly_chart(style_fig(fig_month, height=380), use_container_width=True, theme=None)

    city_share = fdf["hotel"].value_counts(normalize=True) * 100
    top_month = monthly.loc[monthly.groupby("hotel")["bookings"].idxmax()]
    low_month = monthly.loc[monthly.groupby("hotel")["bookings"].idxmin()]

    insight(
        f"<b>City Hotel</b> accounts for <b>{city_share.get('City Hotel', 0):.0f}%</b> of all bookings versus "
        f"<b>{city_share.get('Resort Hotel', 0):.0f}%</b> for Resort Hotel — nearly 3:2 in the City Hotel's favour. "
        f"On average, City Hotel peaks in <b>July</b> and Resort Hotel in <b>October</b>, "
        f"and both are lowest in <b>March</b>."
    )

    st.markdown("##### Why this pattern? What could a manager do?")
    colA, colB = st.columns(2)
    with colA:
        st.markdown("""
**Likely drivers of the seasonal shape**
- City Hotel is busiest from May to August, possibly because of summer holidays.
- City Hotel stays higher all year, possibly because of business travel.
- January to March is the quietest period, possibly because fewer people take holidays.
        """)
    with colB:
        st.markdown("""
**Operational & revenue levers**
- Use dynamic pricing to lift ADR at City Hotel in May–Aug and offer off-season packages in Jan–Mar to smooth demand.
- Grow Resort Hotel's corporate/MICE (meetings & events) segment to reduce its seasonal dependency.
- Staff and inventory planning should track the two curves separately rather than a single blended forecast.
        """)

# ============================================================================
# TAB 2 — STAY DURATION IMPACT
# ============================================================================
with tab2:
    section_tag("Business Question 2")
    st.markdown("#### Does length of stay affect the cancellation rate?")

    cxr = fdf.groupby("hotel")["is_canceled"].mean().reset_index()
    cxr["is_canceled"] = cxr["is_canceled"] * 100

    left, right = st.columns([0.8, 1.7], gap="large")
    with left:
        fig_bar = px.bar(
            cxr, x="hotel", y="is_canceled", color="hotel",
            color_discrete_map=HOTEL_COLORS, text_auto=".1f",
        )
        fig_bar.update_traces(textposition="outside", textfont_size=13)
        fig_bar.update_layout(title="Overall Cancellation Rate by Hotel Type", showlegend=False,
                               yaxis_title="Cancellation Rate (%)", xaxis_title="")
        st.plotly_chart(style_fig(fig_bar, height=380), use_container_width=True, theme=None)

    with right:
        stay_cxr = (
            fdf[fdf["total_stay_nights"] <= 14]
            .groupby(["stay_bucket", "hotel"], observed=True)["is_canceled"]
            .mean().reset_index()
        )
        stay_cxr["is_canceled"] = stay_cxr["is_canceled"] * 100
        stay_order = ["0-1 night", "2 nights", "3 nights", "4-5 nights", "6-7 nights", "8-14 nights"]
        fig_stay = px.line(
            stay_cxr, x="stay_bucket", y="is_canceled", color="hotel",
            markers=True, color_discrete_map=HOTEL_COLORS,
            category_orders={"stay_bucket": stay_order},
        )
        fig_stay.update_traces(line=dict(width=3), marker=dict(size=8))
        fig_stay.update_layout(title="Cancellation Rate vs. Length of Stay", xaxis_title="Total Stay Length",
                                yaxis_title="Cancellation Rate (%)")
        st.plotly_chart(style_fig(fig_stay, height=380), use_container_width=True, theme=None)

    all_rates = df.groupby("hotel")["is_canceled"].mean() * 100
    city_rate = all_rates["City Hotel"]
    resort_rate = all_rates["Resort Hotel"]

    insight(
        f"<b>City Hotel</b> bookings cancel at <b>{city_rate:.1f}%</b> versus <b>{resort_rate:.1f}%</b> for Resort Hotel. "
        f"As stay length increases, the cancellation rate for both hotel types trends <b>upward</b> — short 1–2 night "
        f"stays are the most reliable, while longer bookings (8+ nights) show a noticeably higher share of cancellations, "
        f"more sharply for City Hotel than Resort Hotel."
    )

    st.markdown("##### Possible reasons & policy response")
    colA, colB = st.columns(2)
    with colA:
        st.markdown("""
**Why longer stays cancel more**
- Longer bookings are made further out and are more exposed to changing plans, budgets, or competing offers.
- Big-ticket, multi-night bookings are more likely to be "placeholder" reservations while guests keep comparing prices.
- Business travelers (short City Hotel stays) commit closer to the date, leaving less time to cancel.
        """)
    with colB:
        st.markdown("""
**Policy ideas to protect revenue**
- Tiered cancellation terms: stricter (or partially non-refundable) policies for stays of 6+ nights.
- Small deposit or pre-authorization for long-stay bookings, refundable up to a shorter cutoff window.
- Minimum-stay discounts that reward guests who commit early and don't change dates, in place of blanket free cancellation.
        """)

# ============================================================================
# TAB 3 — LEAD TIME IMPACT
# ============================================================================
with tab3:
    section_tag("Business Question 3")
    st.markdown("#### Does booking lead time affect the cancellation rate?")

    lead_cxr = (
        fdf.groupby(["lead_time_bucket", "hotel"], observed=True)["is_canceled"]
        .mean().reset_index()
    )
    lead_cxr["is_canceled"] = lead_cxr["is_canceled"] * 100
    lead_order = ["0-7 days", "8-30 days", "31-90 days", "91-180 days", "181-365 days", "365+ days"]

    fig_lead = px.bar(
        lead_cxr, x="lead_time_bucket", y="is_canceled", color="hotel",
        barmode="group", color_discrete_map=HOTEL_COLORS,
        category_orders={"lead_time_bucket": lead_order}, text_auto=".0f",
    )
    fig_lead.update_traces(textposition="outside", textfont_size=11)
    fig_lead.update_layout(title="Cancellation Rate by Lead-Time Bucket", xaxis_title="Lead Time (booking → arrival)",
                            yaxis_title="Cancellation Rate (%)")
    st.plotly_chart(style_fig(fig_lead, height=420), use_container_width=True, theme=None)

    scatter = (
        fdf.groupby(["lead_time", "hotel"], observed=True)["is_canceled"]
        .mean().reset_index()
    )
    # Smooth trend line via rolling mean (avoids needing the statsmodels package)
    scatter = scatter.sort_values(["hotel", "lead_time"])
    scatter["trend"] = (
        scatter.groupby("hotel")["is_canceled"]
        .transform(lambda s: s.rolling(15, center=True, min_periods=1).mean())
    )

    fig_scatter = go.Figure()
    for hname, color in HOTEL_COLORS.items():
        sub = scatter[scatter["hotel"] == hname]
        fig_scatter.add_trace(go.Scatter(
            x=sub["lead_time"], y=sub["is_canceled"], mode="markers",
            marker=dict(color=color, opacity=0.25, size=6),
            name=f"{hname} (daily)", showlegend=False,
        ))
        fig_scatter.add_trace(go.Scatter(
            x=sub["lead_time"], y=sub["trend"], mode="lines",
            line=dict(color=color, width=3),
            name=hname,
        ))
    fig_scatter.update_layout(title="Cancellation Probability vs. Exact Lead Time (with trend)",
                               xaxis_title="Lead Time (days)", yaxis_title="Cancellation Rate")
    fig_scatter.update_yaxes(tickformat=".0%")
    st.plotly_chart(style_fig(fig_scatter, height=380), use_container_width=True, theme=None)

    all_lead = (df.groupby(["lead_time_bucket", "hotel"], observed=True)["is_canceled"].mean() * 100).reset_index()
    low_bucket = all_lead.loc[all_lead["is_canceled"].idxmin()]
    high_bucket = all_lead.loc[all_lead["is_canceled"].idxmax()]

    insight(
        f"Cancellation risk is lowest for bookings made <b>{low_bucket['lead_time_bucket']}</b> before arrival "
        f"({low_bucket['is_canceled']:.0f}% at {low_bucket['hotel']}) and climbs steadily as lead time grows, peaking "
        f"in the <b>{high_bucket['lead_time_bucket']}</b> bucket (~{high_bucket['is_canceled']:.0f}% for {high_bucket['hotel']}). "
        f"<b>City Hotel</b> rises more sharply across the lead-time range than Resort Hotel, which stays comparatively flatter."
    )

    st.markdown("##### Reducing cancellations on far-out bookings")
    st.markdown("""
- **Automated reminders**: email/SMS nudges at 30, 14 and 3 days before arrival to reduce "forgotten" bookings and last‑minute drop‑off.
- **Refundable deposits**: a small deposit for bookings made 90+ days out, credited toward the stay — filters out low-commitment reservations.
- **Flexible rescheduling instead of cancellation**: let guests move dates for a small fee rather than cancel outright, preserving revenue.
- **Lead-time-based pricing**: slightly better rates for bookings inside 30 days can shift some risky long-lead demand closer to arrival.
    """)

# ============================================================================
# TAB 4 — SUMMARY & RECOMMENDATIONS
# ============================================================================
with tab4:
    section_tag("Executive Summary")
    st.markdown("#### Bringing the three analyses together")

    st.markdown("""
Across nearly 86,000 bookings from 2017–2019, three patterns stand out. **City Hotel dominates volume** (roughly 3:2
over Resort Hotel) with City Hotel peaking in summer, Resort Hotel in October, and both quietest in March. **Cancellation
risk rises with stay length** — short 1–2 night stays are dependable, while multi-night bookings cancel far more
often, especially at City Hotel. And **cancellation risk rises with lead time** — bookings made months in advance
are considerably more likely to fall through than bookings made in the final days before arrival.
    """)

    st.markdown("##### Recommendations")

    recs = [
        ("01", "Grow Resort Hotel and smooth seasonality",
         "Invest marketing spend in Resort Hotel during shoulder months, and build a corporate/MICE package to "
         "reduce its dependence on leisure travel. Use dynamic pricing to lift ADR during "
         "peak months and run off-season offers in Jan–Mar to flatten the demand curve."),
        ("02", "Tier cancellation policy by stay length",
         "Apply stricter or partially non-refundable terms for stays of 6+ nights, and consider a modest deposit for "
         "long-stay bookings. Offer a small rate discount for guests who accept a shorter cancellation window, "
         "directly targeting the segment most likely to cancel."),
        ("03", "Actively manage far-out bookings",
         "Introduce automated reminder emails/SMS at set intervals before arrival, request a refundable deposit for "
         "bookings made 90+ days out, and offer free rescheduling instead of cancellation to preserve the booking "
         "rather than lose it."),
    ]
    for num, title, body in recs:
        st.markdown(f"""
        <div class="rec-card">
            <span class="rec-num">{num}</span><span class="rec-title">{title}</span>
            <div class="rec-body">{body}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("##### Highest-impact recommendation")
    insight(
        "The <b>lead-time deposit + reminder policy</b> is likely to have the biggest impact. At City Hotel, "
        "bookings made more than 90 days ahead are about one third of bookings but about 44% of cancellations."
    )

    with st.expander("📄 View filtered raw data"):
        st.dataframe(
            fdf[["hotel", "arrival_date", "lead_time", "total_stay_nights", "adr",
                 "is_canceled", "market_segment", "customer_type", "city"]].head(500),
            use_container_width=True, height=350,
        )

st.markdown('<div class="footnote">Hotel Business Intelligence Dashboard · Dataset: 2017–2019 bookings · Built for the Data Visualization project brief</div>', unsafe_allow_html=True)
        )

st.markdown('<div class="footnote">Hotel Business Intelligence Dashboard · Dataset: 2017–2019 bookings · Built for the Data Visualization project brief</div>', unsafe_allow_html=True)
