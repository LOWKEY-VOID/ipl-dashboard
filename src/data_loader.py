"""
Module to load and merge the IPL matches and deliveries datasets.
"""
import os
import pandas as pd
from typing import Tuple, Optional
import src.constants as const

def load_csv(file_path: str) -> pd.DataFrame:
    """
    Loads a CSV file into a pandas DataFrame.

    Parameters:
    -----------
    file_path : str
        The path to the CSV file.

    Returns:
    --------
    pd.DataFrame
        The loaded DataFrame.

    Raises:
    -------
    FileNotFoundError
        If the file does not exist.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"The file at {file_path} was not found. Please ensure it is placed correctly.")
    
    try:
        df = pd.read_csv(file_path)
        df.columns = df.columns.str.strip().str.lower()
        print(f"Successfully loaded {file_path} with shape {df.shape}")
        return df
    except Exception as e:
        print(f"Error loading CSV file {file_path}: {e}")
        raise

def merge_datasets(matches_df: pd.DataFrame, deliveries_df: pd.DataFrame) -> pd.DataFrame:
    """
    Merges matches and deliveries datasets.
    
    The matches DataFrame is merged on its ID column (const.MATCH_ID = 'id')
    with the deliveries DataFrame's match ID column (const.DELIVERY_MATCH_ID = 'match_id').

    Parameters:
    -----------
    matches_df : pd.DataFrame
        Matches dataframe.
    deliveries_df : pd.DataFrame
        Deliveries dataframe.

    Returns:
    --------
    pd.DataFrame
        Merged dataframe containing all ball-by-ball details joined with match context.
    """
    # Verify required columns exist
    if const.MATCH_ID not in matches_df.columns:
        raise ValueError(f"Matches DataFrame missing required ID column: '{const.MATCH_ID}'")
    if const.DELIVERY_MATCH_ID not in deliveries_df.columns:
        raise ValueError(f"Deliveries DataFrame missing required match ID column: '{const.DELIVERY_MATCH_ID}'")
        
    try:
        # Merge on matches.id == deliveries.match_id
        merged_df = pd.merge(
            deliveries_df, 
            matches_df, 
            left_on=const.DELIVERY_MATCH_ID, 
            right_on=const.MATCH_ID, 
            how="inner",
            suffixes=("", "_match")
        )
        print(f"Successfully merged datasets. Merged shape: {merged_df.shape}")
        return merged_df
    except Exception as e:
        print(f"Error merging datasets: {e}")
        raise

def load_and_merge_raw_data(data_dir: str = "data") -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Loads matches.csv and deliveries.csv from the specified data directory
    and returns matches_df, deliveries_df, and the merged DataFrame.

    Parameters:
    -----------
    data_dir : str, default 'data'
        Directory containing matches.csv and deliveries.csv.

    Returns:
    --------
    Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]
        Tuple of (matches_df, deliveries_df, merged_df)
    """
    matches_path = os.path.join(data_dir, "matches.csv")
    deliveries_path = os.path.join(data_dir, "deliveries.csv")
    
    matches_df = load_csv(matches_path)
    deliveries_df = load_csv(deliveries_path)
    merged_df = merge_datasets(matches_df, deliveries_df)
    
    return matches_df, deliveries_df, merged_df
