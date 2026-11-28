import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from utils import (C, CURRENCY, HEAT, HOTEL_COLORS, HOTEL_ORDER, MONTH_SHORT, MONTHS, WEEKDAYS, card, chart_card, core_numbers, html,
                   kpi_row, money, page_footer, page_header, pct, rate_table, section, show, show_table, style)

d = page_header(
    "Exploratory data analysis",
    "Get to know the data before asking questions of it: how big the bookings are, what the typical guest looks like, "
    "how demand moves through time, and which fields move together.",
)
n = core_numbers(d)

kpi_row([
    (f"{n['n']:,}", "Bookings", "rows in the current filters", "dark"),
    (f"{d['lead_time'].median():.0f} days", "Median lead time", f"average {d['lead_time'].mean():.0f}, longest {d['lead_time'].max():.0f}", ""),
    (f"{d['nights'].mean():.1f} nights", "Average stay", f"median {d['nights'].median():.0f} nights", ""),
    (money(d["adr_ok"].median()), "Median nightly rate", f"average {money(d['adr_ok'].mean())}", ""),
    (f"{d['adults'].mean():.1f}", "Adults per booking", f"{pct((d['kids_flag'] == 'With children').mean())} travel with children", ""),
])

t_glance, t_dist, t_cat, t_time, t_rel = st.tabs(["At a glance", "Distributions", "Categories", "Over time", "Relationships"])

NUMERIC = {
    "Lead time (days)": "lead_time", "Nights stayed": "nights", f"Nightly rate ({CURRENCY})": "adr_ok",
    "Adults": "adults", "Special requests": "total_of_special_requests", "Booking changes": "booking_changes",
    "Days on waiting list": "days_in_waiting_list", "Previous cancellations": "previous_cancellations",
}
CATEGORICAL = {
    "Hotel": "hotel", "Booking channel": "market_segment", "Distribution channel": "distribution_channel", "Guest type": "customer_type",
    "Deposit type": "deposit_type", "Meal plan": "meal", "Arrival year": "arrival_date_year", "Arrival month": "month_name",
    "Arrival weekday": "weekday", "Stay type": "stay_type", "Party size": "party_size", "Guest history": "guest_history",
    "Agent (top 15)": "agent_label", "City (top 15)": "city",
}

# ------------------------------------------------------------------ at a glance
with t_glance:
    section("The data at a glance", "Summary numbers for every measurable field, and how complete each column is.")
    c1, c2 = st.columns([1.4, 1], gap="medium")
    with c1:
        rows = []
        for label, col in NUMERIC.items():
            s = d[col].dropna()
            rows.append({"Field": label, "Average": round(s.mean(), 2), "Median": round(s.median(), 2), "Lowest": round(s.min(), 2),
                         "Highest": round(s.max(), 2), "90th percentile": round(s.quantile(.9), 2)})
        with card("eda_describe"):
            html('<div class="card-title">Summary statistics</div><div class="card-hint">Mean, middle and extremes for the main numeric fields.</div>')
            show_table(pd.DataFrame(rows))
            html('<div class="takeaway">Where the <b>average sits far above the median</b> (lead time and waiting list), a few extreme bookings are pulling the average up, so medians are the safer “typical” value.</div>')
    with c2:
        by_hotel = d.groupby("hotel").agg(bookings=("is_canceled", "size"), lead=("lead_time", "median"), nights=("nights", "mean"),
                                           adr=("adr_ok", "median")).reindex(HOTEL_ORDER).dropna(how="all").reset_index()
        by_hotel.columns = ["Hotel", "Bookings", "Median lead (days)", "Average nights", f"Median rate ({CURRENCY})"]
        by_hotel = by_hotel.round(1)
        with card("eda_hotels"):
            html('<div class="card-title">The two hotels side by side</div><div class="card-hint">Typical booking at each hotel.</div>')
            show_table(by_hotel)
            html('<div class="takeaway">The resort sees noticeably longer stays, but at a lower nightly rate. The city hotel is the bigger business and charges more per night.</div>')

# ------------------------------------------------------------------ distributions
with t_dist:
    section("How each measure is spread out", "Pick a field. The histogram shows how common each value is; the box plot compares bookings that stayed with those that cancelled.")
    pick = st.selectbox("Field", list(NUMERIC.keys()), key="eda_num")
    col = NUMERIC[pick]
    s = d[col].dropna()
    cap = float(s.quantile(0.99)) if s.max() > s.quantile(0.99) else float(s.max())
    shown = d[d[col] <= cap]
    c1, c2 = st.columns([1.5, 1], gap="medium")
    with c1:
        fig = go.Figure(go.Histogram(x=shown[col], nbinsx=45, marker_color=C["city"],
                                     hovertemplate=f"{pick}: %{{x}}<br>%{{y:,}} bookings<extra></extra>"))
        fig.add_vline(x=s.median(), line_dash="dot", line_color=C["cancel"], annotation_text=f"Median {s.median():.0f}", annotation_font_color=C["cancel"])
        fig.update_xaxes(title=pick)
        fig.update_yaxes(title="Bookings")
        chart_card("eda_hist", f"Distribution of {pick.lower()}", fig, height=360, legend=False,
                   hint="The top 1% of values are trimmed from the view so the shape stays readable.",
                   takeaway=f"Median <b>{s.median():.1f}</b>, average <b>{s.mean():.1f}</b>, and 9 in 10 bookings are at or below <b>{s.quantile(.9):.0f}</b>.")
    with c2:
        fig = go.Figure()
        for flag, name, color in [(0, "Became a stay", C["stay"]), (1, "Cancelled", C["cancel"])]:
            fig.add_trace(go.Box(y=shown.loc[shown["is_canceled"] == flag, col], name=name, marker_color=color, boxmean=False))
        fig.update_yaxes(title=pick)
        chart_card("eda_box", "Stayed against cancelled", fig, height=360, legend=False,
                   hint="Box = middle half of bookings, line = median.",
                   takeaway="If the two boxes sit at clearly different heights, this field is linked to cancelling. Similar boxes mean it tells us little on its own.")

# ------------------------------------------------------------------ categories
with t_cat:
    section("What the bookings are made of", "Pick a category. Bars show how many bookings fall in each group; the line shows how many of them cancel.")
    pick = st.selectbox("Category", list(CATEGORICAL.keys()), key="eda_cat")
    col = CATEGORICAL[pick]
    g = rate_table(d, col)
    g[col] = g[col].astype(str)
    if pick.endswith("(top 15)"):
        g = g.sort_values("n", ascending=False).head(15)
    elif col in ("month_name", "weekday"):
        order = MONTHS if col == "month_name" else WEEKDAYS
        g = g.set_index(col).reindex([o for o in order if o in set(g[col])]).reset_index()
    else:
        g = g.sort_values("n", ascending=False)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=g[col], y=g["n"], name="Bookings", marker_color=C["city"], opacity=0.85,
                         hovertemplate="%{x}<br>%{y:,} bookings<extra></extra>"), secondary_y=False)
    fig.add_trace(go.Scatter(x=g[col], y=g["rate"], name="Cancellation rate", mode="lines+markers",
                             line=dict(color=C["cancel"], width=3), marker=dict(size=8),
                             hovertemplate="%{x}<br>%{y:.1%} cancelled<extra></extra>"), secondary_y=True)
    fig.update_yaxes(title="Bookings", secondary_y=False)
    fig.update_yaxes(title="Cancelled", tickformat=".0%", rangemode="tozero", showgrid=False, secondary_y=True)
    fig.update_xaxes(type="category")
    biggest = g.sort_values("n", ascending=False).iloc[0]
    chart_card("eda_cat_chart", f"Bookings and cancellation rate by {pick.lower()}", fig, height=420,
               hint="Groups with fewer than 40 bookings have no cancellation rate.",
               takeaway=f"The largest group is <b>{biggest[col]}</b> with {biggest['n']:,} bookings ({pct(biggest['n'] / g['n'].sum())} of those shown), cancelling at {pct(biggest['rate'])}.")

# ------------------------------------------------------------------ over time
with t_time:
    section("How demand moves through time")
    tl = d.dropna(subset=["arrival_month"])
    vol = tl.groupby(["arrival_month", "hotel"]).size().reset_index(name="bookings")
    fig = go.Figure()
    for h in HOTEL_ORDER:
        s = vol[vol["hotel"] == h]
        if s.empty:
            continue
        fig.add_trace(go.Scatter(x=s["arrival_month"], y=s["bookings"], name=h, mode="lines", stackgroup="one", line=dict(color=HOTEL_COLORS[h], width=1.5),
                                 hovertemplate="%{x|%b %Y}<br>" + h + ": %{y:,} bookings<extra></extra>"))
    fig.update_yaxes(title="Bookings per month")
    chart_card("eda_timeline", "Bookings per arrival month", fig, height=360,
               hint="Stacked by hotel.", takeaway="2017 has arrivals only in January, February and September to December, at lower volumes. 2018 is the only complete year, and the record stops in October 2019, so the right-hand edge is not a drop in demand.")

    c1, c2 = st.columns([1.4, 1], gap="medium")
    with c1:
        hm = d.groupby(["arrival_date_year", "month_name"], observed=True).size().reset_index(name="n")
        piv = hm.pivot(index="arrival_date_year", columns="month_name", values="n").reindex(columns=MONTHS)
        fig = go.Figure(go.Heatmap(z=piv.values, x=MONTH_SHORT, y=[str(i) for i in piv.index], colorscale=[[0, "#eaf1fb"], [1, "#1d4f87"]],
                                   xgap=3, ygap=3, text=piv.values, texttemplate="%{text:,.0f}", hoverongaps=False,
                                   colorbar=dict(title="Bookings", thickness=12, outlinewidth=0),
                                   hovertemplate="%{x} %{y}<br>%{z:,} bookings<extra></extra>"))
        fig.update_yaxes(autorange="reversed", showgrid=False)
        chart_card("eda_heat", "Which year and month are covered", fig, height=300, legend=False,
                   hint="Blank cells mean no arrivals are recorded for that month.",
                   takeaway="<b>Coverage is uneven.</b> Some months appear in three arrival years and others in two, so raw monthly totals favour the better-covered months. Compare monthly <i>rates</i>, or averages per year, instead.")
    with c2:
        wd = d.groupby("weekday", observed=True).size().reindex(WEEKDAYS)
        fig = go.Figure(go.Bar(x=[w[:3] for w in WEEKDAYS], y=wd.values, marker_color=C["resort"], hovertemplate="%{x}<br>%{y:,} arrivals<extra></extra>"))
        fig.update_yaxes(title="Arrivals")
        chart_card("eda_weekday", "Arrivals by weekday", fig, height=300, legend=False,
                   takeaway=f"Arrivals are spread fairly evenly across the week; <b>{wd.idxmax()}</b> is the busiest day.")

# ------------------------------------------------------------------ relationships
with t_rel:
    section("Which fields move together", "Correlation runs from −1 to +1. Near 0 means no straight-line link; closer to ±1 means a stronger one. It shows association only.")
    num = d[["is_canceled", "lead_time", "nights", "adr_ok", "adults", "total_of_special_requests", "booking_changes",
             "previous_cancellations", "days_in_waiting_list", "is_repeated_guest", "required_car_parking_spaces"]].copy()
    num.columns = ["Cancelled", "Lead time", "Nights", "Nightly rate", "Adults", "Special requests", "Booking changes",
                   "Prior cancellations", "Waiting list days", "Returning guest", "Parking requested"]
    corr = num.corr(numeric_only=True)
    c1, c2 = st.columns([1.35, 1], gap="medium")
    with c1:
        fig = go.Figure(go.Heatmap(z=corr.values, x=corr.columns, y=corr.index, zmin=-1, zmax=1,
                                   colorscale=[[0, "#2563a8"], [0.5, "#ffffff"], [1, "#e4572e"]], xgap=2, ygap=2,
                                   text=np.round(corr.values, 2), texttemplate="%{text}", textfont=dict(size=11),
                                   colorbar=dict(title="r", thickness=12, outlinewidth=0),
                                   hovertemplate="%{x} and %{y}<br>correlation %{z:.2f}<extra></extra>"))
        fig.update_yaxes(autorange="reversed", showgrid=False)
        fig.update_xaxes(tickangle=-40)
        chart_card("eda_corr", "Correlation between numeric fields", fig, height=520, legend=False,
                   takeaway="Red cells move together, blue cells move in opposite directions. Read the first row and column for what relates to <b>Cancelled</b>.")
    with c2:
        tgt = corr["Cancelled"].drop("Cancelled").sort_values()
        fig = go.Figure(go.Bar(x=tgt.values, y=tgt.index, orientation="h",
                               marker_color=[C["stay"] if v < 0 else C["cancel"] for v in tgt.values],
                               text=[f"{v:+.2f}" for v in tgt.values], textposition="outside", textfont=dict(color=C["ink"], size=12),
                               hovertemplate="%{y}: %{x:+.2f}<extra></extra>"))
        fig.update_xaxes(range=[min(tgt.min() * 1.4, -0.05), max(tgt.max() * 1.4, 0.05)], zeroline=True, zerolinecolor=C["faint"], showgrid=True, gridcolor="#edf0f6")
        fig.update_yaxes(showgrid=False)
        top_pos, top_neg = tgt.idxmax(), tgt.idxmin()
        chart_card("eda_corr_target", "Links with cancelling", fig, height=520, legend=False,
                   hint="Red raises the odds of cancelling, green lowers them.",
                   takeaway=f"<b>{top_pos}</b> has the strongest upward link ({tgt.max():+.2f}); <b>{top_neg}</b> the strongest downward one ({tgt.min():+.2f}). All are modest on their own, so cancelling has <b>several</b> causes, not one.")
    html('<div class="small"><b>Note.</b> “Parking requested” shows a perfect link with staying. That looks like a record-keeping effect, not a cause, so it is excluded from the recommendations.</div>')

page_footer()
