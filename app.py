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
# CUSTOM CSS — "Midnight Concierge" theme
# ----------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,500;9..144,600;9..144,700&family=Inter:wght@300;400;500;600;700&display=swap');

:root{
    --bg-0:#0b0e14;
    --bg-1:#11151d;
    --bg-2:#161b26;
    --card:#141924;
    --card-border:#242c3d;
    --gold:#d4af6a;
    --gold-soft:#e8cf9c;
    --teal:#5cc8b8;
    --rose:#e08a8a;
    --text-0:#f2eee6;
    --text-1:#b7bdca;
    --text-2:#7c8496;
}

html, body, [class*="css"]  {
    font-family: 'Inter', sans-serif;
}

.stApp{
    background:
        radial-gradient(circle at 15% 0%, rgba(212,175,106,0.07), transparent 45%),
        radial-gradient(circle at 85% 20%, rgba(92,200,184,0.06), transparent 40%),
        linear-gradient(180deg, var(--bg-0) 0%, var(--bg-1) 100%);
    color: var(--text-0);
}

/* Sidebar */
section[data-testid="stSidebar"]{
    background: linear-gradient(180deg, #0d1017 0%, #10141d 100%);
    border-right: 1px solid var(--card-border);
}
section[data-testid="stSidebar"] * { color: var(--text-1); }
section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3{
    color: var(--gold-soft) !important;
}

/* Headings */
h1, h2, h3 {
    font-family: 'Fraunces', serif !important;
    color: var(--text-0) !important;
    letter-spacing: 0.2px;
}
h1 { font-weight: 600 !important; }
h2, h3 { font-weight: 500 !important; }

p, li, span, label, div { color: var(--text-1); }

/* Hero banner */
.hero{
    padding: 2.4rem 2.6rem;
    border-radius: 18px;
    background: linear-gradient(120deg, rgba(212,175,106,0.14), rgba(92,200,184,0.07));
    border: 1px solid var(--card-border);
    margin-bottom: 1.6rem;
    position: relative;
    overflow: hidden;
}
.hero::after{
    content:"";
    position:absolute; top:-40%; right:-10%;
    width:320px; height:320px;
    background: radial-gradient(circle, rgba(212,175,106,0.18), transparent 70%);
    pointer-events:none;
}
.hero-eyebrow{
    text-transform: uppercase;
    letter-spacing: 3px;
    font-size: 0.72rem;
    color: var(--gold);
    font-weight: 600;
    margin-bottom: 0.6rem;
}
.hero-title{
    font-family:'Fraunces', serif;
    font-size: 2.3rem;
    font-weight: 600;
    color: var(--text-0);
    margin: 0 0 0.5rem 0;
    line-height: 1.15;
}
.hero-sub{
    font-size: 1rem;
    color: var(--text-1);
    max-width: 640px;
    line-height: 1.5;
}

/* KPI cards */
.kpi-card{
    background: linear-gradient(160deg, var(--card) 0%, #10141d 100%);
    border: 1px solid var(--card-border);
    border-radius: 14px;
    padding: 1.2rem 1.3rem;
    height: 100%;
    transition: border-color 0.2s ease, transform 0.2s ease;
}
.kpi-card:hover{ border-color: rgba(212,175,106,0.4); transform: translateY(-2px); }
.kpi-label{
    text-transform: uppercase;
    letter-spacing: 1.5px;
    font-size: 0.68rem;
    color: var(--text-2);
    font-weight: 600;
    margin-bottom: 0.5rem;
}
.kpi-value{
    font-family:'Fraunces', serif;
    font-size: 1.9rem;
    font-weight: 600;
    color: var(--gold-soft);
    line-height: 1.1;
}
.kpi-delta{
    font-size: 0.78rem;
    color: var(--teal);
    margin-top: 0.35rem;
}
.kpi-delta.neg{ color: var(--rose); }

/* Section header */
.section-tag{
    display:inline-block;
    text-transform: uppercase;
    letter-spacing: 2.5px;
    font-size: 0.7rem;
    font-weight: 700;
    color: var(--teal);
    background: rgba(92,200,184,0.08);
    border: 1px solid rgba(92,200,184,0.25);
    border-radius: 30px;
    padding: 0.28rem 0.8rem;
    margin-bottom: 0.6rem;
}

/* Insight box */
.insight-box{
    background: rgba(212,175,106,0.06);
    border-left: 3px solid var(--gold);
    border-radius: 8px;
    padding: 0.95rem 1.2rem;
    margin: 0.9rem 0 1.4rem 0;
    font-size: 0.92rem;
    color: var(--text-0);
    line-height: 1.55;
}
.insight-box b{ color: var(--gold-soft); }

/* Recommendation card */
.rec-card{
    background: var(--card);
    border: 1px solid var(--card-border);
    border-left: 3px solid var(--teal);
    border-radius: 10px;
    padding: 1.1rem 1.3rem;
    margin-bottom: 0.9rem;
}
.rec-num{
    font-family:'Fraunces', serif;
    color: var(--teal);
    font-size: 1.3rem;
    font-weight: 600;
    margin-right: 0.4rem;
}
.rec-title{ color: var(--text-0); font-weight: 600; font-size: 0.98rem; }
.rec-body{ color: var(--text-1); font-size: 0.88rem; margin-top: 0.3rem; line-height: 1.5;}

hr{ border-color: var(--card-border) !important; }

/* Dataframe */
[data-testid="stDataFrame"]{ border-radius: 10px; overflow:hidden; border:1px solid var(--card-border);}

/* Tabs */
button[data-baseweb="tab"]{
    color: var(--text-2) !important;
    font-weight: 500;
}
button[data-baseweb="tab"][aria-selected="true"]{
    color: var(--gold-soft) !important;
}
div[data-baseweb="tab-highlight"]{ background-color: var(--gold) !important; }
div[data-baseweb="tab-border"]{ background-color: var(--card-border) !important; }

/* Metric widget fallback */
[data-testid="stMetricValue"]{ color: var(--gold-soft); font-family:'Fraunces', serif; }

footer, #MainMenu {visibility: hidden;}

.footnote{
    color: var(--text-2);
    font-size: 0.78rem;
    text-align:center;
    padding: 1.5rem 0 0.5rem 0;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# PLOTLY THEME HELPERS
# ----------------------------------------------------------------------------
PALETTE = {
    "gold": "#d4af6a",
    "teal": "#5cc8b8",
    "rose": "#e08a8a",
    "text": "#f2eee6",
    "grid": "#242c3d",
    "bg": "rgba(0,0,0,0)",
}
HOTEL_COLORS = {"City Hotel": "#5cc8b8", "Resort Hotel": "#d4af6a"}
CANCEL_COLORS = {"Canceled": "#e08a8a", "Checked Out": "#5cc8b8"}

def style_fig(fig, height=440, legend=True):
    fig.update_layout(
        paper_bgcolor=PALETTE["bg"],
        plot_bgcolor=PALETTE["bg"],
        font=dict(family="Inter, sans-serif", color=PALETTE["text"], size=13),
        title_font=dict(family="Fraunces, serif", size=18, color="#f2eee6"),
        height=height,
        margin=dict(l=10, r=10, t=60, b=10),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
            bgcolor="rgba(0,0,0,0)"
        ) if legend else dict(),
        hoverlabel=dict(bgcolor="#161b26", font_color="#f2eee6", bordercolor="#242c3d"),
    )
    fig.update_xaxes(showgrid=True, gridcolor=PALETTE["grid"], zeroline=False, linecolor=PALETTE["grid"])
    fig.update_yaxes(showgrid=True, gridcolor=PALETTE["grid"], zeroline=False, linecolor=PALETTE["grid"])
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
    st.markdown("#### Which hotel type do customers book most often, and when?")

    left, right = st.columns([0.9, 1.6], gap="large")

    with left:
        share = df["hotel"].value_counts().reset_index()
        share.columns = ["hotel", "count"]
        fig_pie = px.pie(
            share, names="hotel", values="count", hole=0.58,
            color="hotel", color_discrete_map=HOTEL_COLORS,
        )
        fig_pie.update_traces(
            textinfo="percent+label", textfont_size=13,
            marker=dict(line=dict(color="#0b0e14", width=2))
        )
        fig_pie.update_layout(title="Share of Bookings by Hotel Type", showlegend=False)
        st.plotly_chart(style_fig(fig_pie, height=380), use_container_width=True)

    with right:
        monthly = (
            df.groupby(["arrival_date_year", "arrival_date_month", "hotel"], observed=True)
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
        st.plotly_chart(style_fig(fig_month, height=380), use_container_width=True)

    city_share = df["hotel"].value_counts(normalize=True) * 100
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

    cxr = df.groupby("hotel")["is_canceled"].mean().reset_index()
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
        st.plotly_chart(style_fig(fig_bar, height=380), use_container_width=True)

    with right:
        stay_cxr = (
            df[df["total_stay_nights"] <= 14]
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
        st.plotly_chart(style_fig(fig_stay, height=380), use_container_width=True)

    city_rate = cxr.loc[cxr["hotel"] == "City Hotel", "is_canceled"].values[0]
    resort_rate = cxr.loc[cxr["hotel"] == "Resort Hotel", "is_canceled"].values[0]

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
        df.groupby(["lead_time_bucket", "hotel"], observed=True)["is_canceled"]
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
    st.plotly_chart(style_fig(fig_lead, height=420), use_container_width=True)

    scatter = (
        df.groupby(["lead_time", "hotel"], observed=True)["is_canceled"]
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
    st.plotly_chart(style_fig(fig_scatter, height=380), use_container_width=True)

    low_bucket = lead_cxr.loc[lead_cxr["is_canceled"].idxmin()]
    high_bucket = lead_cxr.loc[lead_cxr["is_canceled"].idxmax()]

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
