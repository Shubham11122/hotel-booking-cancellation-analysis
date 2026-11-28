# 🏨 Hotel Business Intelligence Dashboard
 
### Investigating booking & cancellation behaviour across 86,000+ hotel reservations (2017–2019)
 
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://YOUR-STREAMLIT-APP-URL.streamlit.app)
![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75?logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white)
 
> **🔗 Live dashboard:** [https://YOUR-STREAMLIT-APP-URL.streamlit.app]([https://YOUR-STREAMLIT-APP-URL.streamlit.app](https://hotel-booking-cancellation-analysis-2dyrpaxxn4ucuas3sxazct.streamlit.app/))
 
An end-to-end data visualization project that acts as a data analyst for a hotel company. It cleans a large real-world booking dataset, explores **what drives guests to book and what drives them to cancel**, and packages the findings into an interactive, dark-themed Streamlit dashboard with business recommendations a non-technical hotel manager can act on.
 
---
 
## 📑 Table of Contents
 
1. [Project Overview](#-project-overview)
2. [Business Questions](#-business-questions)
3. [Dataset](#-dataset)
4. [Data Preprocessing](#-data-preprocessing)
5. [Dashboard Features](#-dashboard-features)
6. [Key Findings (with Visuals)](#-key-findings-with-visuals)
7. [Business Recommendations](#-business-recommendations)
8. [Tech Stack](#-tech-stack)
9. [Project Structure](#-project-structure)
10. [Run Locally](#-run-locally)
11. [Design: "Midnight Concierge" Theme](#-design-midnight-concierge-theme)
12. [Limitations & Future Improvements](#-limitations--future-improvements)
13. [Author](#-author)
---
 
## 📌 Project Overview
 
Hotels lose revenue every time a confirmed booking is cancelled, because rooms that could have been resold sit empty. Understanding **who books, when they book, and who is likely to cancel** helps a hotel make better decisions on pricing, overbooking, deposits, cancellation terms, and marketing spend.
 
**Objective:** produce a clear, evidence-backed analysis of booking and cancellation behaviour and turn it into practical recommendations, delivered as both an exploratory notebook and a live interactive dashboard.
 
**Main deliverable:** an interactive Streamlit dashboard where every insight is tied to a chart, and every recommendation follows directly from what the data shows.
 
---
 
## ❓ Business Questions
 
The project is built around three questions:
 
| # | Question | Where to find it |
|---|----------|------------------|
| 1 | **Which hotel type do customers book most often, and when?** | Tab 1: Hotel Type & Seasonality |
| 2 | **Does the length of stay affect the cancellation rate?** | Tab 2: Stay Duration Impact |
| 3 | **Does lead time (gap between booking and arrival) affect the cancellation rate?** | Tab 3: Lead Time Impact |
 
A fourth tab, **Summary & Recommendations**, brings the three analyses together into actions.
 
---
 
## 📦 Dataset
 
| Property | Detail |
|----------|--------|
| **Source** | Hotel bookings dataset (City Hotel & Resort Hotel) |
| **Period** | Arrivals from 2017 to 2019 |
| **Raw size** | ~119K rows × 29 columns |
| **After cleaning** | ~86K bookings (`hotel_data_clean.csv`) |
| **Hotel types** | City Hotel, Resort Hotel |
 
**Columns most relevant to the analysis**
 
| Column | Meaning |
|--------|---------|
| `hotel` | City Hotel or Resort Hotel |
| `is_canceled` | 1 if the booking was cancelled, 0 otherwise |
| `lead_time` | Days between booking date and arrival date |
| `arrival_date_year` / `arrival_date_month` | When the guest was due to arrive |
| `stays_in_weekend_nights` + `stays_in_weekdays_nights` | Combined into `total_stay_nights` |
| `adr` | Average daily rate (price per night, €) |
| `market_segment` | Booking channel (Online TA, Offline TA/TO, Direct, Groups, Corporate, etc.) |
| `customer_type` | Type of customer |
| `city` | Guest city |
 
---
 
## 🧹 Data Preprocessing
 
Before any chart was drawn, the raw data was assessed and cleaned in the notebook. The cleaning stage covers:
 
- **Missing values**: columns such as `company`, `agent`, `children`, and `city` were checked and filled or handled with an explicit, justified placeholder rather than silently dropped.
- **Duplicates**: duplicate rows were identified and removed.
- **Inconsistent / unclear values**: ambiguous entries such as `Undefined` were re-categorised or grouped sensibly.
- **Anomalies**: negative or extreme `adr` values and bookings recording zero guests were reviewed and handled.
**Feature engineering inside the app** (`load_data()` in `app.py`):
 
- `total_stay_nights` = weekend nights + weekday nights
- `status_label` = "Canceled" / "Checked Out"
- **Lead-time buckets**: `0-7`, `8-30`, `31-90`, `91-180`, `181-365`, `365+` days
- **Stay-length buckets**: `1 night`, `2 nights`, `3 nights`, `4-5 nights`, `6-7 nights`, `8-14 nights`, `15+ nights`
- Months converted to an **ordered categorical** so charts run January → December
---
 
## ✨ Dashboard Features
 
- **4 analysis tabs**: one per business question plus an executive summary.
- **Interactive sidebar filters**: filter by **hotel type** and **arrival year**.
- **Live KPI cards**: Total Bookings, Cancellation Rate, Avg. Lead Time, Avg. Stay Length, Avg. Daily Rate. They update with the filters.
- **Interactive Plotly charts**: hover tooltips, legends, and consistent colour coding (City Hotel = teal, Resort Hotel = gold).
- **Auto-generated insight boxes**: key numbers in the commentary are computed from the data, not hard-coded.
- **"Why this happens" and "What to do" panels** beside each analysis.
- **Recommendation cards** and a highlighted **highest-impact recommendation**.
- **Raw data explorer**: expandable table of the filtered data.
- **Custom dark UI** with Google Fonts (Fraunces + Inter), gradient hero banner, and hover-animated cards.
---
 
## 📊 Key Findings (with Visuals)
 
> The charts below come from the exploratory analysis notebook (Matplotlib / Seaborn). The live dashboard presents the same story with interactive Plotly versions.
 
### 1. Overall booking outcome
 
Of **86,129 bookings**, **62,393 (72.4%)** were honoured and **23,736 (27.6%)** were cancelled. Roughly **more than one in four bookings never turns into a stay**, which is a large pool of lost or uncertain revenue.
 
![Overall booking cancellation distribution](images/01_overall_cancellation.png)
 
---
 
### 2. Which hotel type is booked most often?
 
**City Hotel is booked far more often than Resort Hotel**, at roughly **61% vs 39%** of bookings (about 3:2). City Hotel also **cancels more often**: roughly 30% of its bookings are cancelled, against roughly 23% at Resort Hotel.
 
![Booking status by hotel type](images/05_status_by_hotel.png)
 
---
 
### 3. Seasonality: when do guests arrive?
 
Both hotels follow the same shape. Bookings are **lowest from January to March** (March is the quietest month for both hotels), climb through spring and summer, and **peak in September and October**, with October the busiest month for both (City Hotel ≈ 6,500 bookings, Resort Hotel ≈ 4,650). Volume then drops sharply in November. City Hotel keeps a higher baseline all year, which is consistent with steadier business and corporate travel.
 
![Monthly booking volume by hotel type](images/02_monthly_bookings.png)
 
---
 
### 4. Seasonality of cancellations
 
Cancellation rates are **not flat across the year**, and the two hotels behave differently:
 
- **City Hotel** stays high all year (roughly 25–34%), peaking in **June** (~34%).
- **Resort Hotel** is far more seasonal: it is lowest in **March** (~14%) and climbs steadily to ~**32% in October**, where it almost **meets the City Hotel rate**.
So the busiest months are also among the most cancellation-prone, which is exactly when empty rooms hurt most.
 
![Monthly cancellation rate by hotel type](images/03_monthly_cancellation_rate.png)
 
---
 
### 5. Where do bookings come from?
 
**Online Travel Agents (Online TA) dominate**, generating **51,393 bookings (~60%)**, followed by Offline TA/TO (13,492) and Direct (11,740). Groups, Corporate, Complementary, and Aviation are small by comparison.
 
![Booking distribution by market segment](images/04_market_segment_distribution.png)
 
---
 
### 6. Which channels cancel the most?
 
Booking channel is one of the strongest cancellation signals:
 
- **Online TA** cancels the most among large segments (**~36% City / ~34% Resort**).
- **Groups at City Hotel** are also high (**~36%**), nearly double the Resort rate (~19%).
- **Corporate (~12%), Direct (~13–16%), and Offline TA/TO (~12–18%)** are far more reliable.
- *Note:* the `Undefined` segment shows 100% but contains only **2 bookings**, so it is statistical noise, not a finding.
Because Online TA is both the **largest channel and the most cancellation-prone**, it is the single biggest source of cancellation risk.
 
![Cancellation rate by hotel type and market segment](images/06_cancellation_by_segment.png)
 
---
 
### 7. Does length of stay affect cancellation?
 
**Yes, and the effect is clearly positive.** Longer stays are cancelled more often.
 
- **City Hotel**: cancellation climbs from ~6% for same-day stays to ~30% at 2–3 nights, ~45% at around 8 nights, and **above 55–65% for stays of 10–16 nights**.
- **Resort Hotel**: rises much more gently and stays mostly in the **20–35%** range for stays up to about 16 nights.
- Beyond ~17 nights the lines become erratic and hit 0% or 100%. This is **small-sample noise** (very few bookings that long), which is why the dashboard groups stays into buckets and caps the main view at 14 nights.
![Cancellation rate by stay duration and hotel type](images/07_cancellation_by_stay_duration.png)
 
---
 
### 8. Does lead time affect cancellation?
 
Explored in **Tab 3** of the live dashboard using lead-time buckets and a day-level trend line. The pattern: **cancellation risk is lowest for last-minute bookings (0–7 days) and rises steadily as the booking is made further ahead**, with City Hotel rising more sharply than Resort Hotel. The dashboard computes the lowest and highest buckets live from the data.
 
👉 **[Open the live dashboard](https://YOUR-STREAMLIT-APP-URL.streamlit.app)** to explore this interactively.
 
---
 
## 💡 Business Recommendations
 
| Priority | Recommendation | Evidence |
|----------|----------------|----------|
| **1** | **Tier cancellation policy by lead time and stay length**: refundable deposits on bookings made 90+ days out, stricter or partially non-refundable terms for 6+ night stays | Cancellation rises steadily with both lead time and stay length, most sharply at City Hotel |
| **2** | **Actively manage far-out bookings**: automated reminders (e.g., 30 / 14 / 3 days before arrival) and free *rescheduling* instead of cancellation | Long-lead bookings are the largest, most controllable source of lost revenue |
| **3** | **Reduce dependence on Online TA risk**: tighter terms or incentives to book direct, since Online TA is ~60% of volume and cancels at ~35% | Segment charts (6 and 4) |
| **4** | **Grow Resort Hotel and smooth seasonality**: target shoulder months, build corporate/MICE packages, and use dynamic pricing in the September–October peak | Monthly volume and cancellation charts (2 and 3) |
| **5** | **Plan the two hotels separately**: staffing, inventory, and overbooking should follow each hotel's own curve, not a blended forecast | City and Resort behave differently on every chart |
 
**Highest-impact recommendation:** the **lead-time deposit + reminder policy**. It targets the biggest and most controllable driver of lost revenue, affects both hotel types, and is low-friction for genuine guests while filtering out low-commitment reservations.
 
---
 
## 🛠 Tech Stack
 
| Layer | Tools |
|-------|-------|
| **Language** | Python 3 |
| **Data analysis** | Pandas, NumPy |
| **Exploration charts** | Matplotlib, Seaborn (Jupyter Notebook) |
| **Dashboard & interactive charts** | Streamlit, Plotly (Express + Graph Objects) |
| **Styling** | Custom CSS injected through Streamlit, Google Fonts |
| **Deployment** | Streamlit Community Cloud |
 
---
 
## 📂 Project Structure
 
```
hotel-business-analysis/
│
├── app.py                      # Streamlit dashboard (UI, filters, charts, insights)
├── hotel_data_clean.csv        # Cleaned booking dataset used by the app
├── requirements.txt            # Python dependencies
├── notebook.ipynb              # Cleaning + exploratory analysis (rename to match your file)
├── README.md
│
└── images/                     # Charts used in this README
    ├── 01_overall_cancellation.png
    ├── 02_monthly_bookings.png
    ├── 03_monthly_cancellation_rate.png
    ├── 04_market_segment_distribution.png
    ├── 05_status_by_hotel.png
    ├── 06_cancellation_by_segment.png
    └── 07_cancellation_by_stay_duration.png
```
 
---
 
## 🚀 Run Locally
 
**1. Clone the repository**
 
```bash
git clone https://github.com/Shubham11122/YOUR-REPO-NAME.git
cd YOUR-REPO-NAME
```
 
**2. (Optional) Create a virtual environment**
 
```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```
 
**3. Install dependencies**
 
```bash
pip install -r requirements.txt
```
 
Minimum `requirements.txt`:
 
```
streamlit
pandas
numpy
plotly
```
 
**4. Launch the dashboard**
 
```bash
streamlit run app.py
```
 
The app opens at `http://localhost:8501`. Make sure `hotel_data_clean.csv` sits in the same folder as `app.py`.
 
---
 
## 🎨 Design: "Midnight Concierge" Theme
 
The dashboard uses a custom dark, luxury-hotel-inspired theme instead of Streamlit's default look:
 
- **Palette**: deep midnight backgrounds, **gold** (`#d4af6a`) accents, **teal** (`#5cc8b8`) highlights, **rose** (`#e08a8a`) for negative signals.
- **Typography**: *Fraunces* serif for headings and *Inter* for body text.
- **Components**: gradient hero banner, KPI cards with hover lift, pill-style section tags, gold-bordered insight boxes, teal-bordered recommendation cards.
- **Consistent encoding**: City Hotel is always teal and Resort Hotel always gold, across every chart.
---
 
## ⚠️ Limitations & Future Improvements
 
**Limitations**
 
- Findings show **correlation, not causation**. For example, longer stays cancelling more may partly reflect that they are booked further in advance.
- Very long stays (17+ nights) and rare segments (e.g., `Undefined`) have too few bookings for reliable rates.
- The dataset covers only two hotels and three years of arrivals, so results may not generalise to other properties or markets.
**Future improvements**
 
- 🤖 Add a **cancellation prediction model** (e.g., Random Forest / Logistic Regression) with feature importance.
- 💰 Add **revenue-at-risk** estimates by combining cancellation rate with ADR.
- 🌍 Add geographic analysis by guest country.
- 📅 Add a market-segment filter and date-range slider to the sidebar.
- 📥 Add a CSV download button for filtered data.
---
 
## 👤 Author
 
**Shubham**
Aspiring Data Analyst · Power BI Developer
 
[![GitHub](https://img.shields.io/badge/GitHub-Shubham11122-181717?logo=github)](https://github.com/Shubham11122)
 
⭐ If you found this project useful, consider starring the repo.
 
---
 
<sub>Built as a Data Visualization project investigating hotel booking and cancellation behaviour.</sub>
