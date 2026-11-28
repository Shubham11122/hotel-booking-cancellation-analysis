import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import (C, CURRENCY, MIN_N, callout, card, chart_card, core_numbers, html, kpi_row, money, page_footer, page_header, pct,
                   rate_table, section)

d = page_header(
    "Recommendations",
    "What to do about it. Each action is tied to evidence from the bookings in your filters, sized by the revenue it could protect, "
    "and ends with a way to test it before rolling it out.",
)
n = core_numbers(d)
canc = d["is_canceled"] == 1


def ok(*xs):
    return all(pd.notna(x) for x in xs)


# ------------------------------------------------------------------ evidence
pocket_m = (d["market_segment"] == "Online TA") & (d["lead_time"] > 90)
pocket = d[pocket_m]
lead = rate_table(d, "lead_bucket").set_index("lead_bucket")["rate"]
early, late = lead.get("0–7 days", np.nan), lead.get("181–365 days", np.nan)
city = rate_table(d[d["hotel"] == "City Hotel"], "stay_bucket").set_index("stay_bucket")["rate"]
cs, cl = city.get("1 night", np.nan), city.get("8–14 nights", np.nan)
req = rate_table(d, "requests_grp").set_index("requests_grp")["rate"]
r0, r3 = req.get("0", np.nan), req.get("3", np.nan)
gh = rate_table(d, "guest_history").set_index("guest_history")["rate"]
g_new, g_ret = gh.get("New guest", np.nan), gh.get("Returning guest", np.nan)
mr = rate_table(d, ["hotel", "month_name"])
month_facts = []
for h in ["City Hotel", "Resort Hotel"]:
    s = mr[(mr["hotel"] == h) & mr["rate"].notna()]
    if len(s):
        top = s.sort_values("rate", ascending=False).iloc[0]
        month_facts.append(f"{h} in {top['month_name']} ({pct(top['rate'])})")
direct = d[d["market_segment"] == "Direct"]["is_canceled"].mean() if (d["market_segment"] == "Direct").sum() >= MIN_N else np.nan

# revenue at stake: cancelled room revenue inside the group each action targets (groups overlap; do not add them up)
scopes = {
    "Tighten terms on far-ahead online agency bookings": pocket_m,
    "Reconfirm bookings made 90+ days ahead": d["lead_time"] > 90,
    "Tier terms for stays of 6+ nights": d["nights"] >= 6,
    "Convert uncommitted new guests": (d["total_of_special_requests"] == 0) & (d["is_repeated_guest"] == 0),
}
stake = {k: d.loc[m & canc, "room_revenue"].sum() for k, m in scopes.items()}
stake_n = {k: int((m & canc).sum()) for k, m in scopes.items()}

# ------------------------------------------------------------------ headline
kpi_row([
    (money(n["rev_lost"]), "Room revenue lost to cancellations", "estimate for the bookings in view", "dark"),
    (f"{n['canc']:,}", "Cancelled bookings", f"{pct(n['rate'], 1)} of all bookings", "warn"),
    (money(stake[list(scopes)[0]]), "In the first target group", "cancelled room revenue, far-ahead online agency bookings", ""),
    ("3", "Actions to start now", "low effort, high evidence", "good"),
])

# ------------------------------------------------------------------ revenue at stake
section("Where the money is", "Cancelled room revenue sitting inside the group each action would target. The groups overlap, so do not add the bars together.")
s = pd.Series(stake).sort_values()
fig = go.Figure(go.Bar(
    x=s.values, y=s.index, orientation="h", marker_color=C["cancel"],
    text=[f"{money(v)} ({stake_n[k]:,} bookings)" for k, v in s.items()], textposition="outside", textfont=dict(color=C["ink"], size=12),
    hovertemplate="%{y}<br>%{x:,.0f} estimated room revenue lost<extra></extra>"))
fig.update_xaxes(showgrid=True, gridcolor="#edf0f6", range=[0, max(s.max() * 1.45, 1)])
fig.update_yaxes(showgrid=False)
chart_card("rc_stake", "Revenue at stake by action", fig, height=300, legend=False,
           takeaway=f"The groups overlap heavily, and size is not the same as ease. The widest pool is <b>{s.index[-1].lower()}</b>, but a wide group is hard to change. "
                    "The far-ahead online agency group is narrow and concentrated, which makes it the best place to pilot first.")

# ------------------------------------------------------------------ recommendations
section("Recommended actions", "Ordered with the most concentrated problem first, then by how easily each can be tested.")
recs = []
if len(pocket) >= MIN_N and n["canc"]:
    recs.append(("Tighten terms on far-ahead online agency bookings", "Low effort",
                 f"Online agency bookings made more than 90 days ahead are <b>{pct(len(pocket) / n['n'])}</b> of bookings but <b>{pct(pocket['is_canceled'].sum() / n['canc'])}</b> of cancellations, "
                 f"and <b>{pct(pocket['is_canceled'].mean())}</b> of them cancel." + (f" Direct bookings cancel only <b>{pct(direct)}</b>." if ok(direct) else ""),
                 "Pilot a deposit, a shorter free-cancellation window or a slightly lower non-refundable rate on this group only, keeping a comparison group on today’s terms. "
                 "Offer guests a small incentive to book direct."))
if ok(early, late):
    recs.append(("Reconfirm bookings as arrival approaches", "Low effort",
                 f"Bookings made within a week cancel <b>{pct(early)}</b> of the time; those made 181 to 365 days ahead cancel <b>{pct(late)}</b>.",
                 "Send automatic messages about 30, 14 and 3 days before arrival with a one-tap confirm or change-dates link. Offer date changes for a small fee instead of a cancellation."))
if ok(r0, r3, g_new, g_ret):
    recs.append(("Turn uncommitted bookings into committed ones", "Low effort",
                 f"Guests with no special requests cancel <b>{pct(r0)}</b>, against <b>{pct(r3)}</b> for those with three. Returning guests cancel {pct(g_ret)}; new guests {pct(g_new)}.",
                 "After booking, invite guests to add requests (room, late check-in, transfers). Reward returning guests with perks. Each request makes a booking stickier."))
if ok(cs, cl):
    recs.append(("Tier cancellation terms by length of stay", "Medium effort",
                 f"At the City Hotel, one-night stays cancel <b>{pct(cs)}</b> and 8 to 14 night stays <b>{pct(cl)}</b>.",
                 "From six nights up, use stricter or part-refundable terms, balanced by a small rate discount for guests who accept them."))
if month_facts:
    recs.append(("Plan overbooking and pricing for each hotel separately", "Medium effort",
                 "The hotels do not share a curve. Their highest-cancellation months: " + "; ".join(month_facts) + ".",
                 "Set overbooking buffers per hotel and per month from each hotel’s own history. Price up in strong months knowing how many rooms typically come back."))
for title, effort, evidence, action in recs:
    pill = "ok" if effort.startswith("Low") else "amber"
    html(f"""
    <div class="rec">
      <div><div class="rec-t">{title}</div><div style="margin-top:.6rem"><span class="pill {pill}">{effort}</span></div></div>
      <div><h5>What the data shows</h5><p>{evidence}</p></div>
      <div><h5>What to try</h5><p>{action}</p></div>
    </div>
    """)
if not recs:
    st.info("Too few bookings in these filters to build evidence-backed recommendations. Widen the filters.")

callout("<b>About deposits.</b> Bookings marked non-refundable cancel far more often in this data, which is probably because they are sold as discounts to price-hunting guests. "
        "That means the dataset cannot show whether a deposit would <i>reduce</i> cancellations. Treat deposits as a pilot to test, never as a proven fix.", "")

# ------------------------------------------------------------------ what-if
section("What would you win back?", "Choose which bookings to target and how much you could cut their cancellations. This turns a policy idea into rooms and revenue.")
c1, c2 = st.columns([1, 1.6], gap="large")
with c1:
    with card("rc_inputs"):
        channels = ["All channels"] + d["market_segment"].value_counts().index.tolist()
        chan = st.selectbox("Booking channel", channels, key="sc_chan")
        thr = st.select_slider("Booked at least this many days ahead", options=[0, 30, 60, 90, 120, 180, 270], value=90, key="sc_thr")
        red = st.slider("Cut their cancellations by", 5, 50, 15, step=5, format="%d%%", key="sc_red")
grp_m = (d["lead_time"] >= thr) & canc
if chan != "All channels":
    grp_m &= d["market_segment"] == chan
grp = d[grp_m]
kept = len(grp) * red / 100
nights_back = grp["nights"].sum() * red / 100
rev_back = grp["room_revenue"].sum() * red / 100
with c2:
    kpi_row([
        (f"{kept:,.0f}", "Bookings kept", f"of {len(grp):,} cancelled in this group", "dark"),
        (f"{nights_back:,.0f}", "Room nights back", "rooms that would be filled", ""),
        (money(rev_back), "Revenue won back", "estimate, at the original rates", "good"),
    ])
    html(f'<div class="small">This group is <b>{pct(len(grp) / n["canc"]) if n["canc"] else "n/a"}</b> of all cancellations. '
         "A what-if, not a forecast: it assumes each booking saved is honoured at the rate it was made at, and ignores the cost of the policy that achieves the cut.</div>")

# ------------------------------------------------------------------ roadmap
section("A 90-day plan")
html("""
<div class="steps">
  <div class="step"><div class="step-n">0–30</div><div class="step-t">Quick wins</div>
    <div class="step-d">Switch on reminder messages. Invite special requests after booking. Start tracking the cancellation rate by channel and lead time every week.</div></div>
  <div class="step"><div class="step-n">31–60</div><div class="step-t">Pilot</div>
    <div class="step-d">Test firmer terms on far-ahead online agency bookings and on 6+ night stays, each with a comparison group on current terms.</div></div>
  <div class="step"><div class="step-n">61–90</div><div class="step-t">Decide and roll out</div>
    <div class="step-d">Keep what lowered cancellations without hurting bookings. Set per-hotel overbooking buffers for the coming season.</div></div>
</div>
""")

section("How to know it worked")
html("""
<table class="tbl">
  <tr><th style="width:30%">Measure</th><th style="width:30%">Where to look</th><th>Good looks like</th></tr>
  <tr><td><b>Cancellation rate, by channel and lead time</b></td><td class="m">Cancellation analysis page</td><td class="m">The online agency, far-ahead group falls towards the overall average.</td></tr>
  <tr><td><b>Room revenue lost</b></td><td class="m">Headline figure on this page</td><td class="m">Falls month on month, with total bookings steady.</td></tr>
  <tr><td><b>Booking volume</b></td><td class="m">EDA page, bookings over time</td><td class="m">Does not drop in the pilot group. Firmer terms that kill demand are not a win.</td></tr>
  <tr><td><b>No-show rate</b></td><td class="m">Cancellation analysis page</td><td class="m">Falls once reminders are live.</td></tr>
</table>
""")
page_footer()
