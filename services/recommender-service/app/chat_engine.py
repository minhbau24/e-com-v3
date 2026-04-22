from neo4j import GraphDatabase
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class Neo4jChatEngine:
    def __init__(self):
        self.uri = settings.NEO4J_URI
        self.user = settings.NEO4J_USER
        self.password = settings.NEO4J_PASSWORD
        self.driver = None
        self._connect()

    def _connect(self):
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            logger.info("Connected to Neo4j successfully for Chat Engine.")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            self.driver = None

    def close(self):
        if self.driver:
            self.driver.close()

    def chat(self, message: str) -> dict:
        """
        Process user message and return a response object.
        Returns: { "text": str, "products": list }
        """
        message_lower = message.lower()
        
        # 1. Intent: Best sellers
        if any(kw in message_lower for kw in ["bán chạy", "mua nhiều", "hot nhất"]):
            return self._get_best_sellers()
            
        # 2. Intent: Top rated
        elif any(kw in message_lower for kw in ["tốt nhất", "đánh giá cao", "5 sao"]):
            return self._get_top_rated()
            
        # 3. Intent: Search by keyword
        else:
            # Extract potential keywords by removing stop words (basic approach)
            stop_words = ["tìm", "cho", "tôi", "muốn", "mua", "sản", "phẩm", "xem", "có", "không", "nào"]
            words = message_lower.split()
            keywords = [w for w in words if w not in stop_words]
            
            if keywords:
                keyword = " ".join(keywords)
                return self._search_products(keyword)
            else:
                return {
                    "text": "Xin lỗi, tôi chưa hiểu ý bạn. Bạn có thể nói rõ hơn bạn muốn tìm gì không? (VD: 'Tìm điện thoại', 'Sản phẩm bán chạy nhất')",
                    "products": []
                }

    def _get_best_sellers(self):
        query = """
        MATCH (p:Product)
        WHERE p.quantity_sold > 0
        RETURN p.id AS id, p.name AS name, p.price AS price, p.quantity_sold AS sold, p.rating_average AS rating
        ORDER BY p.quantity_sold DESC
        LIMIT 5
        """
        results = self._run_query(query)
        if not results:
            return {"text": "Hiện chưa có thông tin sản phẩm bán chạy.", "products": []}
            
        text = "Dưới đây là các sản phẩm bán chạy nhất hiện nay:"
        return {"text": text, "products": results}

    def _get_top_rated(self):
        query = """
        MATCH (p:Product)
        WHERE p.review_count > 10
        RETURN p.id AS id, p.name AS name, p.price AS price, p.rating_average AS rating, p.review_count as reviews
        ORDER BY p.rating_average DESC, p.review_count DESC
        LIMIT 5
        """
        results = self._run_query(query)
        if not results:
            return {"text": "Hiện chưa có thông tin đánh giá sản phẩm.", "products": []}
            
        text = "Các sản phẩm được đánh giá cao nhất:"
        return {"text": text, "products": results}

    def _search_products(self, keyword):
        query = """
        MATCH (p:Product)
        OPTIONAL MATCH (p)-[:BELONGS_TO]->(c:Category)
        WHERE toLower(p.name) CONTAINS $keyword OR toLower(c.name) CONTAINS $keyword
        RETURN p.id AS id, p.name AS name, p.price AS price, p.rating_average AS rating
        ORDER BY p.rating_average DESC
        LIMIT 5
        """
        results = self._run_query(query, {"keyword": keyword})
        if not results:
            return {"text": f"Xin lỗi, tôi không tìm thấy sản phẩm nào phù hợp với '{keyword}'.", "products": []}
            
        text = f"Tôi tìm thấy một vài sản phẩm liên quan đến '{keyword}':"
        return {"text": text, "products": results}

    def _run_query(self, query, parameters=None):
        if not self.driver:
            logger.error("Neo4j driver is not initialized.")
            return []
            
        try:
            with self.driver.session() as session:
                result = session.run(query, parameters or {})
                return [dict(record) for record in result]
        except Exception as e:
            logger.error(f"Error executing Cypher query: {e}")
            return []
