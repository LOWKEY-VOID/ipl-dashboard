"""
Module containing analysis functions to compute IPL statistics.
Includes player stats, team performance, venue metrics, and match phase analysis.
"""
import pandas as pd
import numpy as np
from typing import Dict, Any
import src.constants as const

def get_season_trends(merged_df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes season-wise match count, total runs, and average runs per match.

    Parameters:
    -----------
    merged_df : pd.DataFrame
        Merged matches and deliveries DataFrame.

    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: [season, match_count, total_runs, avg_runs_per_match]
    """
    # Group by season
    # Note: deliveries has match_id. Group by season, count unique match IDs, sum total runs.
    trends = merged_df.groupby(const.SEASON).agg(
        match_count=(const.DELIVERY_MATCH_ID, "nunique"),
        total_runs=(const.TOTAL_RUNS_CALCULATED, "sum")
    ).reset_index()
    
    # Calculate average runs per match
    trends["avg_runs_per_match"] = np.round(trends["total_runs"] / trends["match_count"], 2)
    return trends

def get_top_batsmen(merged_df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """
    Returns the top n run-scorers of all time, with balls faced and strike rate.

    Parameters:
    -----------
    merged_df : pd.DataFrame
        Merged matches and deliveries DataFrame.
    n : int, default 10
        Number of batsmen to return.

    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: [batsman, total_runs, balls_faced, strike_rate]
    """
    # A ball is faced by a batsman if it is not a wide ball
    # Filter out wide runs when counting balls faced
    balls_faced_df = merged_df[merged_df[const.WIDE_RUNS] == 0]
    
    batsman_stats = merged_df.groupby(const.BATSMAN).agg(
        total_runs=(const.BATSMAN_RUNS, "sum")
    ).join(
        balls_faced_df.groupby(const.BATSMAN).size().to_frame("balls_faced")
    ).reset_index()
    
    batsman_stats["balls_faced"] = batsman_stats["balls_faced"].fillna(0).astype(int)
    
    # Calculate Strike Rate: (Runs / Balls Faced) * 100
    # Handle division by zero
    batsman_stats["strike_rate"] = np.round(
        (batsman_stats["total_runs"] / np.where(batsman_stats["balls_faced"] == 0, 1, batsman_stats["balls_faced"])) * 100, 
        2
    )
    
    return batsman_stats.sort_values(by="total_runs", ascending=False).head(n).reset_index(drop=True)

def get_top_bowlers(merged_df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """
    Returns the top n wicket-takers of all time.
    Only wickets credited to the bowler (excluding run outs, retired hurt, etc.) are counted.

    Parameters:
    -----------
    merged_df : pd.DataFrame
        Merged matches and deliveries DataFrame.
    n : int, default 10
        Number of bowlers to return.

    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: [bowler, wickets]
    """
    # Filter for bowler-credited wickets
    bowler_wickets = merged_df[merged_df[const.DISMISSAL_KIND].isin(const.BOWLER_WICKET_KINDS)]
    
    bowler_stats = bowler_wickets.groupby(const.BOWLER).size().to_frame("wickets").reset_index()
    return bowler_stats.sort_values(by="wickets", ascending=False).head(n).reset_index(drop=True)

def get_best_strike_rates(merged_df: pd.DataFrame, min_balls: int = 200, n: int = 10) -> pd.DataFrame:
    """
    Returns batsmen with the best strike rates (runs per 100 balls), filtering for a minimum balls faced.

    Parameters:
    -----------
    merged_df : pd.DataFrame
        Merged matches and deliveries DataFrame.
    min_balls : int, default 200
        Minimum number of balls faced to qualify.
    n : int, default 10
        Number of batsmen to return.

    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: [batsman, total_runs, balls_faced, strike_rate]
    """
    # Balls faced exclude wide balls
    balls_faced_df = merged_df[merged_df[const.WIDE_RUNS] == 0]
    
    batsman_stats = merged_df.groupby(const.BATSMAN).agg(
        total_runs=(const.BATSMAN_RUNS, "sum")
    ).join(
        balls_faced_df.groupby(const.BATSMAN).size().to_frame("balls_faced")
    ).reset_index()
    
    batsman_stats["balls_faced"] = batsman_stats["balls_faced"].fillna(0).astype(int)
    
    # Filter by minimum balls faced
    qualified = batsman_stats[batsman_stats["balls_faced"] >= min_balls].copy()
    
    # Calculate strike rate
    qualified["strike_rate"] = np.round((qualified["total_runs"] / qualified["balls_faced"]) * 100, 2)
    
    return qualified.sort_values(by="strike_rate", ascending=False).head(n).reset_index(drop=True)

def get_best_economies(merged_df: pd.DataFrame, min_balls: int = 200, n: int = 10) -> pd.DataFrame:
    """
    Returns bowlers with the best economy rates, filtering for a minimum balls bowled.
    Economy Rate = (Runs Conceded / Overs Bowled)
    - Runs conceded by bowler = batsman_runs + wide_runs + noball_runs
    - Legal balls bowled = count of balls where wide_runs == 0 and noball_runs == 0

    Parameters:
    -----------
    merged_df : pd.DataFrame
        Merged matches and deliveries DataFrame.
    min_balls : int, default 200
        Minimum number of legal balls bowled to qualify.
    n : int, default 10
        Number of bowlers to return.

    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: [bowler, runs_conceded, balls_bowled, economy_rate]
    """
    # 1. Runs conceded: batsman_runs + wide_runs + noball_runs (excluding bye/legbye runs)
    merged_df = merged_df.copy()
    merged_df["runs_conceded"] = merged_df[const.BATSMAN_RUNS] + merged_df[const.WIDE_RUNS] + merged_df[const.NOBALL_RUNS]
    
    # 2. Balls bowled (excluding wides and noballs)
    legal_balls_df = merged_df[(merged_df[const.WIDE_RUNS] == 0) & (merged_df[const.NOBALL_RUNS] == 0)]
    
    bowler_stats = merged_df.groupby(const.BOWLER).agg(
        runs_conceded=("runs_conceded", "sum")
    ).join(
        legal_balls_df.groupby(const.BOWLER).size().to_frame("balls_bowled")
    ).reset_index()
    
    bowler_stats["balls_bowled"] = bowler_stats["balls_bowled"].fillna(0).astype(int)
    
    # Filter by minimum legal balls bowled
    qualified = bowler_stats[bowler_stats["balls_bowled"] >= min_balls].copy()
    
    # Calculate Economy Rate = (Runs / Overs), where Overs = Balls / 6
    # economy = Runs / (Balls / 6) = Runs * 6 / Balls
    qualified["economy_rate"] = np.round((qualified["runs_conceded"] * 6) / qualified["balls_bowled"], 2)
    
    return qualified.sort_values(by="economy_rate", ascending=True).head(n).reset_index(drop=True)

def get_toss_decision_impact(matches_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Analyzes toss decision impact:
    - Match win rate of the toss winner.
    - Ratio of batting first vs chasing decisions.

    Parameters:
    -----------
    matches_df : pd.DataFrame
        Matches DataFrame.

    Returns:
    --------
    Dict[str, Any]
        Dictionary with toss stats.
    """
    # Exclude matches with no winner/no result
    valid_matches = matches_df[matches_df[const.WINNER] != "No Result"].copy()
    
    total_valid = len(valid_matches)
    if total_valid == 0:
        return {"toss_win_match_win_pct": 0.0, "bat_first_pct": 0.0, "field_first_pct": 0.0}
        
    toss_winner_won = (valid_matches[const.TOSS_WINNER] == valid_matches[const.WINNER]).sum()
    toss_win_match_win_pct = np.round((toss_winner_won / total_valid) * 100, 2)
    
    # Toss decisions split
    toss_decisions = valid_matches[const.TOSS_DECISION].value_counts()
    bat_count = toss_decisions.get("bat", 0)
    field_count = toss_decisions.get("field", 0)
    
    bat_first_pct = np.round((bat_count / total_valid) * 100, 2)
    field_first_pct = np.round((field_count / total_valid) * 100, 2)
    
    return {
        "total_matches": total_valid,
        "toss_winner_won_count": int(toss_winner_won),
        "toss_win_match_win_pct": float(toss_win_match_win_pct),
        "bat_first_pct": float(bat_first_pct),
        "field_first_pct": float(field_first_pct)
    }

def get_venue_stats(matches_df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes venue-specific win stats (total matches, bat first wins, chase wins).

    Parameters:
    -----------
    matches_df : pd.DataFrame
        Matches DataFrame.

    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: [venue, total_matches, bat_first_wins, chase_wins, bat_first_win_pct]
    """
    df = matches_df[matches_df[const.WINNER] != "No Result"].copy()
    
    # Identify how the match was won
    # win_by_runs > 0 means the team batting first won
    # win_by_wickets > 0 means the team chasing (batting second) won
    df["won_batting_first"] = (df[const.WIN_BY_RUNS] > 0).astype(int)
    df["won_chasing"] = (df[const.WIN_BY_WICKETS] > 0).astype(int)
    
    venue_stats = df.groupby(const.VENUE).agg(
        total_matches=(const.MATCH_ID, "count"),
        bat_first_wins=("won_batting_first", "sum"),
        chase_wins=("won_chasing", "sum")
    ).reset_index()
    
    # Calculate win percentage batting first
    venue_stats["bat_first_win_pct"] = np.round(
        (venue_stats["bat_first_wins"] / venue_stats["total_matches"]) * 100, 
        2
    )
    
    return venue_stats.sort_values(by="total_matches", ascending=False).reset_index(drop=True)

def get_win_percentage_by_toss_decision(matches_df: pd.DataFrame) -> Dict[str, float]:
    """
    Computes general win percentage of team batting first vs batting second.

    Parameters:
    -----------
    matches_df : pd.DataFrame
        Matches DataFrame.

    Returns:
    --------
    Dict[str, float]
        Dictionary with keys 'batting_first_win_pct' and 'chasing_win_pct'.
    """
    df = matches_df[matches_df[const.WINNER] != "No Result"].copy()
    total_valid = len(df)
    
    if total_valid == 0:
        return {"batting_first_win_pct": 0.0, "chasing_win_pct": 0.0}
        
    bat_first_wins = (df[const.WIN_BY_RUNS] > 0).sum()
    chasing_wins = (df[const.WIN_BY_WICKETS] > 0).sum()
    
    # Note: Ties resolved by Super Over are counted based on how they ended, or remaining
    # Let's count them in overall win percentages
    bat_first_pct = np.round((bat_first_wins / total_valid) * 100, 2)
    chasing_pct = np.round((chasing_wins / total_valid) * 100, 2)
    
    return {
        "batting_first_win_pct": float(bat_first_pct),
        "chasing_win_pct": float(chasing_pct)
    }

def get_most_successful_teams(matches_df: pd.DataFrame) -> pd.DataFrame:
    """
    Identifies the champion of each season (winner of the final match)
    and the team with the most wins in each season.

    Parameters:
    -----------
    matches_df : pd.DataFrame
        Matches DataFrame.

    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: [season, champion, most_wins_team, most_wins_count]
    """
    df = matches_df[matches_df[const.WINNER] != "No Result"].copy()
    
    # 1. Find the champion (winner of the last match of the season by date/id)
    # Sort matches by season, then date, then match ID to ensure we find the final
    sorted_df = df.sort_values(by=[const.SEASON, const.DATE, const.MATCH_ID])
    champions = sorted_df.groupby(const.SEASON).last().reset_index()[[const.SEASON, const.WINNER]]
    champions = champions.rename(columns={const.WINNER: "champion"})
    
    # 2. Find the team with the most wins in each season
    win_counts = df.groupby([const.SEASON, const.WINNER]).size().reset_index(name="wins")
    # Rank wins within each season
    win_counts["rank"] = win_counts.groupby(const.SEASON)["wins"].rank(method="first", ascending=False)
    most_wins = win_counts[win_counts["rank"] == 1].copy()
    most_wins = most_wins.rename(columns={const.WINNER: "most_wins_team", "wins": "most_wins_count"})
    
    # Merge them
    result = pd.merge(champions, most_wins[[const.SEASON, "most_wins_team", "most_wins_count"]], on=const.SEASON)
    return result

def get_phase_distribution(merged_df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes runs, wickets, and run rates in each match phase (Powerplay, Middle, Death).

    Parameters:
    -----------
    merged_df : pd.DataFrame
        Merged matches and deliveries DataFrame.

    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: [phase, total_runs, total_wickets, balls_bowled, run_rate]
    """
    # Wickets in each phase (all dismissals except 'None')
    merged_df = merged_df.copy()
    merged_df["is_wicket"] = (merged_df[const.PLAYER_DISMISSED] != "None").astype(int)
    
    # Calculate run rate = (Runs / Balls) * 6
    # Note: Balls bowled here includes all balls (or we can use legal balls, let's use all balls for general run rate)
    phase_stats = merged_df.groupby(const.PHASE).agg(
        total_runs=(const.TOTAL_RUNS_CALCULATED, "sum"),
        total_wickets=("is_wicket", "sum"),
        balls_bowled=(const.BALL, "count")
    ).reset_index()
    
    # Custom ordering of phases
    phase_order = {const.PHASE_POWERPLAY: 0, const.PHASE_MIDDLE: 1, const.PHASE_DEATH: 2}
    phase_stats["order"] = phase_stats[const.PHASE].map(phase_order)
    phase_stats = phase_stats.sort_values("order").drop(columns=["order"])
    
    phase_stats["run_rate"] = np.round((phase_stats["total_runs"] / phase_stats["balls_bowled"]) * 6, 2)
    return phase_stats.reset_index(drop=True)

def get_batsman_career_summary(merged_df: pd.DataFrame, batsman_name: str) -> Dict[str, Any]:
    """
    Returns a dictionary of career statistics for a specific batsman.
    """
    batsman_df = merged_df[merged_df[const.BATSMAN] == batsman_name]
    if batsman_df.empty:
        return {}
        
    total_runs = batsman_df[const.BATSMAN_RUNS].sum()
    balls_faced = len(batsman_df[batsman_df[const.WIDE_RUNS] == 0])
    innings_played = batsman_df[const.DELIVERY_MATCH_ID].nunique()
    
    # Count of times dismissed (where player_dismissed == batsman_name)
    dismissals = merged_df[merged_df[const.PLAYER_DISMISSED] == batsman_name].shape[0]
    
    strike_rate = np.round((total_runs / balls_faced * 100), 2) if balls_faced > 0 else 0.0
    average = np.round((total_runs / dismissals), 2) if dismissals > 0 else float(total_runs)
    
    fours = batsman_df[batsman_df[const.BATSMAN_RUNS] == 4].shape[0]
    sixes = batsman_df[batsman_df[const.BATSMAN_RUNS] == 6].shape[0]
    
    # Highest score in an innings
    highest_score = batsman_df.groupby(const.DELIVERY_MATCH_ID)[const.BATSMAN_RUNS].sum().max()
    
    # 50s and 100s
    scores_per_match = batsman_df.groupby(const.DELIVERY_MATCH_ID)[const.BATSMAN_RUNS].sum()
    hundreds = (scores_per_match >= 100).sum()
    fifties = ((scores_per_match >= 50) & (scores_per_match < 100)).sum()
    
    return {
        "batsman": batsman_name,
        "innings": int(innings_played),
        "total_runs": int(total_runs),
        "balls_faced": int(balls_faced),
        "average": float(average),
        "strike_rate": float(strike_rate),
        "highest_score": int(highest_score),
        "fours": int(fours),
        "sixes": int(sixes),
        "hundreds": int(hundreds),
        "fifties": int(fifties)
    }

def get_bowler_career_summary(merged_df: pd.DataFrame, bowler_name: str) -> Dict[str, Any]:
    """
    Returns a dictionary of career statistics for a specific bowler.
    """
    bowler_df = merged_df[merged_df[const.BOWLER] == bowler_name]
    if bowler_df.empty:
        return {}
        
    # Runs conceded: batsman_runs + wide_runs + noball_runs
    runs_conceded = (bowler_df[const.BATSMAN_RUNS] + bowler_df[const.WIDE_RUNS] + bowler_df[const.NOBALL_RUNS]).sum()
    
    # Legal balls (excluding wide and noballs)
    legal_balls = len(bowler_df[(bowler_df[const.WIDE_RUNS] == 0) & (bowler_df[const.NOBALL_RUNS] == 0)])
    overs = legal_balls / 6
    
    # Wickets credited to bowler
    wickets = bowler_df[bowler_df[const.DISMISSAL_KIND].isin(const.BOWLER_WICKET_KINDS)].shape[0]
    
    economy = np.round((runs_conceded / overs), 2) if overs > 0 else 0.0
    bowling_average = np.round((runs_conceded / wickets), 2) if wickets > 0 else 0.0
    strike_rate = np.round((legal_balls / wickets), 2) if wickets > 0 else 0.0
    
    # Best bowling figure
    # Group wickets and runs by match
    match_wickets = bowler_df[bowler_df[const.DISMISSAL_KIND].isin(const.BOWLER_WICKET_KINDS)].groupby(const.DELIVERY_MATCH_ID).size()
    
    # Calculate runs conceded per ball and group by match ID
    bowler_df_copy = bowler_df.copy()
    bowler_df_copy["runs_conceded_temp"] = bowler_df_copy[const.BATSMAN_RUNS] + bowler_df_copy[const.WIDE_RUNS] + bowler_df_copy[const.NOBALL_RUNS]
    match_runs = bowler_df_copy.groupby(const.DELIVERY_MATCH_ID)["runs_conceded_temp"].sum()
    
    # Combine to find the best match (max wickets, then min runs)
    performance = pd.DataFrame({"wickets": match_wickets, "runs": match_runs}).fillna({"wickets": 0})
    if not performance.empty:
        best = performance.sort_values(by=["wickets", "runs"], ascending=[False, True]).iloc[0]
        best_figure = f"{int(best['wickets'])}/{int(best['runs'])}"
    else:
        best_figure = "0/0"
        
    # 5 wicket hauls
    five_w = (match_wickets >= 5).sum()
    
    return {
        "bowler": bowler_name,
        "wickets": int(wickets),
        "runs_conceded": int(runs_conceded),
        "overs": np.round(overs, 1),
        "economy": float(economy),
        "average": float(bowling_average),
        "strike_rate": float(strike_rate),
        "best_figure": best_figure,
        "five_w": int(five_w)
    }
