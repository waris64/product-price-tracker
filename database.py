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
        
        
def foreign_key_integrity_check():
    connection = sqlite3.connect('books_price_tracker.db')
    connection.execute("PRAGMA foreign_keys = ON")
    result = connection.execute("""
                       PRAGMA foreign_key_check
                       """).fetchall()
    if not result:
        print("Foreign key integrity verified")
    else:
        print("Foreign key integrity not verified",result)


    count_in_priceHistory = connection.execute("""
                    SELECT  COUNT(*) FROM price_history;
                    """).fetchone()[0]
    Distinct_count_in_priceHistory = connection.execute("""
                    SELECT COUNT(DISTINCT product_id) FROM price_history;
                       """).fetchone()[0]
    if count_in_priceHistory :
        print("Counts exists in price history table",count_in_priceHistory)
    else:
        print("Counts doesn't exists in price history table")
    if Distinct_count_in_priceHistory:
        print("Distinct_count_in_priceHistory exists",Distinct_count_in_priceHistory)
    else:
        print("Distinct_count_in_priceHistory not exists")
                                                
    connection.close()
    
def inspect_priceHistory():
    connection = sqlite3.connect("books_price_tracker.db")
    result = connection.execute("""
                        SELECT sql
                        FROM sqlite_master
                        WHERE type = 'table'
                        AND name = 'price_history'
                        """).fetchone()
    print(result[0] if result else "Table not found")
    connection.close()

def price_history_new():
    connection = sqlite3.connect('books_price_tracker.db')
    result = connection.execute("""
                       SELECT sql
                       FROM sqlite_master
                       WHERE type = 'table'
                       AND name = 'price_history_new'
                    """).fetchone()
    print(result[0] if result else "Table not found" )
    
# migrating the old price history to new one 
def migrate_price_history():
    connection = sqlite3.connect('books_price_tracker.db')
    connection.execute("""
                       INSERT INTO price_history_new( 
                       id,
                       product_id,
                       price,
                       recorded_at
                       )
                       SELECT
                       id,
                       product_id,
                       price,
                       recorded_at
                       FROM price_history
                       """)
    connection.commit()
    
def check_new_price_history():
    connection = sqlite3.connect("books_price_tracker.db")
    newentry =connection.execute("""
                       SELECT COUNT(*) FROM price_history_new
                       """)
    print("History Verify ", newentry.fetchone())
    
    # comparing the new and old tables of price history
     
def compare_price_history():
    connection =sqlite3.connect('books_price_tracker.db')
    result = connection.execute("""
                       SELECT COUNT(*)
                       FROM price_history old
                       JOIN price_history_new new
                       ON old.id =  new.id
                       WHERE 
                            old.product_id != new.product_id
                            OR old.price != new.price
                            OR old.recorded_at != new.recorded_at
                       """).fetchone()[0]
    if result == 0:
        print('Data matched')
    else:
        print('Data not matched',result)
    connection.close()
    
def verify_new_foreign_key():
    connection = sqlite3.connect('books_price_tracker.db')
    result = connection.execute("""
                       PRAGMA foreign_key_list(price_history_new)
                       """).fetchall()
    for row in result: 
        print(row)
    connection.close()
    
def migration():
        connection = None
        try:
            connection = sqlite3.connect('books_price_tracker.db')
            connection.execute('PRAGMA foreign_keys = OFF')
            connection.execute("""
                                BEGIN TRANSACTION
                                """)
            print("Transaction started")
            connection.execute("""
                               DROP TABLE price_history
                               """)
            connection.execute("""
                               DROP TABLE products
                               """)
            connection.execute("""
                               ALTER TABLE products_new RENAME TO products
                               """)
            connection.execute("""
                               ALTER TABLE price_history_new RENAME TO price_history
                               """)
            
            connection.commit()
            print("Transaction sucess")
            connection.execute("PRAGMA foreign_keys = ON")
            result_foreign_keys = connection.execute("PRAGMA foreign_key_check").fetchall()
            print("Fetched result of foreign keys :",result_foreign_keys)
        except Exception as error:
            if connection is not None:
                connection.rollback()
                print("Migration failed",error)
        finally:
            if connection is not None:
                connection.close() 
def migration_verify_books_table():
    connection = sqlite3.connect('books_price_tracker.db')
    result = connection.execute("""
                       SELECT sql
                       FROM sqlite_master
                       WHERE type = 'table'
                       AND name = 'products'
                       """).fetchone()
    print("Migration verify result = " , result)
    connection.close()
    
def migration_verify_price_history():
    connection = sqlite3.connect("books_price_tracker.db")
    connection.execute("PRAGMA foreign_key_list(price_history)")
    result = connection.execute("""
                       SELECT sql 
                       FROM sqlite_master 
                       WHERE type = 'table'
                       AND name = 'price_history'
                       """).fetchall()
    print("Verification of price history : ",result)
    check_products_data = connection.execute("""
                                    SELECT  COUNT(*) FROM products
                                    """).fetchone()
    check_products_in_pricehistoy = connection.execute("""
                                                       SELECT COUNT(*) FROM price_history
                                                       """).fetchone()
    print("Count result of price history table: ",check_products_in_pricehistoy )
    print("Count result of products table : ",check_products_data )
    connection.close()
if __name__=="__main__":
    migration_verify_price_history()
     