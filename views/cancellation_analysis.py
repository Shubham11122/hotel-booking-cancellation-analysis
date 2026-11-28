import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import (ADR_LABELS, C, CURRENCY, HEAT, HOTEL_COLORS, HOTEL_ORDER, LEAD_LABELS, MONTH_SHORT, MONTHS, STAY_LABELS, WEEKDAYS,
                   chart_card, core_numbers, hotel_lines, kpi_row, money, page_footer, page_header, pct, rate_bar, rate_table,
                   section, spread_text)

d = page_header(
    "Cancellation analysis",
    "One question per chart. Work through the tabs to see when cancellations happen, how booking and stay length change the odds, "
    "who cancels, what it costs and where guests come from.",
)
n = core_numbers(d)
kpi_row([
    (pct(n["rate"], 1), "Cancellation rate", f"{n['canc']:,} of {n['n']:,} bookings", "dark"),
    (f"{n['canc'] - n['noshow']:,}", "Cancelled in advance", "guest cancelled before arrival", "warn"),
    (f"{n['noshow']:,}", "No-shows", "guest never turned up", ""),
    (money(n["rev_lost"]), "Room revenue lost", f"{pct(n['lost_share'])} of booked room revenue (estimate)", ""),
])

t_all, t_when, t_lead, t_who, t_money, t_where = st.tabs(
    ["Overall", "When", "Lead time and stay", "Who", "Price and revenue", "Where from"])


def tbl(col, **kw):
    g = rate_table(d, col)
    g[col] = g[col].astype(str)
    return g


# ------------------------------------------------------------------ OVERALL
with t_all:
    section("The big picture")
    c1, c2, c3 = st.columns([1, 1, 1.15], gap="medium")
    with c1:
        out = d["reservation_status"].map({"Check-Out": "Became a stay", "Canceled": "Cancelled in advance", "No-Show": "No-show"}).value_counts()
        fig = go.Figure(go.Pie(labels=out.index, values=out.values, hole=0.62, sort=False, direction="clockwise",
                               marker=dict(colors=[{"Became a stay": C["stay"], "Cancelled in advance": C["cancel"], "No-show": C["resort"]}[i] for i in out.index],
                                           line=dict(color="#fff", width=2)),
                               textinfo="percent", textfont=dict(size=13, color="#fff"),
                               hovertemplate="%{label}<br>%{value:,} bookings (%{percent})<extra></extra>"))
        fig.add_annotation(text=f"<b>{pct(n['rate'])}</b><br>cancelled", showarrow=False, font=dict(size=18, color=C["ink"]))
        chart_card("ca_donut", "How many bookings are cancelled?", fig, height=330,
                   takeaway=f"<b>{n['canc']:,}</b> of {n['n']:,} bookings did not become a stay. Of those, {n['noshow']:,} were guests who simply did not arrive.")
    with c2:
        fig = rate_bar(d, "hotel", order=HOTEL_ORDER)
        fig.update_traces(marker_color=[HOTEL_COLORS.get(h, C["faint"]) for h in HOTEL_ORDER if h in set(d["hotel"])])
        chart_card("ca_hotel", "Which hotel cancels more?", fig, height=330, legend=False,
                   takeaway=spread_text(tbl("hotel"), "hotel"))
    with c3:
        years = [str(y) for y in sorted(d["arrival_date_year"].unique())]
        yr = d.groupby("arrival_date_year")["is_canceled"].mean()
        year_take = "Overall: " + ", ".join(f"<b>{y}</b> {pct(v)}" for y, v in yr.items()) + ". A steady rise would mean the problem is growing, not just persisting."
        fig = rate_bar(d, "arrival_date_year", order=years, split=True)
        chart_card("ca_year", "Is it getting worse year on year?", fig, height=330,
                   hint="2019 runs only to October.",
                   takeaway=year_take)
    section("What happens to the bookings that cancel")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        g = d.groupby(["hotel", "is_canceled"]).size().reset_index(name="n")
        fig = go.Figure()
        for flag, name, color in [(0, "Became a stay", C["stay"]), (1, "Cancelled", C["cancel"])]:
            s = g[g["is_canceled"] == flag].set_index("hotel").reindex(HOTEL_ORDER).dropna()
            fig.add_bar(x=s.index, y=s["n"], name=name, marker_color=color, hovertemplate="%{x}<br>" + name + ": %{y:,}<extra></extra>")
        fig.update_layout(barmode="stack", bargap=0.45)
        fig.update_yaxes(title="Bookings")
        share = d["hotel"].value_counts(normalize=True)
        chart_card("ca_volume", "How big is each hotel, and how much of it cancels?", fig, height=330,
                   takeaway="Bar height is volume; the red part is what was lost. " +
                            (f"<b>{share.index[0]}</b> accounts for {pct(share.iloc[0])} of all bookings." if len(share) else ""))
    with c2:
        mon = d.dropna(subset=["arrival_month"]).groupby("arrival_month").agg(n=("is_canceled", "size"), c=("is_canceled", "sum")).reset_index()
        mon["rate"] = mon["c"] / mon["n"]
        fig = go.Figure(go.Scatter(x=mon["arrival_month"], y=mon["rate"], mode="lines+markers", line=dict(color=C["cancel"], width=3),
                                   marker=dict(size=6), fill="tozeroy", fillcolor="rgba(228,87,46,.10)",
                                   hovertemplate="%{x|%b %Y}<br>%{y:.1%} cancelled<extra></extra>"))
        fig.update_yaxes(tickformat=".0%", rangemode="tozero", title="Cancelled")
        chart_card("ca_trend", "How has the cancellation rate moved month by month?", fig, height=330, legend=False,
                   takeaway=f"Monthly rates range from <b>{pct(mon['rate'].min())}</b> to <b>{pct(mon['rate'].max())}</b>. Look for sustained climbs rather than one-off spikes.")

# ------------------------------------------------------------------ WHEN
with t_when:
    section("When do cancellations happen?", "Arrival month, weekday and type of stay.")
    c1, c2 = st.columns([1.5, 1], gap="medium")
    with c1:
        cm = rate_table(d, ["hotel", "month_name"])
        cm["month"] = cm["month_name"].astype(str).str[:3]
        fig = go.Figure()
        hotel_lines(fig, cm, "month")
        fig.update_xaxes(categoryorder="array", categoryarray=MONTH_SHORT)
        fig.update_yaxes(tickformat=".0%", title="Cancelled", rangemode="tozero")
        mr = d.groupby("month_name", observed=True)["is_canceled"].mean()
        chart_card("ca_month", "Which months cancel most?", fig, height=360,
                   takeaway=f"Overall, <b>{mr.idxmax()}</b> has the highest rate ({pct(mr.max())}) and <b>{mr.idxmin()}</b> the lowest ({pct(mr.min())}). The two hotels peak in different months, so plan them separately.")
    with c2:
        fig = rate_bar(d, "weekday", order=WEEKDAYS)
        wk = tbl("weekday")
        chart_card("ca_weekday", "Does the arrival weekday matter?", fig, height=360, legend=False,
                   takeaway=spread_text(wk, "weekday") + " The effect is small compared with lead time.")

    c1, c2 = st.columns([1, 1.5], gap="medium")
    with c1:
        fig = rate_bar(d, "stay_type", order=["Weekday only", "Weekend only", "Weekend and weekday"])
        chart_card("ca_staytype", "Weekend or weekday stays?", fig, height=360, legend=False,
                   takeaway=spread_text(tbl("stay_type"), "stay_type") + " Stays that span both weekend and weekdays tend to be longer.")
    with c2:
        hm = rate_table(d, ["arrival_date_year", "month_name"])
        piv = hm.pivot(index="arrival_date_year", columns="month_name", values="rate").reindex(columns=MONTHS)
        cnt = hm.pivot(index="arrival_date_year", columns="month_name", values="n").reindex(columns=MONTHS)
        text = np.where(piv.isna(), "", (piv * 100).round(0).astype("Int64").astype(str) + "%")
        fig = go.Figure(go.Heatmap(z=piv.values, x=MONTH_SHORT, y=[str(i) for i in piv.index], colorscale=HEAT, xgap=3, ygap=3,
                                   text=text, texttemplate="%{text}", customdata=cnt.values, hoverongaps=False,
                                   colorbar=dict(title="Cancelled", tickformat=".0%", thickness=12, outlinewidth=0),
                                   hovertemplate="%{x} %{y}<br>%{z:.1%} cancelled<br>%{customdata:,} bookings<extra></extra>"))
        fig.update_yaxes(autorange="reversed", showgrid=False)
        chart_card("ca_cal", "Year by month: where the hot spots are", fig, height=360, legend=False,
                   hint="Blank cells have no arrivals or too few bookings.",
                   takeaway="Darker cells are the months with the most cancellations. If the same month is dark in every year, it is a seasonal pattern, not a one-off.")

# ------------------------------------------------------------------ LEAD & STAY
with t_lead:
    section("Does booking far ahead, or staying longer, change the odds?")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        fig = rate_bar(d, "lead_bucket", order=LEAD_LABELS, split=True)
        lb = tbl("lead_bucket")
        v = lb[lb["rate"].notna()].sort_values("rate")
        take = (f"Bookings made <b>{v.iloc[0]['lead_bucket'].lower()}</b> ahead cancel {pct(v.iloc[0]['rate'])}; those made <b>{v.iloc[-1]['lead_bucket'].lower()}</b> ahead cancel {pct(v.iloc[-1]['rate'])}."
                if len(v) >= 2 else "Too few bookings to compare.")
        chart_card("ca_lead", "Does booking far ahead raise the risk?", fig, height=380,
                   takeaway=take)
    with c2:
        sb = rate_table(d, ["hotel", "stay_bucket"])
        sb["x"] = sb["stay_bucket"].astype(str)
        fig = go.Figure()
        hotel_lines(fig, sb, "x")
        fig.update_xaxes(categoryorder="array", categoryarray=STAY_LABELS)
        fig.update_yaxes(tickformat=".0%", title="Cancelled", rangemode="tozero")
        parts = []
        for h in HOTEL_ORDER:
            s = sb[sb["hotel"] == h].set_index("x")["rate"]
            a, b = s.get("1 night", np.nan), s.get("8–14 nights", np.nan)
            if pd.notna(a) and pd.notna(b):
                parts.append(f"<b>{h}</b>: {pct(a)} for one night, {pct(b)} for 8 to 14 nights")
        chart_card("ca_stay", "Do longer stays cancel more?", fig, height=380,
                   takeaway=("; ".join(parts) + ".") if parts else "Too few bookings to compare short and long stays.")

    hm = rate_table(d, ["lead_bucket", "stay_bucket"])
    piv = hm.pivot(index="stay_bucket", columns="lead_bucket", values="rate").reindex(index=STAY_LABELS, columns=LEAD_LABELS)
    cnt = hm.pivot(index="stay_bucket", columns="lead_bucket", values="n").reindex(index=STAY_LABELS, columns=LEAD_LABELS)
    text = np.where(piv.isna(), "", (piv * 100).round(0).astype("Int64").astype(str) + "%")
    fig = go.Figure(go.Heatmap(z=piv.values, x=LEAD_LABELS, y=STAY_LABELS, colorscale=HEAT, xgap=3, ygap=3, text=text, texttemplate="%{text}",
                               customdata=cnt.values, hoverongaps=False,
                               colorbar=dict(title="Cancelled", tickformat=".0%", thickness=12, outlinewidth=0),
                               hovertemplate="Lead time: %{x}<br>Stay: %{y}<br>%{z:.1%} cancelled<br>%{customdata:,} bookings<extra></extra>"))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    chart_card("ca_leadstay", "Which combination of lead time and stay length is riskiest?", fig, height=440, legend=False,
               hint="Blank cells have fewer than 40 bookings.",
               takeaway="Risk concentrates where <b>both</b> are large: bookings made far ahead for long stays. Short stays booked close to arrival are the safest bookings a hotel has.")

# ------------------------------------------------------------------ WHO
with t_who:
    section("Who cancels?", "Booking channel and the kind of guest.")
    c1, c2 = st.columns([1.15, 1], gap="medium")
    with c1:
        fig = rate_bar(d, "market_segment", horizontal=True)
        chart_card("ca_channel", "Which booking channels cancel most?", fig, height=400, legend=False,
                   hint="Channels with fewer than 40 bookings are hidden.",
                   takeaway=spread_text(tbl("market_segment"), "market_segment"))
    with c2:
        fig = rate_bar(d, "customer_type", horizontal=True)
        chart_card("ca_custtype", "Which kinds of guest cancel most?", fig, height=400, legend=False,
                   takeaway=spread_text(tbl("customer_type"), "customer_type"))

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        fig = rate_bar(d, "kids_flag", order=["No children", "With children"])
        chart_card("ca_kids", "Do families cancel more?", fig, height=330, legend=False, takeaway=spread_text(tbl("kids_flag"), "kids_flag"))
    with c2:
        fig = rate_bar(d, "guest_history", order=["New guest", "Returning guest"])
        chart_card("ca_hist", "Do returning guests cancel less?", fig, height=330, legend=False, takeaway=spread_text(tbl("guest_history"), "guest_history"))
    with c3:
        fig = rate_bar(d, "party_size", order=["1 person", "2 people", "3 people", "4 or more"])
        chart_card("ca_party", "Does party size matter?", fig, height=330, legend=False, takeaway=spread_text(tbl("party_size"), "party_size"))

# ------------------------------------------------------------------ MONEY
with t_money:
    section("Price and revenue", "What cancellations cost, and whether expensive bookings behave differently.")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        fig = rate_bar(d, "adr_bucket", order=ADR_LABELS, split=True)
        fig.update_xaxes(title=f"Nightly rate ({CURRENCY})")
        chart_card("ca_price", "Do pricier bookings cancel more?", fig, height=380,
                   hint="Bookings without a believable nightly rate are left out.",
                   takeaway=spread_text(tbl("adr_bucket"), "adr_bucket", f" ({CURRENCY})") + " Higher-priced bookings carry more at stake.")
    with c2:
        lost = d[d["is_canceled"] == 1].groupby("market_segment")["room_revenue"].sum().sort_values()
        lost = lost[lost > 0]
        fig = go.Figure(go.Bar(x=lost.values, y=lost.index, orientation="h", marker_color=C["cancel"],
                               text=[money(v) for v in lost.values], textposition="outside", textfont=dict(color=C["ink"], size=12),
                               hovertemplate="%{y}<br>%{x:,.0f} estimated revenue lost<extra></extra>"))
        fig.update_xaxes(showgrid=True, gridcolor="#edf0f6", range=[0, lost.max() * 1.2] if len(lost) else None)
        fig.update_yaxes(showgrid=False)
        top = lost.index[-1] if len(lost) else "n/a"
        chart_card("ca_revchan", "Which channels lose the most revenue?", fig, height=380, legend=False,
                   takeaway=f"<b>{top}</b> accounts for {pct(lost.iloc[-1] / lost.sum()) if len(lost) else 'n/a'} of the estimated room revenue lost to cancellations.")

    tl = d.dropna(subset=["arrival_month"]).copy()
    tl["status"] = np.where(tl["is_canceled"] == 1, "Lost to cancellation", "Kept")
    rv = tl.groupby(["arrival_month", "status"])["room_revenue"].sum().reset_index()
    fig = go.Figure()
    for status, color in [("Kept", C["stay"]), ("Lost to cancellation", C["cancel"])]:
        s = rv[rv["status"] == status]
        fig.add_bar(x=s["arrival_month"], y=s["room_revenue"], name=status, marker_color=color,
                    hovertemplate="%{x|%b %Y}<br>" + status + ": %{y:,.0f}<extra></extra>")
    fig.update_layout(barmode="stack", bargap=0.2)
    fig.update_yaxes(title=f"Estimated room revenue ({CURRENCY})")
    chart_card("ca_revmonth", "How much room revenue is lost each month?", fig, height=380,
               hint="Room revenue = nightly rate × nights, using only bookings with a believable rate.",
               takeaway=f"Across the period an estimated <b>{money(n['rev_lost'])}</b> of room revenue ({pct(n['lost_share'])} of what was booked) was lost to cancellations.")

# ------------------------------------------------------------------ WHERE
with t_where:
    section("Where do the bookings come from?", "The busiest guest cities and the agents who sold the most bookings.")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        fig = rate_bar(d, "city", horizontal=True, top=12)
        top_city = tbl("city").sort_values("n", ascending=False).head(12)
        chart_card("ca_city", "Which cities cancel most?", fig, height=480, legend=False,
                   hint="The 12 cities with the most bookings.", takeaway=spread_text(top_city, "city"))
    with c2:
        fig = rate_bar(d, "agent_label", horizontal=True, top=12)
        top_agent = tbl("agent_label").sort_values("n", ascending=False).head(12)
        chart_card("ca_agent", "Which agents cancel most?", fig, height=480, legend=False,
                   hint="The 12 agents with the most bookings. “No agent” means booked without one.", takeaway=spread_text(top_agent, "agent_label"))

page_footer()
