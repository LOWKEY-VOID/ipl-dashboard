"""
Module for cleaning and preprocessing the IPL matches and deliveries datasets.
Includes cleaning null values, adjusting data types, and feature engineering.
"""
import pandas as pd
import numpy as np
from typing import Tuple
import src.constants as const

# Mapping venue names to cities for filling missing city values
VENUE_TO_CITY_MAPPING = {
    "Sharjah Cricket Stadium": "Sharjah",
    "Dubai International Cricket Stadium": "Dubai",
    "Sheikh Zayed Stadium": "Abu Dhabi",
    "M. Chinnaswamy Stadium": "Bengaluru",
    "Punjab Cricket Association IS Bindra Stadium, Mohali": "Mohali",
    "Punjab Cricket Association Stadium, Mohali": "Mohali",
    "Saurashtra Cricket Association Stadium": "Rajkot",
    "JSCA International Stadium Complex": "Ranchi",
    "Subrata Roy Sahara Stadium": "Pune",
    "Maharashtra Cricket Association Stadium": "Pune",
    "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium": "Visakhapatnam",
    "Dr DY Patil Sports Academy": "Mumbai",
    "Brabourne Stadium": "Mumbai",
    "Wankhede Stadium": "Mumbai",
    "Rajiv Gandhi International Stadium, Uppal": "Hyderabad",
    "Eden Gardens": "Kolkata",
    "Feroz Shah Kotla": "Delhi",
    "MA Chidambaram Stadium, Chepauk": "Chennai",
    "Sawai Mansingh Stadium": "Jaipur"
}

# Mapping to standardise team names across different seasons (e.g. Pune Warriors vs Rising Pune Supergiant, or Delhi Daredevils vs Delhi Capitals)
TEAM_NAME_STANDARDIZATION = {
    "Delhi Daredevils": "Delhi Capitals",
    "Deccan Chargers": "Sunrisers Hyderabad",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
    "Pune Warriors": "Rising Pune Supergiant",
    "Kings XI Punjab": "Punjab Kings",
    "Gujarat Lions": "Gujarat Titans"  # If we have matches across old and new eras
}

def clean_matches(matches_df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans matches DataFrame by handling missing values and correcting data types.

    Parameters:
    -----------
    matches_df : pd.DataFrame
        Raw matches data.

    Returns:
    --------
    pd.DataFrame
        Cleaned matches DataFrame.
    """
    df = matches_df.copy()
    
    # 1. Fill missing city based on venue map
    if const.CITY in df.columns and const.VENUE in df.columns:
        # Fill missing cities using venue mapping
        missing_city_mask = df[const.CITY].isna()
        df.loc[missing_city_mask, const.CITY] = df.loc[missing_city_mask, const.VENUE].map(VENUE_TO_CITY_MAPPING)
        # Fallback to 'Unknown' if not in map
        df[const.CITY] = df[const.CITY].fillna("Unknown")

    # 2. Convert date column to datetime
    if const.DATE in df.columns:
        df[const.DATE] = pd.to_datetime(df[const.DATE], errors='coerce')
        
    # 3. Handle matches with no winner (abandoned or tied matches)
    if const.WINNER in df.columns:
        # If winner is missing but we have result as "no result", it's abandoned
        df[const.WINNER] = df[const.WINNER].fillna("No Result")
        
    # 4. Handle missing player of match
    if const.PLAYER_OF_MATCH in df.columns:
        df[const.PLAYER_OF_MATCH] = df[const.PLAYER_OF_MATCH].fillna("No Result")
        
    # 5. Ensure dl_applied is of integer type (0 or 1)
    if const.DL_APPLIED in df.columns:
        df[const.DL_APPLIED] = df[const.DL_APPLIED].fillna(0).astype(int)

    # 6. Standardize team names
    for team_col in [const.TEAM1, const.TEAM2, const.TOSS_WINNER, const.WINNER]:
        if team_col in df.columns:
            # Map team names to standardize them, stripping any leading/trailing whitespace
            df[team_col] = df[team_col].astype(str).str.strip().replace(TEAM_NAME_STANDARDIZATION)

    return df

def clean_deliveries(deliveries_df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans deliveries DataFrame by handling missing values and correcting data types.

    Parameters:
    -----------
    deliveries_df : pd.DataFrame
        Raw deliveries data.

    Returns:
    --------
    pd.DataFrame
        Cleaned deliveries DataFrame.
    """
    df = deliveries_df.copy()
    
    # Fill missing player dismissed, fielder, and dismissal kind with 'None' or empty string
    df[const.PLAYER_DISMISSED] = df[const.PLAYER_DISMISSED].fillna("None")
    df[const.DISMISSAL_KIND] = df[const.DISMISSAL_KIND].fillna("None")
    df[const.FIELDER] = df[const.FIELDER].fillna("None")
    
    # Fill runs-related columns with 0 if null
    run_cols = [
        const.WIDE_RUNS, const.BYE_RUNS, const.LEGBYE_RUNS, 
        const.NOBALL_RUNS, const.PENALTY_RUNS, const.BATSMAN_RUNS, 
        const.EXTRA_RUNS, const.TOTAL_RUNS
    ]
    for col in run_cols:
        if col in df.columns:
            df[col] = df[col].fillna(0).astype(int)

    # Standardize team names in deliveries
    for team_col in [const.BATTING_TEAM, const.BOWLING_TEAM]:
        if team_col in df.columns:
            df[team_col] = df[team_col].astype(str).str.strip().replace(TEAM_NAME_STANDARDIZATION)
            
    return df

def get_match_phase(over: int) -> str:
    """
    Categorizes the over into a cricket phase.
    Overs 1 to 6: Powerplay
    Overs 7 to 15: Middle
    Overs 16 to 20: Death
    """
    if over <= 6:
        return const.PHASE_POWERPLAY
    elif over <= 15:
        return const.PHASE_MIDDLE
    else:
        return const.PHASE_DEATH

def feature_engineer_deliveries(deliveries_df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds engineered features to the deliveries DataFrame:
    - is_boundary (runs == 4 or runs == 6)
    - is_six (runs == 6)
    - phase (Powerplay/Middle/Death)
    - total_runs (if not present or to ensure batsman_runs + extra_runs)

    Parameters:
    -----------
    deliveries_df : pd.DataFrame
        Cleaned deliveries data.

    Returns:
    --------
    pd.DataFrame
        Deliveries DataFrame with engineered features.
    """
    df = deliveries_df.copy()
    
    # 1. Total runs calculation (verify matches raw TOTAL_RUNS)
    df[const.TOTAL_RUNS_CALCULATED] = df[const.BATSMAN_RUNS] + df[const.EXTRA_RUNS]
    
    # 2. Boundary features
    df[const.IS_BOUNDARY] = df[const.BATSMAN_RUNS].isin([4, 6]).astype(int)
    df[const.IS_SIX] = (df[const.BATSMAN_RUNS] == 6).astype(int)
    
    # 3. Game Phase (using vectorized map since over is integer)
    # Note: Kaggle IPL over is usually 1-indexed (1 to 20).
    df[const.PHASE] = df[const.OVER].apply(get_match_phase)
    
    return df

def preprocess_data(matches_df: pd.DataFrame, deliveries_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Preprocesses matches and deliveries dataframes.

    Parameters:
    -----------
    matches_df : pd.DataFrame
        Raw matches data.
    deliveries_df : pd.DataFrame
        Raw deliveries data.

    Returns:
    --------
    Tuple[pd.DataFrame, pd.DataFrame]
        Tuple of (cleaned_matches_df, preprocessed_deliveries_df)
    """
    cleaned_matches = clean_matches(matches_df)
    cleaned_deliveries = clean_deliveries(deliveries_df)
    preprocessed_deliveries = feature_engineer_deliveries(cleaned_deliveries)
    
    return cleaned_matches, preprocessed_deliveries
