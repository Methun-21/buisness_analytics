<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0B1020,55:1E3A8A,100:8B5CF6&height=190&section=header&text=Smart%20Enterprise%20Analytics&fontSize=42&fontColor=E6EDF7&fontAlignY=38&desc=Multi-Agent%20NL-to-SQL%20%C2%B7%20FastAPI%20%C2%B7%20React%20%C2%B7%20Gemini&descSize=16&descAlignY=58&animation=fadeIn" width="100%" alt="Smart Enterprise Analytics"/>

</div>

# Smart Enterprise Analytics Agent 🤖📊

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-v0.110.0-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-v18-61DAFB?logo=react&logoColor=white)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-v5-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-orange?logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/)

An autonomous, multi-agent AI system designed to democratize business intelligence. Business users can query enterprise databases in plain English, and the system coordinates specialized AI agents to parse intent, validate safety, dynamically write and execute SQL queries, determine optimal visualizations, render interactive charts, and write analytical summaries.

---

## 🛠️ Key Architectural Highlights

*   **Decoupled Agentic Pipeline**: Separate, highly specialized LLM agents (Intent Detection, SQL Writer, Chart Selector, Insights Analyst) coordinated in a unified data flow by a central Python manager.
*   **Self-Healing SQL Loop**: If the database throws a syntax or execution error, the coordinator automatically captures the traceback and passes it back to the SQL agent to repair and re-run, resolving ~80% of runtime hallucinations.
*   **Security & Safety Guardrails**: A dual-layer security check blocks destructive queries (`DELETE`, `DROP`, `UPDATE`) and prevents SQL injection using strict read-only database connections and keyword validators.
*   **Schema Explorer**: An interactive collapsible menu tree displaying table columns, keys, and types dynamically synced from the database.
*   **Reasoning Chain Logs Console**: A timestamped step-by-step execution trail showing the thought process, latency, and outputs of individual agents in the frontend UI.
*   **Premium Glassmorphic Dashboard**: A glowing dark-themed interface built using custom Vanilla CSS tokens, micro-animations, and responsive layouts.

---

## 🏗️ System Architecture & Data Flow

```mermaid
graph TD
    User([Business User]) -->|Natural Language Query| Frontend[React Web App]
    Frontend -->|POST /api/query| Backend[FastAPI Backend]
    
    subgraph Multi-Agent Reasoning Core
        Backend -->|1. Detect intent & check safety| Intent[Intent Agent]
        Intent -->|2. Generate read-only SQL| SQL[SQL Generation Agent]
        SQL -->|3. Run SQL query| SQLite[(SQLite Database)]
        SQLite -->|4. Query Result DataFrame| Viz[Visualizer Agent]
        SQLite -->|4. Query Result DataFrame| Analyst[Analyst Insights Agent]
    end
    
    SQL -.->|Self-Healing Retry if SQL fails| SQL
    Viz -->|Plotly Configuration| Backend
    Analyst -->|Markdown Insights & Action items| Backend
    Backend -->|Payload + reasoning logs| Frontend
    Frontend -->|Render Charts & Summaries| User
```

---

## 📂 Project Structure

```
buisness_analytics/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── intent.py        # Classifies user query and blocks unsafe commands
│   │   │   ├── sql_gen.py       # Writes read-only SQLite/Snowflake dialect queries
│   │   │   ├── visualizer.py    # Chooses optimal chart type and coordinates
│   │   │   ├── analyst.py       # Analyzes data in Pandas, returns summaries & actions
│   │   │   └── coordinator.py   # Orchestrates agents & handles self-healing loop
│   │   ├── database.py          # Seed script and SQLite connections manager
│   │   ├── llm_connector.py     # Modern google-genai SDK wrapper (Gemini 2.5 Flash)
│   │   └── main.py              # FastAPI application server entrypoint
│   ├── requirements.txt         # Backend Python packages
│   ├── .env.example             # Template for API keys
│   └── verify_system.py         # Automated CLI testing suite
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Sidebar.tsx      # Database schema explorer
│   │   │   └── PlotlyChart.tsx  # Plotly.js chart renderer wrapper
│   │   ├── App.tsx              # Main UI control dashboard
│   │   ├── index.css            # Custom CSS Glassmorphic design system
│   │   └── main.tsx             # React entrypoint
│   └── package.json             # Frontend Node packages
└── README.md                    # Project documentation
```

---

## 🚀 Setup & Execution Guide

### 1. Prerequisites
*   Python 3.10+ (tested on Python 3.13.7)
*   Node.js 18+

### 2. Backend Setup
1. Navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and configure your Gemini API Key:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
   *(Note: If no API key is specified, the system automatically falls back to a rule-based Mock responder so you can demo the application instantly!)*
4. Run the automated verification tests to seed the sample database and check agent routines:
   ```bash
   python verify_system.py
   ```
5. Start the FastAPI development server:
   ```bash
   python -m uvicorn app.main:app --reload
   ```
   The backend API will run at `http://127.0.0.1:8000`. You can view interactive Swagger docs at `http://127.0.0.1:8000/docs`.

### 3. Frontend Setup
1. Navigate to the `frontend/` directory:
   ```bash
   cd ../frontend
   ```
2. Install Node packages:
   ```bash
   npm install
   ```
3. Start the Vite React development server:
   ```bash
   npm run dev
   ```
   Open your browser to `http://localhost:5173` to interact with the dashboard.

---

## 🧪 Evaluation & Testing (`verify_system.py`)

The system includes a custom test harness to validate agent coordination, SQL compilation success rates, and safety. Run the tests in the `backend/` directory using:
```bash
python verify_system.py
```
This script tests:
1. **Safety Guardrails**: Validates that prompt injections attempting to run `DROP` or `DELETE` commands are correctly intercepted and blocked.
2. **Intent Routing**: Confirms that non-database metadata queries are correctly recognized as `GENERAL_QUERY` and handled by the Analyst agent directly.
3. **Agent Integration & Self-Healing**: Validates the coordinator flow by executing ground-truth queries, verifying the chart selectors, and checking error-repair routines.

---

## Snowflake Cloud Warehouse Integration

Since the database layer is fully decoupled from the agent logic, you can swap the local SQLite database for a production cloud warehouse like **Snowflake** in just two steps:

1. Install the Snowflake connector in `backend/requirements.txt`:
   ```bash
   pip install snowflake-connector-python
   ```
2. Update the `get_db_connection()` function in `backend/app/database.py` to establish a Snowflake session instead of SQLite:
   ```python
   import snowflake.connector

   def get_db_connection():
       return snowflake.connector.connect(
           user=os.getenv("SNOWFLAKE_USER"),
           password=os.getenv("SNOWFLAKE_PASSWORD"),
           account=os.getenv("SNOWFLAKE_ACCOUNT"),
           warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
           database=os.getenv("SNOWFLAKE_DATABASE"),
           schema=os.getenv("SNOWFLAKE_SCHEMA")
       )
   ```
   Because our SQL Generator Agent queries table metadata dynamically, the pipeline will immediately adapt to your Snowflake tables!
