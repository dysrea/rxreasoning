import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker('en_IN')
Faker.seed(42) 

# CONFIGURATION
NUM_REPS = 20
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 3, 31)  
PRODUCTS = {
    'M1': 150,   # Price
    'M2': 80,
    'M3': 250,
    'M4': 500
}
TERRITORIES = ['Nagpur', 'Pune', 'Mumbai', 'Nashik', 'Aurangabad']

# GENERATE REPS
print("Generating Reps...")
reps = []
for i in range(1, NUM_REPS + 1):
    reps.append({
        'Rep_ID': f'REP_{i:03d}',
        'Name': fake.name(),
        'Join_Date': START_DATE - timedelta(days=random.randint(0, 365))
    })

# EDGE CASE 1: New Joinee (Joined mid-February)
reps.append({
    'Rep_ID': f'REP_{NUM_REPS + 1:03d}',
    'Name': 'Amit S',
    'Join_Date': datetime(2025, 2, 15)
})

df_reps = pd.DataFrame(reps)
df_reps.to_csv('reps.csv', index=False)
print(f"Saved {len(df_reps)} Reps to reps.csv")


# GENERATE TERRITORY ALIGNMENTS (SCD TYPE 2)
print("Generating Alignments...")
alignments = []

# Standard Assignments (Most reps stay in one place)
for _, rep in df_reps.iterrows():
    alignments.append({
        'Rep_ID': rep['Rep_ID'],
        'Territory_ID': random.choice(TERRITORIES),
        'Start_Date': rep['Join_Date'],
        'End_Date': datetime(2025, 12, 31) # Future date implies "Current"
    })

# EDGE CASE 2: The Transfer (Rep_001 moves from Nagpur to Pune)
# Manually overwrite Rep_001 to simulate a transfer on Feb 1st.
alignments = [a for a in alignments if a['Rep_ID'] != 'REP_001'] # Remove default

# Old Territory (Nagpur) - Ends Jan 31st
alignments.append({
    'Rep_ID': 'REP_001',
    'Territory_ID': 'Nagpur',
    'Start_Date': datetime(2024, 1, 1),
    'End_Date': datetime(2025, 1, 31)
})

# New Territory (Pune) - Starts Feb 1st
alignments.append({
    'Rep_ID': 'REP_001',
    'Territory_ID': 'Pune',
    'Start_Date': datetime(2025, 2, 1),
    'End_Date': datetime(2025, 12, 31)
})

df_align = pd.DataFrame(alignments)
df_align.to_csv('territory_alignment.csv', index=False)
print(f"Saved {len(df_align)} Alignments to territory_alignment.csv")


# GENERATE TRANSACTIONS 
print("Generating Sales Transactions...")
transactions = []
transaction_id = 1000

current_date = START_DATE
while current_date <= END_DATE:
    daily_sales_count = random.randint(10, 20)
    for _ in range(daily_sales_count):
        # Pick a random territory for the sale
        sale_territory = random.choice(TERRITORIES)
        product = random.choice(list(PRODUCTS.keys()))
        qty = random.randint(1, 10)
        
        transactions.append({
            'Transaction_ID': transaction_id,
            'Date': current_date,
            'Territory_ID': sale_territory, # Critical for matching
            'Product_ID': product,
            'Quantity': qty,
            'Amount': qty * PRODUCTS[product],
            'Doctor_ID': f'DR_{random.randint(100, 999)}'
        })
        transaction_id += 1
    
    current_date += timedelta(days=1)

# EDGE CASE 3: The "Disputed" Sale
# A massive sale in Nagpur on Feb 2nd
transactions.append({
    'Transaction_ID': 99999,
    'Date': datetime(2025, 2, 2),
    'Territory_ID': 'Nagpur',
    'Product_ID': 'M4',
    'Quantity': 100,
    'Amount': 50000,
    'Doctor_ID': 'DR_VIP'
})

df_trans = pd.DataFrame(transactions)
df_trans.to_csv('transactions.csv', index=False)
print(f"Saved {len(df_trans)} Transactions to transactions.csv")

print("\nData generated.")