import os
import sys
import sqlite3
import pandas as pd

# Fix path to allow importing from utils
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.sql_agent import DatabaseSeeder, TextToSQLTranslator, DataAnalystAgent, DB_PATH

def run_tests():
    print("=== RUNNING UNIT & INTEGRATION TESTS ===")
    
    # 1. Test Database Seeding
    print("\n[Test 1] Initializing and seeding SQLite database...")
    try:
        DatabaseSeeder.initialize_db()
        if not os.path.exists(DB_PATH):
            raise AssertionError(f"Database file not found at expected path: {DB_PATH}")
        print("[OK] Database created successfully.")
    except Exception as e:
        print(f"[FAIL] Test 1 Failed: {e}")
        sys.exit(1)
        
    # Verify tables & counts
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM customers;")
        cust_cnt = cursor.fetchone()[0]
        print(f"  - Customers row count: {cust_cnt} (Expected: 25)")
        if cust_cnt != 25:
            raise AssertionError(f"Expected 25 customers, found {cust_cnt}")
            
        cursor.execute("SELECT COUNT(*) FROM subscriptions;")
        sub_cnt = cursor.fetchone()[0]
        print(f"  - Subscriptions row count: {sub_cnt} (Expected: 21)")
        if sub_cnt != 21:
            raise AssertionError(f"Expected 21 subscriptions, found {sub_cnt}")
            
        cursor.execute("SELECT COUNT(*) FROM transactions;")
        tx_cnt = cursor.fetchone()[0]
        print(f"  - Transactions row count: {tx_cnt} (Expected: 61)")
        if tx_cnt != 61:
            raise AssertionError(f"Expected 61 transactions, found {tx_cnt}")
            
        conn.close()
        print("[OK] Database integrity and row counts match specifications.")
    except Exception as e:
        print(f"[FAIL] Test 1 Data Verification Failed: {e}")
        sys.exit(1)

    # 2. Test Translator Engine
    print("\n[Test 2] Testing Semantic Query Translator matching rules...")
    translator = TextToSQLTranslator()
    test_queries = [
        ("What is our total revenue?", "SUM(amount)"),
        ("Show total revenue per country", "c.country"),
        ("failed transactions", "status = 'failed'"),
        ("What is the average transaction amount?", "AVG(amount)"),
        ("how many customers do we have?", "COUNT(*)"),
        ("List active subscriptions", "status = 'active'"),
        ("monthly revenue trend", "SUBSTR(date, 1, 7)")
    ]
    
    for q, expected_snippet in test_queries:
        sql = translator.translate(q)
        if not sql:
            print(f"  [FAIL] Translation failed for: '{q}'")
            sys.exit(1)
        if expected_snippet.lower() not in sql.lower():
            print(f"  [FAIL] Incorrect SQL generated for '{q}':\n  Generated: {sql}\n  Expected snippet: '{expected_snippet}'")
            sys.exit(1)
        print(f"  - Query: '{q}' -> Translated to valid SQL containing '{expected_snippet}'")
    print("[OK] Translation engine matches all test scenarios.")

    # 3. Test Query Execution and Visual Selection
    print("\n[Test 3] Testing Data Analyst execution and visual profiling...")
    agent = DataAnalystAgent()
    
    try:
        # Test Case 3a: KPI selection (Total Revenue)
        sql_kpi = translator.translate("What is our total revenue?")
        df_kpi = agent.execute_sql(sql_kpi)
        config_kpi = agent.determine_chart_config(df_kpi, sql_kpi)
        print(f"  - Total Revenue Chart Type: {config_kpi['type']} (Expected: kpi)")
        if config_kpi['type'] != 'kpi':
            raise AssertionError(f"Expected kpi chart, got {config_kpi['type']}")
            
        # Test Case 3b: Bar chart selection (Revenue per Country)
        sql_bar = translator.translate("Show total revenue per country")
        df_bar = agent.execute_sql(sql_bar)
        config_bar = agent.determine_chart_config(df_bar, sql_bar)
        print(f"  - Revenue per Country Chart Type: {config_bar['type']} (Expected: bar)")
        if config_bar['type'] != 'bar':
            raise AssertionError(f"Expected bar chart, got {config_bar['type']}")
            
        # Test Case 3c: Line chart selection (Monthly Trend)
        sql_line = translator.translate("monthly revenue trend")
        df_line = agent.execute_sql(sql_line)
        config_line = agent.determine_chart_config(df_line, sql_line)
        print(f"  - Monthly Trend Chart Type: {config_line['type']} (Expected: line)")
        if config_line['type'] != 'line':
            raise AssertionError(f"Expected line chart, got {config_line['type']}")
            
        print("[OK] Visualization auto-profiling works correctly.")
    except Exception as e:
        print(f"[FAIL] Test 3 Failed: {e}")
        sys.exit(1)

    # 4. Test Narrative Insights Generator
    print("\n[Test 4] Testing narrative markdown insights generator...")
    try:
        sql_fail = translator.translate("failed transactions")
        df_fail = agent.execute_sql(sql_fail)
        insights = agent.generate_narrative_insights(df_fail, sql_fail)
        
        # Check if contains standard keywords in markdown
        if "### Billing Operational Alert" not in insights:
            raise AssertionError("Grounded insights for failed transactions did not match pattern.")
        print("  - Generated markdown preview:")
        print("\n".join(insights.split("\n")[:4]))
        print("[OK] Insights generation is grounded and contextual.")
    except Exception as e:
        print(f"[FAIL] Test 4 Failed: {e}")
        sys.exit(1)

    print("\n========================================")
    print(" ALL TESTS PASSED SUCCESSFULLY! ")
    print("========================================")
    sys.exit(0)

if __name__ == "__main__":
    run_tests()
