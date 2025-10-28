import sqlite3
import os

DB_DIR = os.path.dirname(os.path.abspath(__file__))

def create_student_db():
    conn = sqlite3.connect(os.path.join(DB_DIR, "student.db"))
    cursor = conn.cursor()
    
    cursor.execute("DROP TABLE IF EXISTS STUDENT")
    
    cursor.execute("""
        CREATE TABLE STUDENT (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            NAME VARCHAR(25),
            CLASS VARCHAR(25),
            SECTION VARCHAR(25),
            MARKS INT,
            AGE INT
        )
    """)
    
    # Insert records
    students = [
        ('Puja', 'Computer Science', 'A', 88, 21),
        ('Amit', 'Computer Science', 'B', 74, 23),
        ('Sunita', 'Business Management', 'A', 79, 22),
        ('Pratik', 'Business Management', 'B', 81, 24),
        ('Rajesh', 'Economics', 'A', 68, 25),
        ('Neha', 'Economics', 'B', 83, 21),
        ('Anil', 'Computer Science', 'A', 91, 22),
        ('Jyoti', 'Computer Science', 'B', 87, 23),
        ('Nabin', 'Business Management', 'A', 75, 24),
        ('Pratima', 'Business Management', 'B', 89, 20),
        ('Sushil', 'Economics', 'A', 66, 22),
        ('Rekha', 'Economics', 'B', 71, 23),
        ('Sarita', 'Computer Science', 'A', 84, 21),
        ('Hari', 'Computer Science', 'B', 92, 24),
        ('Maya', 'Business Management', 'A', 78, 22),
        ('Gopal', 'Business Management', 'B', 80, 23),
        ('Deepak', 'Economics', 'A', 73, 21),
        ('Binita', 'Economics', 'B', 69, 22),
        ('Rohit', 'Computer Science', 'A', 86, 23),
        ('Sharmila', 'Computer Science', 'B', 77, 24)
    ]
    
    cursor.executemany("INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS, AGE) VALUES (?, ?, ?, ?, ?)", students)
    conn.commit()
    print(f"✓ Created STUDENT database with {len(students)} records")
    conn.close()

def create_customer_db():
    """Create CUSTOMER database"""
    conn = sqlite3.connect(os.path.join(DB_DIR, "customer.db"))
    cursor = conn.cursor()
    
    cursor.execute("DROP TABLE IF EXISTS CUSTOMER")
    
    cursor.execute("""
        CREATE TABLE CUSTOMER (
            CUSTOMER_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            NAME VARCHAR(50),
            EMAIL VARCHAR(50),
            PHONE VARCHAR(15),
            CITY VARCHAR(30),
            COUNTRY VARCHAR(30),
            JOIN_DATE DATE,
            TOTAL_SPENT DECIMAL(10,2)
        )
    """)
    
    customers = [
        ('Rahul Sharma', 'rahul@email.com', '9876543210', 'Mumbai', 'India', '2024-01-15', 15000.50),
        ('Priya Patel', 'priya@email.com', '9876543211', 'Delhi', 'India', '2024-02-20', 22000.75),
        ('John Doe', 'john@email.com', '9876543212', 'New York', 'USA', '2024-03-10', 45000.00),
        ('Emma Wilson', 'emma@email.com', '9876543213', 'London', 'UK', '2024-01-25', 32000.25),
        ('Arjun Singh', 'arjun@email.com', '9876543214', 'Bangalore', 'India', '2024-04-05', 18000.00),
        ('Sneha Gupta', 'sneha@email.com', '9876543215', 'Pune', 'India', '2024-02-15', 12000.50),
        ('Michael Brown', 'michael@email.com', '9876543216', 'Sydney', 'Australia', '2024-03-20', 28000.75),
        ('Anita Desai', 'anita@email.com', '9876543217', 'Kolkata', 'India', '2024-01-30', 9500.00),
        ('David Lee', 'david@email.com', '9876543218', 'Toronto', 'Canada', '2024-04-12', 38000.50),
        ('Sakshi Reddy', 'sakshi@email.com', '9876543219', 'Hyderabad', 'India', '2024-02-28', 16500.25)
    ]
    
    cursor.executemany("""
        INSERT INTO CUSTOMER (NAME, EMAIL, PHONE, CITY, COUNTRY, JOIN_DATE, TOTAL_SPENT) 
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, customers)
    
    conn.commit()
    print(f"✓ Created CUSTOMER database with {len(customers)} records")
    conn.close()

def create_products_db():
    """Create PRODUCTS database"""
    conn = sqlite3.connect(os.path.join(DB_DIR, "products.db"))
    cursor = conn.cursor()
    
    cursor.execute("DROP TABLE IF EXISTS PRODUCT")
    
    cursor.execute("""
        CREATE TABLE PRODUCT (
            PRODUCT_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            NAME VARCHAR(50),
            CATEGORY VARCHAR(30),
            PRICE DECIMAL(10,2),
            STOCK_QUANTITY INT,
            SUPPLIER VARCHAR(50),
            RATING DECIMAL(3,2)
        )
    """)
    
    products = [
        ('Laptop Dell XPS', 'Electronics', 75000.00, 15, 'Dell India', 4.5),
        ('iPhone 15 Pro', 'Electronics', 129900.00, 25, 'Apple Inc', 4.8),
        ('Sony Headphones', 'Electronics', 8500.00, 50, 'Sony Corp', 4.3),
        ('Office Chair', 'Furniture', 12000.00, 30, 'Furniture Plus', 4.0),
        ('Desk Lamp', 'Furniture', 1500.00, 100, 'Lighting Co', 4.2),
        ('Python Book', 'Books', 650.00, 200, 'Tech Publishers', 4.7),
        ('Wireless Mouse', 'Electronics', 1200.00, 150, 'Logitech', 4.4),
        ('Mechanical Keyboard', 'Electronics', 5500.00, 40, 'Keychron', 4.6),
        ('Standing Desk', 'Furniture', 25000.00, 10, 'Furniture Plus', 4.5),
        ('USB-C Hub', 'Electronics', 2500.00, 80, 'Anker', 4.3),
        ('Water Bottle', 'Accessories', 500.00, 300, 'Lifestyle Brand', 4.1),
        ('Backpack', 'Accessories', 2000.00, 120, 'Travel Gear', 4.4),
        ('Monitor 27inch', 'Electronics', 18000.00, 35, 'LG Electronics', 4.6),
        ('Webcam HD', 'Electronics', 3500.00, 60, 'Logitech', 4.2),
        ('Notebook Set', 'Stationery', 300.00, 500, 'Paper Co', 4.0)
    ]
    
    cursor.executemany("""
        INSERT INTO PRODUCT (NAME, CATEGORY, PRICE, STOCK_QUANTITY, SUPPLIER, RATING) 
        VALUES (?, ?, ?, ?, ?, ?)
    """, products)
    
    conn.commit()
    print(f"✓ Created PRODUCTS database with {len(products)} records")
    conn.close()

def create_orders_db():
    """Create ORDERS database"""
    conn = sqlite3.connect(os.path.join(DB_DIR, "orders.db"))
    cursor = conn.cursor()
    
    cursor.execute("DROP TABLE IF EXISTS ORDERS")
    
    cursor.execute("""
        CREATE TABLE ORDERS (
            ORDER_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            CUSTOMER_ID INT,
            PRODUCT_ID INT,
            QUANTITY INT,
            ORDER_DATE DATE,
            STATUS VARCHAR(20),
            TOTAL_AMOUNT DECIMAL(10,2)
        )
    """)
    
    orders = [
        (1, 1, 3, '2024-09-15', 'Delivered', 25500.00),
        (2, 2, 2, '2024-09-18', 'Delivered', 259800.00),
        (1, 5, 1, '2024-09-20', 'Shipped', 1500.00),
        (3, 8, 5, '2024-09-22', 'Processing', 27500.00),
        (4, 3, 1, '2024-09-25', 'Delivered', 8500.00),
        (5, 1, 1, '2024-10-01', 'Delivered', 75000.00),
        (6, 6, 2, '2024-10-03', 'Shipped', 1300.00),
        (7, 4, 1, '2024-10-05', 'Processing', 12000.00),
        (2, 9, 1, '2024-10-08', 'Delivered', 25000.00),
        (8, 7, 3, '2024-10-10', 'Delivered', 16500.00),
        (3, 10, 2, '2024-10-12', 'Shipped', 5000.00),
        (9, 3, 1, '2024-10-15', 'Processing', 8500.00),
        (4, 13, 1, '2024-10-18', 'Delivered', 18000.00),
        (10, 11, 100, '2024-10-20', 'Delivered', 50000.00),
        (1, 14, 2, '2024-10-22', 'Shipped', 7000.00)
    ]
    
    cursor.executemany("""
        INSERT INTO ORDERS (CUSTOMER_ID, PRODUCT_ID, QUANTITY, ORDER_DATE, STATUS, TOTAL_AMOUNT) 
        VALUES (?, ?, ?, ?, ?, ?)
    """, orders)
    
    conn.commit()
    print(f"✓ Created ORDERS database with {len(orders)} records")
    conn.close()

def get_database_info():
    """Return metadata about all databases"""
    return {
        'student.db': {
            'tables': ['STUDENT'],
            'columns': {
                'STUDENT': ['ID', 'NAME', 'CLASS', 'SECTION', 'MARKS', 'AGE']
            },
            'description': 'Contains student academic records with names, classes, sections, marks and ages'
        },
        'customer.db': {
            'tables': ['CUSTOMER'],
            'columns': {
                'CUSTOMER': ['CUSTOMER_ID', 'NAME', 'EMAIL', 'PHONE', 'CITY', 'COUNTRY', 'JOIN_DATE', 'TOTAL_SPENT']
            },
            'description': 'Contains customer information including contact details and spending history'
        },
        'products.db': {
            'tables': ['PRODUCT'],
            'columns': {
                'PRODUCT': ['PRODUCT_ID', 'NAME', 'CATEGORY', 'PRICE', 'STOCK_QUANTITY', 'SUPPLIER', 'RATING']
            },
            'description': 'Contains product catalog with prices, stock levels, and ratings'
        },
        'orders.db': {
            'tables': ['ORDERS'],
            'columns': {
                'ORDERS': ['ORDER_ID', 'CUSTOMER_ID', 'PRODUCT_ID', 'QUANTITY', 'ORDER_DATE', 'STATUS', 'TOTAL_AMOUNT']
            },
            'description': 'Contains order transactions linking customers and products'
        }
    }

if __name__ == "__main__":
    print("\n🗄️  Setting up multiple databases...\n")
    create_student_db()
    create_customer_db()
    create_products_db()
    create_orders_db()
    print("\n✅ All databases created successfully!\n")
    print("Database Information:")
    for db_name, info in get_database_info().items():
        print(f"\n📊 {db_name}: {info['description']}")
        for table, columns in info['columns'].items():
            print(f"   Table: {table}")
            print(f"   Columns: {', '.join(columns)}")
