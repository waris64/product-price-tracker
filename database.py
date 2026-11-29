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
            url TEXT NOT NULL,  
            CHECK(current_price > 0) REAL NOT NULL, 
            availability TEXT DEFAULT 'Unknown',    
            rating REAL DEFAULT 0.0,
            CHECK(stock_count > 0) INTEGER NOT NULL,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        
        """)
        connection.execute("""
                           CREATE UNIQUE INDEX IF NOT EXISTS idx_url
                           ON products(url)
                           """)
        
        # price_history table logic starts from here        
        connection.execute("""          
            CREATE TABLE IF NOT EXISTS price_history (
                        id INTEGER primary key,
                        product_id INTEGER NOT NULL,
                        price REAL NOT NULL,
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
if __name__=="__main__":
    verify()
