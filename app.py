
print("Natural Language to Verified SQL Dashboard")

import streamlit as st
import duckdb
import plotly.express as px
import hashlib
from company_database import (
    upload_company_database,
    verify_company_database,
    get_database_columns,
    get_table_preview,
    get_company_database_path,
    verify_database_owner
)
# PASSWORD HASHING
def make_hash(password):
    return hashlib.sha256(password.encode()).hexdigest()

# USER REGISTRATION
def register_user(username, password):

    existing_user = user_conn.execute(
        "SELECT username FROM users WHERE username = ?",
        [username]
    ).fetchone()

    if existing_user:
        return False

    user_conn.execute(
        "INSERT INTO users VALUES (?, ?)",
        [username, make_hash(password)]
    )

    return True
#check login 
def check_login(username, password):
    result = user_conn.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        [username]
    ).fetchone()

    if result and result[0] == make_hash(password):
        return True

    return False

st.set_page_config(
    page_title="Verified SQL Dashboard",
    layout="wide"
)

# Sidebar Navigation
st.sidebar.title("Navigation")

if st.session_state.get("logged_in", False):
    options = [
    "Home",
    "Dashboard",
    "Sales Analysis",
    "Data Table",
    "Help",
    "Company Database"
]
else:
    options = ["Sign In"]

page = st.sidebar.radio(
    "Go to",
    options,
    key="navigation"
)
if st.session_state.get("logged_in", False):

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()
# custom display
st.markdown("""
<style>
.stApp {
    background-color: #0B1315;
}
h1, h2, h3 {
    color: #2DD4BF !important;
}
.stMetric {
    background-color: #132226;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #14B8A6;
}
[data-testid="stMetricValue"] {
    color: #5EEAD4 !important;
}
.stButton > button {
    background-color: #14B8A6;
    color: #042F2E !important;
    font-weight: 600;
    border-radius: 8px;
    border: none;
}
.stButton > button:hover {
    background-color: #2DD4BF;
}
[data-testid="stSidebar"] {
    background-color: #0F1A1D;
    border-right: 1px solid #1E353B;
}
p, label {
    color: #E6F4F1;
}
</style>
""", unsafe_allow_html=True)
# USER DATABASE
user_conn = duckdb.connect("users.duckdb")

user_conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username VARCHAR PRIMARY KEY,
        password_hash VARCHAR
    )
""")
# Connect to Database
conn = duckdb.connect("company_sales.duckdb", read_only=True)

df = conn.execute("SELECT * FROM sales").fetchdf()
df["order_date"] = df["order_date"].dt.date

# Common Filters
st.sidebar.subheader("Sales Filters")

start_date = st.sidebar.date_input(
    "Start Date",
    value=df["order_date"].min()
)

end_date = st.sidebar.date_input(
    "End Date",
    value=df["order_date"].max()
)

categories = ["All Categories"] + sorted(
    df["category"].unique().tolist()
)

selected_category = st.sidebar.selectbox(
    "Select Category",
    categories
)

filtered_df = df[
    (df["order_date"] >= start_date) &
    (df["order_date"] <= end_date)
]

if selected_category != "All Categories":
    filtered_df = filtered_df[
        filtered_df["category"] == selected_category
    ]
# SIGN IN PAGE
if page == "Sign In":

    st.title("Welcome!")

    auth_option = st.radio(
        "Choose Option",
        ["Sign In", "Sign Up"],
        horizontal=True
    )

    if auth_option == "Sign In":

        st.subheader("Welcome Back!")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if check_login(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.page = "Home"
                st.success("Login Successful!")
            else:
                st.error("Invalid Username or Password")

    elif auth_option == "Sign Up":

        st.subheader("Create New Account")

        new_username = st.text_input("Create Username")
        new_password = st.text_input(
            "Create Password", type="password"
        )
        confirm_password = st.text_input(
            "Confirm Password", type="password"
        )

        if st.button("Sign Up"):

            if not new_username or not new_password:
                st.warning("Please fill all fields")

            elif new_password != confirm_password:
                st.error("Passwords do not match")

            elif register_user(new_username, new_password):
                st.success("Account Created Successfully!")

            else:
                st.error("Username already exists")
# HOME PAGE
if page == "Home":

    st.markdown(
        "<h1 style='text-align:center;'>"
        "Natural Language to Verified SQL Dashboard"
        "</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<h3 style='text-align:center;'>"
        "AI-Powered Business Analytics"
        "</h3>",
        unsafe_allow_html=True
    )

    st.divider()

    col1, col2 = st.columns(2)

    if not filtered_df.empty:

        top_product = filtered_df.loc[
            filtered_df["sales"].idxmax(), "product"
        ]

        category_sales = filtered_df.groupby("category")["sales"].sum()
        best_category = category_sales.idxmax()

        col1.subheader("Top Selling Product")
        col1.success(top_product)

        col2.subheader("Best Performing Category")
        col2.success(best_category)

    else:
        st.warning("No sales data available.")

    st.divider()

    st.subheader("About Our Project")

    st.write("""
    This project helps users analyze business sales data
    using simple natural language questions.

    It converts user questions into SQL queries and
    validates them using SQLGlot before execution.

    The results are displayed through interactive
    dashboards, charts and data tables.

    Our goal is to make database analysis easier
    for non-technical users.
    """)

# DASHBOARD PAGE
if page == "Dashboard":

    st.title("Dashboard")
    st.subheader("AI-Powered Business Analytics Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Products", len(filtered_df))
    col2.metric("Total Sales", f"₹{filtered_df['sales'].sum():,.0f}")
    col3.metric("Total Quantity", int(filtered_df["quantity"].sum()))

    st.subheader("Top Selling Product")

    if not filtered_df.empty:
        top_product = filtered_df.loc[
            filtered_df["sales"].idxmax(), "product"
        ]
        top_sales = filtered_df["sales"].max()

        st.success(
            f"{top_product} | Sales: ₹{top_sales:,.0f}"
        )
    else:
        st.warning("No sales data available for this selection.")
            # Best Performing Category

    st.subheader("Best Performing Category")

    if not filtered_df.empty:
        category_sales = filtered_df.groupby("category")["sales"].sum()

        best_category = category_sales.idxmax()
        best_sales = category_sales.max()

        st.success(
            f"{best_category} | Sales: ₹{best_sales:,.0f}"
        )
    else:
        st.warning("No category data available.")

# SALES ANALYSIS PAGE
elif page == "Sales Analysis":

    st.title("Sales Analysis")
    st.subheader("Ask your question")

    user_question = st.text_input(
        "Enter your question in English"
    )

    if user_question:

        st.write("Your Question:", user_question)

        from query_executor import execute_query
        from company_database import (
            get_company_database_path,
            get_database_columns
        )
        from llama_sql import generate_sql

        username = st.session_state.get("username")
        database_path = get_company_database_path(username)

        if database_path is None:

            st.warning("Please upload your company database first.")

        else:

            try:

                database_schema = get_database_columns(database_path)

                if database_schema is None:

                    st.error("Unable to read database schema.")

                else:

                    schema_text = "\n".join(
                        f"Table: {table} ({', '.join(columns)})"
                        for table, columns in database_schema.items()
                    )

                    query = generate_sql(
                        user_question,
                        schema_text
                    )

                    st.subheader("Generated SQL")
                    st.code(query, language="sql")

                    result, message = execute_query(
                        query,
                        database_path
                    )

                    if result is None:

                        st.error(message)

                    else:

                        st.success("SQL Validation Passed!")
                        st.success(message)

                        st.subheader("Query Result")

                        st.dataframe(
                            result,
                            use_container_width=True
                        )

                        if len(result.columns) >= 2:

                            x_col = result.columns[0]
                            y_col = result.columns[1]

                            if result[y_col].dtype.kind in "iuf":

                                fig = px.bar(
                                    result,
                                    x=x_col,
                                    y=y_col,
                                    title=f"{y_col} by {x_col}",
                                    text=y_col
                                )

                                st.plotly_chart(
                                    fig,
                                    use_container_width=True
                                )

            except Exception as e:

                st.error(f"AI Query Error: {e}")

    # CSV DOWNLOAD
    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Sales Data as CSV",
        data=csv,
        file_name="sales_report.csv",
        mime="text/csv"
    )
# DATA TABLE PAGE
elif page == "Data Table":

    st.title("Sales Data Table")
    st.subheader("Sales Data in Selected Date Range")

    st.dataframe(filtered_df, use_container_width=True)

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Sales Data as CSV",
        data=csv,
        file_name="sales_report.csv",
        mime="text/csv"
    )
# HELP PAGE
elif page == "Help":

    st.title("Help & Guide")

    st.subheader("About Our Website")

    st.write("""
    Our website helps users analyze sales data using simple English questions.
    It converts user requests into SQL queries, validates them, and displays
    results through interactive dashboards and charts.
    """)

    st.divider()

    st.subheader("How It Works")

    st.markdown("""
    **1. Sign Up / Sign In**

    Create an account and log in to access the dashboard.

    **2. Dashboard**

    View total sales, orders and product information.

    **3. Ask Questions**

    Enter sales-related questions in simple English.

    **4. SQL Validation**

    SQL queries are checked before execution.

    **5. View Results**

    See results in tables, bar charts and line charts.

    **6. Download Data**

    Download filtered sales data as a CSV file.
    """)

    st.divider()

    st.subheader("Created By")

    st.write("**Name:** MOHAMMED ANEES M S")
    st.write("**Department:** Artificial Intelligence and Data Science")
    st.write("**College:** VSB College of Engineering and Technology")

    st.caption("Thank you for using our website!")

# COMPANY DATABASE PAGE
elif page == "Company Database":

    st.title("Company Database Upload")
    st.success("TEST: Company Database Page Working")
    st.write("UPLOAD TEST")

    st.write(
        "Upload your company's DuckDB database "
        "to store it under your account."
    )

    # GET LOGGED-IN USERNAME
    username = st.session_state.get("username")

    st.write("Logged-in Username:", username)

    if username:

        # --------------------------------
        # DISPLAY PREVIOUSLY SAVED DATABASE
        # --------------------------------

        saved_path = get_company_database_path(username)

        if saved_path and verify_database_owner(
            saved_path, username
        ):

            st.success(
                "Previously Uploaded Database Found!"
            )

            saved_tables = verify_company_database(
                saved_path
            )

            if saved_tables is None:

                st.error(
                    "Unable to read the saved database."
                )

            elif saved_tables:

                st.subheader("Saved Database Tables")

                for table in saved_tables:

                    st.write("📁", table)

                    preview_df = get_table_preview(
                        saved_path, table
                    )

                    if preview_df is not None:

                        st.dataframe(
                            preview_df,
                            use_container_width=True
                        )

            else:

                st.info("No tables found in saved database.")

        else:

            st.info(
                "No previously uploaded database found."
            )

        st.divider()

        # --------------------------------
        # UPLOAD NEW DATABASE
        # --------------------------------

        st.subheader("Upload New Company Database")

        uploaded_file = st.file_uploader(
            "Choose your Company Database",
            type=["duckdb"],
            key="company_database_uploader"
        )

        if uploaded_file is not None:

            st.info(
                "File selected: " + uploaded_file.name
            )

            if st.button("Upload Database"):

                try:

                    file_path = upload_company_database(
                        uploaded_file,
                        username
                    )

                    # VERIFY DATABASE
                    tables = verify_company_database(
                        file_path
                    )

                    if tables is None:

                        st.error(
                            "Unable to read this database."
                        )

                    else:

                        st.success(
                            "Company Database Uploaded Successfully!"
                        )

                        if tables:

                            st.subheader(
                                "Available Database Tables"
                            )

                            for table in tables:

                                st.write("📁", table)

                                preview_df = get_table_preview(
                                    file_path, table
                                )

                                if preview_df is not None:

                                    st.dataframe(
                                        preview_df,
                                        use_container_width=True
                                    )

                        else:

                            st.info(
                                "No tables found in this database."
                            )

                except ValueError as e:

                    st.error(str(e))

                except Exception as e:

                    st.error(
                        "Database upload failed: " + str(e)
                    )

    else:

        st.warning("Please login first.")

conn.close()