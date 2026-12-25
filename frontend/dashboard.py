import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.api_client import (
    query_backend,
    query_sql_assistant,
    FrontendAPIError
)


st.set_page_config(
    page_title="QueryPilot",
    page_icon="📊",
    layout="wide"
)

mode = st.sidebar.radio(
    "Application mode",
    [
        "Database Analytics",
        "SQL Assistant"
    ]
)


if mode == "SQL Assistant":

    st.title("QueryPilot — SQL Assistant")

    st.caption(
        "Generate SQL queries for learning, "
        "development and interview preparation."
    )

    st.sidebar.info(
        "This mode generates SQL examples "
        "without connecting to a database."
    )

    with st.sidebar:

        st.subheader("Example questions")

        st.markdown("""
        - Find the fifth-highest salary.
        - Find duplicate employee records.
        - Explain INNER JOIN with an example.
        - Find employees earning above average.
        - Write a query using window functions.
        """)

    with st.form("sql_assistant_form"):

        dialect = st.selectbox(
            "SQL dialect",
            ["MySQL", "PostgreSQL", "SQLite"]
        )

        question = st.text_area(
            "Enter your SQL question",
            placeholder=(
                "Write an SQL query to find "
                "the fifth-highest-paid employee."
            ),
            max_chars=1000,
            height=140
        )

        submitted = st.form_submit_button(
            "Generate SQL",
            type="primary"
        )

    if submitted:

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            with st.spinner("Generating SQL example..."):

                try:

                    sql = query_sql_assistant(
                        question,
                        dialect.lower()
                    )

                    st.subheader("Generated SQL")

                    st.code(
                        sql,
                        language="sql"
                    )

                    st.info(
                        "This SQL is an educational example. "
                        "It has not been validated against "
                        "or executed on a database."
                    )

                except (
                    ValueError,
                    FrontendAPIError
                ) as exc:

                    st.error(str(exc))

    st.stop()
def unique_columns(columns):

    result = []
    used = set()

    for index, column in enumerate(columns, start=1):

        base = column or f"Column {index}"
        name = base
        suffix = 2

        while name in used:
            name = f"{base} ({suffix})"
            suffix += 1

        result.append(name)
        used.add(name)

    return result


# Sidebar

with st.sidebar:

    st.header("QueryPilot")

    st.caption("Local AI-powered business analytics")

    st.divider()

    st.subheader("Example questions")

    st.markdown("""
    - How many customers are registered?
    - Which city has the most customers?
    - Show revenue by product category.
    - Who are the top five customers by spending?
    - Show completed-order revenue by month.
    """)

    st.divider()

    st.subheader("Environment")

    st.write("Model: Llama 3.2")
    st.write("Database: SQLite")
    st.write("Inference: Local")
    st.write("Database access: Read-only")


# Main header

st.title("QueryPilot")

st.caption(
    "Ask questions about your business data "
    "using natural language."
)


# Session state

if "query_result" not in st.session_state:

    st.session_state.query_result = None

if "last_question" not in st.session_state:

    st.session_state.last_question = ""


# Question form

with st.form("query_form"):

    question = st.text_area(
        "Ask your database",
        placeholder=(
            "Which product category generates "
            "the highest revenue?"
        ),
        max_chars=1000,
        height=110
    )

    submitted = st.form_submit_button(
        "Run query",
        type="primary"
    )


if submitted:

    # Clear the previous result before a new request
    st.session_state.query_result = None

    st.session_state.last_question = ""

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        with st.spinner(
            "Generating and executing SQL..."
        ):

            try:

                result = query_backend(question)

                st.session_state.query_result = result

                st.session_state.last_question = (
                    question.strip()
                )

            except (
                FrontendAPIError,
                ValueError
            ) as exc:

                st.error(str(exc))


# Display query results

result = st.session_state.query_result


if result is not None:

    st.divider()

    st.subheader("Query results")

    st.text(st.session_state.last_question)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Rows returned",
        result.row_count
    )

    col2.metric(
        "Columns",
        len(result.columns)
    )

    col3.metric(
        "Execution mode",
        "Read-only"
    )

    if result.truncated:

        st.warning(
            "Results have been limited to 100 rows."
        )

    dataframe = pd.DataFrame(
        result.rows,
        columns=unique_columns(result.columns)
    )

    table_tab, sql_tab, chart_tab = st.tabs(
        [
            "Results table",
            "Generated SQL",
            "Visualization"
        ]
    )


    # Results table

    with table_tab:

        if dataframe.empty:

            st.info(
                "The query returned no records."
            )

        else:

            st.dataframe(
                dataframe,
                width="stretch",
                hide_index=True
            )


    # Generated SQL

    with sql_tab:

        st.code(
            result.sql,
            language="sql"
        )


    # Visualization

    with chart_tab:

        numeric_columns = [

            column

            for column in dataframe.columns

            if pd.api.types.is_numeric_dtype(
                dataframe[column]
            )
        ]

        if (
            len(dataframe) < 2
            or not numeric_columns
            or len(dataframe.columns) < 2
        ):

            st.info(
                "This result does not contain enough "
                "data for a meaningful chart."
            )

        else:

            chart_type = st.selectbox(
                "Chart type",
                ["Bar chart", "Line chart"]
            )

            y_axis = st.selectbox(
                "Y-axis",
                numeric_columns
            )

            x_options = [
                column
                for column in dataframe.columns
                if column != y_axis
            ]

            x_axis = st.selectbox(
                "X-axis",
                x_options
            )

            if chart_type == "Bar chart":

                figure = px.bar(
                    dataframe,
                    x=x_axis,
                    y=y_axis,
                    color_discrete_sequence=["#2563EB"]
                )

            else:

                figure = px.line(
                    dataframe,
                    x=x_axis,
                    y=y_axis,
                    markers=True,
                    color_discrete_sequence=["#2563EB"]
                )

            figure.update_layout(
                height=400
            )

            st.plotly_chart(
                figure,
                width="stretch"
            )

            if result.truncated:

                st.caption(
                    "The chart represents only "
                    "the returned rows."
                )

else:

    st.info(
        "Enter a business question to get started."
    )


st.divider()

st.caption(
    "QueryPilot • Local AI • Synthetic business data"
)