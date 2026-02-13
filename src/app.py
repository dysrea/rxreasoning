import streamlit as st
import pandas as pd
import sqlite3
from src.ai_agent import generate_coaching_email
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', 'data', 'warehouse.db')
st.set_page_config(page_title="RxReasoning Dashboard", layout="wide")

def load_data():
    conn = sqlite3.connect(DB_PATH)
    query = """
    SELECT 
        f.Rep_ID, 
        r.Name, 
        f.Total_Sales, 
        f.Target, 
        f.Achievement_Pct, 
        f.Incentive_Payout 
    FROM FACT_INCENTIVE f
    JOIN DIM_REP r ON f.Rep_ID = r.Rep_ID
    WHERE f.Month = '2025-01'
    ORDER BY f.Total_Sales DESC
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# LAYOUT
st.title("RxReasoning: Sales Performance & Coaching")
st.markdown("### Pharma Sales Performance Dashboard - January 2025")

df = load_data()

# TOP ROW
total_payout = df['Incentive_Payout'].sum()
avg_achievement = df['Achievement_Pct'].mean() * 100
top_performer = df.iloc[0]['Name']

col1, col2, col3 = st.columns(3)
col1.metric("Total Payout (Jan)", f"₹{total_payout:,.0f}")
col2.metric("Avg Achievement", f"{avg_achievement:.1f}%")
col3.metric("Top Performer", top_performer)

st.divider()

# MAIN DATA TABLE
st.subheader("Rep Performance Leaderboard")
st.dataframe(
    df.style.format({
        "Total_Sales": "₹{:,.0f}", 
        "Target": "₹{:,.0f}", 
        "Achievement_Pct": "{:.1%}",
        "Incentive_Payout": "₹{:,.0f}"
    })
)

st.divider()

st.subheader("AI Agent Coach")

c1, c2 = st.columns([1, 2])

with c1:
    st.info("Select a Rep to generate a personalized coaching email using GenAI.")
    selected_rep_name = st.selectbox("Choose a Representative:", df['Name'])
    
    # Find the ID for the selected name
    selected_rep_id = df[df['Name'] == selected_rep_name]['Rep_ID'].values[0]
    
    if st.button("Generate Email 🚀"):
        with st.spinner(f"Consulting the Playbook for {selected_rep_name}..."):
            email_content = generate_coaching_email(selected_rep_id)
            st.session_state['generated_email'] = email_content

with c2:
    if 'generated_email' in st.session_state:
        st.success("Email Generated Successfully!")
        st.text_area("Draft Email:", value=st.session_state['generated_email'], height=300)
    else:
        st.write("Select a rep and click Generate.")