from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import os
import sqlite3
import google.generativeai as genai
import time
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

from modules.rag_system import RAGSystem
from modules.query_optimizer import QueryOptimizer
from modules.security_validator import SQLValidator
from modules.sql_agent import SQLAgent
from modules.multimodal_interface import MultiModalInterface
from modules.caching import QueryCache, SmartCache
from databases.setup_databases import get_database_info

# Function to validate API key
def validate_api_key(api_key):
    """Test if the API key is valid and has quota available"""
    try:
        genai.configure(api_key=api_key)
        # Try a simple API call to validate
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        response = model.generate_content("Hello", 
            generation_config={'max_output_tokens': 10})
        return True, "API key is valid and working!"
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "quota" in error_msg.lower():
            return False, "⚠️ API Key quota exceeded! You've reached your usage limit."
        elif "401" in error_msg or "invalid" in error_msg.lower():
            return False, "❌ Invalid API Key! Please check your key."
        elif "403" in error_msg:
            return False, "❌ API Key forbidden! Check your permissions."
        else:
            return False, f"❌ API Error: {error_msg[:200]}"

st.set_page_config(
    page_title="Text-to-SQL System",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state for API key
if 'api_key' not in st.session_state:
    st.session_state.api_key = os.environ.get("GOOGLE_API_KEY", "AIzaSyBHqAbDNfSB-BsQGu6TGH6b-4YAhPDJ6wc")
if 'api_key_valid' not in st.session_state:
    st.session_state.api_key_valid = False
if 'show_api_input' not in st.session_state:
    st.session_state.show_api_input = False

# Validate API key on first load
if not st.session_state.api_key_valid and st.session_state.api_key:
    is_valid, message = validate_api_key(st.session_state.api_key)
    st.session_state.api_key_valid = is_valid
    if not is_valid:
        st.session_state.show_api_input = True

# Show API key input section if needed
if st.session_state.show_api_input or not st.session_state.api_key_valid:
    st.warning("🔑 API Key Configuration Required")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.info("""
        **Your API key has an issue. Please enter a valid Google Gemini API key:**
        - Get your free API key from: https://ai.google.dev/
        - Click "Get API Key" → "Create API Key in new project"
        """)
        
        new_api_key = st.text_input(
            "Enter your Google Gemini API Key:",
            type="password",
            value="",
            placeholder="AIza..."
        )
        
        if st.button("🔄 Validate & Use This Key", type="primary"):
            if new_api_key:
                with st.spinner("Validating API key..."):
                    is_valid, message = validate_api_key(new_api_key)
                    
                    if is_valid:
                        st.session_state.api_key = new_api_key
                        st.session_state.api_key_valid = True
                        st.session_state.show_api_input = False
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
                        st.warning("Please check your API key and try again.")
            else:
                st.error("Please enter an API key!")
    
    with col2:
        st.markdown("### 📚 Help")
        st.markdown("""
        **Common Issues:**
        
        🔴 **Quota Exceeded**
        - Wait 24 hours for reset
        - Or create new API key
        
        🔴 **Invalid Key**
        - Check for typos
        - Ensure key is active
        
        🔴 **No Balance**
        - Free tier: 60 req/min
        - Check usage dashboard
        """)
    
    st.stop()

# Configure with validated API key
genai.configure(api_key=st.session_state.api_key)

@st.cache_resource
def init_components():
    rag = RAGSystem()
    optimizer = QueryOptimizer()
    validator = SQLValidator()
    agent = SQLAgent(validator, optimizer)
    multimodal = MultiModalInterface()
    cache = SmartCache()
    return rag, optimizer, validator, agent, multimodal, cache

try:
    rag, optimizer, validator, agent, multimodal, cache = init_components()
except Exception as e:
    st.error(f"❌ Error initializing components: {str(e)}")
    if "quota" in str(e).lower() or "429" in str(e):
        st.session_state.api_key_valid = False
        st.session_state.show_api_input = True
        st.rerun()
    st.stop()

st.title("🤖 Text-to-SQL System")

tabs = st.tabs([
    "Query Generator", 
    "Visualizations", 
    "Agent Mode",
    "Upload Data",
    "Security",
    "Analytics"
])

db_metadata = get_database_info()

with tabs[0]:
    st.header("Query Generator")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        question = st.text_area(
            "Enter your question:",
            placeholder="e.g., Show me students in Computer Science with marks above 85",
            height=100
        )
    
    with col2:
        st.write("**Available Databases:**")
        for db_name, info in db_metadata.items():
            with st.expander(f"{db_name}"):
                st.write(info['description'])
    
    use_rag = st.checkbox("Use RAG", value=True)
    use_cache = st.checkbox("Enable Cache", value=True)
    
    if st.button("Generate Query", type="primary"):
        if question:
            with st.spinner("Processing..."):
                start_time = time.time()
                
                if use_rag:
                    relevant_dbs = rag.select_relevant_database(question, db_metadata)
                    st.info(f"Selected: {', '.join(relevant_dbs)}")
                else:
                    relevant_dbs = list(db_metadata.keys())
                
                primary_db = relevant_dbs[0]
                db_path = f"databases/{primary_db}"
                
                if use_rag:
                    prompt = rag.build_enhanced_prompt(question, db_metadata, relevant_dbs)
                else:
                    prompt = f"Generate SQL for: {question}\nDatabase: {primary_db}"
                
                try:
                    model = genai.GenerativeModel('gemini-2.0-flash-exp')
                    response = model.generate_content(prompt)
                    generated_sql = response.text.strip()
                    generated_sql = generated_sql.replace('```sql', '').replace('```', '').strip()
                except Exception as e:
                    error_msg = str(e)
                    if "429" in error_msg or "quota" in error_msg.lower():
                        st.error("⚠️ **API Quota Exceeded!**")
                        st.warning("""
                        Your API key has reached its usage limit. You can:
                        1. Wait for quota reset (usually 24 hours)
                        2. Use a different API key (click "Change API Key" in sidebar)
                        3. Get a new free key from: https://ai.google.dev/
                        """)
                        if st.button("🔑 Change API Key Now"):
                            st.session_state.show_api_input = True
                            st.rerun()
                        st.stop()
                    elif "401" in error_msg or "403" in error_msg:
                        st.error("❌ **API Key Authentication Failed!**")
                        st.warning("Your API key is invalid or expired. Please update it.")
                        if st.button("🔑 Update API Key"):
                            st.session_state.show_api_input = True
                            st.rerun()
                        st.stop()
                    else:
                        st.error(f"API Error: {error_msg}")
                        st.stop()
                
                st.code(generated_sql, language='sql')
                
                validation = validator.validate_query(generated_sql)
                
                if validation['is_valid'] and validation['is_safe']:
                    st.success(f"Query validated - Risk: {validation['risk_level']}")
                    
                    cached_result = cache.base_cache.get(generated_sql, db_path) if use_cache else None
                    
                    if cached_result:
                        results = cached_result['results']
                        st.info(f"Retrieved from cache ({cached_result['cache_age_seconds']:.1f}s ago)")
                    else:
                        try:
                            conn = sqlite3.connect(db_path)
                            cursor = conn.cursor()
                            cursor.execute(generated_sql)
                            results = cursor.fetchall()
                            columns = [desc[0] for desc in cursor.description]
                            conn.close()
                            
                            execution_time = time.time() - start_time
                            
                            if use_cache and cache.should_cache(generated_sql, execution_time, len(results)):
                                cache.base_cache.set(generated_sql, db_path, results, execution_time)
                            
                            st.success(f"Executed in {execution_time:.2f}s")
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                            results = None
                    
                    if results:
                        st.write(f"**Results ({len(results)} rows):**")
                        
                        conn = sqlite3.connect(db_path)
                        cursor = conn.cursor()
                        cursor.execute(generated_sql)
                        columns = [desc[0] for desc in cursor.description]
                        conn.close()
                        
                        import pandas as pd
                        df = pd.DataFrame(results, columns=columns)
                        st.dataframe(df, use_container_width=True)
                        
                        with st.expander("Optimization Report"):
                            opt_report = optimizer.get_optimization_report(
                                generated_sql, db_path, primary_db
                            )
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                st.metric("Complexity", opt_report['complexity'])
                            with col2:
                                st.metric("Score", opt_report['performance_score'])
                            
                            st.write("**Explanation:**")
                            st.write(opt_report['explanation'])
                            
                            st.write("**Suggestions:**")
                            for suggestion in opt_report['suggestions']:
                                st.write(suggestion)
                        
                        if use_rag:
                            rag.add_to_history(question, generated_sql, primary_db, True)
                    
                else:
                    st.error("❌ Query validation failed!")
                    for error in validation['errors']:
                        st.error(f"  • {error}")
                    for warning in validation['warnings']:
                        st.warning(f"  • {warning}")
        else:
            st.warning("Please enter a question")

with tabs[1]:
    st.header("Visualizations")
    
    st.write("Execute a query first to see visualizations.")
    
    if 'results' in locals() and results:
        chart_types = multimodal.suggest_visualizations(results, columns)
        
        selected_chart = st.selectbox("Chart Type:", chart_types)
        
        if st.button("Generate"):
            viz_result = multimodal.generate_visualization(results, columns, selected_chart)
            
            if viz_result['success']:
                st.plotly_chart(viz_result['figure'], use_container_width=True)
            else:
                st.error(f"Error: {viz_result['error']}")
        
        with st.expander("Data Summary"):
            summary = multimodal.get_data_summary(results, columns)
            st.json(summary)
        
        st.write("**Export:**")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("CSV"):
                filepath = multimodal.export_results(results, columns, 'csv')
                st.success(f"Saved: {filepath}")
        with col2:
            if st.button("Excel"):
                filepath = multimodal.export_results(results, columns, 'excel')
                st.success(f"Saved: {filepath}")
        with col3:
            if st.button("JSON"):
                filepath = multimodal.export_results(results, columns, 'json')
                st.success(f"Saved: {filepath}")
    else:
        st.info("Run a query first.")

with tabs[2]:
    st.header("Agent Mode")
    st.write("Handles complex queries with self-correction.")
    
    agent_question = st.text_area(
        "Complex question:",
        placeholder="e.g., Which class has highest average marks and who is top student?",
        height=100
    )
    
    if st.button("Execute", type="primary"):
        if agent_question:
            with st.spinner("Processing..."):
                relevant_dbs = rag.select_relevant_database(agent_question, db_metadata)
                primary_db = relevant_dbs[0]
                db_path = f"databases/{primary_db}"
                
                schema_context = rag.build_enhanced_prompt(agent_question, db_metadata, relevant_dbs)
                
                result = agent.execute_with_retry(agent_question, schema_context, db_path)
                
                if result['success']:
                    st.success(f"Success in {result['attempts']} attempt(s)")
                    
                    st.code(result['sql'], language='sql')
                    
                    if result['final_attempt']['results']:
                        import pandas as pd
                        conn = sqlite3.connect(db_path)
                        cursor = conn.cursor()
                        cursor.execute(result['sql'])
                        columns = [desc[0] for desc in cursor.description]
                        conn.close()
                        
                        df = pd.DataFrame(result['final_attempt']['results'], columns=columns)
                        st.dataframe(df, use_container_width=True)
                        
                        with st.expander("Agent Reasoning"):
                            reasoning = agent.explain_reasoning(
                                agent_question,
                                result['sql'],
                                result['final_attempt']['results']
                            )
                            st.write(reasoning)
                else:
                    st.error(f"Failed after {result['attempts']} attempts")
                    
                    with st.expander("All Attempts"):
                        for attempt in result['all_attempts']:
                            st.write(f"**Attempt {attempt['iteration']}:**")
                            st.code(attempt['sql'], language='sql')
                            if attempt.get('error'):
                                st.error(f"Error: {attempt['error']}")

# TAB 4: Upload Data
with tabs[3]:
    st.header("📤 Upload Custom Data")
    st.write("Upload CSV or Excel files to query your own data")
    
    uploaded_file = st.file_uploader("Choose a file", type=['csv', 'xlsx', 'xls'])
    
    if uploaded_file:
        # Save file
        file_path = os.path.join('uploads', uploaded_file.name)
        with open(file_path, 'wb') as f:
            f.write(uploaded_file.getbuffer())
        
        # Process file
        result = multimodal.process_uploaded_file(file_path, uploaded_file.name)
        
        if result['success']:
            st.success(f"✅ File uploaded successfully as table: {result['table_name']}")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Rows", result['row_count'])
            with col2:
                st.metric("Columns", len(result['columns']))
            
            st.write("**Columns:**", ', '.join(result['columns']))
            
            st.write("**Preview:**")
            import pandas as pd
            st.dataframe(pd.DataFrame(result['preview']), use_container_width=True)
            
            st.write(f"**Database Path:** `{result['db_path']}`")
            st.info("You can now query this data in the Query Generator tab!")
        else:
            st.error(f"Error: {result['error']}")

# TAB 5: Security Check
with tabs[4]:
    st.header("🔒 SQL Security Validator")
    
    test_sql = st.text_area(
        "Enter SQL query to validate:",
        placeholder="SELECT * FROM STUDENT WHERE CLASS = 'Computer Science'",
        height=150
    )
    
    if st.button("🔍 Validate Query"):
        if test_sql:
            validation = validator.validate_query(test_sql)
            
            # Display results
            col1, col2, col3 = st.columns(3)
            with col1:
                if validation['is_valid']:
                    st.success("✅ Valid")
                else:
                    st.error("❌ Invalid")
            with col2:
                if validation['is_safe']:
                    st.success("✅ Safe")
                else:
                    st.error("❌ Unsafe")
            with col3:
                risk_color = {
                    'LOW': 'green',
                    'MEDIUM': 'orange',
                    'HIGH': 'red',
                    'CRITICAL': 'red'
                }.get(validation['risk_level'], 'gray')
                st.markdown(f"**Risk:** <span style='color:{risk_color}'>{validation['risk_level']}</span>", 
                          unsafe_allow_html=True)
            
            if validation['errors']:
                st.error("**Errors:**")
                for error in validation['errors']:
                    st.write(f"  • {error}")
            
            if validation['warnings']:
                st.warning("**Warnings:**")
                for warning in validation['warnings']:
                    st.write(f"  • {warning}")
            
            # Sanitized version
            sanitized = validator.sanitize_query(test_sql)
            if sanitized != test_sql:
                st.write("**Sanitized Query:**")
                st.code(sanitized, language='sql')

# TAB 6: Analytics
with tabs[5]:
    st.header("📈 System Analytics")
    
    # Cache statistics
    st.subheader("⚡ Cache Performance")
    cache_stats = cache.base_cache.get_cache_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Cache Entries", cache_stats['total_entries'])
    with col2:
        st.metric("Hit Rate", f"{cache_stats['hit_rate']:.1f}%")
    with col3:
        st.metric("Cache Size", f"{cache_stats['total_size_mb']:.2f} MB")
    with col4:
        st.metric("TTL", f"{cache_stats['ttl_seconds']}s")
    
    # Popular queries
    st.subheader("🔥 Most Popular Queries")
    popular = cache.base_cache.get_popular_queries()
    if popular:
        for i, query in enumerate(popular, 1):
            with st.expander(f"#{i}: {query['sql'][:80]}..."):
                st.code(query['sql'], language='sql')
                st.write(f"**Hits:** {query['hits']}")
                st.write(f"**Last accessed:** {query['last_accessed']}")
    else:
        st.info("No queries cached yet")
    
    # RAG Statistics
    st.subheader("🎯 RAG System Statistics")
    rag_stats = rag.get_query_statistics()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Queries", rag_stats['total_queries'])
    with col2:
        st.metric("Successful", rag_stats['successful_queries'])
    with col3:
        st.metric("Success Rate", f"{rag_stats['success_rate']:.1f}%")
    
    if rag_stats['databases_used']:
        st.write("**Database Usage:**")
        for db, count in rag_stats['databases_used'].items():
            st.write(f"  • {db}: {count} queries")
    
    # Clear cache button
    if st.button("🗑️ Clear Cache"):
        cache.base_cache.clear_cache()
        st.success("Cache cleared!")

with st.sidebar:
    st.header("⚙️ Settings")
    
    # API Key Status
    if st.session_state.api_key_valid:
        st.success("✅ API Key: Active")
        masked_key = st.session_state.api_key[:10] + "..." + st.session_state.api_key[-4:]
        st.caption(f"Current: {masked_key}")
    else:
        st.error("❌ API Key: Invalid")
    
    # Change API Key button
    if st.button("🔑 Change API Key"):
        st.session_state.show_api_input = True
        st.rerun()
    
    st.divider()
    
    st.header("About")
    st.write("""
    **Text-to-SQL System**
    
    Features:
    - RAG-powered schema selection
    - Self-correcting AI agent
    - Security validation
    - Auto-visualization
    - Intelligent caching
    - Custom data upload
    - Query optimization
    """)
    
    st.divider()
    
    st.header("Project Info")
    st.write("MTech GenAI Project")
    st.caption("Powered by Google Gemini")
    
    if st.button("🔄 Refresh App"):
        st.cache_resource.clear()
        st.rerun()
    
    st.divider()
    
    # Quick help
    with st.expander("📖 Quick Help"):
        st.markdown("""
        **API Key Issues:**
        - Quota exceeded? Wait 24hrs or use new key
        - Invalid key? Get from ai.google.dev
        - Click "Change API Key" to update
        
        **Usage Tips:**
        - Start with Query Generator tab
        - Try Agent Mode for complex queries
        - Upload CSV in Upload Data tab
        - Check Analytics for statistics
        """)
