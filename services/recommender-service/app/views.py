from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .recommender import RNNRecommender


class RecommendView(APIView):
    """
    GET /api/recommend/?user_id=<id>&limit=10
    Returns recommended product IDs for a user.
    Falls back to popular products for cold-start users.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        user_id = request.query_params.get('user_id')
        limit = int(request.query_params.get('limit', 10))

        recommender = RNNRecommender()

        if user_id:
            product_ids = recommender.recommend(
                customer_id=int(user_id),
                top_k=limit
            )
            source = 'rnn' if len(recommender._get_user_sequence(int(user_id))) >= 2 else 'cold_start'
        else:
            product_ids = recommender._cold_start(top_k=limit)
            source = 'cold_start'

        return Response({
            'product_ids': product_ids,
            'source': source,
            'count': len(product_ids),
        })


class SimilarProductsView(APIView):
    """
    GET /api/recommend/similar/<product_id>/?limit=10
    Returns similar product IDs based on embedding similarity.
    """
    permission_classes = [AllowAny]

    def get(self, request, product_id):
        limit = int(request.query_params.get('limit', 10))

        recommender = RNNRecommender()
        product_ids = recommender.get_similar_products(
            product_id=product_id,
            top_k=limit
        )

        return Response({
            'product_id': product_id,
            'similar_ids': product_ids,
            'count': len(product_ids),
        })


class HealthView(APIView):
    """
    GET /api/recommend/health/
    Check if recommender model is loaded.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        recommender = RNNRecommender()
        return Response({
            'status': 'ok' if recommender.ready else 'degraded',
            'model_loaded': recommender.ready,
            'num_products': recommender.num_products,
        })

from .chat_engine import Neo4jChatEngine

class ChatView(APIView):
    """
    POST /api/recommend/chat/
    Body: {"message": "Tìm điện thoại"}
    Returns products from Neo4j graph based on simple intent parsing.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        message = request.data.get('message', '')
        if not message:
            return Response({"error": "Message is required"}, status=400)
            
        engine = Neo4jChatEngine()
        response_data = engine.chat(message)
        engine.close()
        
        return Response(response_data)
