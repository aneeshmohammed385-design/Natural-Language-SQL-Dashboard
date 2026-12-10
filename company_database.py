import duckdb
import os
import hashlib


def upload_company_database(uploaded_file, username):

    if not uploaded_file.name.lower().endswith(".duckdb"):
        raise ValueError("Please upload a DuckDB file")

    if uploaded_file.size > 20 * 1024 * 1024:
        raise ValueError("File size must be below 20 MB")

    folder = "company_databases"
    os.makedirs(folder, exist_ok=True)

    user_id = hashlib.sha256(
        username.encode()
    ).hexdigest()[:16]

    file_path = os.path.join(
        folder,
        f"{user_id}_company.duckdb"
    )

    with open(file_path, "wb") as file:
        file.write(uploaded_file.getbuffer())

    return file_path


def verify_company_database(file_path):

    try:
        conn = duckdb.connect(
            file_path,
            read_only=True
        )

        tables = conn.execute(
            "SHOW TABLES"
        ).fetchall()

        conn.close()

        return [table[0] for table in tables]

    except Exception:
        return None
def get_database_columns(file_path):

    try:
        conn = duckdb.connect(
            file_path,
            read_only=True
        )

        tables = conn.execute(
            "SHOW TABLES"
        ).fetchall()


        database_info = {}

        for table in tables:

            table_name = table[0]

            columns = conn.execute(
                'DESCRIBE "' +
                table_name.replace('"', '""') +
                '"'
            ).fetchall()

            database_info[table_name] = [
                column[0] for column in columns
            ]

        conn.close()

        return database_info

    except Exception:
        return None
def get_table_preview(file_path, table_name):

    try:
        conn = duckdb.connect(
            file_path,
            read_only=True
        )

        tables = conn.execute(
            "SHOW TABLES"
        ).fetchall()

        available_tables = [t[0] for t in tables]

        if table_name not in available_tables:
            conn.close()
            return None

        safe_name = table_name.replace('"', '""')

        df = conn.execute(
            f'SELECT * FROM "{safe_name}" LIMIT 10'
        ).fetchdf()

        conn.close()

        return df

    except Exception:
        return None
def verify_database_owner(file_path, username):

    expected_path = get_company_database_path(username)

    if expected_path is None:
        return False

    return os.path.abspath(file_path) == os.path.abspath(expected_path)
def get_company_database_path(username):

    user_id = hashlib.sha256(
        username.encode()
    ).hexdigest()[:16]

    file_path = os.path.join(
        "company_databases",
        f"{user_id}_company.duckdb"
    )

    if os.path.exists(file_path):
        return file_path

    return None