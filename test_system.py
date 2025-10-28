"""
Quick test script to verify all modules are working
Run this before your demo/presentation to ensure everything is set up correctly
"""
import os
import sys
from dotenv import load_dotenv

print("🧪 Testing Enhanced Text-to-SQL System...\n")

# Test 1: Check environment
print("1️⃣ Testing environment setup...")
load_dotenv()
# Hardcoded API key for testing
api_key = "AIzaSyBHqAbDNfSB-BsQGu6TGH6b-4YAhPDJ6wc"
if api_key and len(api_key) > 20:
    print("   ✅ API key found (hardcoded)")
else:
    print("   ❌ API key not found or invalid")
    print("   Please set GOOGLE_API_KEY in .env file")
    sys.exit(1)

# Test 2: Check directory structure
print("\n2️⃣ Testing directory structure...")
required_dirs = ['databases', 'modules', 'uploads', 'cache']
for dir_name in required_dirs:
    if os.path.exists(dir_name):
        print(f"   ✅ {dir_name}/ exists")
    else:
        print(f"   ❌ {dir_name}/ missing")
        os.makedirs(dir_name, exist_ok=True)
        print(f"   Created {dir_name}/")

# Test 3: Check databases
print("\n3️⃣ Testing databases...")
required_dbs = ['student.db', 'customer.db', 'products.db', 'orders.db']
all_dbs_exist = True
for db_name in required_dbs:
    db_path = os.path.join('databases', db_name)
    if os.path.exists(db_path):
        print(f"   ✅ {db_name} exists")
    else:
        print(f"   ❌ {db_name} missing")
        all_dbs_exist = False

if not all_dbs_exist:
    print("\n   Run: cd databases && python setup_databases.py && cd ..")

# Test 4: Import modules
print("\n4️⃣ Testing module imports...")
sys.path.append(os.path.dirname(__file__))

try:
    from modules.rag_system import RAGSystem
    print("   ✅ RAGSystem imported")
except Exception as e:
    print(f"   ❌ RAGSystem import failed: {e}")

try:
    from modules.query_optimizer import QueryOptimizer
    print("   ✅ QueryOptimizer imported")
except Exception as e:
    print(f"   ❌ QueryOptimizer import failed: {e}")

try:
    from modules.security_validator import SQLValidator
    print("   ✅ SQLValidator imported")
except Exception as e:
    print(f"   ❌ SQLValidator import failed: {e}")

try:
    from modules.sql_agent import SQLAgent
    print("   ✅ SQLAgent imported")
except Exception as e:
    print(f"   ❌ SQLAgent import failed: {e}")

try:
    from modules.multimodal_interface import MultiModalInterface
    print("   ✅ MultiModalInterface imported")
except Exception as e:
    print(f"   ❌ MultiModalInterface import failed: {e}")

try:
    from modules.caching import QueryCache, SmartCache
    print("   ✅ Caching modules imported")
except Exception as e:
    print(f"   ❌ Caching import failed: {e}")

# Test 5: Test API connection
print("\n5️⃣ Testing Google Gemini API...")
try:
    import google.generativeai as genai
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    response = model.generate_content("Say 'API works!'")
    if response and response.text:
        print("   ✅ Google Gemini API connected")
    else:
        print("   ❌ API response empty")
except Exception as e:
    print(f"   ❌ API connection failed: {e}")
    print("   Check your API key and internet connection")

# Test 6: Test database connection
print("\n6️⃣ Testing database connections...")
if all_dbs_exist:
    try:
        import sqlite3
        conn = sqlite3.connect('databases/student.db')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM STUDENT")
        count = cursor.fetchone()[0]
        conn.close()
        print(f"   ✅ Database query works ({count} students)")
    except Exception as e:
        print(f"   ❌ Database query failed: {e}")

# Test 7: Test components initialization
print("\n7️⃣ Testing component initialization...")
try:
    from modules.rag_system import RAGSystem
    from modules.query_optimizer import QueryOptimizer
    from modules.security_validator import SQLValidator
    from modules.sql_agent import SQLAgent
    from modules.multimodal_interface import MultiModalInterface
    from modules.caching import SmartCache
    
    rag = RAGSystem()
    print("   ✅ RAGSystem initialized")
    
    optimizer = QueryOptimizer()
    print("   ✅ QueryOptimizer initialized")
    
    validator = SQLValidator()
    print("   ✅ SQLValidator initialized")
    
    agent = SQLAgent(validator, optimizer)
    print("   ✅ SQLAgent initialized")
    
    multimodal = MultiModalInterface()
    print("   ✅ MultiModalInterface initialized")
    
    cache = SmartCache()
    print("   ✅ SmartCache initialized")
    
except Exception as e:
    print(f"   ❌ Component initialization failed: {e}")

# Test 8: Quick functional test
print("\n8️⃣ Testing basic functionality...")
try:
    test_sql = "SELECT * FROM STUDENT WHERE MARKS > 85"
    validation = validator.validate_query(test_sql)
    
    if validation['is_valid'] and validation['is_safe']:
        print("   ✅ Query validation works")
    else:
        print("   ❌ Query validation failed")
    
    # Test database metadata
    from databases.setup_databases import get_database_info
    db_metadata = get_database_info()
    
    if len(db_metadata) == 4:
        print("   ✅ Database metadata loaded")
    else:
        print(f"   ⚠️  Expected 4 databases, found {len(db_metadata)}")
    
except Exception as e:
    print(f"   ❌ Functional test failed: {e}")

# Summary
print("\n" + "="*50)
print("📊 Test Summary")
print("="*50)
print("\nIf all tests passed ✅, you're ready to:")
print("  1. Run: streamlit run app_enhanced.py")
print("  2. Open: http://localhost:8501")
print("  3. Start your demo! 🎉")
print("\nIf any tests failed ❌, check:")
print("  - .env file has valid GOOGLE_API_KEY")
print("  - All dependencies installed: pip install -r requirements_enhanced.txt")
print("  - Databases created: cd databases && python setup_databases.py")
print("\n" + "="*50)
