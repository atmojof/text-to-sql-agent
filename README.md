# QueryInsight AI: Conversational Data Analyst Console

QueryInsight AI is a zero-dependency, local **Text-to-SQL Data Analyst Agent** that translates natural language queries into executable SQLite syntax, executes it, auto-selects appropriate visual representation charts, and synthesizes executive business summaries. 

It features a full-stack implementation running a **FastAPI** backend and a high-fidelity, interactive **Glassmorphic Obsidian** dark mode dashboard.

---

## 🌟 Key Features

1. **Natural Language to SQL Translator**: Parses plain English queries (e.g. *"Show revenue per country"*, *"What is our average ticket size?"*) using a rule-based regex compiler mapping keywords and synonyms (sales, users, churn, failures) to precise SQL commands.
2. **Interactive Database Schema Accordion**: Sidebar schema catalog loading live table attributes, column types, primary key (`PK`) labels, and foreign key (`FK`) links.
3. **Agent Thought Logger**: Retro CRT-style console logging reasoning steps (parsing input, checking schemas, executing SQL, formatting visuals, compiling insights) in real-time.
4. **Adaptive Chart selector**: Scans DataFrame columns and shapes to dynamically determine the optimal display:
   - **KPI Card** with a count-up transition for single metric totals.
   - **Bar Chart** for categorical comparisons.
   - **Line Chart** with fill-area gradients for monthly or temporal trends.
   - **Pie Chart** for proportional divisions (e.g. billing statuses).
   - **Raw Data Table** with paginated row highlights and currency formatter support.
5. **Contextual Narrative Insights**: Synthesizes grounded observations and operational recommendations based on output data (warning on high transaction failure, advice on country sales volume, etc.).

---

## 📊 Database Schema

The SQLite database is pre-seeded with **60+ rows** representing a SaaS subscription model:

```mermaid
erDiagram
    customers ||--o{ subscriptions : "has"
    subscriptions ||--o{ transactions : "makes"

    customers {
        int id PK
        string name
        string email
        string country
        string signup_date
        string tier
    }
    subscriptions {
        int id PK
        int customer_id FK
        string plan_name
        float monthly_price
        string status
        string start_date
    }
    transactions {
        int id PK
        int subscription_id FK
        string date
        float amount
        string status
    }
```

---

## 🚀 Getting Started

### 📋 Prerequisites
- Python 3.9+
- PIP

### 🔧 Local Installation
1. Navigate to the project root:
   ```bash
   cd text-to-sql-agent
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the development server:
   ```bash
   python -m uvicorn main:app --reload --port 8000
   ```

4. Open the application in your browser:
   [http://localhost:8000](http://localhost:8000)

---

## 🐳 Running with Docker

1. Build the Docker image:
   ```bash
   docker build -t text-to-sql-agent .
   ```

2. Spin up the container:
   ```bash
   docker run -p 8000:8000 text-to-sql-agent
   ```

3. Access the service at `http://localhost:8000`.

---

## 🛣️ API Reference

### `GET /api/schema`
Fetches the tables, column attributes, and primary/foreign key mappings dynamically from the active SQLite database structure.
* **Response**: A mapped dictionary of tables containing columns array schema data.

### `POST /api/query`
Receives a plain English question, compile and runs the query pipeline.
* **Payload**: `{"query": "Show revenue per country"}`
* **Response**:
  - `query`: Original search query.
  - `sql`: Translated SQL syntax.
  - `columns`: Array of header columns returned.
  - `results`: Row dict values list.
  - `chart`: Mapped visual type (`kpi` | `bar` | `line` | `pie` | `none`), labels array, and matching value array.
  - `insights`: Grounded markdown insights string.
  - `thoughts`: Diagnostic execution log array.

### `POST /api/reset`
Re-initializes the sqlite tables (`customers`, `subscriptions`, `transactions`) and seeds fresh transaction values.

---

## 🛠️ Verification & Testing

Verify correctness by running the local verification test suite:
```bash
python verify_sql.py
```
This tests database structure initialization, translation compiler matches, chart profiling output configurations, and markdown content generators.
