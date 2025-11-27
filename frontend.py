#Step3: Build Streamlit frontend
import streamlit as st
from main import get_data_from_database

st.set_page_config(
    page_title="AI Data Analyst 2.0",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 AI Data Analyst 2.0")
st.markdown("Ask questions about your data in natural language.")

# Using a form to make hitting "Enter" work nicely
with st.form("query_form"):
    user_query = st.text_area("💬 Enter your question:", placeholder="e.g., Total products sold in 2025")
    submitted = st.form_submit_button("Analyze")

if submitted:
    if user_query.strip() == "":
        st.warning("Please enter a question to analyze.")
    else:
        with st.spinner("Analyzing your query..."):
            # UNPACKING HAPPENS HERE
            # We separate the data (result) from the code (sql_query)
            result, sql_query = get_data_from_database(user_query)

        # 1. Show the SQL Query (The "First Part")
        st.markdown("**📝 Generated SQL Query:**")
        st.code(sql_query, language="sql")
        
        # 2. Show the Answer (The "Second Part")
        st.markdown("**📊 Analysis Result:**")
        
        # Check if result is None (Error) or valid Data
        if result is None:
            st.error("An error occurred.")
        elif hasattr(result, 'empty') and result.empty:
            st.info("Query ran successfully but returned no data.")
        else:
            # Display the data nicely as a table
            st.dataframe(result, hide_index=True)

st.markdown("""
    <style>
    textarea {
        font-size: 16px !important;
    }
    </style>
""", unsafe_allow_html=True)