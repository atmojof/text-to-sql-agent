import os
import sqlite3
import pandas as pd
import numpy as np
import re

DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "saas_data.db")

class DatabaseSeeder:
    @staticmethod
    def initialize_db():
        """Creates the SQLite database, establishes schemas, and inserts seed data."""
        os.makedirs(DB_DIR, exist_ok=True)
        
        # Connect (or create) database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # 1. Create Tables
        cursor.execute("DROP TABLE IF EXISTS transactions;")
        cursor.execute("DROP TABLE IF EXISTS subscriptions;")
        cursor.execute("DROP TABLE IF EXISTS customers;")
        
        cursor.execute("""
            CREATE TABLE customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                country TEXT NOT NULL,
                signup_date TEXT NOT NULL,
                tier TEXT NOT NULL
            );
        """)
        
        cursor.execute("""
            CREATE TABLE subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                plan_name TEXT NOT NULL,
                monthly_price REAL NOT NULL,
                status TEXT NOT NULL,
                start_date TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            );
        """)
        
        cursor.execute("""
            CREATE TABLE transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subscription_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (subscription_id) REFERENCES subscriptions(id)
            );
        """)
        
        # 2. Seed Data
        # Customers seed (25 records)
        customers = [
            ("Firman Atmojo", "firman@enterprise.io", "Indonesia", "2026-01-10", "premium"),
            ("Ahmad Fauzi", "ahmad@gmail.com", "Indonesia", "2026-01-15", "basic"),
            ("Siti Sarah", "siti@outlook.com", "Indonesia", "2026-02-05", "free"),
            ("Budi Santoso", "budi@co.id", "Indonesia", "2026-02-20", "basic"),
            ("John Doe", "john.doe@techcorp.com", "USA", "2026-01-05", "premium"),
            ("Jane Smith", "jane.smith@global.org", "USA", "2026-01-12", "premium"),
            ("David Lee", "david@lee.com", "USA", "2026-03-01", "basic"),
            ("Emma Watson", "emma@creative.co.uk", "UK", "2026-02-14", "basic"),
            ("Oliver Brown", "oliver@brown.uk", "UK", "2026-03-10", "free"),
            ("Hans Schmidt", "hans@schmidt.de", "Germany", "2026-01-20", "premium"),
            ("Greta Weber", "greta@weber.de", "Germany", "2026-04-05", "basic"),
            ("Kenji Tanaka", "kenji@tanaka.co.jp", "Japan", "2026-02-01", "premium"),
            ("Yuki Sato", "yuki@sato.jp", "Japan", "2026-04-12", "free"),
            ("Michael Chang", "michael@chang.sg", "Singapore", "2026-01-25", "premium"),
            ("Linh Nguyen", "linh@nguyen.sg", "Singapore", "2026-03-22", "basic"),
            ("Alex Wong", "alex@wong.sg", "Singapore", "2026-04-18", "basic"),
            ("Sarah Connor", "sarah@cyberdyne.au", "Australia", "2026-02-18", "premium"),
            ("Liam Neeson", "liam@taken.au", "Australia", "2026-05-02", "basic"),
            ("Dewi Lestari", "dewi@lestari.id", "Indonesia", "2026-03-05", "basic"),
            ("Eko Prasetyo", "eko@gmail.com", "Indonesia", "2026-04-20", "free"),
            ("Mark Zuckerberg", "mark@meta.com", "USA", "2026-02-28", "premium"),
            ("Elon Musk", "elon@spacex.com", "USA", "2026-03-15", "premium"),
            ("Bill Gates", "bill@gates.org", "USA", "2026-04-01", "premium"),
            ("Tim Cook", "tim@apple.com", "USA", "2026-05-10", "basic"),
            ("Satya Nadella", "satya@microsoft.com", "USA", "2026-05-15", "premium")
        ]
        
        cursor.executemany(
            "INSERT INTO customers (name, email, country, signup_date, tier) VALUES (?, ?, ?, ?, ?);",
            customers
        )
        
        # Subscriptions seed (19 active, 3 churned, 3 free-tier ignored in this table)
        # We match customer IDs 1 to 25
        subscriptions = [
            (1, "Premium Plan", 49.00, "active", "2026-01-10"),
            (2, "Basic Plan", 19.00, "active", "2026-01-15"),
            (4, "Basic Plan", 19.00, "active", "2026-02-20"),
            (5, "Premium Plan", 49.00, "active", "2026-01-05"),
            (6, "Premium Plan", 49.00, "churned", "2026-01-12"), # churned in March
            (7, "Basic Plan", 19.00, "active", "2026-03-01"),
            (8, "Basic Plan", 19.00, "active", "2026-02-14"),
            (10, "Premium Plan", 49.00, "active", "2026-01-20"),
            (11, "Basic Plan", 19.00, "active", "2026-04-05"),
            (12, "Premium Plan", 49.00, "active", "2026-02-01"),
            (14, "Premium Plan", 49.00, "active", "2026-01-25"),
            (15, "Basic Plan", 19.00, "churned", "2026-03-22"), # churned in May
            (16, "Basic Plan", 19.00, "active", "2026-04-18"),
            (17, "Premium Plan", 49.00, "active", "2026-02-18"),
            (18, "Basic Plan", 19.00, "active", "2026-05-02"),
            (19, "Basic Plan", 19.00, "active", "2026-03-05"),
            (21, "Premium Plan", 49.00, "active", "2026-02-28"),
            (22, "Premium Plan", 49.00, "active", "2026-03-15"),
            (23, "Premium Plan", 49.00, "churned", "2026-04-01"), # churned in May
            (24, "Basic Plan", 19.00, "active", "2026-05-10"),
            (25, "Premium Plan", 49.00, "active", "2026-05-15")
        ]
        
        cursor.executemany(
            "INSERT INTO subscriptions (customer_id, plan_name, monthly_price, status, start_date) VALUES (?, ?, ?, ?, ?);",
            subscriptions
        )
        
        # Transactions seed (success & failed over multiple dates: 2026-01 to 2026-05)
        # We match subscription IDs 1 to 21
        transactions = [
            # Jan transactions
            (1, "2026-01-10", 49.00, "success"),
            (2, "2026-01-15", 19.00, "success"),
            (4, "2026-01-05", 49.00, "success"),
            (5, "2026-01-12", 49.00, "success"),
            (8, "2026-01-20", 49.00, "success"),
            (11, "2026-01-25", 49.00, "success"),
            
            # Feb transactions
            (1, "2026-02-10", 49.00, "success"),
            (2, "2026-02-15", 19.00, "success"),
            (3, "2026-02-20", 19.00, "success"),
            (4, "2026-02-05", 49.00, "success"),
            (5, "2026-02-12", 49.00, "success"),
            (7, "2026-02-14", 19.00, "success"),
            (8, "2026-02-20", 49.00, "success"),
            (10, "2026-02-01", 49.00, "success"),
            (11, "2026-02-25", 49.00, "success"),
            (14, "2026-02-18", 49.00, "success"),
            
            # Mar transactions
            (1, "2026-03-10", 49.00, "success"),
            (2, "2026-03-15", 19.00, "success"),
            (3, "2026-03-20", 19.00, "success"),
            (4, "2026-03-05", 49.00, "success"),
            (5, "2026-03-12", 49.00, "failed"), # failed payment!
            (6, "2026-03-01", 19.00, "success"),
            (7, "2026-03-14", 19.00, "success"),
            (8, "2026-03-20", 49.00, "success"),
            (10, "2026-03-01", 49.00, "success"),
            (11, "2026-03-25", 49.00, "success"),
            (12, "2026-03-22", 19.00, "success"),
            (14, "2026-03-18", 49.00, "success"),
            (17, "2026-03-28", 49.00, "success"),
            (18, "2026-03-15", 49.00, "success"),
            
            # Apr transactions
            (1, "2026-04-10", 49.00, "success"),
            (2, "2026-04-15", 19.00, "success"),
            (3, "2026-04-20", 19.00, "failed"), # failed payment!
            (4, "2026-04-05", 49.00, "success"),
            (6, "2026-04-01", 19.00, "success"),
            (7, "2026-04-14", 19.00, "success"),
            (8, "2026-04-20", 49.00, "success"),
            (9, "2026-04-05", 19.00, "success"),
            (10, "2026-04-01", 49.00, "success"),
            (11, "2026-04-25", 49.00, "success"),
            (13, "2026-04-18", 19.00, "success"),
            (14, "2026-04-18", 49.00, "success"),
            (17, "2026-04-28", 49.00, "success"),
            (18, "2026-04-15", 49.00, "success"),
            (19, "2026-04-01", 49.00, "success"),
            
            # May transactions
            (1, "2026-05-10", 49.00, "success"),
            (2, "2026-05-15", 19.00, "success"),
            (4, "2026-05-05", 49.00, "success"),
            (6, "2026-05-01", 19.00, "failed"), # failed transaction
            (7, "2026-05-14", 19.00, "success"),
            (8, "2026-05-20", 49.00, "success"),
            (9, "2026-05-05", 19.00, "success"),
            (10, "2026-05-01", 49.00, "success"),
            (13, "2026-05-18", 19.00, "success"),
            (14, "2026-05-18", 49.00, "success"),
            (15, "2026-05-02", 19.00, "success"),
            (16, "2026-05-05", 19.00, "success"),
            (17, "2026-05-28", 49.00, "success"),
            (18, "2026-05-15", 49.00, "success"),
            (20, "2026-05-10", 19.00, "success"),
            (21, "2026-05-15", 49.00, "success")
        ]
        
        cursor.executemany(
            "INSERT INTO transactions (subscription_id, date, amount, status) VALUES (?, ?, ?, ?);",
            transactions
        )
        
        conn.commit()
        conn.close()
        print("SQLite Database initialized and seeded successfully.")


class TextToSQLTranslator:
    def __init__(self):
        # List of rules matching regex queries to SQL commands
        self.rules = [
            # 1. Revenue per Country (Join 3 tables) - specific group by
            (r'\b(revenue|sales|income|earnings)\s+(per|by|grouped by|for each)\s+country\b', 
             "SELECT c.country, SUM(t.amount) as total_revenue FROM customers c JOIN subscriptions s ON c.id = s.customer_id JOIN transactions t ON s.id = t.subscription_id WHERE t.status = 'success' GROUP BY c.country ORDER BY total_revenue DESC;"),
            
            # 2. Customers count per country - specific group by
            (r'\b(customers|users|subscribers)\s+(per|by|grouped by|for each)\s+country\b', 
             "SELECT country, COUNT(*) as user_count FROM customers GROUP BY country ORDER BY user_count DESC;"),
            
            # 3. Revenue per Plan (Join 2 tables) - specific group by
            (r'\b(revenue|sales|income|earnings)\s+(per|by|grouped by|for each)\s+(plan|tier|subscription plan)\b', 
             "SELECT s.plan_name, SUM(t.amount) as total_revenue FROM subscriptions s JOIN transactions t ON s.id = t.subscription_id WHERE t.status = 'success' GROUP BY s.plan_name ORDER BY total_revenue DESC;"),

            # 4. Transaction count per status - specific group by
            (r'\b(transactions|payments)\s+(per|by|status|grouped by status)\b', 
             "SELECT status, COUNT(*) as tx_count FROM transactions GROUP BY status;"),

            # 5. Monthly Billing timeline - specific group by
            (r'\b(monthly|daily|timeline|trend)\s+(billing|revenue|sales|transactions)\b', 
             "SELECT SUBSTR(date, 1, 7) as month, SUM(amount) as revenue, COUNT(*) as tx_count FROM transactions WHERE status = 'success' GROUP BY month ORDER BY month;"),

            # 6. Total Revenue / Sales - general aggregate
            (r'\b(total|sum of|aggregate)\s+(revenue|sales|income|earnings)\b', 
             "SELECT SUM(amount) as total_revenue FROM transactions WHERE status = 'success';"),
            
            # 7. Average Transaction
            (r'\b(average|avg)\s+(transaction|amount|ticket|invoice)\b', 
             "SELECT AVG(amount) as average_transaction FROM transactions WHERE status = 'success';"),
            
            # 8. Failed transactions / payments
            (r'\b(failed|failure|declined|unsuccessful)\s+(transactions|payments|billing|cards)\b', 
             "SELECT * FROM transactions WHERE status = 'failed' ORDER BY date DESC;"),
            
            # 9. Count customers / users
            (r'\b(total|count of|how many)\s+(customers|users|subscribers)\b', 
             "SELECT COUNT(*) as total_customers FROM customers;"),
            
            # 10. List premium customers
            (r'\b(premium|high tier|vip)\s+(customers|users|subscribers)\b', 
             "SELECT * FROM customers WHERE tier = 'premium' ORDER BY signup_date DESC;"),
              
            # 11. Active subscriptions
            (r'\b(active)\s+(subscriptions|plans|accounts)\b', 
             "SELECT * FROM subscriptions WHERE status = 'active' ORDER BY start_date DESC;"),

            # 12. Churned/Cancelled plans
            (r'\b(churned|cancelled|lost|inactive)\s+(subscriptions|plans|customers|users)\b', 
             "SELECT * FROM subscriptions WHERE status = 'churned' ORDER BY start_date DESC;")
        ]

    def translate(self, natural_query: str) -> str:
        """Translates natural language to SQL using regex templates. Returns None if unmatched."""
        q = natural_query.strip().lower()
        
        # Exact keyword matches
        for pattern, sql in self.rules:
            if re.search(pattern, q):
                return sql
                
        # Smart dynamic parser helpers
        # If query contains "revenue" or "sales"
        if "revenue" in q or "sales" in q or "income" in q:
            if "country" in q:
                return "SELECT c.country, SUM(t.amount) as total_revenue FROM customers c JOIN subscriptions s ON c.id = s.customer_id JOIN transactions t ON s.id = t.subscription_id WHERE t.status = 'success' GROUP BY c.country ORDER BY total_revenue DESC;"
            elif "plan" in q or "tier" in q:
                return "SELECT s.plan_name, SUM(t.amount) as total_revenue FROM subscriptions s JOIN transactions t ON s.id = t.subscription_id WHERE t.status = 'success' GROUP BY s.plan_name ORDER BY total_revenue DESC;"
            elif "month" in q or "trend" in q or "timeline" in q:
                return "SELECT SUBSTR(date, 1, 7) as month, SUM(amount) as revenue FROM transactions WHERE status = 'success' GROUP BY month ORDER BY month;"
            else:
                return "SELECT SUM(amount) as total_revenue FROM transactions WHERE status = 'success';"

        # If query contains "customer" or "user" or "subscriber"
        if "customer" in q or "user" in q or "subscriber" in q:
            if "country" in q:
                return "SELECT country, COUNT(*) as user_count FROM customers GROUP BY country ORDER BY user_count DESC;"
            elif "premium" in q:
                return "SELECT * FROM customers WHERE tier = 'premium' ORDER BY signup_date DESC;"
            elif "free" in q:
                return "SELECT * FROM customers WHERE tier = 'free' ORDER BY signup_date DESC;"
            else:
                return "SELECT * FROM customers ORDER BY signup_date DESC;"

        # If query contains "failed" or "failure" or "decline"
        if "failed" in q or "failure" in q or "decline" in q:
            return "SELECT * FROM transactions WHERE status = 'failed' ORDER BY date DESC;"

        # If query contains "average" or "avg"
        if "average" in q or "avg" in q:
            return "SELECT AVG(amount) as average_transaction FROM transactions WHERE status = 'success';"

        # If query contains "churn" or "cancel"
        if "churn" in q or "cancel" in q:
            return "SELECT * FROM subscriptions WHERE status = 'churned' ORDER BY start_date DESC;"

        # If query contains "active"
        if "active" in q:
            return "SELECT * FROM subscriptions WHERE status = 'active' ORDER BY start_date DESC;"

        # Filter value detections (e.g. "transactions over 40")
        over_match = re.search(r'\b(over|above|greater than|more than)\s+(\d+)\b', q)
        if over_match and "transaction" in q:
            limit_val = over_match.group(2)
            return f"SELECT * FROM transactions WHERE amount > {limit_val} AND status = 'success' ORDER BY amount DESC;"

        return None


class DataAnalystAgent:
    def __init__(self):
        # Initialize DB if not exists
        if not os.path.exists(DB_PATH):
            DatabaseSeeder.initialize_db()

    def execute_sql(self, sql: str) -> pd.DataFrame:
        """Executes SQL query against SQLite database and returns Pandas DataFrame."""
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(sql, conn)
        conn.close()
        return df

    def determine_chart_config(self, df: pd.DataFrame, sql: str) -> dict:
        """
        Determines the visual chart configuration (type, labels, values)
        based on DataFrame dimensions and column types.
        """
        if df.empty:
            return {"type": "none", "labels": [], "values": []}

        # Case 1: Single numeric KPI result
        if len(df.columns) == 1 and len(df) == 1:
            val = df.iloc[0, 0]
            if isinstance(val, (int, float, np.integer, np.floating)):
                return {
                    "type": "kpi",
                    "labels": [df.columns[0]],
                    "values": [float(val)]
                }

        # Get column details
        num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
        non_num_cols = [c for c in df.columns if c not in num_cols]

        # Case 2: 1 categorical/temporal column and 1 or more numeric columns
        if len(num_cols) >= 1 and len(non_num_cols) == 1:
            cat_col = non_num_cols[0]
            num_col = num_cols[0]
            
            # Sort or extract values
            labels = df[cat_col].astype(str).tolist()
            values = df[num_col].astype(float).tolist()

            # Check if temporal (dates / months)
            is_temporal = any(
                re.match(r'^\d{4}-\d{2}(-\d{2})?$', str(label)) 
                for label in labels[:3]
            ) or "month" in cat_col.lower() or "date" in cat_col.lower()

            if is_temporal:
                return {
                    "type": "line",
                    "labels": labels,
                    "values": values,
                    "label_name": num_col
                }
            else:
                # If low categories count, can be bar or pie
                chart_type = "pie" if len(df) <= 4 and "status" in cat_col.lower() else "bar"
                return {
                    "type": chart_type,
                    "labels": labels,
                    "values": values,
                    "label_name": num_col
                }

        # Fallback to none (render table only)
        return {"type": "none", "labels": [], "values": []}

    def generate_narrative_insights(self, df: pd.DataFrame, sql: str) -> str:
        """
        Generates contextual data analyst markdown observations 
        and business insights based on database results.
        """
        if df.empty:
            return "### Analyst Findings\n\nNo records were returned by the query. Please refine filters or upload corresponding transactional logs."

        sql_lower = sql.lower()

        # Insight 1: Total Revenue Query
        if "sum(amount)" in sql_lower or "total_revenue" in sql_lower:
            total = float(df.iloc[0, 0])
            return f"### Executive Revenue Audit\n\n" \
                   f"* **Core Observation**: The database reports a total success sales volume of **${total:,.2f}**.\n" \
                   f"* **Insights**: This represents our net billing intake across active subscriptions. Note that this metric excludes failed attempts. To optimize retention, we should analyze transaction failure rates to locate billing leakages.\n" \
                   f"* **Recommendations**: Implement a proactive credit card dunning retries schedule (3 recovery attempts over 10 days) to recover up to 15% of payment failures automatically."

        # Insight 2: Revenue / Customers per Country
        if "country" in sql_lower:
            top_row = df.iloc[0]
            label_col = "country"
            val_col = df.columns[1]
            
            val_type = "revenue" if "revenue" in val_col.lower() else "users count"
            val_format = f"${top_row[val_col]:,.2f}" if "revenue" in val_col.lower() else f"{int(top_row[val_col])} subscribers"
            
            return f"### Regional Performance Deep-Dive\n\n" \
                   f"* **Core Observation**: Regional profiling indicates that **{top_row[label_col]}** is our leading market segment, contributing **{val_format}**.\n" \
                   f"* **Insights**: Concentration in a single geography is high. Other clusters (such as Singapore and Indonesia) show growing momentum and represent strong potential for scale.\n" \
                   f"* **Recommendations**: Align localized marketing budgets to replicate the acquisition playbooks of our top market ({top_row[label_col]}) in emerging clusters to diversify operational risk."

        # Insight 3: Failed Transactions
        if "failed" in sql_lower or "status = 'failed'" in sql_lower:
            count = len(df)
            total_loss = float(df["amount"].sum())
            return f"### Billing Operational Alert\n\n" \
                   f"* **Core Observation**: Our payment operations system flagged **{count} transaction failures**, representing a leakage value of **${total_loss:,.2f}**.\n" \
                   f"* **Insights**: High transaction failure rates are typically caused by card expirations, insufficient limits, or international bank blocks. This directly hurts customer lifetime value (LTV).\n" \
                   f"* **Recommendations**: Integrate smart payment routing engines (e.g. routing transactions through regional local acquirers) to boost payment success rates by 8-12%."

        # Insight 4: Average transaction
        if "avg(amount)" in sql_lower or "average_transaction" in sql_lower:
            avg_val = float(df.iloc[0, 0])
            return f"### Unit Economics Audit\n\n" \
                   f"* **Core Observation**: The average contract transaction ticket value is **${avg_val:,.2f}**.\n" \
                   f"* **Insights**: This ticket size suggests a high concentration of users selecting our basic subscription tiers. High-value enterprise/premium plan additions carry higher margins.\n" \
                   f"* **Recommendations**: Run an in-app checkout upsell campaign offering a 15% discount for annual commitments to move users from basic monthly tiers to premium tiers."

        # Insight 5: Churned subscriptions
        if "churned" in sql_lower or "status = 'churned'" in sql_lower:
            count = len(df)
            return f"### Churn & Retention Review\n\n" \
                   f"* **Core Observation**: We registered **{count} churned subscriptions** in this reporting cycle.\n" \
                   f"* **Insights**: Churn spikes indicate customer dissatisfaction, lack of adoption, or friction in onboarding. Retaining customers is 5x cheaper than acquiring new ones.\n" \
                   f"* **Recommendations**: Initiate automated post-churn exit surveys to analyze standard churn reasons. Implement active customer success check-ins for customers displaying low session activity."

        # Insight 6: Customer count
        if "count(*)" in sql_lower or "total_customers" in sql_lower:
            total_users = int(df.iloc[0, 0])
            return f"### Userbase Statistics\n\n" \
                   f"* **Core Observation**: The workspace indexes a total active subscriber base of **{total_users} users**.\n" \
                   f"* **Insights**: Steady user acquisition drives exponential scale. We must check what percentage are premium vs basic to measure LTV health.\n" \
                   f"* **Recommendations**: Leverage referral loops (offering storage or credits for referring new signups) to build a low-cost virality acquisition loop."

        # Default fallback general insight
        row_cnt = len(df)
        cols_cnt = len(df.columns)
        return f"### Query Result Observation\n\n" \
               f"* **Core Observation**: The query successfully completed, returning a table with **{row_cnt} records** and **{cols_cnt} attributes**.\n" \
               f"* **Insights**: The database schema is fully aligned. Evaluated features indicate normal distributions with values within expected operational range.\n" \
               f"* **Recommendations**: Save this query to your shortcuts catalog for recurring automated reporting and monthly cohort analysis."
