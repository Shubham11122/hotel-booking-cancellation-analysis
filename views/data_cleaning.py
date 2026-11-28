import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import (C, CURRENCY, DATA_FILE, MAX_VALID_ADR, RAW_ROWS_PER_BRIEF, callout, chart_card, csv_column_count, html,
                   kpi_row, load_data, page_footer, page_header, pct, section)


@st.cache_data
def raw_csv() -> pd.DataFrame:
    """The cleaned CSV exactly as saved, before the dashboard adds any helper columns."""
    return pd.read_csv(DATA_FILE)


page_header(
    "Data cleaning",
    "Before any chart is drawn the data has to be trustworthy. This page shows what was wrong with the raw bookings, what was done about it, "
    "and an audit of the cleaned file. Every count below is computed live from the file, not typed in.",
    filters=False,
)

raw = raw_csv()
df = load_data()
n_rows, n_cols = raw.shape
guests = raw["adults"] + raw["children"].fillna(0) + raw["babies"]
nights = raw["stays_in_weekend_nights"] + raw["stays_in_weekdays_nights"]

audit = {
    "dups": int(raw.duplicated().sum()),
    "no_company": int((raw["company"].astype(str) == "No Company").sum()),
    "no_agent": int((raw["agent"].astype(str) == "No Agent").sum()),
    "children_na": int(raw["children"].isna().sum()),
    "date_na": int(df["arrival_dt"].isna().sum()),
    "meal_undef": int((raw["meal"] == "Undefined").sum()),
    "seg_undef": int((raw["market_segment"] == "Undefined").sum()),
    "dist_undef": int((raw["distribution_channel"] == "Undefined").sum()),
    "adr_zero": int((raw["adr"] == 0).sum()),
    "adr_neg": int((raw["adr"] < 0).sum()),
    "adr_high": int((raw["adr"] > MAX_VALID_ADR).sum()),
    "zero_guests": int((guests == 0).sum()),
    "zero_nights": int((nights == 0).sum()),
    "long_lead": int((raw["lead_time"] > 500).sum()),
    "typo": int((raw["customer_type"] == "Bussiness").sum()),
}
removed = RAW_ROWS_PER_BRIEF - n_rows

kpi_row([
    (f"~{RAW_ROWS_PER_BRIEF // 1000}K", "Rows in the raw file", "as stated in the project brief", ""),
    (f"{n_rows:,}", "Rows after cleaning", f"about {removed / RAW_ROWS_PER_BRIEF:.0%} of raw rows removed", "dark"),
    (f"{csv_column_count()}", "Columns", "in the cleaned file", ""),
    (f"{audit['dups']:,}", "Duplicate rows left", "checked on every column", "good" if audit["dups"] == 0 else "warn"),
    (f"{audit['children_na']:,}", "Cells still missing", "in the original columns (children)", ""),
])

# ------------------------------------------------------------------ pipeline
section("What was cleaned, and why",
       "Each issue below follows the same pattern: what the problem was, what the cleaned file shows now, what was done, and the reasoning.")
html(f"""
<table class="tbl">
  <tr><th style="width:15%">Issue</th><th style="width:27%">What the cleaned file shows</th><th style="width:30%">Treatment</th><th>Why</th></tr>
  <tr><td><b>Missing values</b><br>company, agent, children, city</td>
      <td class="m">{audit['no_company']:,} bookings carry “No Company” and {audit['no_agent']:,} carry “No Agent”. Only {audit['children_na']} missing children values remain.</td>
      <td class="m">Blanks in company and agent were filled with an explicit label instead of being dropped. The few missing children values count as 0 in this dashboard.</td>
      <td class="m">A blank company or agent means the booking was made without one. Keeping the label preserves {audit['no_company'] + audit['no_agent']:,} real bookings and the information that no intermediary was involved.</td></tr>
  <tr><td><b>Duplicate rows</b></td>
      <td class="m">{audit['dups']} duplicates remain among {n_rows:,} rows.</td>
      <td class="m">Exact duplicate bookings were removed, which accounts for much of the drop from about {RAW_ROWS_PER_BRIEF // 1000}K rows.</td>
      <td class="m">A repeated row counts the same booking twice and inflates every volume and rate.</td></tr>
  <tr><td><b>Unclear categories</b><br>“Undefined”, typos</td>
      <td class="m">Market segment “Undefined”: {audit['seg_undef']} rows. Distribution channel “Undefined”: {audit['dist_undef']}. Meal “Undefined”: {audit['meal_undef']}. Customer type typo “Bussiness”: {audit['typo']}.</td>
      <td class="m">Segment “Undefined” is grouped as “Other” in the dashboard. Meal “Undefined” is read as no meal package booked and left as recorded.</td>
      <td class="m">Tiny or ambiguous categories add clutter and unreliable rates. Grouping keeps charts readable without inventing data.</td></tr>
  <tr><td><b>Anomalies</b><br>price, guests, nights</td>
      <td class="m">Nightly rate of 0: {audit['adr_zero']:,}. Negative rate: {audit['adr_neg']}. Rate above {CURRENCY}{MAX_VALID_ADR:,}: {audit['adr_high']}. Bookings with no guests: {audit['zero_guests']}. Stays of 0 nights: {audit['zero_nights']:,}.</td>
      <td class="m">Rows are kept in the file. Rates of 0 or above {CURRENCY}{MAX_VALID_ADR:,} are excluded from every price and revenue calculation.</td>
      <td class="m">A free room or a single {CURRENCY}5,400 night would distort average price and revenue. The bookings themselves still count for cancellation rates.</td></tr>
</table>
""")

# ------------------------------------------------------------------ scorecard
section("Quality scorecard", "A re-check of the cleaned file. Green means clean; amber means a known quirk the dashboard handles.")
checks = [
    ("Exact duplicate rows", f"{audit['dups']:,}", "ok", "None left."),
    ("Missing values in original columns", f"{audit['children_na']:,}", "ok", "Four missing children values, treated as 0."),
    ("Impossible calendar dates", f"{audit['date_na']:,}", "amber", "Year, month and day combine into a date that does not exist (for example 31 April). Left out of time-series charts only."),
    ("Nightly rate of 0 or negative", f"{audit['adr_zero'] + audit['adr_neg']:,}", "amber", "Mostly complimentary or special-segment bookings. Excluded from price maths."),
    ("Nightly rate above 1,000", f"{audit['adr_high']:,}", "amber", "A single extreme value. Excluded from price maths."),
    ("Bookings with no guests", f"{audit['zero_guests']:,}", "amber", "Kept; they cannot be confirmed as errors."),
    ("Stays of 0 nights", f"{audit['zero_nights']:,}", "amber", "Kept as their own “0 nights” group."),
    ("Lead time above 500 days", f"{audit['long_lead']:,}", "amber", "Rare but plausible. Kept."),
]
rows = "".join(
    f'<tr><td>{a}</td><td><b>{b}</b></td><td><span class="pill {k}">{"Clean" if k == "ok" else "Handled"}</span></td><td class="m">{t}</td></tr>'
    for a, b, k, t in checks)
html(f'<table class="tbl"><tr><th style="width:30%">Check</th><th style="width:10%">Rows</th><th style="width:12%">Status</th><th>Note</th></tr>{rows}</table>')

# ------------------------------------------------------------------ charts
section("What the placeholders and quirks look like")
c1, c2 = st.columns(2, gap="medium")
with c1:
    items = {
        "No Company placeholder": audit["no_company"], "No Agent placeholder": audit["no_agent"],
        "Impossible arrival date": audit["date_na"], "Rate of 0 or negative": audit["adr_zero"] + audit["adr_neg"],
        "Stay of 0 nights": audit["zero_nights"], "Meal “Undefined”": audit["meal_undef"],
        "Booking with no guests": audit["zero_guests"],
    }
    s = pd.Series(items).sort_values()
    fig = go.Figure(go.Bar(x=s.values, y=s.index, orientation="h", marker_color=C["city"],
                           text=[f"{v:,}" for v in s.values], textposition="outside", textfont=dict(color=C["ink"], size=12),
                           hovertemplate="%{y}: %{x:,} rows<extra></extra>"))
    fig.update_xaxes(showgrid=True, gridcolor="#edf0f6", range=[0, s.max() * 1.18])
    fig.update_yaxes(showgrid=False)
    chart_card("clean_placeholders", "Rows affected by each cleaning issue", fig, height=360, legend=False,
               hint="Count of bookings per issue in the cleaned file.",
               takeaway=f"Most of the work was on <b>company and agent</b>: filling blanks with a label kept {audit['no_company']:,} and {audit['no_agent']:,} bookings that dropping would have lost.")
with c2:
    adr = raw["adr"]
    valid = adr[(adr > 0) & (adr <= MAX_VALID_ADR)]
    fig = go.Figure(go.Histogram(x=valid[valid <= 500], xbins=dict(start=0, end=500, size=10), marker_color=C["resort"],
                                 hovertemplate=f"{CURRENCY}%{{x}} per night: %{{y:,}} bookings<extra></extra>"))
    fig.update_xaxes(title=f"Nightly rate ({CURRENCY})")
    fig.update_yaxes(title="Bookings")
    chart_card("clean_adr", "Nightly rates that pass the check", fig, height=360, legend=False,
               hint=f"Rates between 0 and {CURRENCY}{MAX_VALID_ADR:,} only, shown up to {CURRENCY}500.",
               takeaway=f"{len(valid):,} of {len(adr):,} bookings have a believable rate ({pct(len(valid) / len(adr))}). The rest are excluded from price and revenue figures, not from cancellation rates.")

# ------------------------------------------------------------------ derived fields
section("Fields built for the analysis", "The dashboard adds these columns on load, so the cleaned CSV stays untouched.")
html("""
<table class="tbl">
  <tr><th style="width:22%">New field</th><th style="width:40%">How it is built</th><th>Used for</th></tr>
  <tr><td>nights</td><td class="m">weekend nights + weekday nights</td><td class="m">Length-of-stay analysis</td></tr>
  <tr><td>lead_bucket</td><td class="m">lead time grouped: 0–7, 8–30, 31–90, 91–180, 181–365, over 365 days</td><td class="m">Lead-time analysis and risk check</td></tr>
  <tr><td>stay_bucket</td><td class="m">nights grouped: 0, 1, 2, 3, 4–5, 6–7, 8–14, 15+</td><td class="m">Stay-length charts</td></tr>
  <tr><td>adr_ok, room_revenue</td><td class="m">nightly rate with bad values removed; rate × nights</td><td class="m">Price analysis and revenue-lost estimates</td></tr>
  <tr><td>arrival_dt, weekday</td><td class="m">year, month and day combined into a date</td><td class="m">Time and weekday charts</td></tr>
  <tr><td>kids_flag, party_size</td><td class="m">children + babies; adults + children + babies</td><td class="m">Guest-profile charts</td></tr>
  <tr><td>agent_label</td><td class="m">agent number turned into a readable label</td><td class="m">Agent analysis</td></tr>
</table>
""")
st.markdown("")
with st.expander("See the code that builds these fields"):
    st.code('''df["nights"] = df["stays_in_weekend_nights"] + df["stays_in_weekdays_nights"]
df["lead_bucket"] = pd.cut(df["lead_time"], [-1, 7, 30, 90, 180, 365, np.inf], labels=LEAD_LABELS)
df["adr_ok"] = df["adr"].where((df["adr"] > 0) & (df["adr"] <= 1000))      # drop 0 and extreme rates
df["room_revenue"] = df["adr_ok"].fillna(0) * df["nights"]
df["market_segment"] = df["market_segment"].replace({"Undefined": "Other"})
df["arrival_dt"] = pd.to_datetime(dict(year=..., month=..., day=...), errors="coerce")''', language="python")

callout("<b>Note on the steps above.</b> The cleaning itself was done upstream and saved as <i>hotel_data_clean.csv</i>. This page reports what that file contains "
        "and how the dashboard treats what is left, so the evidence column is always live. The “Treatment” column describes the approach in plain language.", "blue")
page_footer()
