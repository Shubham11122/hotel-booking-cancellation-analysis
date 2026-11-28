import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import (ADR_LABELS, C, HOTEL_ORDER, LEAD_LABELS, MIN_N, MONTHS, WEEKDAYS, STAY_LABELS, callout, card, chart_card, cramers_v,
                   html, kpi_row, page_footer, page_header, pct, rate_bar, rate_table, section, show_table, spread_text)

PURPLE = "#7a5cc7"

d = page_header(
    "Cancellation reasons",
    "The dataset does not record why a guest cancelled, so this page works out which factors are most strongly linked to cancelling, "
    "then profiles the kinds of booking most likely to fall through.",
)

callout("<b>Read this first.</b> These are statistical <i>patterns</i>, not stated reasons. A strong link means the factor is a good warning sign, "
        "not necessarily the cause. Where a pattern might be a quirk of how the data was recorded, it is flagged with a warning.", "")


def top_other(s: pd.Series, k: int = 15) -> pd.Series:
    keep = s.value_counts().head(k).index
    return s.where(s.isin(keep), "Other").astype(str)


# (label, series, group, caution)
FEATURES = [
    ("Lead time", d["lead_bucket"], "Booking behaviour", False),
    ("Stay length", d["stay_bucket"], "Booking behaviour", False),
    ("Previous cancellations", d["prev_cancel_grp"], "Booking behaviour", False),
    ("Booking changes", d["changes_grp"], "Booking behaviour", False),
    ("Days on waiting list", d["waiting_grp"], "Booking behaviour", False),
    ("Booking channel", d["market_segment"], "Channel and payment", False),
    ("Distribution channel", d["distribution_channel"], "Channel and payment", False),
    ("Agent", top_other(d["agent_label"], 15), "Channel and payment", False),
    ("Deposit type", d["deposit_type"], "Channel and payment", True),
    ("Nightly rate", d["adr_bucket"], "Channel and payment", False),
    ("Meal plan", d["meal"], "Channel and payment", False),
    ("Special requests", d["requests_grp"], "Guest", False),
    ("Guest type", d["customer_type"], "Guest", False),
    ("Returning guest", d["guest_history"], "Guest", False),
    ("Children in party", d["kids_flag"], "Guest", False),
    ("Party size", d["party_size"], "Guest", False),
    ("Parking requested", d["parking_flag"], "Guest", True),
    ("City", top_other(d["city"], 15), "Place and time", False),
    ("Hotel", d["hotel"], "Place and time", False),
    ("Arrival month", d["month_name"], "Place and time", False),
    ("Arrival year", d["arrival_date_year"], "Place and time", False),
    ("Arrival weekday", d["weekday"], "Place and time", False),
]
GROUP_COLORS = {"Booking behaviour": C["city"], "Channel and payment": C["resort"], "Guest": C["stay"], "Place and time": PURPLE}

rows = []
for label, s, group, caution in FEATURES:
    ok = s.notna()
    if ok.sum() < 200 or s[ok].nunique() < 2:
        continue
    rows.append(dict(label=label, group=group, caution=caution, v=cramers_v(s[ok].astype(str), d.loc[ok, "is_canceled"])))
drv = pd.DataFrame(rows).sort_values("v", ascending=False).reset_index(drop=True)
drv["name"] = np.where(drv["caution"], drv["label"] + " (check)", drv["label"])

# ------------------------------------------------------------------ ranked drivers
section("Which factors are most strongly linked to cancelling?",
        "Each bar scores one factor from 0 (no link to cancelling) to 1 (perfect link). It measures how much knowing that factor tells you about whether a booking cancels.")
usable = drv[~drv["caution"]]
top3 = usable.head(3)
kpi_row([
    (top3.iloc[0]["label"], "Strongest warning sign", f"link score {top3.iloc[0]['v']:.2f}", "dark"),
    (top3.iloc[1]["label"], "Second strongest", f"link score {top3.iloc[1]['v']:.2f}", ""),
    (top3.iloc[2]["label"], "Third strongest", f"link score {top3.iloc[2]['v']:.2f}", ""),
    (f"{(usable['v'] >= 0.1).sum()} of {len(usable)}", "Factors with a clear link", "score of 0.10 or more", ""),
]) if len(usable) >= 3 else None

s = drv.sort_values("v")
fig = go.Figure()
for g, color in GROUP_COLORS.items():
    t = s[s["group"] == g]
    if t.empty:
        continue
    fig.add_bar(x=t["v"], y=t["name"], orientation="h", name=g, marker_color=color,
                marker_pattern_shape=["/" if c else "" for c in t["caution"]],
                text=[f"{v:.2f}" for v in t["v"]], textposition="outside", textfont=dict(color=C["ink"], size=12),
                hovertemplate="%{y}<br>link score %{x:.3f}<extra>" + g + "</extra>")
fig.update_layout(barmode="overlay")
fig.update_xaxes(range=[0, max(s["v"].max() * 1.18, 0.1)], showgrid=True, gridcolor="#edf0f6", title="Link with cancelling (bias-corrected Cramér’s V)")
fig.update_yaxes(showgrid=False, categoryorder="array", categoryarray=s["name"].tolist())
names = ", ".join(f"<b>{r.label.lower()}</b>" for r in top3.itertuples())
chart_card("cr_rank", "Ranking of factors by how strongly they relate to cancelling", fig, height=max(520, 26 * len(s) + 90),
           hint="Striped bars marked “(check)” may reflect how the data was recorded, so they are not used in the recommendations.",
           takeaway=f"The three strongest warning signs are {names}. Most single factors are only moderate, so cancelling has <b>several</b> contributing causes rather than one.")

# ------------------------------------------------------------------ deep dives
section("Looking inside the strongest factors", "Each chart shows the cancellation rate for every group of one factor, with the dotted line marking the overall average.")
t1, t2, t3, t4 = st.tabs(["Booking behaviour", "Channel and payment", "The guest", "Place and price"])

with t1:
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        chart_card("cr_lead", "Lead time", rate_bar(d, "lead_bucket", order=LEAD_LABELS), height=340, legend=False,
                   takeaway=spread_text(rate_table(d, "lead_bucket").astype({"lead_bucket": str}), "lead_bucket"))
    with c2:
        chart_card("cr_prev", "Previous cancellations", rate_bar(d, "prev_cancel_grp", order=["None", "One", "Two or more"]), height=340, legend=False,
                   hint="How many earlier bookings this guest cancelled.",
                   takeaway="A guest who has cancelled <b>once before</b> is a very strong warning sign. Guests who cancelled several times show a different pattern, so look at the counts before acting on it.")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        chart_card("cr_changes", "Changes made to the booking", rate_bar(d, "changes_grp", order=["0", "1", "2", "3+"]), height=340, legend=False,
                   takeaway=spread_text(rate_table(d, "changes_grp").astype({"changes_grp": str}), "changes_grp", " changes") + " A guest who edits a booking is engaged with it.")
    with c2:
        chart_card("cr_wait", "Time on the waiting list", rate_bar(d, "waiting_grp", order=["No wait", "1–30 days", "31–100 days", "Over 100 days"]), height=340, legend=False,
                   takeaway="Almost every booking has no wait, so the groups with a wait are small. Treat that chart as a hint, not a rule.")

with t2:
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        chart_card("cr_dist", "Distribution channel", rate_bar(d, "distribution_channel", horizontal=True), height=340, legend=False,
                   takeaway=spread_text(rate_table(d, "distribution_channel").astype({"distribution_channel": str}), "distribution_channel"))
    with c2:
        chart_card("cr_dep", "Deposit type (read with care)", rate_bar(d, "deposit_type", horizontal=True), height=340, legend=False,
                   takeaway="Non-refundable bookings cancel far more often. A likely reason is that they are sold as discounts to price-hunters who hold several options, "
                            "<b>not</b> that deposits cause cancellations. This data cannot tell you whether a deposit would help.")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        ag = rate_table(d, "agent_label").astype({"agent_label": str}).sort_values("n", ascending=False).head(12)
        chart_card("cr_agent", "Agent", rate_bar(d, "agent_label", horizontal=True, top=12), height=420, legend=False,
                   hint="The 12 agents with the most bookings.", takeaway=spread_text(ag, "agent_label"))
    with c2:
        chart_card("cr_meal", "Meal plan", rate_bar(d, "meal", horizontal=True), height=420, legend=False,
                   takeaway=spread_text(rate_table(d, "meal").astype({"meal": str}), "meal") + " “Undefined” means no meal package was recorded.")

with t3:
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        chart_card("cr_req", "Special requests", rate_bar(d, "requests_grp", order=["0", "1", "2", "3", "4+"]), height=340, legend=False,
                   hint="Number of requests the guest made (room type, late arrival and so on).",
                   takeaway=spread_text(rate_table(d, "requests_grp").astype({"requests_grp": str}), "requests_grp", " requests") + " Asking for something is a sign the guest intends to come.")
    with c2:
        chart_card("cr_hist", "New or returning guest", rate_bar(d, "guest_history", order=["New guest", "Returning guest"]), height=340, legend=False,
                   takeaway=spread_text(rate_table(d, "guest_history").astype({"guest_history": str}), "guest_history"))
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        chart_card("cr_cust", "Guest type", rate_bar(d, "customer_type", horizontal=True), height=330, legend=False,
                   takeaway=spread_text(rate_table(d, "customer_type").astype({"customer_type": str}), "customer_type"))
    with c2:
        chart_card("cr_kids", "Children in the party", rate_bar(d, "kids_flag", order=["No children", "With children"]), height=330, legend=False,
                   takeaway=spread_text(rate_table(d, "kids_flag").astype({"kids_flag": str}), "kids_flag"))

with t4:
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        ct = rate_table(d, "city").astype({"city": str}).sort_values("n", ascending=False).head(12)
        chart_card("cr_city", "City the guest books from", rate_bar(d, "city", horizontal=True, top=12), height=460, legend=False,
                   hint="The 12 cities with the most bookings.", takeaway=spread_text(ct, "city"))
    with c2:
        chart_card("cr_adr", "Nightly rate", rate_bar(d, "adr_bucket", order=ADR_LABELS, split=True), height=460,
                   takeaway=spread_text(rate_table(d, "adr_bucket").astype({"adr_bucket": str}), "adr_bucket") + " Higher prices mean a bigger loss when a booking falls through.")

# ------------------------------------------------------------------ profiles
section("Profiles of the riskiest and safest bookings", f"Bookings grouped by hotel, channel and lead time. Only groups with at least 150 bookings are shown.")
prof = (d.groupby(["hotel", "market_segment", "lead_bucket"], observed=True)
         .agg(n=("is_canceled", "size"), c=("is_canceled", "sum")).reset_index())
prof = prof[prof["n"] >= 150]
prof["rate"] = prof["c"] / prof["n"]
total_c = d["is_canceled"].sum()
prof["share"] = prof["c"] / total_c if total_c else 0
prof["Profile"] = prof["hotel"] + ", " + prof["market_segment"] + ", booked " + prof["lead_bucket"].astype(str).str.lower() + " ahead"


def profile_table(t: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame({"Profile": t["Profile"], "Bookings": t["n"], "Cancelled": (t["rate"] * 100).round(0).astype(int).astype(str) + "%",
                        "Share of all cancellations": (t["share"] * 100).round(1).astype(str) + "%"})
    return out


c1, c2 = st.columns(2, gap="medium")
with c1:
    with card("cr_risky"):
        html('<div class="card-title">Riskiest profiles</div><div class="card-hint">Highest cancellation rate first.</div>')
        show_table(profile_table(prof.sort_values("rate", ascending=False).head(8)))
        html('<div class="takeaway">These are the bookings to watch. In the full data, online agency and group bookings made many months ahead lead the list.</div>')
with c2:
    with card("cr_safe"):
        html('<div class="card-title">Safest profiles</div><div class="card-hint">Lowest cancellation rate first.</div>')
        show_table(profile_table(prof.sort_values("rate").head(8)))
        html('<div class="takeaway">In the full data, bookings made within a week of arrival are the safest, whichever channel they come through.</div>')

# ------------------------------------------------------------------ hypotheses
section("What might be behind the patterns", "Plausible human explanations for each pattern. They are hypotheses to test, since the data cannot confirm motive.")
html("""
<table class="tbl">
  <tr><th style="width:24%">Pattern in the data</th><th style="width:42%">A possible reason</th><th>How a hotel could test it</th></tr>
  <tr><td><b>Far-ahead bookings cancel more</b></td><td class="m">Plans change over months; guests keep booking options open while they compare; early bookers are less committed.</td><td class="m">Send reminders and offer date changes to a trial group, and compare with an untouched group.</td></tr>
  <tr><td><b>Online agency bookings cancel more</b></td><td class="m">Free-cancellation listings make it easy to hold several rooms at once and drop the extras.</td><td class="m">Tighten terms on one agency or rate plan and watch the cancellation rate.</td></tr>
  <tr><td><b>No special requests, new guest</b></td><td class="m">Guests with no stake in the stay (no requests, no history with the hotel) have little to lose by cancelling.</td><td class="m">Invite requests after booking; reward returning guests; compare cancellations.</td></tr>
  <tr><td><b>A guest cancelled before</b></td><td class="m">Cancelling is a habit for some guests, who book speculatively.</td><td class="m">Apply firmer terms to guests with a cancellation history.</td></tr>
  <tr><td><b>Higher nightly rate cancels more</b></td><td class="m">Expensive bookings get more price comparison and second thoughts.</td><td class="m">Offer a modest discount in return for firmer terms on high-priced rooms.</td></tr>
  <tr><td><b>Some cities cancel more</b></td><td class="m">Different travel patterns, or the agencies that sell to those cities, may drive it.</td><td class="m">Check whether the pattern holds once you control for channel.</td></tr>
</table>
""")
page_footer()
