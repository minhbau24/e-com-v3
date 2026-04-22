import mysql.connector
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError
import logging
from db_config import DB_CONFIG as MYSQL_CONFIG
from neo4j_config import NEO4J_CONFIG, BATCH_SIZE, LOGGING_CONFIG

# Cấu hình logging
logging.basicConfig(
    filename='neo4j_import.log',
    level=logging.INFO,
    format=LOGGING_CONFIG['format']
)
logger = logging.getLogger(__name__)

class Neo4jImporter:
    def __init__(self, neo4j_config, mysql_config):
        self.neo4j_config = neo4j_config
        self.mysql_config = mysql_config
        self.neo4j_driver = None
        self.mysql_conn = None
        self.mysql_cursor = None
    
    def connect_neo4j(self):
        """Kết nối Neo4j"""
        try:
            self.neo4j_driver = GraphDatabase.driver(
                self.neo4j_config['uri'],
                auth=(self.neo4j_config['user'], self.neo4j_config['password'])
            )
            self.neo4j_driver.verify_connectivity()
            logger.info("Kết nối Neo4j thành công")
            print("✓ Kết nối Neo4j thành công")
        except Exception as e:
            logger.error(f"Lỗi kết nối Neo4j: {e}")
            print(f"✗ Lỗi kết nối Neo4j: {e}")
            raise
    
    def connect_mysql(self):
        """Kết nối MySQL"""
        try:
            self.mysql_conn = mysql.connector.connect(**self.mysql_config)
            self.mysql_cursor = self.mysql_conn.cursor(dictionary=True)
            logger.info("Kết nối MySQL thành công")
            print("✓ Kết nối MySQL thành công")
        except Exception as e:
            logger.error(f"Lỗi kết nối MySQL: {e}")
            print(f"✗ Lỗi kết nối MySQL: {e}")
            raise
    
    def disconnect_neo4j(self):
        """Ngắt kết nối Neo4j"""
        if self.neo4j_driver:
            self.neo4j_driver.close()
        logger.info("Ngắt kết nối Neo4j")
        print("✓ Ngắt kết nối Neo4j")
    
    def disconnect_mysql(self):
        """Ngắt kết nối MySQL"""
        if self.mysql_cursor:
            self.mysql_cursor.close()
        if self.mysql_conn:
            self.mysql_conn.close()
        logger.info("Ngắt kết nối MySQL")
        print("✓ Ngắt kết nối MySQL")
    
    def clear_neo4j(self):
        """Xóa toàn bộ dữ liệu cũ trong Neo4j"""
        try:
            with self.neo4j_driver.session() as session:
                session.run("MATCH (n) DETACH DELETE n")
            logger.info("Xóa dữ liệu cũ thành công")
            print("✓ Xóa dữ liệu cũ thành công")
        except Exception as e:
            logger.error(f"Lỗi xóa dữ liệu: {e}")
            print(f"✗ Lỗi xóa dữ liệu: {e}")
    
    def create_indices(self):
        """Tạo indices để tăng performance"""
        try:
            with self.neo4j_driver.session() as session:
                # Tạo constraints
                session.run("""
                    CREATE CONSTRAINT IF NOT EXISTS FOR (p:Product) 
                    REQUIRE p.id IS UNIQUE
                """)
                session.run("""
                    CREATE CONSTRAINT IF NOT EXISTS FOR (c:Category) 
                    REQUIRE c.id IS UNIQUE
                """)
                session.run("""
                    CREATE CONSTRAINT IF NOT EXISTS FOR (cust:Customer) 
                    REQUIRE cust.id IS UNIQUE
                """)
                session.run("""
                    CREATE CONSTRAINT IF NOT EXISTS FOR (s:Seller) 
                    REQUIRE s.id IS UNIQUE
                """)
                session.run("""
                    CREATE CONSTRAINT IF NOT EXISTS FOR (r:Review) 
                    REQUIRE r.id IS UNIQUE
                """)
                
                # Tạo indices
                session.run("CREATE INDEX IF NOT EXISTS FOR (p:Product) ON (p.price)")
                session.run("CREATE INDEX IF NOT EXISTS FOR (p:Product) ON (p.rating_average)")
                session.run("CREATE INDEX IF NOT EXISTS FOR (c:Category) ON (c.name)")
                
            logger.info("Tạo indices thành công")
            print("✓ Tạo indices thành công")
        except Exception as e:
            logger.warning(f"Lỗi tạo indices: {e}")
            print(f"⚠ Lỗi tạo indices: {e}")
    
    def import_categories(self):
        """Import categories"""
        try:
            self.mysql_cursor.execute("SELECT * FROM categories")
            categories = self.mysql_cursor.fetchall()
            
            with self.neo4j_driver.session() as session:
                for i, cat in enumerate(categories):
                    session.run("""
                        CREATE (c:Category {
                            id: $id,
                            name: $name,
                            url_key: $url_key,
                            level: $level
                        })
                    """, {
                        'id': cat['category_id'],
                        'name': cat['category_name'],
                        'url_key': cat['url_key'],
                        'level': cat['level']
                    })
                    
                    # Tạo relationship parent-child
                    if cat['parent_id']:
                        session.run("""
                            MATCH (parent:Category {id: $parent_id})
                            MATCH (child:Category {id: $category_id})
                            CREATE (parent)-[:HAS_SUBCATEGORY]->(child)
                        """, {
                            'parent_id': cat['parent_id'],
                            'category_id': cat['category_id']
                        })
            
            logger.info(f"Import {len(categories)} categories thành công")
            print(f"✓ Import {len(categories)} categories")
        except Exception as e:
            logger.error(f"Lỗi import categories: {e}")
            print(f"✗ Lỗi import categories: {e}")
    
    def import_sellers(self):
        """Import sellers"""
        try:
            self.mysql_cursor.execute("SELECT DISTINCT seller_id, seller_name FROM sellers")
            sellers = self.mysql_cursor.fetchall()
            
            with self.neo4j_driver.session() as session:
                for seller in sellers:
                    session.run("""
                        CREATE (s:Seller {
                            id: $id,
                            name: $name
                        })
                    """, {
                        'id': seller['seller_id'],
                        'name': seller['seller_name']
                    })
            
            logger.info(f"Import {len(sellers)} sellers thành công")
            print(f"✓ Import {len(sellers)} sellers")
        except Exception as e:
            logger.error(f"Lỗi import sellers: {e}")
            print(f"✗ Lỗi import sellers: {e}")
    
    def import_products(self):
        """Import products"""
        try:
            self.mysql_cursor.execute("SELECT * FROM products")
            products = self.mysql_cursor.fetchall()
            
            with self.neo4j_driver.session() as session:
                for i, prod in enumerate(products):
                    session.run("""
                        CREATE (p:Product {
                            id: $id,
                            name: $name,
                            price: $price,
                            rating_average: $rating,
                            review_count: $review_count,
                            stock: $stock,
                            quantity_sold: $quantity_sold,
                            description: $description
                        })
                    """, {
                        'id': prod['product_id'],
                        'name': prod['product_name'],
                        'price': float(prod['price']) if prod['price'] else 0,
                        'rating': float(prod['rating_average']) if prod['rating_average'] else 0,
                        'review_count': prod['review_count'],
                        'stock': prod['stock'],
                        'quantity_sold': prod['quantity_sold'],
                        'description': prod['description'][:500] if prod['description'] else ''
                    })
                    
                    # Relationship product belongs to category
                    if prod['category_id']:
                        session.run("""
                            MATCH (p:Product {id: $product_id})
                            MATCH (c:Category {id: $category_id})
                            CREATE (p)-[:BELONGS_TO]->(c)
                        """, {
                            'product_id': prod['product_id'],
                            'category_id': prod['category_id']
                        })
                    
                    # Relationship product sold by seller
                    if prod['seller_id']:
                        session.run("""
                            MATCH (p:Product {id: $product_id})
                            MATCH (s:Seller {id: $seller_id})
                            CREATE (p)-[:SOLD_BY]->(s)
                        """, {
                            'product_id': prod['product_id'],
                            'seller_id': prod['seller_id']
                        })
                    
                    if (i + 1) % BATCH_SIZE == 0:
                        logger.info(f"Imported {i + 1} products...")
            
            logger.info(f"Import {len(products)} products thành công")
            print(f"✓ Import {len(products)} products")
        except Exception as e:
            logger.error(f"Lỗi import products: {e}")
            print(f"✗ Lỗi import products: {e}")
    
    def import_customers(self):
        """Import customers"""
        try:
            self.mysql_cursor.execute("SELECT * FROM customers LIMIT 10000")
            customers = self.mysql_cursor.fetchall()
            
            with self.neo4j_driver.session() as session:
                for cust in customers:
                    session.run("""
                        CREATE (c:Customer {
                            id: $id,
                            full_name: $name,
                            total_reviews: $total_reviews,
                            total_thanks: $total_thanks
                        })
                    """, {
                        'id': cust['customer_id'],
                        'name': cust['full_name'],
                        'total_reviews': cust['total_reviews'],
                        'total_thanks': cust['total_thanks']
                    })
            
            logger.info(f"Import {len(customers)} customers thành công")
            print(f"✓ Import {len(customers)} customers")
        except Exception as e:
            logger.error(f"Lỗi import customers: {e}")
            print(f"✗ Lỗi import customers: {e}")
    
    def import_purchases(self):
        """Import purchase relationships"""
        try:
            self.mysql_cursor.execute("""
                SELECT customer_id, product_id, quantity, purchased_at 
                FROM buy_histories 
                WHERE purchased_at IS NOT NULL
                LIMIT 50000
            """)
            purchases = self.mysql_cursor.fetchall()
            
            with self.neo4j_driver.session() as session:
                for pur in purchases:
                    session.run("""
                        MATCH (c:Customer {id: $customer_id})
                        MATCH (p:Product {id: $product_id})
                        CREATE (c)-[:PURCHASES {
                            quantity: $quantity,
                            purchased_at: $purchased_at
                        }]->(p)
                    """, {
                        'customer_id': pur['customer_id'],
                        'product_id': pur['product_id'],
                        'quantity': pur['quantity'],
                        'purchased_at': str(pur['purchased_at']) if pur['purchased_at'] else None
                    })
            
            logger.info(f"Import {len(purchases)} purchase relationships thành công")
            print(f"✓ Import {len(purchases)} purchases")
        except Exception as e:
            logger.error(f"Lỗi import purchases: {e}")
            print(f"✗ Lỗi import purchases: {e}")
    
    def import_reviews(self):
        """Import review relationships"""
        try:
            self.mysql_cursor.execute("""
                SELECT id, customer_id, product_id, rating, title
                FROM reviews
                LIMIT 20000
            """)
            reviews = self.mysql_cursor.fetchall()
            
            with self.neo4j_driver.session() as session:
                for rev in reviews:
                    session.run("""
                        CREATE (r:Review {
                            id: $id,
                            rating: $rating,
                            title: $title
                        })
                    """, {
                        'id': rev['id'],
                        'rating': rev['rating'],
                        'title': rev['title']
                    })
                    
                    # Connect review to customer
                    session.run("""
                        MATCH (r:Review {id: $review_id})
                        MATCH (c:Customer {id: $customer_id})
                        CREATE (r)-[:BY]->(c)
                    """, {
                        'review_id': rev['id'],
                        'customer_id': rev['customer_id']
                    })
                    
                    # Connect review to product
                    session.run("""
                        MATCH (r:Review {id: $review_id})
                        MATCH (p:Product {id: $product_id})
                        CREATE (r)-[:REVIEWS]->(p)
                    """, {
                        'review_id': rev['id'],
                        'product_id': rev['product_id']
                    })
                    
                    # Create REVIEWS relationship between customer and product
                    session.run("""
                        MATCH (c:Customer {id: $customer_id})
                        MATCH (p:Product {id: $product_id})
                        CREATE (c)-[:REVIEWS {rating: $rating}]->(p)
                    """, {
                        'customer_id': rev['customer_id'],
                        'product_id': rev['product_id'],
                        'rating': rev['rating']
                    })
            
            logger.info(f"Import {len(reviews)} reviews thành công")
            print(f"✓ Import {len(reviews)} reviews")
        except Exception as e:
            logger.error(f"Lỗi import reviews: {e}")
            print(f"✗ Lỗi import reviews: {e}")
    
    def create_similarity_relationships(self):
        """Tạo relationships giữa các sản phẩm tương tự"""
        try:
            with self.neo4j_driver.session() as session:
                # Sản phẩm trong cùng category
                session.run("""
                    MATCH (p1:Product)-[:BELONGS_TO]->(c:Category)<-[:BELONGS_TO]-(p2:Product)
                    WHERE p1.id < p2.id AND p1.price > 0 AND p2.price > 0
                    AND abs(p1.price - p2.price) / p1.price < 0.5
                    CREATE (p1)-[:SIMILAR_TO]->(p2)
                """)
                
                logger.info("Tạo similarity relationships thành công")
                print("✓ Tạo similarity relationships")
        except Exception as e:
            logger.error(f"Lỗi tạo similarity relationships: {e}")
            print(f"✗ Lỗi tạo similarity relationships: {e}")
    
    def get_stats(self):
        """Lấy thống kê graph"""
        try:
            with self.neo4j_driver.session() as session:
                stats = {}
                
                result = session.run("MATCH (p:Product) RETURN COUNT(p) as count")
                stats['products'] = result.single()['count']
                
                result = session.run("MATCH (c:Customer) RETURN COUNT(c) as count")
                stats['customers'] = result.single()['count']
                
                result = session.run("MATCH (c:Category) RETURN COUNT(c) as count")
                stats['categories'] = result.single()['count']
                
                result = session.run("MATCH (s:Seller) RETURN COUNT(s) as count")
                stats['sellers'] = result.single()['count']
                
                result = session.run("MATCH (r:Review) RETURN COUNT(r) as count")
                stats['reviews'] = result.single()['count']
                
                result = session.run("MATCH ()-[rel]->() RETURN COUNT(rel) as count")
                stats['relationships'] = result.single()['count']
                
                return stats
        except Exception as e:
            logger.error(f"Lỗi lấy stats: {e}")
            return {}

def main():
    print("=" * 70)
    print("IMPORT DỮ LIỆU TỪ MYSQL VÀO NEO4J KNOWLEDGE GRAPH")
    print("=" * 70)
    
    importer = Neo4jImporter(NEO4J_CONFIG, MYSQL_CONFIG)
    
    try:
        # Kết nối
        print("\n[1/8] Kết nối Neo4j & MySQL...")
        importer.connect_neo4j()
        importer.connect_mysql()
        
        # Xóa dữ liệu cũ
        print("\n[2/8] Xóa dữ liệu cũ...")
        importer.clear_neo4j()
        
        # Tạo indices
        print("\n[3/8] Tạo indices...")
        importer.create_indices()
        
        # Import dữ liệu
        print("\n[4/8] Import categories...")
        importer.import_categories()
        
        print("\n[5/8] Import sellers...")
        importer.import_sellers()
        
        print("\n[6/8] Import products...")
        importer.import_products()
        
        print("\n[7/8] Import customers & purchases & reviews...")
        importer.import_customers()
        importer.import_purchases()
        importer.import_reviews()
        
        # Tạo relationships
        print("\n[8/8] Tạo similarity relationships...")
        importer.create_similarity_relationships()
        
        # Thống kê
        print("\n" + "=" * 70)
        print("THỐNG KÊ KNOWLEDGE GRAPH")
        print("=" * 70)
        stats = importer.get_stats()
        print(f"✓ Products: {stats.get('products', 0):,}")
        print(f"✓ Customers: {stats.get('customers', 0):,}")
        print(f"✓ Categories: {stats.get('categories', 0):,}")
        print(f"✓ Sellers: {stats.get('sellers', 0):,}")
        print(f"✓ Reviews: {stats.get('reviews', 0):,}")
        print(f"✓ Relationships: {stats.get('relationships', 0):,}")
        
        print("\n" + "=" * 70)
        print("✓ HOÀN THÀNH IMPORT VÀO NEO4J")
        print("=" * 70)
        print("\nBạn có thể truy cập Neo4j Browser tại: http://localhost:7474")
        print("Username: neo4j")
        
        logger.info("Hoàn thành import dữ liệu")
        
    except Exception as e:
        logger.error(f"Lỗi chung: {e}")
        print(f"\n✗ Lỗi: {e}")
    finally:
        importer.disconnect_neo4j()
        importer.disconnect_mysql()

if __name__ == "__main__":
    main()
