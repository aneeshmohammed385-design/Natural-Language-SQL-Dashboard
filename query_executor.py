
import duckdb
from sql_validator import validate_sql
from company_database import get_database_columns


def execute_query(query, database_path="company_sales.duckdb"):

    conn = None

    try:
        # CONNECT TO SELECTED DATABASE
        conn = duckdb.connect(
            database_path,
            read_only=True
        )

        # GET DATABASE SCHEMA
        database_schema = get_database_columns(
            database_path
        )

        if database_schema is None:
            return None, "Unable to read database schema."

        # VALIDATE SQL USING DATABASE SCHEMA
        is_valid, message = validate_sql(
            query,
            database_schema
        )

        if not is_valid:
            return None, message

        # EXECUTE VALIDATED QUERY
        result = conn.execute(query).fetchdf()

        return result, "Query executed successfully!"

    except Exception as e:

        return None, f"Execution error: {e}"

    finally:

        if conn is not None:
            conn.close()
