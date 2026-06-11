import os
import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

# Import the agent and seeder from utils
from utils.sql_agent import DatabaseSeeder, TextToSQLTranslator, DataAnalystAgent, DB_PATH

app = FastAPI(
    title="QueryInsight API",
    description="Backend for the Text-to-SQL Data Analyst Agent",
    version="1.0.0"
)

# Enable CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    query: str
    sql: Optional[str]
    columns: List[str]
    results: List[Dict[str, Any]]
    chart: Dict[str, Any]
    insights: str
    thoughts: List[str]
    error: Optional[str] = None

# Initialize Agent and Translator
agent = DataAnalystAgent()
translator = TextToSQLTranslator()

@app.on_event("startup")
def startup_event():
    # Make sure DB is initialized and seeded
    DatabaseSeeder.initialize_db()

@app.get("/api/schema")
def get_schema():
    """Retrieves SQLite tables, columns, and foreign key relationships."""
    if not os.path.exists(DB_PATH):
        DatabaseSeeder.initialize_db()
        
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Get list of tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        tables = [row[0] for row in cursor.fetchall()]
        
        schema = {}
        for table in tables:
            # Get columns info
            cursor.execute(f"PRAGMA table_info({table});")
            columns_info = cursor.fetchall()
            
            # Get foreign key info
            cursor.execute(f"PRAGMA foreign_key_list({table});")
            fk_info = cursor.fetchall()
            fkeys = {fk[3]: {"to_table": fk[2], "to_column": fk[4]} for fk in fk_info}
            
            schema[table] = []
            for col in columns_info:
                col_name = col[1]
                col_type = col[2]
                is_pk = bool(col[5])
                
                col_data = {
                    "name": col_name,
                    "type": col_type,
                    "pk": is_pk,
                    "fk": fkeys.get(col_name, None)
                }
                schema[table].append(col_data)
                
        conn.close()
        return schema
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/query", response_model=QueryResponse)
def execute_query(request: QueryRequest):
    """Translates a natural language query into SQL, executes it, and profiles the result."""
    query_text = request.query.strip()
    thoughts = []
    
    thoughts.append(f"Received natural language query: '{query_text}'")
    
    # Translate
    thoughts.append("Activating Semantic Query Translator...")
    sql = translator.translate(query_text)
    
    if not sql:
        thoughts.append("WARNING: No predefined regex pattern or semantic rule matched this query.")
        return QueryResponse(
            query=query_text,
            sql=None,
            columns=[],
            results=[],
            chart={"type": "none", "labels": [], "values": []},
            insights="### Analysis Failed\n\nI was unable to translate your question into a valid SQL query. Try asking something like:\n* *'What is our total revenue?'*\n* *'Show total revenue per country'* \n* *'List active subscriptions'* \n* *'Show billing timeline'* \n* *'List failed transactions'*",
            thoughts=thoughts,
            error="Translation failed. Query did not match any analytical template."
        )
    
    thoughts.append(f"Successfully translated to SQL: '{sql}'")
    thoughts.append("Executing SQL query against SQLite 'saas_data.db'...")
    
    try:
        df = agent.execute_sql(sql)
        row_count = len(df)
        thoughts.append(f"Query executed successfully. Returned {row_count} rows.")
        
        # Convert df to JSON serializable structures
        # Pandas replacement of NaNs to None for JSON compatibility
        df = df.replace({np.nan: None})
        columns = list(df.columns)
        results = df.to_dict(orient="records")
        
        # Determine Chart Configuration
        thoughts.append("Analyzing columns and data distributions to determine optimal visualization type...")
        chart_config = agent.determine_chart_config(df, sql)
        thoughts.append(f"Auto-selected visualization type: '{chart_config.get('type', 'none').upper()}'")
        
        # Generate Markdown Narrative Insights
        thoughts.append("Synthesizing data findings and generating narrative business insights...")
        insights = agent.generate_narrative_insights(df, sql)
        thoughts.append("Insights generation complete.")
        
        return QueryResponse(
            query=query_text,
            sql=sql,
            columns=columns,
            results=results,
            chart=chart_config,
            insights=insights,
            thoughts=thoughts
        )
        
    except Exception as e:
        thoughts.append(f"ERROR: Execution failed. Detail: {str(e)}")
        return QueryResponse(
            query=query_text,
            sql=sql,
            columns=[],
            results=[],
            chart={"type": "none", "labels": [], "values": []},
            insights=f"### Database Execution Error\n\nAn error occurred while executing the generated SQL query:\n\n```\n{str(e)}\n```",
            thoughts=thoughts,
            error=str(e)
        )


@app.post("/api/reset")
def reset_database():
    """Drops tables and re-seeds the SQLite database."""
    try:
        DatabaseSeeder.initialize_db()
        return {"status": "success", "message": "Database re-seeded successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount frontend static files directory
# Note: It must be mounted last so API routes are matched first
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

os.makedirs(static_dir, exist_ok=True)
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
