"""
Database module for Inventory Management System.
Handles SQLite database operations and table creation.
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any, Optional


class DatabaseManager:
    """Manages SQLite database operations for the inventory system."""
    
    def __init__(self, db_path: str = "inventory.db"):
        """Initialize database manager with path to SQLite database."""
        self.db_path = db_path
        self.connection = None
        
    def get_connection(self):
        """Get database connection, creating it if necessary."""
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Enable column access by name
        return self.connection
        
    def close_connection(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
            
    def initialize_database(self):
        """Create database tables if they don't exist."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                qty INTEGER NOT NULL DEFAULT 0,
                purchase_price REAL NOT NULL DEFAULT 0.0,
                sell_price REAL NOT NULL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create sales table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                customer TEXT,
                total REAL NOT NULL DEFAULT 0.0,
                discount REAL DEFAULT 0.0,
                tax REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create sale_items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sale_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                qty INTEGER NOT NULL,
                price REAL NOT NULL,
                FOREIGN KEY (sale_id) REFERENCES sales (id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        """)
        
        # Create purchases table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                supplier TEXT,
                total REAL NOT NULL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create purchase_items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchase_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                purchase_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                qty INTEGER NOT NULL,
                price REAL NOT NULL,
                FOREIGN KEY (purchase_id) REFERENCES purchases (id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        """)
        
        # Create indexes for better performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_name ON products (name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products (category)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sales_date ON sales (date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_purchases_date ON purchases (date)")
        
        conn.commit()
        
    # Product operations
    def add_product(self, name: str, category: str, qty: int, 
                   purchase_price: float, sell_price: float) -> int:
        """Add a new product to the database."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO products (name, category, qty, purchase_price, sell_price)
            VALUES (?, ?, ?, ?, ?)
        """, (name, category, qty, purchase_price, sell_price))
        conn.commit()
        return cursor.lastrowid
        
    def get_products(self, search_term: str = "", category: str = "") -> List[Dict]:
        """Get all products with optional search and category filter."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM products WHERE 1=1"
        params = []
        
        if search_term:
            query += " AND (name LIKE ? OR category LIKE ?)"
            params.extend([f"%{search_term}%", f"%{search_term}%"])
            
        if category:
            query += " AND category = ?"
            params.append(category)
            
        query += " ORDER BY name"
        
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
        
    def get_product(self, product_id: int) -> Optional[Dict]:
        """Get a specific product by ID."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
        
    def update_product(self, product_id: int, name: str, category: str, 
                      qty: int, purchase_price: float, sell_price: float):
        """Update an existing product."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE products 
            SET name = ?, category = ?, qty = ?, purchase_price = ?, 
                sell_price = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (name, category, qty, purchase_price, sell_price, product_id))
        conn.commit()
        
    def delete_product(self, product_id: int):
        """Delete a product from the database."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        
    def update_product_stock(self, product_id: int, qty_change: int):
        """Update product stock quantity."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE products 
            SET qty = qty + ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (qty_change, product_id))
        conn.commit()
        
    # Sales operations
    def add_sale(self, customer: str, items: List[Dict], 
                discount: float = 0.0, tax: float = 0.0) -> int:
        """Add a new sale with items."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Calculate total
        total = sum(item['qty'] * item['price'] for item in items)
        total = total - discount + tax
        
        # Insert sale
        cursor.execute("""
            INSERT INTO sales (customer, total, discount, tax)
            VALUES (?, ?, ?, ?)
        """, (customer, total, discount, tax))
        sale_id = cursor.lastrowid
        
        # Insert sale items and update stock
        for item in items:
            cursor.execute("""
                INSERT INTO sale_items (sale_id, product_id, qty, price)
                VALUES (?, ?, ?, ?)
            """, (sale_id, item['product_id'], item['qty'], item['price']))
            
            # Update product stock
            cursor.execute("""
                UPDATE products 
                SET qty = qty - ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (item['qty'], item['product_id']))
            
        conn.commit()
        return sale_id
        
    def get_sales(self, start_date: str = "", end_date: str = "") -> List[Dict]:
        """Get sales with optional date range filter."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM sales WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND DATE(date) >= DATE(?)"
            params.append(start_date)
            
        if end_date:
            query += " AND DATE(date) <= DATE(?)"
            params.append(end_date)
            
        query += " ORDER BY date DESC"
        
        print(f"SQL Query: {query}")
        print(f"Parameters: {params}")
        
        cursor.execute(query, params)
        results = [dict(row) for row in cursor.fetchall()]
        print(f"Database returned {len(results)} sales")
        
        return results
        
    def get_all_sales(self) -> List[Dict]:
        """Get all sales without date filtering for debugging."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM sales ORDER BY date DESC")
        results = [dict(row) for row in cursor.fetchall()]
        print(f"get_all_sales returned {len(results)} sales")
        
        return results
        
    def get_sale_items(self, sale_id: int) -> List[Dict]:
        """Get items for a specific sale."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT si.*, p.name as product_name
            FROM sale_items si
            JOIN products p ON si.product_id = p.id
            WHERE si.sale_id = ?
        """, (sale_id,))
        return [dict(row) for row in cursor.fetchall()]
        
    # Purchase operations
    def add_purchase(self, supplier: str, items: List[Dict]) -> int:
        """Add a new purchase with items."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Calculate total
        total = sum(item['qty'] * item['price'] for item in items)
        
        # Insert purchase
        cursor.execute("""
            INSERT INTO purchases (supplier, total)
            VALUES (?, ?)
        """, (supplier, total))
        purchase_id = cursor.lastrowid
        
        # Insert purchase items and update stock
        for item in items:
            cursor.execute("""
                INSERT INTO purchase_items (purchase_id, product_id, qty, price)
                VALUES (?, ?, ?, ?)
            """, (purchase_id, item['product_id'], item['qty'], item['price']))
            
            # Update product stock
            cursor.execute("""
                UPDATE products 
                SET qty = qty + ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (item['qty'], item['product_id']))
            
        conn.commit()
        return purchase_id
        
    def get_purchases(self, start_date: str = "", end_date: str = "") -> List[Dict]:
        """Get purchases with optional date range filter."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM purchases WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND DATE(date) >= DATE(?)"
            params.append(start_date)
            
        if end_date:
            query += " AND DATE(date) <= DATE(?)"
            params.append(end_date)
            
        query += " ORDER BY date DESC"
        
        print(f"SQL Query (purchases): {query}")
        print(f"Parameters (purchases): {params}")
        
        cursor.execute(query, params)
        results = [dict(row) for row in cursor.fetchall()]
        print(f"Database returned {len(results)} purchases")
        
        return results
        
    def get_all_purchases(self) -> List[Dict]:
        """Get all purchases without date filtering for debugging."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM purchases ORDER BY date DESC")
        results = [dict(row) for row in cursor.fetchall()]
        print(f"get_all_purchases returned {len(results)} purchases")
        
        return results
        
    def get_purchase_items(self, purchase_id: int) -> List[Dict]:
        """Get items for a specific purchase."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT pi.*, p.name as product_name
            FROM purchase_items pi
            JOIN products p ON pi.product_id = p.id
            WHERE pi.purchase_id = ?
        """, (purchase_id,))
        return [dict(row) for row in cursor.fetchall()]
        
    # Dashboard statistics
    def get_dashboard_stats(self) -> Dict:
        """Get statistics for dashboard."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total products
        cursor.execute("SELECT COUNT(*) as count FROM products")
        total_products = cursor.fetchone()['count']
        
        # Total stock value
        cursor.execute("SELECT SUM(qty * purchase_price) as value FROM products")
        stock_value = cursor.fetchone()['value'] or 0
        
        # Today's sales
        cursor.execute("""
            SELECT COUNT(*) as count, COALESCE(SUM(total), 0) as total
            FROM sales 
            WHERE DATE(date) = DATE('now')
        """)
        today_sales = cursor.fetchone()
        
        # Recent sales (last 5)
        cursor.execute("""
            SELECT * FROM sales 
            ORDER BY date DESC 
            LIMIT 5
        """)
        recent_sales = [dict(row) for row in cursor.fetchall()]
        
        # Recent purchases (last 5)
        cursor.execute("""
            SELECT * FROM purchases 
            ORDER BY date DESC 
            LIMIT 5
        """)
        recent_purchases = [dict(row) for row in cursor.fetchall()]
        
        return {
            'total_products': total_products,
            'stock_value': stock_value,
            'today_sales_count': today_sales['count'],
            'today_sales_total': today_sales['total'],
            'recent_sales': recent_sales,
            'recent_purchases': recent_purchases
        }
        
    def get_categories(self) -> List[str]:
        """Get all unique product categories."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM products ORDER BY category")
        return [row['category'] for row in cursor.fetchall()]
