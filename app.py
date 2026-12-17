
import streamlit as st
import pandas as pd

from ai_engine import generate_sql
from query_engine import execute_query


# Page configuration
st.set_page_config(
    page_title="Local AI Database Assistant",
    page_icon="🤖",
    layout="wide"
)


# Application title
st.title("🤖 Local AI Database Assistant")

st.caption(
    "Ask questions about your PostgreSQL database "
    "using natural language."
)


# Sidebar
with st.sidebar:
    st.header("Database Information")
    st.success("PostgreSQL Connected")
    st.info("AI Model: Qwen 2.5 3B")

    st.divider()

    st.write("Available tables:")
    st.write("- customers")
    st.write("- sales")

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()


# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if "sql" in message:
            st.code(message["sql"], language="sql")

        if "data" in message:
            st.dataframe(
                message["data"],
                use_container_width=True
            )


# User input
question = st.chat_input(
    "Ask your database question..."
)


if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("Generating SQL..."):

            try:
                sql = generate_sql(question)

                st.subheader("Generated SQL")
                st.code(sql, language="sql")

                # Execute validated SQL
                with st.spinner("Executing query..."):

                    result = execute_query(sql)

                if isinstance(result, tuple):

                    columns, rows = result

                    dataframe = pd.DataFrame(
                        rows,
                        columns=columns
                    )

                    st.subheader("Query Results")

                    st.dataframe(
                        dataframe,
                        use_container_width=True
                    )

                    st.success(
                        f"Query executed successfully. "
                        f"{len(dataframe)} records found."
                    )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": "Query executed successfully.",
                        "sql": sql,
                        "data": dataframe
                    })

                else:

                    st.error(result)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": str(result),
                        "sql": sql
                    })

            except Exception as error:

                st.error(f"Error: {error}")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Error: {error}"
                })
