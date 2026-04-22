#!/bin/bash
# Start all Django services locally on different ports

echo "Starting services..."
echo ""

# User Service
cd services/user-service
echo "Starting user-service on port 8001..."
python manage.py runserver 0.0.0.0:8001 &
USER_PID=$!

# Product Service
cd ../product-service
echo "Starting product-service on port 8002..."
python manage.py runserver 0.0.0.0:8002 &
PRODUCT_PID=$!

# Order Service
cd ../order-service
echo "Starting order-service on port 8003..."
python manage.py runserver 0.0.0.0:8003 &
ORDER_PID=$!

# Recommender Service
cd ../recommender-service
echo "Starting recommender-service on port 8004..."
python manage.py runserver 0.0.0.0:8004 &
RECOMMENDER_PID=$!

cd ../..

echo ""
echo "All services started!"
echo "- User Service: http://localhost:8001/api/users/"
echo "- Product Service: http://localhost:8002/api/products/"
echo "- Order Service: http://localhost:8003/api/orders/"
echo "- Recommender Service: http://localhost:8004/api/recommend/"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for all processes
wait $USER_PID $PRODUCT_PID $ORDER_PID $RECOMMENDER_PID
