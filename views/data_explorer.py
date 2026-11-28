import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import (C, CURRENCY, HOTEL_COLORS, HOTEL_ORDER, callout, card, chart_card, core_numbers, html, kpi_row, money, page_footer,
                   page_header, pct, show_table)

d = page_header(
    "Data explorer",
    "Browse the full dataset. Use the filters in the header to narrow it down, sort by any column, page through the rows, "
    "and download exactly what you are looking at.",
    advanced=True,
)
n = core_numbers(d)
total = len(d)

kpi_row([
    (f"{total:,}", "Bookings in view", "after your filters", "dark"),
    (pct(n["rate"], 1), "Cancelled", f"{n['canc']:,} bookings", "warn"),
    (f"{d['lead_time'].median():.0f} days", "Median lead time", "booking to arrival", ""),
    (f"{d['nights'].mean():.1f}", "Average nights", "per booking", ""),
    (money(d["adr_ok"].median()), "Median nightly rate", "valid rates only", ""),
])

# ------------------------------------------------------------------ presentation copy of the data
view = d.copy()
view["Outcome"] = np.where(view["is_canceled"] == 1, "Cancelled", "Stayed")
view["Arrival date"] = view["arrival_dt"].dt.date
view["Nights"] = view["nights"]
view["Returning guest"] = np.where(view["is_repeated_guest"] == 1, "Yes", "No")
view["Guests"] = (view["adults"] + view["children"].fillna(0) + view["babies"]).astype(int)

COLUMN_SETS = {
    "Essentials": ["hotel", "Arrival date", "Outcome", "lead_time", "Nights", "adr", "market_segment", "customer_type", "deposit_type", "city"],
    "Stay and guests": ["hotel", "Arrival date", "Outcome", "Nights", "stays_in_weekend_nights", "stays_in_weekdays_nights", "adults", "children", "babies",
                        "Guests", "meal"],
    "Booking behaviour": ["hotel", "Outcome", "lead_time", "market_segment", "distribution_channel", "agent_label", "Returning guest", "previous_cancellations",
                          "booking_changes", "total_of_special_requests", "days_in_waiting_list", "deposit_type"],
    "Everything": [c for c in view.columns if c not in {"arrival_dt", "arrival_month", "month_name", "weekday", "adr_ok", "room_revenue", "lead_bucket",
                                                       "stay_bucket", "adr_bucket", "kids_flag", "party_size", "requests_grp", "changes_grp",
                                                       "prev_cancel_grp", "waiting_grp", "parking_flag", "guest_history", "stay_type", "nights",
                                                       "is_repeated_guest"}],
}
RENAME = {"hotel": "Hotel", "lead_time": "Lead time (days)", "adr": f"Nightly rate ({CURRENCY})", "market_segment": "Booking channel",
          "customer_type": "Guest type", "deposit_type": "Deposit type", "city": "City", "agent_label": "Agent",
          "distribution_channel": "Distribution channel", "previous_cancellations": "Previous cancellations",
          "booking_changes": "Booking changes", "total_of_special_requests": "Special requests", "days_in_waiting_list": "Waiting list (days)",
          "stays_in_weekend_nights": "Weekend nights", "stays_in_weekdays_nights": "Weekday nights", "adults": "Adults", "children": "Children",
          "babies": "Babies", "meal": "Meal plan"}

t_table, t_sum, t_dl = st.tabs(["Browse the data", "Summary of this selection", "Download"])

# ------------------------------------------------------------------ browse
with t_table:
    with card("ex_controls"):
        c1, c2, c3, c4 = st.columns([1.3, 1.3, 1, 1], gap="medium")
        with c1:
            cset = st.selectbox("Columns to show", list(COLUMN_SETS.keys()), key="ex_cols")
        cols = COLUMN_SETS[cset]
        with c2:
            sort_by = st.selectbox("Sort by", [RENAME.get(c, c) for c in cols], key="ex_sort")
        with c3:
            order = st.selectbox("Order", ["Highest first", "Lowest first"], key="ex_order")
        with c4:
            per_page = st.selectbox("Rows per page", [25, 50, 100, 250, 500], index=2, key="ex_pp")

    shown = view[cols].rename(columns=RENAME)
    inv = {v: k for k, v in RENAME.items()}
    shown = shown.sort_values(sort_by, ascending=(order == "Lowest first"), kind="mergesort", na_position="last")

    pages = max(1, int(np.ceil(len(shown) / per_page)))
    st.session_state["ex_page"] = int(min(max(st.session_state.get("ex_page", 1), 1), pages))

    def _go(delta: int) -> None:
        st.session_state["ex_page"] = int(min(max(st.session_state["ex_page"] + delta, 1), pages))

    nav = st.columns([1, 1, 1.2, 4], gap="small")
    with nav[0]:
        st.button("Previous", on_click=_go, args=(-1,), key="ex_prev", disabled=st.session_state["ex_page"] <= 1)
    with nav[1]:
        st.button("Next", on_click=_go, args=(1,), key="ex_next", disabled=st.session_state["ex_page"] >= pages)
    with nav[2]:
        page = st.number_input("Page", 1, pages, key="ex_page", label_visibility="collapsed")
    start = (page - 1) * per_page
    end = min(start + per_page, len(shown))
    with nav[3]:
        html(f'<div class="fcount" style="margin-top:.55rem">Rows <b>{start + 1:,}</b> to <b>{end:,}</b> of <b>{len(shown):,}</b>. Page {page} of {pages:,}.</div>')

    page_df = shown.iloc[start:end]
    cfg = {}
    for c in page_df.columns:
        if c.startswith("Nightly rate"):
            cfg[c] = st.column_config.NumberColumn(format="%.2f")
    show_table(page_df, height=min(620, 38 + 35 * len(page_df)), column_config=cfg)
    st.markdown("")
    html('<div class="small"><b>Outcome</b> is Cancelled when the booking was cancelled or the guest did not show up. '
         'Nightly rates of 0 are kept in this table so you can see them; they are excluded from price figures elsewhere.</div>')

# ------------------------------------------------------------------ summary
with t_sum:
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        g = d.groupby("hotel").agg(n=("is_canceled", "size"), c=("is_canceled", "sum")).reindex(HOTEL_ORDER).dropna().reset_index()
        fig = go.Figure()
        fig.add_bar(x=g["hotel"], y=g["n"] - g["c"], name="Stayed", marker_color=C["stay"])
        fig.add_bar(x=g["hotel"], y=g["c"], name="Cancelled", marker_color=C["cancel"])
        fig.update_layout(barmode="stack", bargap=0.5)
        chart_card("ex_hotel", "Outcome by hotel in this selection", fig, height=320,
                   takeaway=f"{total:,} bookings match your filters; {pct(n['rate'], 1)} of them were cancelled.")
    with c2:
        fig = go.Figure(go.Histogram(x=d["lead_time"].clip(upper=400), xbins=dict(start=0, end=400, size=20), marker_color=C["city"],
                                     hovertemplate="%{x} days: %{y:,} bookings<extra></extra>"))
        fig.update_xaxes(title="Lead time (days, capped at 400)")
        fig.update_yaxes(title="Bookings")
        chart_card("ex_lead", "Lead time in this selection", fig, height=320, legend=False,
                   takeaway=f"Typical lead time is <b>{d['lead_time'].median():.0f} days</b>; 1 in 10 bookings was made more than <b>{d['lead_time'].quantile(.9):.0f}</b> days ahead.")
    with card("ex_desc"):
        html('<div class="card-title">Numbers for this selection</div><div class="card-hint">Average, middle and extremes for the main numeric fields.</div>')
        num = d[["lead_time", "nights", "adr_ok", "adults", "total_of_special_requests", "booking_changes"]].describe().T
        num = num[["mean", "50%", "min", "max"]].round(2).reset_index()
        num.columns = ["Field", "Average", "Median", "Lowest", "Highest"]
        num["Field"] = ["Lead time (days)", "Nights", f"Nightly rate ({CURRENCY})", "Adults", "Special requests", "Booking changes"]
        show_table(num)

# ------------------------------------------------------------------ download
with t_dl:
    section_cols = COLUMN_SETS["Everything"]
    export = view[section_cols].rename(columns=RENAME)
    html(f'<div class="body">Your current selection has <b>{total:,}</b> bookings and <b>{len(section_cols)}</b> columns. '
         'The file contains every column, not just the ones shown in the table.</div>')
    st.markdown("")
    st.download_button("Download this selection as CSV", export.to_csv(index=False).encode("utf-8"),
                       file_name="hotel_bookings_selection.csv", mime="text/csv", key="ex_dl")
    callout("Tip: set your filters first, then download. To download the whole dataset, choose <b>Reset filters</b> in the header.", "blue")

page_footer()
