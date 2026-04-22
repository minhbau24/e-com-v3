from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Customer, UserInteraction
from .serializers import (
    CustomerSerializer, CustomerLoginSerializer,
    UserInteractionSerializer, UserInteractionCreateSerializer
)


class LoginView(APIView):
    """
    POST /api/users/login/
    Body: {"customer_id": 12345}
    Returns JWT tokens for the customer.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CustomerLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        customer_id = serializer.validated_data['customer_id']
        customer = Customer.objects.get(customer_id=customer_id)

        # Generate JWT tokens with customer_id as the identifier
        refresh = RefreshToken()
        refresh['customer_id'] = customer_id
        refresh['full_name'] = customer.full_name or ''

        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'customer': CustomerSerializer(customer).data,
        })


class CustomerListView(generics.ListAPIView):
    """
    GET /api/users/
    List all customers (paginated).
    """
    serializer_class = CustomerSerializer
    queryset = Customer.objects.all()
    permission_classes = [AllowAny]


class ProfileView(APIView):
    """
    GET /api/users/<customer_id>/
    Get customer profile by ID.
    """
    permission_classes = [AllowAny]

    def get(self, request, customer_id):
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return Response(
                {'error': 'Không tìm thấy khách hàng'},
                status=status.HTTP_404_NOT_FOUND
            )
        return Response(CustomerSerializer(customer).data)


class InteractionLogView(APIView):
    """
    GET /api/users/<customer_id>/interactions/
    POST /api/users/interactions/
    """
    permission_classes = [AllowAny]

    def get(self, request, customer_id):
        interactions = UserInteraction.objects.filter(
            customer_id=customer_id
        ).order_by('-timestamp')[:50]
        serializer = UserInteractionSerializer(interactions, many=True)
        return Response(serializer.data)


class InteractionCreateView(APIView):
    """
    POST /api/users/interactions/
    Log a user interaction (click, view, add_to_cart, etc.)
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserInteractionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        interaction = UserInteraction.objects.create(**serializer.validated_data)
        return Response(
            UserInteractionSerializer(interaction).data,
            status=status.HTTP_201_CREATED
        )
