#Step1: Extract Schema
import streamlit as st
import sqlite3
import pandas as pd
from sqlalchemy import create_engine, inspect
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
import json
import re

# --- CONFIGURATION ---
DB_NAME = "test.db" 
DB_URL = f"sqlite:///{DB_NAME}"

# --- FUNCTIONS ---

def extract_schema(db_url):
    """
    Extracts table names and columns to send to the AI.
    """
    try:
        engine = create_engine(db_url)
        inspector = inspect(engine)
        schema = {}

        for table_name in inspector.get_table_names():
            columns = inspector.get_columns(table_name)
            schema[table_name] = [col['name'] for col in columns]
        return json.dumps(schema)
    except Exception as e:
        return json.dumps({"error": str(e)})

def text_to_sql(schema, prompt):
    """
    Generates SQL using the Groq Llama 3.3 model.
    """
    SYSTEM_PROMPT = """
    You are an expert SQL generator. 
    1. Look at the Schema below. 
    2. ONLY use the exact table names and column names from the Schema.
    3. Output ONLY the SQL query. No markdown, no "Here is the code".
    4. Do not provide explanations or conversational text.
    """
    
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("user", "Schema:\n{schema}\n\nQuestion: {user_prompt}\n\nSQL Query:")
    ])

    # UPDATED: Using Llama 3.3 70B (Official Replacement)
    llm = ChatGroq(
        model_name="llama-3.3-70b-versatile", 
        groq_api_key=st.secrets["GROQ_API_KEY"],
        temperature=0
    )
    
    chain = prompt_template | llm

    try:
        response = chain.invoke({"schema": schema, "user_prompt": prompt})
        content = response.content
        
        # --- CLEANING LOGIC ---
        # Extract code from markdown blocks if present (```sql ... ```)
        match = re.search(r"```sql(.*?)```", content, re.DOTALL | re.IGNORECASE)
        if match:
            sql = match.group(1).strip()
        else:
            # Fallback: Remove all backticks and trim if it's just raw code
            sql = content.replace("```", "").strip()
            
        # Extra safety: remove any leading "SQL Query:" text if the model outputs it
        sql = re.sub(r"^SQL Query:\s*", "", sql, flags=re.IGNORECASE)
            
        return sql
    except Exception as e:
        return f"Error generating SQL: {e}"

def get_data_from_database(prompt):
    """
    Main pipeline: Schema -> AI -> SQL -> Execution
    """
    # 1. Get Schema
    schema = extract_schema(DB_URL)
    
    # 2. Generate SQL
    sql_query = text_to_sql(schema, prompt)
    
    # Check if AI failed
    if "Error" in sql_query:
        return None, sql_query

    # 3. Execute SQL safely
    try:
        conn = sqlite3.connect(DB_NAME) 
        results_df = pd.read_sql_query(sql_query, conn)
        conn.close()
        
        return results_df, sql_query
    except Exception as e:
        return None, f"SQL Error: {e}\n\nGenerated Query: {sql_query}"