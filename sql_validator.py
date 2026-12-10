
import sqlglot
from sqlglot import exp


def validate_sql(query, database_schema=None):

    try:

        if database_schema is None:
            database_schema = {
                "sales": [
                    "order_id",
                    "product",
                    "category",
                    "sales",
                    "quantity",
                    "order_date"
                ]
            }

        schema = {
            table.lower(): [
                column.lower() for column in columns
            ]
            for table, columns in database_schema.items()
        }

        parsed = sqlglot.parse_one(
            query,
            dialect="duckdb"
        )

        if not isinstance(parsed, exp.Select):
            return False, "Only SELECT queries are allowed!"

        tables = list(parsed.find_all(exp.Table))

        if not tables:
            return False, "No database table found!"

        referenced_tables = set()
        alias_map = {}

        for table in tables:

            table_name = table.name.lower()

            if table_name not in schema:
                return False, f"Unauthorized table: {table_name}"

            referenced_tables.add(table_name)

            alias_map[table.alias_or_name.lower()] = table_name

        # GET SELECT ALIASES
        select_aliases = set()

        for projection in parsed.expressions:

            if isinstance(projection, exp.Alias):
                select_aliases.add(
                    projection.args["alias"].name.lower()
                )

        # CHECK COLUMNS
        for column in parsed.find_all(exp.Column):

            column_name = column.name.lower()

            if column_name == "*":
                continue

            if not column.table and column_name in select_aliases:
                continue

            if column.table:

                table_name = alias_map.get(
                    column.table.lower()
                )

                if table_name is None:
                    return False, f"Unknown table alias: {column.table}"

                if column_name not in schema[table_name]:
                    return False, f"Invalid column: {column_name}"

            else:

                valid_columns = set()

                for table_name in referenced_tables:
                    valid_columns.update(schema[table_name])

                if column_name not in valid_columns:
                    return False, f"Invalid column: {column_name}"

        return True, "SQL query is valid!"

    except Exception as e:

        return False, f"Invalid SQL: {e}"
# SAMPLE DATABASE TESTS
print(validate_sql(
    "SELECT product, sales FROM sales"
))

print(validate_sql(
    "DELETE FROM sales"
))

print(validate_sql(
    "SELECT unknown_column FROM sales"
))
