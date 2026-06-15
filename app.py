"""
Streamlit dashboard for IPL Cricket Analytics.
Provides interactive pages for overview metrics, batsman and bowler analysis,
and team/venue head-to-head statistics.
"""
import streamlit as st
import os
import pandas as pd
import numpy as np
import plotly.express as px

# Import project components
from src.data_loader import load_and_merge_raw_data
from src.preprocessing import preprocess_data
import src.analysis as analysis
import src.visualizations as viz
import src.constants as const

# Set page config
st.set_page_config(
    page_title="IPL Cricket Analytics Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for Premium Design
st.markdown("""
<style>
    /* Main container styling */
    .main {
        background-color: #f8fafc;
        font-family: 'Inter', sans-serif;
    }
    
    /* Premium Title styling */
    .dashboard-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #1e3a8a 0%, #0d9488 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .dashboard-subtitle {
        font-size: 1.1rem;
        color: #64748b;
        margin-bottom: 2rem;
    }
    
    /* KPI card styling */
    .kpi-card {
        background: white;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.05), 0 2px 4px -2px rgb(0 0 0 / 0.05);
        padding: 1.5rem;
        border-left: 5px solid #1e3a8a;
        text-align: left;
        transition: transform 0.2s;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
    }
    .kpi-label {
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748b;
        font-weight: 600;
        margin-bottom: 0.25rem;
    }
    .kpi-value {
        font-size: 2.25rem;
        font-weight: 800;
        color: #0f172a;
    }
    
    /* Stats box styling */
    .stats-box {
        background: white;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px 0 rgb(0 0 0 / 0.05);
    }

    /* PREMIUM SIDEBAR STYLING */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b0f19 0%, #111827 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
    }
    
    /* Custom style for radio label navigation */
    div[role="radiogroup"] {
        display: flex !important;
        flex-direction: column !important;
        gap: 0.6rem !important;
        padding: 0.5rem 0 !important;
    }
    
    div[role="radiogroup"] label {
        background-color: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        border-radius: 10px !important;
        padding: 0.8rem 1rem !important;
        color: #94a3b8 !important;
        cursor: pointer !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
        display: flex !important;
        align-items: center !important;
        margin-bottom: 0px !important;
    }
    
    /* Hover state for nav cards */
    div[role="radiogroup"] label:hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        color: #ffffff !important;
        border-color: rgba(255, 255, 255, 0.15) !important;
        transform: translateX(4px) !important;
    }
    
    /* Selected/checked radio item card styling */
    div[role="radiogroup"] label:has(input[type="radio"]:checked) {
        background: linear-gradient(95deg, #1e3a8a 0%, #0d9488 100%) !important;
        color: #ffffff !important;
        border-color: transparent !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px rgba(13, 148, 136, 0.35) !important;
    }
    
    /* Hide the standard radio dots/circles */
    div[role="radiogroup"] label [data-testid="stRadioCircle"],
    div[role="radiogroup"] label span[data-baseweb="radio"],
    div[role="radiogroup"] label div[role="presentation"] {
        display: none !important;
    }
    
    /* Remove margins of the inner text */
    div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] p {
        margin: 0 !important;
        font-size: 0.95rem !important;
        font-family: 'Inter', sans-serif !important;
    }
    
    /* Selectbox styling in sidebar */
    section[data-testid="stSidebar"] div[data-testid="stSelectbox"] > label {
        color: #94a3b8 !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
        margin-top: 1.5rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    section[data-testid="stSidebar"] div[data-testid="stSelectbox"] div[role="combobox"] {
        background-color: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 8px !important;
        color: #f8fafc !important;
        padding: 0.25rem 0.5rem !important;
    }
    
    section[data-testid="stSidebar"] div[data-testid="stSelectbox"] div[role="combobox"]:hover {
        border-color: rgba(255, 255, 255, 0.2) !important;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to construct KPI cards
def kpi_card(label: str, value: str, border_color: str = "#1e3a8a"):
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color: {border_color};">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

# Cache data loading for performance
@st.cache_data
def get_cached_data():
    try:
        # Force cache refresh by adding a real print statement to change bytecode (v3)
        print("DEBUG: Force refreshing cached data v3...")
        matches_df, deliveries_df, merged_df = load_and_merge_raw_data(data_dir="data")
        matches_df, deliveries_df = preprocess_data(matches_df, deliveries_df)
        
        # Re-merge after preprocessing
        merged_df = pd.merge(
            deliveries_df, 
            matches_df, 
            left_on=const.DELIVERY_MATCH_ID, 
            right_on=const.MATCH_ID, 
            how="inner",
            suffixes=("", "_match")
        )
        return matches_df, deliveries_df, merged_df, None
    except Exception as e:
        return None, None, None, str(e)

# Load data
matches_df, deliveries_df, merged_df, error_msg = get_cached_data()

# ----------------- SIDEBAR FILTERS -----------------
st.sidebar.markdown("""
<div style="background: linear-gradient(135deg, #1e3a8a 0%, #0d9488 100%); padding: 1.5rem 1rem; border-radius: 12px; margin-bottom: 1.5rem; text-align: center; box-shadow: 0 4px 12px rgba(13, 148, 136, 0.25); border: 1px solid rgba(255, 255, 255, 0.1);">
    <div style="font-size: 2.5rem; margin-bottom: 0.5rem; animation: pulse 2s infinite;">🏏</div>
    <h2 style="color: white; margin: 0; font-size: 1.4rem; font-weight: 800; letter-spacing: 0.02em; font-family: 'Outfit', 'Inter', sans-serif;">IPL ANALYTICS</h2>
    <p style="color: rgba(255, 255, 255, 0.7); margin: 0.2rem 0 0 0; font-size: 0.8rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.1em;">Premium Stats Hub</p>
</div>
""", unsafe_allow_html=True)

if error_msg:
    st.sidebar.error("Data missing or load error!")
    st.title("IPL Cricket Analytics Dashboard 🏏")
    st.warning("⚠️ **Dataset Not Found**")
    st.markdown(f"""
    The application could not find the required files `matches.csv` and `deliveries.csv` in the `data/` directory.
    
    ### How to Setup the Data:
    1. Create a folder named `data` in the root of your project directory.
    2. Download the IPL Dataset from [Kaggle](https://www.kaggle.com/datasets/ramjidoolla/ipl-data-set).
    3. Place both `matches.csv` and `deliveries.csv` inside the `data/` folder.
    4. Refresh this dashboard.
    
    **Error details:** `{error_msg}`
    """)
    st.stop()

# 1. Page navigation
pages = ["Overview & Trends", "Batsman Analyzer", "Bowler Analyzer", "Team & Venue Stats"]
selected_page = st.sidebar.radio("Navigate to Page", pages)

# 2. Season filter
seasons_list = ["All Seasons"] + sorted(list(matches_df[const.SEASON].unique()), reverse=True)
selected_season = st.sidebar.selectbox("Select Season", seasons_list)

# Filter Dataframes based on season
if selected_season == "All Seasons":
    filtered_matches = matches_df
    filtered_deliveries = deliveries_df
    filtered_merged = merged_df
else:
    filtered_matches = matches_df[matches_df[const.SEASON] == selected_season]
    filtered_deliveries = merged_df[merged_df[const.SEASON] == selected_season]  # Deliveries filtered via merged season context
    filtered_merged = merged_df[merged_df[const.SEASON] == selected_season]

# ----------------- PAGE 1: OVERVIEW & TRENDS -----------------
if selected_page == "Overview & Trends":
    st.markdown('<div class="dashboard-title">IPL Cricket Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="dashboard-subtitle">Exploratory insights for <b>{selected_season}</b></div>', unsafe_allow_html=True)
    
    # Calculate KPIs
    total_matches = filtered_matches[const.MATCH_ID].nunique()
    total_runs = filtered_merged[const.TOTAL_RUNS_CALCULATED].sum()
    total_sixes = filtered_merged[const.IS_SIX].sum()
    
    # Find top winning team
    wins = filtered_matches[filtered_matches[const.WINNER] != "No Result"][const.WINNER].value_counts()
    top_team = wins.index[0] if len(wins) > 0 else "N/A"
    
    # KPI Grid layout
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_card("Total Matches", f"{total_matches:,}", "#1e3a8a")
    with col2:
        kpi_card("Total Runs Scored", f"{total_runs:,}", "#0d9488")
    with col3:
        kpi_card("Total Sixes", f"{total_sixes:,}", "#f59e0b")
    with col4:
        kpi_card("Top Team (Most Wins)", top_team, "#e11d48")
        
    st.markdown("---")
    
    # Season run trends
    st.subheader("Match and Run Trends Across Seasons")
    trends_df = analysis.get_season_trends(merged_df)  # Season-wide trends uses the overall dataset
    fig_trends = viz.plot_season_trends_line(trends_df)
    st.plotly_chart(fig_trends, use_container_width=True)
    
    # Top Players columns
    col_bats, col_bowl = st.columns(2)
    with col_bats:
        st.subheader("Top 10 Batsmen of the Season")
        top_batsmen = analysis.get_top_batsmen(filtered_merged, n=10)
        fig_batsmen = viz.plot_top_players(top_batsmen, "batsman")
        st.plotly_chart(fig_batsmen, use_container_width=True)
        
    with col_bowl:
        st.subheader("Top 10 Bowlers of the Season")
        top_bowlers = analysis.get_top_bowlers(filtered_merged, n=10)
        fig_bowlers = viz.plot_top_players(top_bowlers, "bowler")
        st.plotly_chart(fig_bowlers, use_container_width=True)

# ----------------- PAGE 2: BATSMAN ANALYZER -----------------
elif selected_page == "Batsman Analyzer":
    st.markdown('<div class="dashboard-title">Batsman Profile Analyzer</div>', unsafe_allow_html=True)
    st.markdown('<div class="dashboard-subtitle">Deep dive into individual batting careers and season-wise performance</div>', unsafe_allow_html=True)
    
    # Get all unique batsmen
    batsmen_list = sorted(list(merged_df[const.BATSMAN].unique()))
    
    # Pre-select a popular batsman (e.g. Virat Kohli) if available, otherwise first batsman
    default_index = batsmen_list.index("V Kohli") if "V Kohli" in batsmen_list else 0
    selected_batsman = st.selectbox("Search/Select Batsman", batsmen_list, index=default_index)
    
    # Calculate career stats
    career = analysis.get_batsman_career_summary(merged_df, selected_batsman)
    
    if not career:
        st.warning(f"No batting data found for player: {selected_batsman}")
    else:
        # Display Batsman Stats in columns
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            kpi_card("Innings", f"{career['innings']}", "#1e3a8a")
        with col2:
            kpi_card("Runs", f"{career['total_runs']}", "#0d9488")
        with col3:
            kpi_card("Strike Rate", f"{career['strike_rate']}", "#f59e0b")
        with col4:
            kpi_card("Average", f"{career['average']}", "#8b5cf6")
        with col5:
            kpi_card("Highest Score", f"{career['highest_score']}", "#e11d48")
            
        # Additional summary info
        st.markdown(f"""
        **Milestones**: 💯 **{career['hundreds']}** Hundreds | 🏑 **{career['fifties']}** Fifties | 
        💥 **{career['fours']}** Fours | 🚀 **{career['sixes']}** Sixes
        """)
        
        st.markdown("---")
        
        # Season-wise runs chart
        batsman_df = merged_df[merged_df[const.BATSMAN] == selected_batsman]
        season_runs = batsman_df.groupby(const.SEASON)[const.BATSMAN_RUNS].sum().reset_index()
        
        col_charts_left, col_charts_right = st.columns(2)
        with col_charts_left:
            fig_player_season = viz.plot_player_season_runs(season_runs, selected_batsman)
            st.plotly_chart(fig_player_season, use_container_width=True)
            
        with col_charts_right:
            # Phase-wise performance
            phase_runs = batsman_df.groupby(const.PHASE)[const.BATSMAN_RUNS].sum().reset_index()
            fig_player_phase = viz.plot_player_phase_performance(phase_runs, selected_batsman, "runs")
            st.plotly_chart(fig_player_phase, use_container_width=True)

# ----------------- PAGE 3: BOWLER ANALYZER -----------------
elif selected_page == "Bowler Analyzer":
    st.markdown('<div class="dashboard-title">Bowler Profile Analyzer</div>', unsafe_allow_html=True)
    st.markdown('<div class="dashboard-subtitle">Deep dive into individual bowling careers and phase-wise wicket trends</div>', unsafe_allow_html=True)
    
    # Get all unique bowlers
    bowlers_list = sorted(list(merged_df[const.BOWLER].unique()))
    
    # Pre-select a popular bowler (e.g. SL Malinga) if available, otherwise first bowler
    default_index = bowlers_list.index("SL Malinga") if "SL Malinga" in bowlers_list else 0
    selected_bowler = st.selectbox("Search/Select Bowler", bowlers_list, index=default_index)
    
    # Calculate career stats
    career = analysis.get_bowler_career_summary(merged_df, selected_bowler)
    
    if not career:
        st.warning(f"No bowling data found for bowler: {selected_bowler}")
    else:
        # Display Bowler Stats in columns
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            kpi_card("Wickets", f"{career['wickets']}", "#0d9488")
        with col2:
            kpi_card("Economy", f"{career['economy']}", "#1e3a8a")
        with col3:
            kpi_card("Average", f"{career['average']}", "#f59e0b")
        with col4:
            kpi_card("Strike Rate", f"{career['strike_rate']}", "#8b5cf6")
        with col5:
            kpi_card("Best Figure", career['best_figure'], "#e11d48")
            
        st.markdown(f"**Milestones**: 🔥 **{career['five_w']}** Five-Wicket Hauls | 🏏 Total Overs Bowled: **{career['overs']}**")
        
        st.markdown("---")
        
        # Wicket phase distribution
        bowler_df = merged_df[merged_df[const.BOWLER] == selected_bowler].copy()
        
        # Filter bowler wickets
        bowler_wickets = bowler_df[bowler_df[const.DISMISSAL_KIND].isin(const.BOWLER_WICKET_KINDS)].copy()
        bowler_wickets["wickets"] = 1
        
        col_charts_left, col_charts_right = st.columns(2)
        with col_charts_left:
            # Phase-wise wickets
            if not bowler_wickets.empty:
                phase_wickets = bowler_wickets.groupby(const.PHASE)["wickets"].sum().reset_index()
                fig_bowler_phase = viz.plot_player_phase_performance(phase_wickets, selected_bowler, "wickets")
                st.plotly_chart(fig_bowler_phase, use_container_width=True)
            else:
                st.info("No wickets taken to show phase-wise distribution.")
                
        with col_charts_right:
            # Season-wise wickets
            if not bowler_wickets.empty:
                season_wickets = bowler_wickets.groupby(const.SEASON)["wickets"].sum().reset_index()
                fig_season_w = px.bar(
                    season_wickets,
                    x=const.SEASON,
                    y="wickets",
                    title=f"Season-wise Wickets by {selected_bowler}",
                    labels={const.SEASON: "Season", "wickets": "Wickets"},
                    color_discrete_sequence=[COLOR_SECONDARY],
                    template=viz.PLOT_TEMPLATE
                )
                fig_season_w.update_layout(xaxis=dict(type="category"))
                st.plotly_chart(fig_season_w, use_container_width=True)
            else:
                st.info("No wickets taken to show season-wise wicket chart.")

# ----------------- PAGE 4: TEAM & VENUE STATS -----------------
elif selected_page == "Team & Venue Stats":
    st.markdown('<div class="dashboard-title">Team & Venue Performance Insights</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="dashboard-subtitle">Head-to-head match matrices, venue statistics, and toss impacts for <b>{selected_season}</b></div>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Head-to-Head Matrix", "Venue Run Distribution", "Toss Impact Details"])
    
    with tab1:
        st.subheader("Team Head-to-Head Win Counter")
        fig_h2h = viz.plot_team_h2h_matrix(filtered_matches)
        st.plotly_chart(fig_h2h, use_container_width=True)
        
    with tab2:
        st.subheader("Venue Winning Percentages (Bat First vs Chase)")
        venue_stats = analysis.get_venue_stats(filtered_matches)
        
        if not venue_stats.empty:
            fig_venues = viz.plot_venue_win_percentage(venue_stats, top_n=15)
            st.plotly_chart(fig_venues, use_container_width=True)
        else:
            st.info("No venue stats available for the selected filters.")
            
        st.subheader("Runs per Over across Match Phases")
        fig_phase = viz.plot_phase_runs_box(filtered_merged)
        st.plotly_chart(fig_phase, use_container_width=True)
        
    with tab3:
        st.subheader("Toss Analysis Summary")
        
        toss_impact = analysis.get_toss_decision_impact(filtered_matches)
        win_split = analysis.get_win_percentage_by_toss_decision(filtered_matches)
        
        col_toss_left, col_toss_right = st.columns(2)
        
        with col_toss_left:
            st.markdown(f"""
            #### Toss Decisions
            - **Bowl First Chosen**: {toss_impact['field_first_pct']}%
            - **Bat First Chosen**: {toss_impact['bat_first_pct']}%
            
            #### Toss Win Impact on Match
            - **Toss Winner Wins Match**: {toss_impact['toss_win_match_win_pct']}% of the time.
            - **Toss Winner Loses Match**: {100 - toss_impact['toss_win_match_win_pct']}% of the time.
            """)
            
            st.markdown("---")
            
            st.markdown(f"""
            #### General Match Outcome Analysis
            - **Matches won by defending target (Batting 1st)**: {win_split['batting_first_win_pct']}%
            - **Matches won by chasing target (Batting 2nd)**: {win_split['chasing_win_pct']}%
            """)
            
        with col_toss_right:
            fig_toss = viz.plot_toss_decision_pie(filtered_matches)
            st.plotly_chart(fig_toss, use_container_width=True)
