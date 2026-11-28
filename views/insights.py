import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import (C, CURRENCY, HEAT, HOTEL_ORDER, callout, chart_card, core_numbers, html, money, page_footer, page_header, pct, rate_table, section)

d = page_header(
    "Insights",
    "What the analysis found, in plain language. Every number below is calculated from the bookings in your current filters, "
    "so change the filters and the findings update with them.",
)
n = core_numbers(d)


def r(table: pd.DataFrame, col: str, value: str) -> float:
    s = table[table[col].astype(str) == value]["rate"]
    return float(s.iloc[0]) if len(s) and pd.notna(s.iloc[0]) else np.nan


lead = rate_table(d, "lead_bucket")
stay = rate_table(d[d["hotel"] == "City Hotel"], "stay_bucket")
stay_res = rate_table(d[d["hotel"] == "Resort Hotel"], "stay_bucket")
hot = rate_table(d, "hotel")
req = rate_table(d, "requests_grp")
hist = rate_table(d, "guest_history")
prev = rate_table(d, "prev_cancel_grp")
adr = rate_table(d, "adr_bucket")
yrs = d.groupby("arrival_date_year")["is_canceled"].mean()
mon = d.groupby("month_name", observed=True)["is_canceled"].mean().dropna()

seg = d.groupby("market_segment").agg(n=("is_canceled", "size"), c=("is_canceled", "sum")).sort_values("c", ascending=False)
ag = d.groupby("agent_label").agg(n=("is_canceled", "size"), c=("is_canceled", "sum")).sort_values("c", ascending=False)
pocket = d[(d["market_segment"] == "Online TA") & (d["lead_time"] > 90)]


def ok(*xs):
    return all(pd.notna(x) for x in xs)


def grid(cards):
    html('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:1rem;">' + "".join(cards) + "</div>")


def ins(num: str, title: str, desc: str) -> str:
    return f'<div class="ins"><div class="ins-num">{num}</div><div class="ins-t">{title}</div><div class="ins-d">{desc}</div></div>'


# ------------------------------------------------------------------ executive summary
top_seg = seg.index[0]
top_share = seg.iloc[0]["c"] / seg["c"].sum() if seg["c"].sum() else np.nan
section("The summary", "If you read only one paragraph.")
summary = (f"<b>{pct(n['rate'], 1)}</b> of the {n['n']:,} bookings in view were cancelled, which is an estimated <b>{money(n['rev_lost'])}</b> of room revenue ({pct(n['lost_share'])} of what was booked). "
           f"Cancellations are not random. They rise sharply when bookings are made far ahead, they come disproportionately from <b>{top_seg}</b> bookings "
           f"({pct(top_share)} of all cancellations), and they fall when guests are engaged with their booking, for example by making special requests or returning to the hotel. "
           "The good news is that these patterns are visible at the moment of booking, so a hotel can act on them early.")
html(f'<div class="callout blue" style="font-size:1.05rem;line-height:1.75;">{summary}</div>')

# ------------------------------------------------------------------ insights by theme
section("When and how people book")
cards = []
a, b = r(lead, "lead_bucket", "0–7 days"), r(lead, "lead_bucket", "181–365 days")
if ok(a, b):
    cards.append(ins(f"{pct(a)} → {pct(b)}", "Booking far ahead is the clearest risk signal",
                     f"Bookings made within a week cancel <b>{pct(a)}</b> of the time; those made 6 to 12 months ahead cancel <b>{pct(b)}</b>. Risk climbs with every step further out."))
a1, a2 = r(stay, "stay_bucket", "1 night"), r(stay, "stay_bucket", "8–14 nights")
if ok(a1, a2):
    res = r(stay_res, "stay_bucket", "8–14 nights")
    extra = f" At the resort the same long stays cancel only <b>{pct(res)}</b>." if pd.notna(res) else ""
    cards.append(ins(f"{pct(a1)} → {pct(a2)}", "Longer stays cancel more, mostly at the city hotel",
                     f"At the City Hotel, one-night stays cancel <b>{pct(a1)}</b> and 8 to 14 night stays <b>{pct(a2)}</b>.{extra}"))
if len(mon) >= 2:
    cards.append(ins(f"{mon.idxmax()[:3]} vs {mon.idxmin()[:3]}", "Cancellations have a season",
                     f"Cancellations peak in <b>{mon.idxmax()}</b> ({pct(mon.max())}) and are lowest in <b>{mon.idxmin()}</b> ({pct(mon.min())}). "
                     "The two hotels peak in different months, so each needs its own plan."))
if len(yrs) >= 2:
    cards.append(ins(f"{pct(yrs.iloc[0])} → {pct(yrs.iloc[-1])}", f"The rate has moved from {yrs.index[0]} to {yrs.index[-1]}",
                     "Compare years to see whether cancellations are a growing problem. " +
                     ("It has <b>risen</b>, so waiting will not fix it." if yrs.iloc[-1] > yrs.iloc[0] + 0.02 else "It is broadly <b>stable</b>, so it is a standing issue rather than a new one.")))
if cards:
    grid(cards)

section("Where cancellations come from")
cards = []
if len(seg) and seg["n"].sum():
    cards.append(ins(pct(top_share), f"{top_seg} supplies the most cancellations",
                     f"It brings <b>{pct(seg.iloc[0]['n'] / seg['n'].sum())}</b> of bookings but <b>{pct(top_share)}</b> of cancellations, with <b>{pct(seg.iloc[0]['c'] / seg.iloc[0]['n'])}</b> of its bookings cancelled."))
if len(pocket) >= 40 and n["canc"]:
    cards.append(ins(pct(pocket["is_canceled"].sum() / n["canc"]), "One pocket holds a big share of the problem",
                     f"Online agency bookings made more than 90 days ahead are only <b>{pct(len(pocket) / n['n'])}</b> of bookings yet <b>{pct(pocket['is_canceled'].sum() / n['canc'])}</b> of cancellations, and <b>{pct(pocket['is_canceled'].mean())}</b> of them cancel."))
if len(ag) >= 2 and n["canc"]:
    two = ag.head(2)
    names = " and ".join(two.index)
    cards.append(ins(pct(two["c"].sum() / n["canc"]), "Two agents account for a large share",
                     f"<b>{names}</b> together bring <b>{pct(two['n'].sum() / n['n'])}</b> of bookings and <b>{pct(two['c'].sum() / n['canc'])}</b> of cancellations. A conversation with each is worth having."))
c1, c2 = r(hot, "hotel", "City Hotel"), r(hot, "hotel", "Resort Hotel")
if ok(c1, c2):
    cards.append(ins(f"{pct(c1)} vs {pct(c2)}", "The two hotels behave differently",
                     f"City Hotel cancels <b>{pct(c1)}</b> and Resort Hotel <b>{pct(c2)}</b>. Their seasonal and lead-time curves differ too, so policies should be set per hotel."))
if cards:
    grid(cards)

section("Who sticks and who doesn’t")
cards = []
q0, q3 = r(req, "requests_grp", "0"), r(req, "requests_grp", "3")
if ok(q0, q3):
    cards.append(ins(f"{pct(q0)} → {pct(q3)}", "Guests who make requests tend to show up",
                     f"Bookings with no special requests cancel <b>{pct(q0)}</b>; with three requests, <b>{pct(q3)}</b>. A request signals real intent."))
gn, gr = r(hist, "guest_history", "New guest"), r(hist, "guest_history", "Returning guest")
if ok(gn, gr):
    cards.append(ins(f"{pct(gn)} vs {pct(gr)}", "Returning guests are far more reliable",
                     f"New guests cancel <b>{pct(gn)}</b> of the time, returning guests only <b>{pct(gr)}</b>. Loyalty pays twice."))
p1 = r(prev, "prev_cancel_grp", "One")
if ok(p1):
    cards.append(ins(pct(p1), "A past cancellation predicts the next one",
                     f"Guests who have cancelled once before cancel again <b>{pct(p1)}</b> of the time, though this group is small."))
lo, hi = r(adr, "adr_bucket", "Up to 50"), r(adr, "adr_bucket", "Over 200")
if ok(lo, hi):
    cards.append(ins(f"{pct(lo)} → {pct(hi)}", "The pricier the room, the likelier the cancellation",
                     f"Bookings at up to {CURRENCY}50 a night cancel <b>{pct(lo)}</b>, those above {CURRENCY}200 cancel <b>{pct(hi)}</b>, so the loss per cancellation is also larger."))
if cards:
    grid(cards)

# ------------------------------------------------------------------ treemap
section("Seeing the concentration")
g = d.groupby(["hotel", "market_segment"]).agg(n=("is_canceled", "size"), c=("is_canceled", "sum")).reset_index()
g = g[g["c"] > 0]
if len(g):
    hotels = g.groupby("hotel").agg(n=("n", "sum"), c=("c", "sum")).reset_index()
    ids = list(hotels["hotel"]) + [f"{h}|{s}" for h, s in zip(g["hotel"], g["market_segment"])]
    labels = list(hotels["hotel"]) + list(g["market_segment"])
    parents = [""] * len(hotels) + list(g["hotel"])
    values = list(hotels["c"]) + list(g["c"])
    rates = list(hotels["c"] / hotels["n"]) + list(g["c"] / g["n"])
    fig = go.Figure(go.Treemap(
        ids=ids, labels=labels, parents=parents, values=values, branchvalues="total",
        marker=dict(colors=rates, colorscale=HEAT, cmin=0.1, cmax=0.45, line=dict(color="#fff", width=2),
                    colorbar=dict(title="Cancelled", tickformat=".0%", thickness=12, outlinewidth=0)),
        customdata=np.stack([rates, [0] * len(ids)], axis=-1),
        texttemplate="<b>%{label}</b><br>%{value:,} cancelled<br>%{customdata[0]:.0%} rate",
        hovertemplate="%{label}<br>%{value:,} cancelled bookings<br>%{customdata[0]:.1%} of its bookings cancel<extra></extra>"))
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    chart_card("in_tree", "Where the cancelled bookings sit", fig, height=460, legend=False,
               hint="Box size is the number of cancelled bookings. Colour is the cancellation rate: the darker, the riskier.",
               takeaway="The biggest, darkest boxes are where effort pays off most: they are both numerous and likely to cancel.")

callout("<b>A word of caution.</b> These findings describe patterns in two hotels over three years. They show association, not cause, and they should be tested "
        "on a small scale (a pilot with a comparison group) before being rolled out across the business.", "")
page_footer()
