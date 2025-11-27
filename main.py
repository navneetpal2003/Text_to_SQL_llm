#Step1: Extract Schema
import streamlit as st
import sqlite3
import pandas as pd
from sqlalchemy import create_engine, inspect
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
import json
import re

DB_NAME = "test.db" 
DB_URL = f"sqlite:///{DB_NAME}"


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

    llm = ChatGroq(
        model_name="llama-3.3-70b-versatile", 
        groq_api_key=st.secrets["GROQ_API_KEY"],
        temperature=0
    )
    
    chain = prompt_template | llm

    try:
        response = chain.invoke({"schema": schema, "user_prompt": prompt})
        content = response.content
        
        match = re.search(r"```sql(.*?)```", content, re.DOTALL | re.IGNORECASE)
        if match:
            sql = match.group(1).strip()
        else:
            
            sql = content.replace("```", "").strip()
            
        
        sql = re.sub(r"^SQL Query:\s*", "", sql, flags=re.IGNORECASE)
            
        return sql
    except Exception as e:
        return f"Error generating SQL: {e}"

def get_data_from_database(prompt):
    """
    Main pipeline: Schema -> AI -> SQL -> Execution
    """
    
    schema = extract_schema(DB_URL)
    
   
    sql_query = text_to_sql(schema, prompt)
    
   
    if "Error" in sql_query:
        return None, sql_query

   
    try:
        conn = sqlite3.connect(DB_NAME) 
        results_df = pd.read_sql_query(sql_query, conn)
        conn.close()
        
        return results_df, sql_query
    except Exception as e:
        return None, f"SQL Error: {e}\n\nGenerated Query: {sql_query}"