from dotenv import load_dotenv
load_dotenv()  # Load environment variables from a .env file

import streamlit as st
import os
import sqlite3
import google.generativeai as genai

# Function to validate API key
def validate_api_key(api_key):
    """Test if the API key is valid and has quota available"""
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        response = model.generate_content("Test", 
            generation_config={'max_output_tokens': 5})
        return True, "API key is valid!"
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "quota" in error_msg.lower():
            return False, "⚠️ API quota exceeded! Your key has reached its usage limit."
        elif "401" in error_msg or "invalid" in error_msg.lower():
            return False, "❌ Invalid API Key!"
        elif "403" in error_msg:
            return False, "❌ API Key forbidden!"
        else:
            return False, f"❌ Error: {error_msg[:200]}"

# Streamlit app setup
st.set_page_config(page_title="SQL Query Generator", page_icon="🤖")

# Initialize session state
if 'api_key' not in st.session_state:
    st.session_state.api_key = os.environ.get("GOOGLE_API_KEY", "")
if 'api_key_valid' not in st.session_state:
    st.session_state.api_key_valid = False
if 'show_api_input' not in st.session_state:
    st.session_state.show_api_input = False

# Validate on first load
if not st.session_state.api_key_valid and st.session_state.api_key:
    is_valid, message = validate_api_key(st.session_state.api_key)
    st.session_state.api_key_valid = is_valid
    if not is_valid:
        st.session_state.show_api_input = True

# Show API key input if needed
if st.session_state.show_api_input or not st.session_state.api_key_valid:
    st.warning("🔑 API Key Configuration Required")
    st.info("""
    **Enter your Google Gemini API key:**
    - Get free key from: https://ai.google.dev/
    - Click "Get API Key" → "Create API Key in new project"
    """)
    
    new_api_key = st.text_input("Google Gemini API Key:", type="password", placeholder="AIza...")
    
    col1, col2 = st.columns([1, 3])
    with col1:
        if st.button("✅ Validate Key", type="primary"):
            if new_api_key:
                with st.spinner("Validating..."):
                    is_valid, message = validate_api_key(new_api_key)
                    if is_valid:
                        st.session_state.api_key = new_api_key
                        st.session_state.api_key_valid = True
                        st.session_state.show_api_input = False
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
            else:
                st.error("Please enter an API key!")
    
    with col2:
        st.caption("**Common Issues:** Quota exceeded? Wait 24hrs or get new key. Invalid? Check for typos.")
    
    st.stop()

# Configure validated API key
genai.configure(api_key=st.session_state.api_key)

# Function to interact with the Gemini model and get an SQL query back
def get_gemini_response(question, prompt):
    try:
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        response = model.generate_content([prompt[0], question])
        return response.text, None
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "quota" in error_msg.lower():
            return None, "quota_exceeded"
        elif "401" in error_msg or "403" in error_msg:
            return None, "invalid_key"
        else:
            return None, str(e)

# Function to actually run the SQL query against the SQLite database
def read_sql_query(sql, db):
    conn = sqlite3.connect(db)  # Connect to the SQLite database
    cur = conn.cursor()
    try:
        cur.execute(sql)  # Execute the query
        rows = cur.fetchall()  # Get the results
    except sqlite3.Error as e:
        rows = [(str(e),)]  # In case of error, return it as part of the result
    finally:
        conn.close()  # Always close the connection
    return rows

# Define the prompt that tells the AI how to generate SQL queries from natural language
prompt = [
    """
    You are an assistant skilled in converting natural language to SQL queries.
    The SQL database is called 'STUDENT' and has the following columns: NAME, CLASS, SECTION.

    Example queries:
    1. "How many entries are in the database?"
       SQL: SELECT COUNT(*) FROM STUDENT;
    
    2. "Show me the students in the Data Science class."
       SQL: SELECT * FROM STUDENT WHERE CLASS = 'Data Science';

    Make sure the SQL query doesn't have any backticks or the word 'sql' in it.
    """
]

# Streamlit app setup
st.set_page_config(page_title="SQL Query Generator")
st.title("SQL Query Generator with Gemini AI")
st.write("Enter a question related to the 'STUDENT' database, and this app will generate the corresponding SQL query.")

# Text input field for the user's question
question = st.text_input("Your question:")

# Button to submit the question
submit = st.button("Generate SQL Query")

# When the button is pressed and the user has entered a question
if submit and question:
    # Show a spinner while the AI is generating the SQL query
    with st.spinner("Generating SQL query..."):
        # Call the function to get the SQL query
        generated_sql, error = get_gemini_response(question, prompt)
        
        if error:
            if error == "quota_exceeded":
                st.error("⚠️ **API Quota Exceeded!**")
                st.warning("""
                Your API key has reached its usage limit. You can:
                - Wait 24 hours for quota reset
                - Use a different API key (click button below)
                - Get a new free key from: https://ai.google.dev/
                """)
                if st.button("🔑 Change API Key"):
                    st.session_state.show_api_input = True
                    st.rerun()
            elif error == "invalid_key":
                st.error("❌ **API Key Invalid!**")
                st.warning("Your API key is expired or invalid.")
                if st.button("🔑 Update API Key"):
                    st.session_state.show_api_input = True
                    st.rerun()
            else:
                st.error(f"Error: {error}")
        else:
            st.write(f"**Generated SQL Query:** `{generated_sql}`")

            # Execute the query against the SQLite database
            st.write("Running query against the database...")
            query_result = read_sql_query(generated_sql, "student.db")

            # Display the results of the query
            st.subheader("Results:")
            if query_result:
                for row in query_result:
                    st.write(row)
            else:
                st.write("No results found, or there was an error in your query.")
else:
    st.info("Please enter a question to generate an SQL query.")

# Sidebar with API key management
with st.sidebar:
    st.header("⚙️ Settings")
    
    if st.session_state.api_key_valid:
        st.success("✅ API Key: Active")
        masked = st.session_state.api_key[:10] + "..." + st.session_state.api_key[-4:]
        st.caption(f"Key: {masked}")
    else:
        st.error("❌ API Key: Invalid")
    
    if st.button("🔑 Change API Key"):
        st.session_state.show_api_input = True
        st.rerun()
    
    st.divider()
    
    st.header("📖 Help")
    st.markdown("""
    **How to use:**
    1. Enter your question
    2. Click "Generate SQL Query"
    3. View results
    
    **API Issues?**
    - Quota exceeded: Wait 24hrs
    - Invalid key: Get from ai.google.dev
    - Click "Change API Key" to update
    """)

# Basic styling for the app (nothing too fancy)
st.markdown(
    """
    <style>
        .stButton>button {
            background-color: #28a745;
            color: white;
        }
        .css-1d391kg {
            background-color: #f9f9f9;
        }
    </style>
    """, unsafe_allow_html=True
)
