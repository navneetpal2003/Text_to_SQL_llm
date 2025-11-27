
import streamlit as st
from main import get_data_from_database

st.set_page_config(
    page_title="AI Text to SQL",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 AI Text to SQL")
st.markdown("Ask questions about your data in natural language.")

with st.form("query_form"):
    user_query = st.text_area("💬 Enter your question:", placeholder="e.g., Total products sold in 2025")
    submitted = st.form_submit_button("Analyze")

if submitted:
    if user_query.strip() == "":
        st.warning("Please enter a question to analyze.")
    else:
        with st.spinner("Analyzing your query..."):
            
            result, sql_query = get_data_from_database(user_query)


        st.markdown("**📝 Generated SQL Query:**")
        st.code(sql_query, language="sql")
        
        st.markdown("**📊 Analysis Result:**")
        
        if result is None:
            st.error("An error occurred.")
        elif hasattr(result, 'empty') and result.empty:
            st.info("Query ran successfully but returned no data.")
        else:
            
            st.dataframe(result, hide_index=True)

st.markdown("""
    <style>
    textarea {
        font-size: 16px !important;
    }
    </style>
""", unsafe_allow_html=True)