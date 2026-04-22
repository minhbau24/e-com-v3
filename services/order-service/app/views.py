import uuid
from django.utils import timezone
from django.db import connection
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import CartSession, BuyHistory
from .serializers import (
    CartSessionSerializer, CartAddSerializer,
    BuyHistorySerializer, CheckoutSerializer
)


class CartView(APIView):
    """
    GET  /api/orders/cart/?customer_id=X  — Get cart items
    POST /api/orders/cart/                — Add to cart
    """
    permission_classes = [AllowAny]

    def get(self, request):
        customer_id = request.query_params.get('customer_id')
        if not customer_id:
            return Response({'error': 'customer_id is required'}, status=400)

        items = CartSession.objects.filter(
            customer_id=customer_id,
            purchased_at__isnull=True,
            removed_at__isnull=True
        )
        serializer = CartSessionSerializer(items, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CartAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        customer_id = serializer.validated_data['customer_id']
        product_id = serializer.validated_data['product_id']
        quantity = serializer.validated_data['quantity']

        # Check if already in cart
        existing = CartSession.objects.filter(
            customer_id=customer_id,
            product_id=product_id,
            purchased_at__isnull=True,
            removed_at__isnull=True
        ).first()

        if existing:
            existing.quantity += quantity
            existing.save()
            cart_item = existing
        else:
            cart_item = CartSession.objects.create(
                customer_id=customer_id,
                product_id=product_id,
                quantity=quantity
            )

        # Log user interaction: add_to_cart
        self._log_interaction(customer_id, product_id, 'add_to_cart', quantity)

        return Response(
            CartSessionSerializer(cart_item).data,
            status=status.HTTP_201_CREATED
        )

    def _log_interaction(self, customer_id, product_id, action, quantity=1):
        """Log interaction to user_interactions table directly."""
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO user_interactions (customer_id, product_id, action_type, quantity)
                       VALUES (%s, %s, %s, %s)""",
                    [customer_id, product_id, action, quantity]
                )
        except Exception:
            pass  # Non-critical


class CartDeleteView(APIView):
    """
    DELETE /api/orders/cart/<cart_session_id>/
    """
    permission_classes = [AllowAny]

    def delete(self, request, cart_session_id):
        try:
            item = CartSession.objects.get(cart_session_id=cart_session_id)
            item.removed_at = timezone.now()
            item.save()

            # Log interaction
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO user_interactions (customer_id, product_id, action_type)
                           VALUES (%s, %s, 'remove_from_cart')""",
                        [item.customer_id, item.product_id]
                    )
            except Exception:
                pass

            return Response(status=status.HTTP_204_NO_CONTENT)
        except CartSession.DoesNotExist:
            return Response({'error': 'Cart item not found'}, status=404)


class CartUpdateView(APIView):
    """
    PATCH /api/orders/cart/<cart_session_id>/
    Body: {"quantity": 3}
    """
    permission_classes = [AllowAny]

    def patch(self, request, cart_session_id):
        try:
            item = CartSession.objects.get(
                cart_session_id=cart_session_id,
                purchased_at__isnull=True,
                removed_at__isnull=True
            )
        except CartSession.DoesNotExist:
            return Response({'error': 'Cart item not found'}, status=404)

        quantity = request.data.get('quantity')
        if quantity is not None and int(quantity) > 0:
            item.quantity = int(quantity)
            item.save()

        return Response(CartSessionSerializer(item).data)


class CheckoutView(APIView):
    """
    POST /api/orders/checkout/
    Body: {"customer_id": 12345}
    Moves all active cart items to buy_histories.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        customer_id = serializer.validated_data['customer_id']
        cart_items = CartSession.objects.filter(
            customer_id=customer_id,
            purchased_at__isnull=True,
            removed_at__isnull=True
        )

        if not cart_items.exists():
            return Response(
                {'error': 'Giỏ hàng trống'},
                status=status.HTTP_400_BAD_REQUEST
            )

        order_id = str(uuid.uuid4())[:12].upper()
        now = timezone.now()
        purchases = []

        for item in cart_items:
            # Get product price from products table
            price = self._get_product_price(item.product_id)

            purchase = BuyHistory.objects.create(
                order_id=order_id,
                customer_id=customer_id,
                product_id=item.product_id,
                quantity=item.quantity,
                price_at_purchase=price,
                total_price=(price or 0) * item.quantity,
                purchased_at=now,
            )
            purchases.append(purchase)

            # Mark cart item as purchased
            item.purchased_at = now
            item.save()

            # Log purchase interaction
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO user_interactions
                           (customer_id, product_id, action_type, quantity)
                           VALUES (%s, %s, 'purchase', %s)""",
                        [customer_id, item.product_id, item.quantity]
                    )
            except Exception:
                pass

        return Response({
            'order_id': order_id,
            'items': BuyHistorySerializer(purchases, many=True).data,
            'total': sum(float(p.total_price or 0) for p in purchases),
        }, status=status.HTTP_201_CREATED)

    def _get_product_price(self, product_id):
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT price FROM products WHERE product_id = %s",
                    [product_id]
                )
                row = cursor.fetchone()
                return row[0] if row else 0
        except Exception:
            return 0


class OrderHistoryView(APIView):
    """
    GET /api/orders/history/?customer_id=X
    """
    permission_classes = [AllowAny]

    def get(self, request):
        customer_id = request.query_params.get('customer_id')
        if not customer_id:
            return Response({'error': 'customer_id is required'}, status=400)

        purchases = BuyHistory.objects.filter(
            customer_id=customer_id
        ).order_by('-purchased_at')[:50]

        return Response(BuyHistorySerializer(purchases, many=True).data)
