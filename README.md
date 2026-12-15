# Natural Language to Verified SQL Dashboard

An AI-powered dashboard that converts natural language questions into SQL queries, validates them, and displays results through interactive visualizations.

## Features

- User Signup and Login
- Company Database Upload
- Dynamic Database Schema Detection
- Natural Language to SQL Generation using Llama 3.2
- SQL Validation using SQLGlot
- Safe SELECT Query Execution
- Interactive Dashboard and Charts
- Data Table and CSV Export

## Technologies Used

- Python
- Streamlit
- DuckDB
- Llama 3.2
- Ollama
- SQLGlot
- Plotly
- Pandas

## How It Works

1. Manager logs into the application.
2. Uploads a DuckDB database.
3. Enters a question in natural language.
4. Llama generates an SQL query using the database schema.
5. SQLGlot validates the generated query.
6. DuckDB executes the validated query.
7. Results are displayed in tables and charts.

## Installation

```bash
git clone https://github.com/aneeshmohammed385-design/Natural-Language-SQL-Dashboard.git
cd Natural-Language-SQL-Dashboard
python -m pip install -r requirements.txt
```

Install and start Ollama, then pull the model:

```bash
ollama pull llama3.2:3b
```

Run the application:

```bash
python -m streamlit run app.py
```

## Project Status

Local prototype completed. Public deployment and production security improvements are pending.

## Author

Mohammed Anees M S
