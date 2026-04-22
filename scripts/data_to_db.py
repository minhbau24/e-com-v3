import os
import pandas as pd
import logging
from pathlib import Path
from datetime import datetime
import mysql.connector
from mysql.connector import Error
from db_config import DB_CONFIG, LOGGING_CONFIG

# Cấu hình logging
logging.basicConfig(
    filename='data_import.log',
    level=logging.INFO,
    format=LOGGING_CONFIG['format']
)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, config):
        self.config = config
        self.conn = None
        self.cursor = None
        
    def connect(self):
        """Kết nối database"""
        try:
            self.conn = mysql.connector.connect(**self.config)
            self.cursor = self.conn.cursor()
            logger.info("Kết nối database thành công")
            print("✓ Kết nối database thành công")
        except Error as e:
            logger.error(f"Lỗi kết nối: {e}")
            print(f"✗ Lỗi kết nối: {e}")
            raise
    
    def disconnect(self):
        """Ngắt kết nối database"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        logger.info("Ngắt kết nối database")
        print("✓ Ngắt kết nối database")
    
    def create_schema(self):
        """Tạo schema database"""
        try:
            self.cursor.execute("SET FOREIGN_KEY_CHECKS=0")
            
            # 1. CATEGORIES
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    category_id INT PRIMARY KEY,
                    category_name VARCHAR(255) NOT NULL,
                    parent_id INT,
                    url_key VARCHAR(255) UNIQUE,
                    level INT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (parent_id) REFERENCES categories(category_id)
                )
            """)
            
            # 2. SELLERS
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS sellers (
                    seller_id INT PRIMARY KEY,
                    seller_name VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 3. PRODUCTS
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    product_id INT PRIMARY KEY,
                    product_name VARCHAR(500) NOT NULL,
                    short_description TEXT,
                    description LONGTEXT,
                    category_id INT,
                    seller_id INT,
                    price DECIMAL(15, 2),
                    stock INT DEFAULT 0,
                    rating_average FLOAT,
                    review_count INT DEFAULT 0,
                    quantity_sold INT DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_category (category_id),
                    INDEX idx_seller (seller_id),
                    INDEX idx_price (price)
                )
            """)
            
            # 4. PRODUCT_IMAGES
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS product_images (
                    image_id INT AUTO_INCREMENT PRIMARY KEY,
                    product_id INT,
                    base_url VARCHAR(1000),
                    large_url VARCHAR(1000),
                    medium_url VARCHAR(1000),
                    small_url VARCHAR(1000),
                    thumbnail_url VARCHAR(1000),
                    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
                    INDEX idx_product (product_id)
                )
            """)
            
            # 5. CUSTOMERS
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    customer_id INT PRIMARY KEY,
                    full_name VARCHAR(255),
                    avatar_url VARCHAR(1000),
                    joined_time TIMESTAMP,
                    total_reviews INT DEFAULT 0,
                    total_thanks INT DEFAULT 0,
                    group_id INT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 6. REVIEWS
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS reviews (
                    review_id INT PRIMARY KEY,
                    product_id INT NOT NULL,
                    customer_id INT NOT NULL,
                    rating INT CHECK(rating BETWEEN 1 AND 5),
                    title VARCHAR(500),
                    content LONGTEXT,
                    status VARCHAR(50),
                    thank_count INT DEFAULT 0,
                    comment_count INT DEFAULT 0,
                    seller_id INT,
                    delivery_rating VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products(product_id),
                    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                    FOREIGN KEY (seller_id) REFERENCES sellers(seller_id),
                    INDEX idx_product (product_id),
                    INDEX idx_customer (customer_id),
                    INDEX idx_rating (rating)
                )
            """)
            
            # 7. BUY_HISTORIES
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS buy_histories (
                    purchase_id INT AUTO_INCREMENT PRIMARY KEY,
                    order_id VARCHAR(255),
                    customer_id INT NOT NULL,
                    product_id INT NOT NULL,
                    seller_id INT,
                    quantity INT DEFAULT 1,
                    price_at_purchase DECIMAL(15, 2),
                    total_price DECIMAL(15, 2),
                    purchased_at TIMESTAMP,
                    delivery_date TIMESTAMP,
                    review_id INT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                    FOREIGN KEY (product_id) REFERENCES products(product_id),
                    FOREIGN KEY (seller_id) REFERENCES sellers(seller_id),
                    FOREIGN KEY (review_id) REFERENCES reviews(review_id),
                    INDEX idx_customer (customer_id),
                    INDEX idx_product (product_id),
                    INDEX idx_purchased_at (purchased_at)
                )
            """)
            
            # 8. USER_INTERACTIONS
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_interactions (
                    interaction_id BIGINT AUTO_INCREMENT PRIMARY KEY,
                    customer_id INT NOT NULL,
                    product_id INT NOT NULL,
                    action_type ENUM(
                        'impression',
                        'click',
                        'view_detail',
                        'add_to_wishlist',
                        'add_to_cart',
                        'remove_from_cart',
                        'purchase',
                        'review'
                    ) NOT NULL,
                    rating INT,
                    quantity INT DEFAULT 1,
                    session_id VARCHAR(255),
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                    FOREIGN KEY (product_id) REFERENCES products(product_id),
                    INDEX idx_customer (customer_id),
                    INDEX idx_product (product_id),
                    INDEX idx_action (action_type),
                    INDEX idx_timestamp (timestamp)
                )
            """)
            
            # 9. CART_SESSIONS
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS cart_sessions (
                    cart_session_id INT AUTO_INCREMENT PRIMARY KEY,
                    customer_id INT NOT NULL,
                    product_id INT NOT NULL,
                    quantity INT DEFAULT 1,
                    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    removed_at TIMESTAMP NULL,
                    purchased_at TIMESTAMP NULL,
                    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                    FOREIGN KEY (product_id) REFERENCES products(product_id),
                    INDEX idx_customer (customer_id)
                )
            """)
            
            self.cursor.execute("SET FOREIGN_KEY_CHECKS=1")
            self.conn.commit()
            logger.info("Tạo schema thành công")
            print("✓ Tạo schema database thành công")
        except Error as e:
            logger.error(f"Lỗi tạo schema: {e}")
            print(f"✗ Lỗi tạo schema: {e}")
            raise
    
    def import_categories(self, category_path):
        """Import dữ liệu categories"""
        try:
            df = pd.read_csv(category_path)
            df = df.fillna(None)
            
            for _, row in df.iterrows():
                sql = """
                    INSERT IGNORE INTO categories (category_id, category_name, parent_id, url_key)
                    VALUES (%s, %s, %s, %s)
                """
                values = (
                    int(row['id']) if pd.notna(row['id']) else None,
                    row['name'] if pd.notna(row['name']) else None,
                    int(row['parent']) if pd.notna(row['parent']) else None,
                    row['name'] if pd.notna(row['name']) else None
                )
                self.cursor.execute(sql, values)
            
            self.conn.commit()
            logger.info(f"Import {len(df)} categories từ {category_path}")
            print(f"✓ Import {len(df)} categories")
        except Error as e:
            logger.error(f"Lỗi import categories: {e}")
            print(f"✗ Lỗi import categories: {e}")
    
    def import_products(self, product_path, category_id=None):
        """Import dữ liệu products"""
        try:
            df = pd.read_csv(product_path)
            df = df.fillna(None)

            # Lấy seller từ CSV nếu có (upsert trước)
            if 'seller_id' in df.columns and 'seller_name' in df.columns:
                sellers = df[['seller_id', 'seller_name']].dropna(subset=['seller_id']).drop_duplicates('seller_id')
                for _, s in sellers.iterrows():
                    try:
                        self.cursor.execute(
                            "INSERT IGNORE INTO sellers (seller_id, seller_name) VALUES (%s, %s)",
                            (int(s['seller_id']), s['seller_name'] if pd.notna(s['seller_name']) else None)
                        )
                    except Exception:
                        pass
                self.conn.commit()

            success_count = 0
            for _, row in df.iterrows():
                try:
                    # Ưu tiên category_id từ CSV nếu có, fallback sang argument
                    cat_id = None
                    if 'category_id' in df.columns and pd.notna(row.get('category_id')):
                        cat_id = int(row['category_id'])
                    elif category_id is not None:
                        cat_id = category_id

                    seller_id = int(row['seller_id']) if 'seller_id' in df.columns and pd.notna(row.get('seller_id')) else None

                    sql = """
                        INSERT IGNORE INTO products 
                        (product_id, product_name, short_description, description, price, 
                         stock, rating_average, review_count, quantity_sold, category_id, seller_id)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON DUPLICATE KEY UPDATE
                            seller_id = COALESCE(VALUES(seller_id), seller_id),
                            category_id = COALESCE(VALUES(category_id), category_id)
                    """
                    values = (
                        int(row['id']) if pd.notna(row['id']) else None,
                        row['name'] if pd.notna(row['name']) else None,
                        row['short_description'] if pd.notna(row['short_description']) else None,
                        row['description'] if pd.notna(row['description']) else None,
                        float(row['price']) if pd.notna(row['price']) else None,
                        int(row['stock']) if pd.notna(row['stock']) else 0,
                        float(row['rating_average']) if pd.notna(row['rating_average']) else 0,
                        int(row['review_count']) if pd.notna(row['review_count']) else 0,
                        int(row['quantity_sold']) if pd.notna(row['quantity_sold']) else 0,
                        cat_id,
                        seller_id
                    )
                    self.cursor.execute(sql, values)
                    success_count += 1
                except Exception as e:
                    logger.warning(f"Lỗi insert product {row.get('id')}: {e}")
                    continue
            
            self.conn.commit()
            logger.info(f"Import {success_count} products từ {product_path}")
            print(f"✓ Import {success_count} products từ {product_path}")
        except Error as e:
            logger.error(f"Lỗi import products: {e}")
            print(f"✗ Lỗi import products: {e}")
    
    def import_product_images(self, product_path):
        """Import dữ liệu product images"""
        try:
            df = pd.read_csv(product_path)
            df = df.fillna(None)
            
            image_columns = ['image_base_url', 'image_large_url', 'image_medium_url', 
                           'image_small_url', 'image_thumbnail_url']
            
            for _, row in df.iterrows():
                product_id = int(row['id']) if pd.notna(row['id']) else None
                
                for col in image_columns:
                    if col in df.columns and pd.notna(row[col]):
                        # Tách các URL (nếu có nhiều URL cách nhau bằng dấu phẩy)
                        urls = [u.strip() for u in str(row[col]).split(',')]
                        for url in urls:
                            if url and url != 'N/A':
                                sql = """
                                    INSERT INTO product_images (product_id, {})
                                    VALUES (%s, %s)
                                """.format(col.replace('image_', ''))
                                self.cursor.execute(sql, (product_id, url))
            
            self.conn.commit()
            logger.info(f"Import product images từ {product_path}")
            print(f"✓ Import product images")
        except Error as e:
            logger.error(f"Lỗi import product images: {e}")
            print(f"✗ Lỗi import product images: {e}")
    
    def import_customers(self, customer_path):
        """Import dữ liệu customers"""
        try:
            df = pd.read_csv(customer_path)
            df = df.fillna(None)
            
            success_count = 0
            for _, row in df.iterrows():
                try:
                    sql = """
                        INSERT IGNORE INTO customers 
                        (customer_id, full_name, avatar_url, joined_time, total_reviews, total_thanks, group_id)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """
                    values = (
                        int(row['id']) if pd.notna(row['id']) else None,
                        row['full_name'] if pd.notna(row['full_name']) else None,
                        row['avatar_url'] if pd.notna(row['avatar_url']) else None,
                        row['joined_time'] if pd.notna(row['joined_time']) else None,
                        int(row['total_review']) if pd.notna(row['total_review']) else 0,
                        int(row['total_thank']) if pd.notna(row['total_thank']) else 0,
                        int(row['group_id']) if pd.notna(row['group_id']) else None
                    )
                    self.cursor.execute(sql, values)
                    success_count += 1
                except Exception as e:
                    logger.warning(f"Lỗi insert customer {row['id']}: {e}")
                    continue
            
            self.conn.commit()
            logger.info(f"Import {success_count} customers từ {customer_path}")
            print(f"✓ Import {success_count} customers từ {customer_path}")
        except Error as e:
            logger.error(f"Lỗi import customers: {e}")
            print(f"✗ Lỗi import customers: {e}")
    
    def import_reviews(self, review_path):
        """Import dữ liệu reviews"""
        try:
            df = pd.read_csv(review_path)
            df = df.fillna(None)
            
            success_count = 0
            for _, row in df.iterrows():
                try:
                    # Trước tiên insert seller nếu chưa có
                    if pd.notna(row['seller_id']) and pd.notna(row['seller_name']):
                        seller_sql = """
                            INSERT IGNORE INTO sellers (seller_id, seller_name)
                            VALUES (%s, %s)
                        """
                        self.cursor.execute(seller_sql, (int(row['seller_id']), row['seller_name']))
                    
                    sql = """
                        INSERT IGNORE INTO reviews 
                        (review_id, product_id, customer_id, rating, title, content, status, 
                         thank_count, comment_count, seller_id, delivery_rating)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    values = (
                        int(row['id']) if pd.notna(row['id']) else None,
                        int(row['product_id']) if pd.notna(row['product_id']) else None,
                        int(row['customer_id']) if pd.notna(row['customer_id']) else None,
                        int(row['rating']) if pd.notna(row['rating']) else None,
                        row['title'] if pd.notna(row['title']) else None,
                        row['content'] if pd.notna(row['content']) else None,
                        row['status'] if pd.notna(row['status']) else None,
                        int(row['thank_count']) if pd.notna(row['thank_count']) else 0,
                        int(row['comment_count']) if pd.notna(row['comment_count']) else 0,
                        int(row['seller_id']) if pd.notna(row['seller_id']) else None,
                        str(row['delivery_rating']) if pd.notna(row['delivery_rating']) else None
                    )
                    self.cursor.execute(sql, values)
                    success_count += 1
                except Exception as e:
                    logger.warning(f"Lỗi insert review {row['id']}: {e}")
                    continue
            
            self.conn.commit()
            logger.info(f"Import {success_count} reviews từ {review_path}")
            print(f"✓ Import {success_count} reviews từ {review_path}")
        except Error as e:
            logger.error(f"Lỗi import reviews: {e}")
            print(f"✗ Lỗi import reviews: {e}")
    
    def import_buy_histories(self, buy_history_path):
        """Import dữ liệu buy histories"""
        try:
            df = pd.read_csv(buy_history_path)
            df = df.fillna(None)
            
            success_count = 0
            for _, row in df.iterrows():
                try:
                    # Trước tiên insert seller nếu chưa có
                    if pd.notna(row['seller_id']) and pd.notna(row['seller_name']):
                        seller_sql = """
                            INSERT IGNORE INTO sellers (seller_id, seller_name)
                            VALUES (%s, %s)
                        """
                        self.cursor.execute(seller_sql, (int(row['seller_id']), row['seller_name']))
                    
                    sql = """
                        INSERT INTO buy_histories 
                        (customer_id, product_id, seller_id, quantity, price_at_purchase, 
                         total_price, purchased_at, delivery_date, review_id)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    values = (
                        int(row['customer_id']) if pd.notna(row['customer_id']) else None,
                        int(row['product_id']) if pd.notna(row['product_id']) else None,
                        int(row['seller_id']) if pd.notna(row['seller_id']) else None,
                        int(row['quantity']) if pd.notna(row['quantity']) else 1,
                        float(row['price_at_purchase']) if pd.notna(row['price_at_purchase']) else None,
                        float(row['total_price']) if pd.notna(row['total_price']) else None,
                        row['purchased_at'] if pd.notna(row['purchased_at']) else None,
                        row['delivery_date'] if pd.notna(row['delivery_date']) else None,
                        int(row['review_id']) if pd.notna(row['review_id']) else None
                    )
                    self.cursor.execute(sql, values)
                    success_count += 1
                except Exception as e:
                    logger.warning(f"Lỗi insert buy history: {e}")
                    continue
            
            self.conn.commit()
            logger.info(f"Import {success_count} buy histories từ {buy_history_path}")
            print(f"✓ Import {success_count} buy histories từ {buy_history_path}")
        except Error as e:
            logger.error(f"Lỗi import buy histories: {e}")
            print(f"✗ Lỗi import buy histories: {e}")
    
    def import_interactions_from_data(self):
        """Tạo user interactions từ reviews và buy histories"""
        try:
            # Từ reviews
            sql = """
                INSERT INTO user_interactions (customer_id, product_id, action_type, rating, timestamp)
                SELECT customer_id, product_id, 'review', rating, created_at
                FROM reviews
                ON DUPLICATE KEY UPDATE interaction_id=interaction_id
            """
            self.cursor.execute(sql)
            
            # Từ buy histories
            sql = """
                INSERT INTO user_interactions (customer_id, product_id, action_type, quantity, timestamp)
                SELECT customer_id, product_id, 'purchase', quantity, purchased_at
                FROM buy_histories
                WHERE purchased_at IS NOT NULL
                ON DUPLICATE KEY UPDATE interaction_id=interaction_id
            """
            self.cursor.execute(sql)
            
            self.conn.commit()
            logger.info("Tạo user interactions từ reviews và buy histories")
            print("✓ Tạo user interactions")
        except Error as e:
            logger.error(f"Lỗi tạo interactions: {e}")
            print(f"✗ Lỗi tạo interactions: {e}")

    def update_product_sellers_from_reviews(self):
        """Sau khi import reviews, cập nhật seller_id cho products dựa vào review data."""
        try:
            sql = """
                UPDATE products p
                JOIN (
                    SELECT product_id, seller_id
                    FROM reviews
                    WHERE seller_id IS NOT NULL
                    GROUP BY product_id, seller_id
                ) r ON p.product_id = r.product_id
                SET p.seller_id = r.seller_id
                WHERE p.seller_id IS NULL
            """
            self.cursor.execute(sql)
            self.conn.commit()
            affected = self.cursor.rowcount
            logger.info(f"Cập nhật seller_id cho {affected} sản phẩm từ reviews")
            print(f"✓ Cập nhật seller_id cho {affected} sản phẩm")
        except Error as e:
            logger.error(f"Lỗi update seller_id: {e}")
            print(f"✗ Lỗi update seller_id: {e}")

    def build_category_slug_map(self):
        """Lấy mapping {slug: category_id} từ DB."""
        self.cursor.execute("SELECT category_id, category_name FROM categories")
        rows = self.cursor.fetchall()
        return {name: cid for cid, name in rows}


def scan_data_folders(root_path='./data', category_slug_map=None):
    """Quét tất cả các folder trong data để tìm CSV files"""
    data_info = {
        'categories': [],
        'products': [],   # list of (path, category_id)
        'reviews': [],
        'customers': [],
        'buy_histories': []
    }
    category_slug_map = category_slug_map or {}

    for root, dirs, files in os.walk(root_path):
        for file in files:
            if file == 'category.csv':
                data_info['categories'].append(os.path.join(root, file))
            elif file == 'product.csv':
                # Map tên folder (slug) → category_id từ DB
                folder_slug = os.path.basename(root)
                cat_id = category_slug_map.get(folder_slug)
                data_info['products'].append((os.path.join(root, file), cat_id))
            elif file == 'reviews.csv':
                data_info['reviews'].append(os.path.join(root, file))
            elif file == 'customers.csv':
                data_info['customers'].append(os.path.join(root, file))
            elif file == 'buy_historys.csv':
                data_info['buy_histories'].append(os.path.join(root, file))
    
    return data_info

def main():
    print("=" * 60)
    print("IMPORT DỮ LIỆU TỪ CSV VÀO DATABASE")
    print("=" * 60)
    
    db = DatabaseManager(DB_CONFIG)
    
    try:
        # Kết nối database
        db.connect()
        
        # Tạo schema
        print("\n[1/5] Tạo schema database...")
        db.create_schema()
        
        # Scan các folder
        print("\n[2/5] Quét dữ liệu từ folders...")
        category_slug_map = db.build_category_slug_map()
        print(f"   - Category map từ DB: {category_slug_map}")
        data_info = scan_data_folders(category_slug_map=category_slug_map)
        
        print(f"   - Tìm thấy {len(data_info['categories'])} file categories")
        print(f"   - Tìm thấy {len(data_info['products'])} file products")
        print(f"   - Tìm thấy {len(data_info['reviews'])} file reviews")
        print(f"   - Tìm thấy {len(data_info['customers'])} file customers")
        print(f"   - Tìm thấy {len(data_info['buy_histories'])} file buy_histories")
        
        # Import categories (từ file đầu tiên)
        if data_info['categories']:
            print("\n[3/5] Import categories...")
            db.import_categories(data_info['categories'][0])
        
        # Import products, images, customers, reviews, buy_histories
        print("\n[4/5] Import products & related data...")
        for i, (product_path, category_id) in enumerate(data_info['products'], 1):
            folder_path = os.path.dirname(product_path)
            print(f"\n   Processing folder {i}/{len(data_info['products'])}: {folder_path}")
            if category_id:
                print(f"   (category_id từ folder: {category_id})")

            db.import_products(product_path, category_id=category_id)
            
            # Import images
            db.import_product_images(product_path)
            
            # Import customers, reviews, buy_histories từ cùng folder
            customers_path = os.path.join(folder_path, 'customers.csv')
            if os.path.exists(customers_path):
                db.import_customers(customers_path)
            
            reviews_path = os.path.join(folder_path, 'reviews.csv')
            if os.path.exists(reviews_path):
                db.import_reviews(reviews_path)
            
            buy_history_path = os.path.join(folder_path, 'buy_historys.csv')
            if os.path.exists(buy_history_path):
                db.import_buy_histories(buy_history_path)
        
        # Patch seller_id vào products từ reviews
        print("\n[5/6] Cập nhật seller_id cho products từ reviews...")
        db.update_product_sellers_from_reviews()

        # Tạo interactions
        print("\n[6/6] Tạo user interactions từ reviews & purchases...")
        db.import_interactions_from_data()
        
        print("\n" + "=" * 60)
        print("✓ HOÀN THÀNH IMPORT DỮ LIỆU")
        print("=" * 60)
        logger.info("Hoàn thành import dữ liệu")
        
    except Exception as e:
        logger.error(f"Lỗi chung: {e}")
        print(f"\n✗ Lỗi: {e}")
    finally:
        db.disconnect()

if __name__ == "__main__":
    main()
