# RxReasoning: Incentive Comp & AI Coaching

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white)
![Pandas](https://img.shields.io/badge/pandas-%23150458.svg?style=for-the-badge&logo=pandas&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=LangChain&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)

## Project Overview
A comprehensive Data Engineering & AI solution designed to automate **Sales Incentive Compensation (IC)** calculations and generate personalized **AI Coaching** emails for pharmaceutical representatives.

This project mimics a real-world **Pharma Commercial Operations** workflow, moving data from raw transactions to a final payout report, and then using a Large Language Model (LLM) to act as a "Virtual Regional Manager."

---

## Tech Stack & Architecture

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Database** | SQLite | Star Schema Warehouse (Facts & Dimensions). |
| **ETL Pipeline** | Python (Pandas) | Processes raw sales & handles **SCD Type 2** (History). |
| **Logic Core** | Python | Implements complex IC logic (Gates, Accelerators, Payout Curves). |
| **GenAI Agent** | LangChain + Ollama | RAG-based agent that writes personalized emails based on performance. |
| **Dashboard** | Streamlit | Interactive UI for managers to view payouts & trigger AI coaching. |

---

## Key Features

### 1. Advanced Data Modeling (Star Schema)
- Designed a **Fact/Dimension** architecture.
- Implemented **Slowly Changing Dimensions (SCD Type 2)** for `DIM_TERRITORY` to track Rep movements across territories over time.
- **Why:** Ensures historical accuracy when crediting sales to the correct Rep.

### 2. The Incentive Calculation Engine (ETL)
- **Problem:** Raw sales data is granular (transaction-level).
- **Solution:** Aggregated millions of rows into a monthly summary.
- **Business Logic:**
  - **The Gate:** 0% Payout if achievement < 80%.
  - **The Accelerator:** 1.5x Multiplier for every % above 100% target.

### 3. The AI Coaching Agent (Hybrid RAG)
- Uses **Retrieval-Augmented Generation (RAG)** to fetch specific rep performance stats from the SQL Warehouse.
- **Hybrid Engineering:** Critical business logic (Math/Feedback) is calculated in Python to prevent hallucinations, while the LLM handles tone and phrasing.
- Generates a "Manager-style" email:
  - *High Performers:* Congratulates on hitting the "Accelerator."
  - *Low Performers:* Identifies gaps and suggests "Target Doctor" focus.

---

## Screenshots

### 1. The Manager Dashboard
![Dashboard](/screenshots/dash.png)

### 2. The AI Email Generation
![AI Agent](/screenshots/email.png)

---

## How to Run Locally

1. **Clone the Repo**
```bash
git clone https://github.com/dysrea/rxreasoning.git
```
2. **Install Dependencies**
```bash
pip install -r requirements.txt
```
3. **Run the ETL Pipeline**
```bash
python src/etl_engine.py
```
4. **Launch the Dashboard**
```bash
streamlit run src/app.py
```