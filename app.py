"""
Hotel Booking Cancellation Analysis: multi-page Streamlit dashboard.

Run locally:   streamlit run app.py

Project layout
    app.py                     this file: page setup and navigation
    utils.py                   theme, data loading, header filters, chart helpers
    views/                     one file per page
    hotel_data_clean.csv       cleaned dataset
    .streamlit/config.toml     light theme
    requirements.txt
"""

import streamlit as st

from utils import PROJECT_NAME, inject_css

st.set_page_config(
    page_title=PROJECT_NAME,
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_css()

if st.get_option("theme.base") != "light":
    st.warning("For the intended look, add `.streamlit/config.toml` with a light theme (see the README), then restart the app.")

PAGES = {
    "Project": [
        st.Page("views/overview.py", title="Project overview", icon=":material/home:", default=True, url_path="overview"),
        st.Page("views/data_cleaning.py", title="Data cleaning", icon=":material/cleaning_services:", url_path="data-cleaning"),
    ],
    "Explore": [
        st.Page("views/eda.py", title="EDA", icon=":material/query_stats:", url_path="eda"),
        st.Page("views/cancellation_analysis.py", title="Cancellation analysis", icon=":material/event_busy:", url_path="cancellation-analysis"),
        st.Page("views/cancellation_reasons.py", title="Cancellation reasons", icon=":material/psychology_alt:", url_path="cancellation-reasons"),
    ],
    "Act": [
        st.Page("views/insights.py", title="Insights", icon=":material/lightbulb:", url_path="insights"),
        st.Page("views/recommendations.py", title="Recommendations", icon=":material/task_alt:", url_path="recommendations"),
    ],
    "Data": [
        st.Page("views/data_explorer.py", title="Data explorer", icon=":material/table_view:", url_path="data-explorer"),
    ],
}

try:
    nav = st.navigation(PAGES, position="top")
except TypeError:  # older Streamlit without top navigation: fall back to the sidebar
    nav = st.navigation(PAGES)
nav.run()
