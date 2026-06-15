"""
Module containing reusable plotting functions for IPL analytics.
Uses Plotly to generate premium, interactive visualizations.
"""
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, Any
import src.constants as const

# Premium color palette definitions
COLOR_PRIMARY = "#1e3a8a"     # Dark Blue
COLOR_SECONDARY = "#0d9488"   # Teal
COLOR_ACCENT = "#f59e0b"      # Amber
COLOR_MUTED = "#64748b"       # Slate Grey
COLOR_LIGHT = "#f8fafc"       # Soft White
COLOR_DARK = "#0f172a"        # Charcoal Dark

# Sequence colors for multi-class charts
COLOR_SEQUENCE = [
    "#1e3a8a",  # Deep Blue
    "#0d9488",  # Teal
    "#f59e0b",  # Amber
    "#e11d48",  # Rose Red
    "#8b5cf6",  # Violet
    "#06b6d4",  # Cyan
    "#10b981",  # Emerald
    "#f43f5e"   # Pink
]

PLOT_TEMPLATE = "plotly_white"

def plot_top_players(df: pd.DataFrame, player_type: str = "batsman") -> go.Figure:
    """
    Plots a bar chart of top batsmen (runs) or top bowlers (wickets).

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame from get_top_batsmen or get_top_bowlers.
    player_type : str, default 'batsman'
        Either 'batsman' or 'bowler'.

    Returns:
    --------
    go.Figure
        Plotly Figure object.
    """
    if player_type == "batsman":
        x_col = const.BATSMAN
        y_col = "total_runs"
        title = "Top 10 Run Scorers (All Time)"
        labels = {const.BATSMAN: "Batsman", "total_runs": "Runs"}
        hover_data = ["balls_faced", "strike_rate"]
        color = COLOR_PRIMARY
    else:
        x_col = const.BOWLER
        y_col = "wickets"
        title = "Top 10 Wicket Takers (All Time)"
        labels = {const.BOWLER: "Bowler", "wickets": "Wickets"}
        hover_data = []
        color = COLOR_SECONDARY
        
    fig = px.bar(
        df,
        x=x_col,
        y=y_col,
        title=title,
        labels=labels,
        hover_data=hover_data,
        color_discrete_sequence=[color],
        template=PLOT_TEMPLATE
    )
    
    fig.update_layout(
        title_font=dict(size=18, color=COLOR_DARK),
        xaxis=dict(title=labels[x_col], tickangle=-30),
        yaxis=dict(title=labels[y_col]),
        margin=dict(l=40, r=40, t=60, b=40),
        hoverlabel=dict(bgcolor="white", font_size=12)
    )
    
    return fig

def plot_season_trends_line(trends_df: pd.DataFrame) -> go.Figure:
    """
    Plots season-wise trends for matches played and runs scored.
    Uses a dual-axis line/bar chart for visual richness.

    Parameters:
    -----------
    trends_df : pd.DataFrame
        DataFrame from get_season_trends.

    Returns:
    --------
    go.Figure
        Plotly Figure object.
    """
    fig = go.Figure()
    
    # 1. Bar for match count (left axis)
    fig.add_trace(
        go.Bar(
            x=trends_df[const.SEASON],
            y=trends_df["match_count"],
            name="Matches Played",
            marker_color=COLOR_MUTED,
            opacity=0.4,
            yaxis="y1"
        )
    )
    
    # 2. Line for total runs (right axis)
    fig.add_trace(
        go.Scatter(
            x=trends_df[const.SEASON],
            y=trends_df["total_runs"],
            name="Total Runs Scored",
            line=dict(color=COLOR_PRIMARY, width=3),
            mode="lines+markers",
            yaxis="y2"
        )
    )
    
    fig.update_layout(
        title="Season-wise Match Count and Run Trends",
        title_font=dict(size=18, color=COLOR_DARK),
        template=PLOT_TEMPLATE,
        xaxis=dict(title="Season", type="category"),
        yaxis=dict(
            title=dict(text="Matches Played", font=dict(color=COLOR_MUTED)),
            tickfont=dict(color=COLOR_MUTED)
        ),
        yaxis2=dict(
            title=dict(text="Total Runs Scored", font=dict(color=COLOR_PRIMARY)),
            tickfont=dict(color=COLOR_PRIMARY),
            overlaying="y",
            side="right"
        ),
        legend=dict(x=0.01, y=0.99, bgcolor="rgba(255,255,255,0.7)"),
        margin=dict(l=40, r=40, t=60, b=40)
    )
    
    return fig

def plot_toss_decision_pie(matches_df: pd.DataFrame) -> go.Figure:
    """
    Plots a pie chart showing the distribution of toss decisions (Bat vs Field).

    Parameters:
    -----------
    matches_df : pd.DataFrame
        Matches DataFrame.

    Returns:
    --------
    go.Figure
        Plotly Figure object.
    """
    # Exclude No Result
    df = matches_df[matches_df[const.WINNER] != "No Result"].copy()
    
    decision_counts = df[const.TOSS_DECISION].value_counts().reset_index()
    decision_counts.columns = ["Decision", "Count"]
    
    # Capitalize for labels
    decision_counts["Decision"] = decision_counts["Decision"].map({"bat": "Bat First", "field": "Bowl/Field First"})
    
    fig = px.pie(
        decision_counts,
        names="Decision",
        values="Count",
        title="Toss Decisions Split",
        color_discrete_sequence=[COLOR_PRIMARY, COLOR_SECONDARY],
        template=PLOT_TEMPLATE,
        hole=0.4
    )
    
    fig.update_traces(
        textinfo="percent+label",
        marker=dict(line=dict(color="white", width=2))
    )
    
    fig.update_layout(
        title_font=dict(size=18, color=COLOR_DARK),
        legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5),
        margin=dict(l=40, r=40, t=60, b=40)
    )
    
    return fig

def plot_team_h2h_matrix(matches_df: pd.DataFrame) -> go.Figure:
    """
    Plots a Heatmap showing the Head-to-Head win matrix between teams.

    Parameters:
    -----------
    matches_df : pd.DataFrame
        Matches DataFrame.

    Returns:
    --------
    go.Figure
        Plotly Figure object.
    """
    # Exclude No Result matches
    df = matches_df[matches_df[const.WINNER] != "No Result"].copy()
    
    teams = sorted(list(set(df[const.TEAM1].unique()).union(set(df[const.TEAM2].unique()))))
    
    # Create empty matrix
    h2h = pd.DataFrame(0, index=teams, columns=teams)
    
    # Count wins
    for _, match in df.iterrows():
        winner = match[const.WINNER]
        t1 = match[const.TEAM1]
        t2 = match[const.TEAM2]
        
        # Check that winner matches one of the teams
        loser = t2 if winner == t1 else t1
        if winner in teams and loser in teams:
            h2h.at[winner, loser] += 1
            
    # Mask diagonals (cannot play against self)
    h2h_masked = h2h.astype(float)
    for team in teams:
        h2h_masked.at[team, team] = np.nan
        
    fig = go.Figure(
        data=go.Heatmap(
            z=h2h_masked.values,
            x=h2h.columns,
            y=h2h.index,
            colorscale="Viridis",
            hoverongaps=False,
            colorbar=dict(title="Wins")
        )
    )
    
    fig.update_layout(
        title="Team Head-to-Head Win Matrix",
        title_font=dict(size=18, color=COLOR_DARK),
        xaxis=dict(title="Opponent Team (Loser)", tickangle=-45),
        yaxis=dict(title="Winning Team"),
        template=PLOT_TEMPLATE,
        width=800,
        height=800,
        margin=dict(l=150, r=40, t=80, b=150)
    )
    
    return fig

def plot_phase_runs_box(merged_df: pd.DataFrame) -> go.Figure:
    """
    Plots a box plot showing the distribution of runs scored per over
    across the three match phases (Powerplay, Middle, Death).

    Parameters:
    -----------
    merged_df : pd.DataFrame
        Merged matches and deliveries DataFrame.

    Returns:
    --------
    go.Figure
        Plotly Figure object.
    """
    # Calculate runs in each individual over of each inning in each match
    # Group by match_id, inning, over, phase, and sum total_runs
    over_runs = merged_df.groupby(
        [const.DELIVERY_MATCH_ID, const.INNING, const.OVER, const.PHASE]
    )[const.TOTAL_RUNS_CALCULATED].sum().reset_index()
    
    fig = px.box(
        over_runs,
        x=const.PHASE,
        y=const.TOTAL_RUNS_CALCULATED,
        title="Runs Scored per Over by Match Phase",
        labels={const.PHASE: "Match Phase", const.TOTAL_RUNS_CALCULATED: "Runs in an Over"},
        color=const.PHASE,
        color_discrete_map={
            const.PHASE_POWERPLAY: COLOR_PRIMARY,
            const.PHASE_MIDDLE: COLOR_SECONDARY,
            const.PHASE_DEATH: COLOR_ACCENT
        },
        category_orders={
            const.PHASE: [const.PHASE_POWERPLAY, const.PHASE_MIDDLE, const.PHASE_DEATH]
        },
        template=PLOT_TEMPLATE
    )
    
    fig.update_layout(
        title_font=dict(size=18, color=COLOR_DARK),
        xaxis=dict(title="Match Phase"),
        yaxis=dict(title="Runs Per Over"),
        showlegend=False,
        margin=dict(l=40, r=40, t=60, b=40)
    )
    
    return fig

def plot_venue_win_percentage(venue_df: pd.DataFrame, top_n: int = 15) -> go.Figure:
    """
    Plots a stacked horizontal bar chart showing win percentages for batting first vs chasing
    at the top N venues.

    Parameters:
    -----------
    venue_df : pd.DataFrame
        DataFrame from get_venue_stats.
    top_n : int, default 15
        Number of top venues to plot based on match count.

    Returns:
    --------
    go.Figure
        Plotly Figure object.
    """
    # Get top N venues by match count
    top_venues = venue_df.nlargest(top_n, "total_matches").copy()
    
    # Calculate percentage chasing wins
    top_venues["chase_win_pct"] = 100 - top_venues["bat_first_win_pct"]
    
    # Sort by total matches for better display
    top_venues = top_venues.sort_values(by="total_matches", ascending=True)
    
    fig = go.Figure()
    
    fig.add_trace(
        go.Bar(
            y=top_venues[const.VENUE],
            x=top_venues["bat_first_win_pct"],
            name="Batting First Win %",
            orientation="h",
            marker=dict(color=COLOR_PRIMARY)
        )
    )
    
    fig.add_trace(
        go.Bar(
            y=top_venues[const.VENUE],
            x=top_venues["chase_win_pct"],
            name="Chasing Win %",
            orientation="h",
            marker=dict(color=COLOR_SECONDARY)
        )
    )
    
    fig.update_layout(
        title=f"Win % split (Batting First vs Chasing) - Top {top_n} Venues",
        title_font=dict(size=18, color=COLOR_DARK),
        barmode="stack",
        xaxis=dict(title="Win Percentage (%)", range=[0, 100]),
        yaxis=dict(title="Venue"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
        template=PLOT_TEMPLATE,
        height=600,
        margin=dict(l=200, r=40, t=60, b=80)
    )
    
    return fig

def plot_player_season_runs(season_runs_df: pd.DataFrame, player_name: str) -> go.Figure:
    """
    Plots a bar chart showing the runs scored by a batsman across seasons.
    """
    fig = px.bar(
        season_runs_df,
        x=const.SEASON,
        y=const.BATSMAN_RUNS,
        title=f"Season-wise Runs Scored by {player_name}",
        labels={const.SEASON: "Season", const.BATSMAN_RUNS: "Runs"},
        color_discrete_sequence=[COLOR_PRIMARY],
        template=PLOT_TEMPLATE
    )
    
    fig.update_layout(
        title_font=dict(size=18, color=COLOR_DARK),
        xaxis=dict(title="Season", type="category"),
        yaxis=dict(title="Runs"),
        margin=dict(l=40, r=40, t=60, b=40)
    )
    
    return fig

def plot_player_phase_performance(phase_df: pd.DataFrame, player_name: str, metric: str = "runs") -> go.Figure:
    """
    Plots a pie chart of a player's performance split by phase.
    metric can be 'runs' (for batsman) or 'wickets' (for bowler).
    """
    if metric == "runs":
        values_col = const.BATSMAN_RUNS
        title = f"{player_name}'s Career Runs by Match Phase"
        hole = 0.4
    else:
        values_col = "wickets"
        title = f"{player_name}'s Career Wickets by Match Phase"
        hole = 0.4
        
    fig = px.pie(
        phase_df,
        names=const.PHASE,
        values=values_col,
        title=title,
        color=const.PHASE,
        color_discrete_map={
            const.PHASE_POWERPLAY: COLOR_PRIMARY,
            const.PHASE_MIDDLE: COLOR_SECONDARY,
            const.PHASE_DEATH: COLOR_ACCENT
        },
        template=PLOT_TEMPLATE,
        hole=hole
    )
    
    fig.update_traces(textinfo="percent+label")
    fig.update_layout(
        title_font=dict(size=16, color=COLOR_DARK),
        margin=dict(l=30, r=30, t=60, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5)
    )
    
    return fig
