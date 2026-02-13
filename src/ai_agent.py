import sqlite3
import pandas as pd
import os
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', 'data', 'warehouse.db')

def get_rep_performance(rep_id, month='2025-01'):
    
    conn = sqlite3.connect(DB_PATH)
    
    # Fetch the calculated numbers
    query = f"""
    SELECT 
        r.Name, 
        f.Total_Sales, 
        f.Target, 
        f.Achievement_Pct, 
        f.Incentive_Payout
    FROM FACT_INCENTIVE f
    JOIN DIM_REP r ON f.Rep_ID = r.Rep_ID
    WHERE f.Rep_ID = '{rep_id}' AND f.Month = '{month}'
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    if df.empty:
        return None
    return df.iloc[0]

def generate_coaching_email(rep_id):
   
    data = get_rep_performance(rep_id)
    if data is None:
        return "Error: Rep not found."

    sales = data['Total_Sales']
    target = data['Target']
    payout = data['Incentive_Payout']
    achievement = data['Achievement_Pct'] 

    if achievement >= 1.0:
        feedback_sentence = "Since you exceeded the target, you have unlocked the Accelerator Bonus! Great work."
    else:
        feedback_sentence = "We missed the target this month. Let's review your top doctor list to get back on track."

    template = f"""
    You are a professional Sales Manager.
    
    TASK: 
    Rewrite the following raw data into a polite, professional, short email to {data['Name']}.

    DATA:
    - Sales: ₹{sales:,.0f}
    - Target: ₹{target:,.0f}
    - Payout: ₹{payout:,.0f}
    - Manager's Feedback: "{feedback_sentence}"

    CONSTRAINTS:
    1. Use the EXACT numbers above. Do not round them.
    2. Include the Manager's Feedback exactly as written.
    3. Do not add flowery language like "market presence" or "client engagement".
    4. Keep it under 75 words.
    5. No subject line. Body only.

    EMAIL BODY:
    """

    print(f"--- GENERATING EMAIL FOR {data['Name']} ---")
    
    llm = ChatOllama(model="phi3") 
    
    response = llm.invoke(template)
    return response.content

def list_all_reps():
   
    conn = sqlite3.connect(DB_PATH)
    
    query = """
    SELECT r.Rep_ID, r.Name, f.Achievement_Pct 
    FROM DIM_REP r
    JOIN FACT_INCENTIVE f ON r.Rep_ID = f.Rep_ID
    WHERE f.Month = '2025-01'
    ORDER BY f.Achievement_Pct DESC
    """
    df = pd.read_sql(query, conn)
    conn.close()
    
    print("\n--- AVAILABLE REPS (Jan 2025) ---")
    print(f"{'ID':<10} | {'Name':<20} | {'Achievement'}")
    print("-" * 50)
    for _, row in df.iterrows():
        print(f"{row['Rep_ID']:<10} | {row['Name']:<20} | {row['Achievement_Pct']*100:.1f}%")
    print("-" * 50)
    return df['Rep_ID'].tolist()

if __name__ == "__main__":
    while True:
        
        valid_ids = list_all_reps()
        
        selected_id = input("\nEnter Rep ID to coach (or 'q' to quit): ").strip().upper()
        
        if selected_id == 'Q':
            print("Exiting.")
            break
            
        if selected_id not in valid_ids:
            print("Invalid Rep ID. Please try again.")
            continue
        
        email = generate_coaching_email(selected_id)
        
        print("\n" + "="*60)
        print(email)
        print("="*60 + "\n")
        
        input("Press Enter to continue...")