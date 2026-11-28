import numpy as np
import streamlit as st

from utils import (AUTHOR, CURRENCY, GITHUB_URL, PROJECT_NAME, PROJECT_TAGLINE, core_numbers, facade_html, html,
                   kpi_row, load_data, money, page_footer, pct, section, callout, rate_table, RAW_ROWS_PER_BRIEF, csv_column_count)

df = load_data()
n = core_numbers(df)
first, last = df["arrival_dt"].min(), df["arrival_dt"].max()

# ---------------------------------------------------------------- hero
html(f"""
<div class="hero">
  <div class="hero-text">
    <div class="hero-name">{PROJECT_NAME}</div>
    <div class="hero-tag">{PROJECT_TAGLINE}</div>
    <div class="hero-sub">A hotel group with a city hotel and a resort loses money every time a confirmed booking
    is cancelled. This project studies {n['n']:,} bookings to find out how often it happens, when, to whom and why,
    and turns the answer into actions a hotel manager can use.</div>
  </div>
  {facade_html(n['rate'], '')}
</div>
""")

kpi_row([
    (f"{n['n']:,}", "Bookings analysed", f"{first:%b %Y} to {last:%b %Y}", "dark"),
    (pct(n["rate"], 1), "Cancelled", f"{n['canc']:,} bookings, incl. {n['noshow']:,} no-shows", "warn"),
    (money(n["rev_lost"]), "Room revenue lost (estimate)", f"{pct(n['lost_share'])} of booked room revenue", ""),
    ("2", "Hotels compared", "City Hotel and Resort Hotel", ""),
    (f"{df['city'].nunique()}", "Guest cities", "where bookings originate", ""),
])

# ---------------------------------------------------------------- problem
section("The problem", "Why this project exists.")
c1, c2 = st.columns([1.25, 1], gap="large")
with c1:
    html(f"""
    <div class="body">
    Roughly <b>{round(n['rate'] * 100)} in every 100 bookings</b> in this dataset never turn into a stay. A cancelled booking is not just lost income:
    the room may sit empty because it was held for someone who never came, staff and stock were planned around that guest, and
    the hotel cannot tell which of tomorrow’s bookings will fall through too.<br><br>
    The hotel group currently has no clear picture of <b>which bookings are at risk, when cancellations cluster, and what drives them</b>.
    Without that, it cannot set fair cancellation terms, plan overbooking, or decide where to spend its effort.
    </div>
    """)
with c2:
    html("""
    <div class="callout blue"><b>Objective.</b> Produce an evidence-based picture of booking and cancellation behaviour,
    and one clear set of recommendations that reduce revenue lost to cancellations.</div>
    <div class="body"><b>Business questions</b><ul>
      <li>Which hotel type do customers book most, and when?</li>
      <li>Does the length of stay affect the cancellation rate?</li>
      <li>Does lead time affect the cancellation rate?</li>
      <li>Which booking channels and guests cancel most, and why might they?</li>
    </ul></div>
    """)

# ---------------------------------------------------------------- approach
section("Approach", "Six steps, from raw data to recommendations. Each one has its own page in this dashboard.")
html("""
<div class="steps">
  <div class="step"><div class="step-n">1</div><div class="step-t">Understand</div><div class="step-d">Frame the problem, the audience and the questions to answer.</div></div>
  <div class="step"><div class="step-n">2</div><div class="step-t">Clean the data</div><div class="step-d">Handle missing values, duplicates, unclear categories and impossible values.</div></div>
  <div class="step"><div class="step-n">3</div><div class="step-t">Explore (EDA)</div><div class="step-d">Learn the shape of the data: distributions, categories, time, relationships.</div></div>
  <div class="step"><div class="step-n">4</div><div class="step-t">Analyse cancellations</div><div class="step-d">Answer specific questions with focused charts: when, who, how long, how much.</div></div>
  <div class="step"><div class="step-n">5</div><div class="step-t">Find the reasons</div><div class="step-d">Rank the factors linked to cancelling and profile the riskiest bookings.</div></div>
  <div class="step"><div class="step-n">6</div><div class="step-t">Recommend</div><div class="step-d">Turn findings into prioritised actions with an estimate of what they are worth.</div></div>
</div>
""")

# ---------------------------------------------------------------- dataset
section("The dataset", f"{n['n']:,} cleaned hotel bookings with arrival dates from {first:%B %Y} to {last:%B %Y}. One row is one booking.")
c1, c2 = st.columns([1, 1.3], gap="large")
with c1:
    html(f"""
    <div class="body">
    <ul>
      <li><b>Size:</b> {n['n']:,} rows and {csv_column_count()} columns after cleaning, down from about {RAW_ROWS_PER_BRIEF // 1000}K rows in the raw file (per the project brief).</li>
      <li><b>Hotels:</b> a city hotel and a resort hotel.</li>
      <li><b>Target:</b> <i>is_canceled</i>, where 1 means the booking was cancelled or the guest did not show up.</li>
      <li><b>Not in the data:</b> the guest’s stated reason for cancelling. Reasons here are statistical patterns, not confessions.</li>
    </ul></div>
    """)
with c2:
    html("""
    <table class="tbl">
      <tr><th>Field</th><th>What it tells us</th></tr>
      <tr><td>is_canceled</td><td class="m">Whether the booking was cancelled (1) or became a stay (0)</td></tr>
      <tr><td>hotel</td><td class="m">City Hotel or Resort Hotel</td></tr>
      <tr><td>lead_time</td><td class="m">Days between booking and arrival</td></tr>
      <tr><td>stays_in_weekend / weekdays_nights</td><td class="m">Length of stay, split by weekend and weekday nights</td></tr>
      <tr><td>market_segment, distribution_channel</td><td class="m">How the booking was made: online agency, direct, corporate, groups…</td></tr>
      <tr><td>adr</td><td class="m">Average daily rate, the price per night</td></tr>
      <tr><td>deposit_type, customer_type</td><td class="m">Payment terms and kind of guest</td></tr>
      <tr><td>total_of_special_requests, booking_changes</td><td class="m">Signs of how engaged the guest is</td></tr>
      <tr><td>city, agent, previous_cancellations</td><td class="m">Where the guest comes from, who sold the booking, and past behaviour</td></tr>
    </table>
    """)

# ---------------------------------------------------------------- tools
section("Tools and methods")
c1, c2 = st.columns(2, gap="large")
with c1:
    html("""
    <div class="body"><b>Tools</b><ul>
      <li><b>Python</b> with <b>pandas</b> and <b>NumPy</b> for cleaning and analysis</li>
      <li><b>Jupyter Notebook</b> with Matplotlib and Seaborn for the first exploration</li>
      <li><b>Plotly</b> for the interactive charts</li>
      <li><b>Streamlit</b> for this dashboard, deployed on Streamlit Community Cloud</li>
    </ul></div>
    """)
with c2:
    html(f"""
    <div class="body"><b>Methods</b><ul>
      <li><b>Cancellation rate</b> = cancelled bookings ÷ all bookings, for any group</li>
      <li><b>Bucketing</b> of lead time, stay length and price so patterns are readable</li>
      <li><b>Cramér’s V</b> to rank how strongly each factor is linked to cancelling</li>
      <li><b>What-if scenarios</b> to estimate what a cut in cancellations would be worth</li>
      <li>Rates on fewer than 40 bookings are hidden, because they are mostly noise</li>
    </ul></div>
    """)

# ---------------------------------------------------------------- headline results
section("Headline results", "A first look at what the analysis found. The Insights page has the full list.")
hot = rate_table(df, "hotel").set_index("hotel")["rate"]
lead = rate_table(df, "lead_bucket").set_index("lead_bucket")["rate"]
seg = df.groupby("market_segment").agg(n=("is_canceled", "size"), c=("is_canceled", "sum"))
top_seg = seg.sort_values("c", ascending=False).iloc[0]
top_seg_name = seg.sort_values("c", ascending=False).index[0]
c1, c2, c3 = st.columns(3, gap="medium")
with c1:
    html(f"""<div class="ins"><div class="ins-num">{pct(hot.get('City Hotel'))} vs {pct(hot.get('Resort Hotel'))}</div>
    <div class="ins-t">The city hotel cancels more</div>
    <div class="ins-d">City Hotel is booked more often and cancels more often than Resort Hotel.</div></div>""")
with c2:
    html(f"""<div class="ins"><div class="ins-num">{pct(lead.get('0–7 days'))} to {pct(lead.get('181–365 days'))}</div>
    <div class="ins-t">Booking early raises the risk</div>
    <div class="ins-d">Bookings made within a week rarely cancel. Those made 6 to 12 months ahead often do.</div></div>""")
with c3:
    html(f"""<div class="ins"><div class="ins-num">{pct(top_seg['c'] / seg['c'].sum())}</div>
    <div class="ins-t">Of cancellations come from {top_seg_name}</div>
    <div class="ins-d">That channel supplies {pct(top_seg['n'] / seg['n'].sum())} of bookings, so it is where the problem is biggest.</div></div>""")

callout("<b>How to use this dashboard.</b> Use the menu at the top to move between pages. On every analysis page, the filters just under the title "
        "(hotel, year, channel, guest type) change every chart and number on that page. Use <b>Reset filters</b> to go back to the full data.", "blue")

html(f'<div class="small">Built by <b>{AUTHOR}</b>. Source code and notebooks: <a href="{GITHUB_URL}" target="_blank">{GITHUB_URL.replace("https://", "")}</a>. '
     'The dataset records stays between 2017 and 2019. Findings describe association in these two hotels and are not proof of cause.</div>')
page_footer()
