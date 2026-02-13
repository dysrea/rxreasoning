import sqlite3
import pandas as pd

conn = sqlite3.connect('warehouse.db')
cursor = conn.cursor()

print("Creating Tables...")

# TABLE 1: DIM_REP (The Sales Reps)
cursor.execute('''
CREATE TABLE IF NOT EXISTS DIM_REP (
    Rep_ID TEXT PRIMARY KEY,
    Name TEXT,
    Join_Date DATE
)
''')

# TABLE 2: DIM_TERRITORY_SCD (The History Tracker) 
cursor.execute('''
CREATE TABLE IF NOT EXISTS DIM_TERRITORY_SCD (
    Record_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Rep_ID TEXT,
    Territory_ID TEXT,
    Start_Date DATE,
    End_Date DATE,
    FOREIGN KEY(Rep_ID) REFERENCES DIM_REP(Rep_ID)
)
''')

# TABLE 3: FACT_SALES (The Transactions)
# Raw sales logs.
cursor.execute('''
CREATE TABLE IF NOT EXISTS FACT_SALES (
    Transaction_ID INTEGER PRIMARY KEY,
    Date DATE,
    Product_ID TEXT,
    Amount REAL,
    Territory_ID TEXT,
    Doctor_ID TEXT
)
''')

# TABLE 4: FACT_INCENTIVE
cursor.execute('''
CREATE TABLE IF NOT EXISTS FACT_INCENTIVE (
    Month TEXT,
    Rep_ID TEXT,
    Total_Sales REAL,
    Target REAL,
    Achievement_Pct REAL,
    Incentive_Payout REAL,
    PRIMARY KEY (Month, Rep_ID)
)
''')

print("Tables Created.")

# --- LOAD DATA FROM CSV ---
print("Loading Data...")

reps_df = pd.read_csv('Reps.csv')
reps_df.to_sql('DIM_REP', conn, if_exists='replace', index=False)

align_df = pd.read_csv('Territory_Alignment.csv')
align_df.to_sql('DIM_TERRITORY_SCD', conn, if_exists='replace', index=False)

trans_df = pd.read_csv('Transactions.csv')
trans_df.to_sql('FACT_SALES', conn, if_exists='replace', index=False)

print("Data Loaded Successfully!")
conn.commit()
conn.close()