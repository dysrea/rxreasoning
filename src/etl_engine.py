import os
import sqlite3
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', 'data', 'warehouse.db')

MONTHLY_TARGET = 100000  # Per rep

def extract_data():
    conn = sqlite3.connect(DB_PATH)
    
    # Join Transactions (t) with Territory History (h)
    # matching the territory and ensuring the sale date falls 
    # within the reps active period.
    query = """
    SELECT 
        t.Transaction_ID,
        t.Date,
        t.Amount,
        h.Rep_ID,
        h.Territory_ID
    FROM FACT_SALES t
    JOIN DIM_TERRITORY_SCD h
      ON t.Territory_ID = h.Territory_ID
      AND t.Date >= h.Start_Date
      AND (t.Date <= h.End_Date OR h.End_Date IS NULL)
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    df['Date'] = pd.to_datetime(df['Date'])
    return df

def calculate_payout(attainment_pct):

    BASE_BONUS = 50000
    
    # <80%  -> 0 Payout
    # 80-100% -> Linear (Base Bonus)
    # > 100% -> Accelerator (1.5x)
    if attainment_pct < 0.80:
        return 0.0
    elif attainment_pct <= 1.00:
        return attainment_pct * BASE_BONUS
    else:
        base_part = BASE_BONUS
        over_achievement = attainment_pct - 1.0
        accelerator_part = over_achievement * BASE_BONUS * 1.5
        return base_part + accelerator_part

def transform_data(df_raw):
    
    print(f"Extracted {len(df_raw)} validated transactions.")

    # Create Month column
    df_raw['Month'] = df_raw['Date'].dt.strftime('%Y-%m')

    # Group by rep and month to get total sales
    df_incentive = df_raw.groupby(['Month', 'Rep_ID'])['Amount'].sum().reset_index()
    df_incentive.rename(columns={'Amount': 'Total_Sales'}, inplace=True)

    # Apply targets
    df_incentive['Target'] = MONTHLY_TARGET

    # Calculate achievement %
    df_incentive['Achievement_Pct'] = df_incentive['Total_Sales'] / df_incentive['Target']

    # Final payout
    df_incentive['Incentive_Payout'] = df_incentive['Achievement_Pct'].apply(calculate_payout)

    return df_incentive

def load_data(df_final):

    conn = sqlite3.connect(DB_PATH)
    
    # Append to fact table 
    df_final.to_sql('FACT_INCENTIVE', conn, if_exists='replace', index=False)
    
    print("--- MONTHLY PAYOUT REPORT ---")
    print(df_final[['Month', 'Rep_ID', 'Total_Sales', 'Incentive_Payout']].head(10))
    print(f"\nSaved {len(df_final)} payout records to FACT_INCENTIVE.")
    
    conn.close()

# MAIN EXECUTION FLOW 
if __name__ == "__main__":
    print("Starting ETL Pipeline...")
    try:
        raw_data = extract_data()
        final_data = transform_data(raw_data)
        load_data(final_data)
        print("ETL Completed.")
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure 'warehouse.db' exists in the 'data/' folder.")