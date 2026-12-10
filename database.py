
import duckdb

conn = duckdb.connect("company_sales.duckdb")

# Create sales table
conn.execute("""
CREATE TABLE IF NOT EXISTS sales (
    order_id INTEGER,
    product VARCHAR,
    category VARCHAR,
    sales DOUBLE,
    quantity INTEGER,
    order_date DATE
)
""")

# Add order_date column if it does not exist
columns = conn.execute("DESCRIBE sales").fetchdf()["column_name"].tolist()

if "order_date" not in columns:
    conn.execute("ALTER TABLE sales ADD COLUMN order_date DATE")

conn.execute("""
UPDATE sales SET order_date = CASE order_id
    WHEN 101 THEN '2026-11-01'
    WHEN 102 THEN '2026-11-03'
    WHEN 103 THEN '2026-11-05'
    WHEN 104 THEN '2026-11-07'
    WHEN 105 THEN '2026-11-09'
    WHEN 106 THEN '2026-11-11'
    WHEN 107 THEN '2026-11-13'
    WHEN 108 THEN '2026-11-15'
    WHEN 109 THEN '2026-11-17'
    WHEN 110 THEN '2026-11-19'
END
""")


print("Database structure updated successfully!")

result = conn.execute("SELECT * FROM sales").fetchdf()
print(result)

conn.close()
