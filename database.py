import sqlite3 

# Enable foreign key validation
# create the products table
def initialize_database():
        connection = sqlite3.connect('books_price_tracker.db')
        connection.execute("PRAGMA foreign_keys = ON" )
        connection.execute("""
        CREATE TABLE IF NOT EXISTS products 
        (
        
            id INTEGER PRIMARY KEY ,
            name TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,  
            current_price REAL NOT NULL CHECK(current_price > 0), 
            availability TEXT NOT NULL
                CHECK(availability IN ('In Stock','Out of Stock')),    
            rating REAL NOT NULL  CHECK (rating BETWEEN 1 AND 5),
            stock_count INTEGER  NOT NULL CHECK(stock_count>=0),
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        
        """)
        
            # price_history table logic starts from here        
        connection.execute("""          
            CREATE TABLE IF NOT EXISTS price_history (
                        id INTEGER primary key,
                        product_id INTEGER NOT NULL,
                        price REAL NOT NULL CHECK(price > 0),
                        recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (product_id) REFERENCES products(id)   
                        )
                           """)
        connection.commit()
        connection.close()
        
# def price_history():
#     connection = sqlite3.connect('books_price_tracker.db')
#     connection.execute("PRAGMA foreign_keys = ON")
#     connection.execute("""
#         CREATE TABLE IF NOT EXISTS price_history (
#             id INTEGER primary key,
#             product_id INTEGER NOT NULL,
#             price REAL NOT NULL,
#             recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#             FOREIGN KEY (product_id) REFERENCES products(id))
#             """)
#     connection.commit()
#     connection.close()
def save_price_history():
    connection = sqlite3.connect('books_price_tracker.db')
    connection.execute("PRAGMA foreign_keys = ON")
    products_data = connection.execute("""
                                  SELECT id , name , current_price FROM products
                                 """)
    for product_id,name,current_price in products_data:
        
        history = connection.execute("""
                                            SELECT * FROM price_history
                                            WHERE product_id = ?
                                            AND DATE(recorded_at) = DATE('now')
                                            """,(product_id,))
        h_checking = history.fetchall()
        if h_checking:
                        print("History already exists. Skip insertion ")
        else:
                        connection.execute("""
                                        INSERT INTO price_history(product_id,price)
                                        VALUES(?,?)
                                        """,(product_id,current_price))
    
    connection.commit()
    connection.close()
def verify():
    connection = sqlite3.connect('books_price_tracker.db')
    res = connection.execute("""
                    SELECT COUNT(*) FROM products
                       """)
    print("Result of products count :",res.fetchone()[0])
    resu = connection.execute("""
                       SELECT COUNT(*) FROM price_history
                       """)
    print("Price history record :",resu.fetchone()[0])
    connection.close() 
# Temp testing code

def check_invalid_data():
    connection = sqlite3.connect('books_price_tracker.db')

    checks = {
        "Invalid prices": """
            SELECT COUNT(*) FROM products
            WHERE current_price <= 0
        """,
        "Invalid ratings": """
            SELECT COUNT(*) FROM products
            WHERE rating NOT BETWEEN 1 AND 5
        """,
        "Invalid stock": """
            SELECT COUNT(*) FROM products
            WHERE stock_count < 0
        """,
        "Invalid availability": """
            SELECT COUNT(*) FROM products
            WHERE availability NOT IN ('In Stock', 'Out of Stock')
            OR availability IS NULL
        """,
        "Invalid history prices": """
            SELECT COUNT(*) FROM price_history
            WHERE price <= 0
        """
    }

    for label, query in checks.items():
        result = connection.execute(query)
        print(label + ":", result.fetchone()[0])

    connection.close()
    
def migrate_database():
    connection = sqlite3.connect('books_price_tracker.db')
    connection.execute("PRAGMA foreign_keys = ON")
    
    connection.execute("""
                        CREATE TABLE IF NOT EXISTS products_new(
                            id INTEGER PRIMARY KEY ,
                            name TEXT NOT NULL,
                            url TEXT NOT NULL UNIQUE,  
                            current_price REAL NOT NULL CHECK(current_price > 0), 
                            availability TEXT NOT NULL
                                CHECK(availability IN ('In Stock','Out of Stock')),    
                            rating REAL NOT NULL  CHECK (rating BETWEEN 1 AND 5),
                            stock_count INTEGER  NOT NULL CHECK(stock_count>=0),
                            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                            )
                        """) 
    
    connection.execute("""
        INSERT INTO products_new(
                id,name,url,current_price,availability,
                rating,stock_count,last_updated
        )
        SELECT
            id,name,url,current_price,availability,
            rating,stock_count,last_updated
        FROM products;
""")
    # verify records
    productsNew = connection.execute("SELECT COUNT(*) FROM products_new").fetchone()[0]
    productsPrev = connection.execute("""SELECT COUNT(*) FROM products""").fetchone()[0]
    print("Products New = ", productsNew)
    print("Products Prev = ", productsPrev)
    if productsNew ==  productsPrev:
        print("Migration data count verified")
    else:
        print("Migration data count doesn't match")
    connection.commit()
    
    
def check_foreign_keys():
    connection = sqlite3.connect("books_price_tracker.db")
    result = connection.execute("PRAGMA foreign_key_list(price_history)"
                                )
    
    for row in result.fetchall():
        print(row)
        
    connection.close()
    

def check_migration_table():
    connection = sqlite3.connect("books_price_tracker.db")
    
    result = connection .execute("""
                                 SELECT name
                                 FROM sqlite_master
                                 WHERE type = 'table'
                                 AND name = 'products_new'
                                 """).fetchone()
    if result:
        count=connection.execute("""
                                 SELECT COUNT(*) FROM products_new
                                 """).fetchone()[0]
        print("Products_new exists")
        print("Records:",count)
    else:
        print("Products_new does not exists")
    
    connection.close()
    
def create_new_products_table():
    connection = sqlite3.connect('books_price_tracker.db')
    connection.execute("""
                       CREATE TABLE products_new(
                           id INTEGER PRIMARY KEY,
                           name TEXT NOT NULL,
                           url TEXT NOT NULL UNIQUE,
                           current_price REAL NOT NULL CHECK (current_price > 0),
                           availability TEXT NOT NULL
                             CHECK (availability IN ('In Stock' , 'Out of Stock')),
                           rating REAL NOT NULL CHECK (rating BETWEEN 1 AND 5),
                           stock_count INTEGER NOT NULL CHECK(stock_count >= 0),
                           last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                           )
                       """)
    connection.commit()
    connection.close()
    print("products_new table created successfully")
    
    
def verify_new_table_structure():
    connection = sqlite3.connect('books_price_tracker.db')
    
    result = connection.execute(
        "PRAGMA table_info(products_new)"
        )
    for column in result.fetchall():
        print(column)
def copy_products_data():
    connection = sqlite3.connect('books_price_tracker.db')
    connection.execute("""
                       INSERT INTO products_new(
                           id,name,url,current_price,availability,
                           rating,stock_count,last_updated
                       )
                       SELECT 
                             id,name,url,current_price,availability,
                             rating,stock_count,last_updated
                       FROM products
                       """)
    connection.commit()
    connection.close()  
    print("Products data copied successfully")
def compare_products_data():
    connection=sqlite3.connect('books_price_tracker.db')
    result = connection.execute("""
                                SELECT COUNT(*)
                                FROM products AS old
                                JOIN products_new AS new
                                ON old.id = new.id
                                WHERE
                                old.Name IS NOT new.Name
                                OR old.url IS NOT new.url
                                OR old.current_price IS NOT new.current_price 
                                OR old.availability IS NOT new.availability
                                OR old.rating IS NOT new.rating 
                                OR old.stock_count IS NOT new.stock_count
                                """).fetchone()[0]
    if result == 0:
        print("products are matched ")
    else:
        print("products data not matched")
    connection.close()  
                                                
if __name__=="__main__":
    compare_products_data()
     