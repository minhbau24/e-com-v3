@echo off
REM Start all Django services locally on different ports

echo Starting services...
echo.

cd services\user-service
echo Starting user-service on port 8001...
start "user-service" cmd /k "python manage.py runserver 0.0.0.0:8001"

cd ..\product-service
echo Starting product-service on port 8002...
start "product-service" cmd /k "python manage.py runserver 0.0.0.0:8002"

cd ..\order-service
echo Starting order-service on port 8003...
start "order-service" cmd /k "python manage.py runserver 0.0.0.0:8003"

cd ..\recommender-service
echo Starting recommender-service on port 8004...
start "recommender-service" cmd /k "python manage.py runserver 0.0.0.0:8004"

cd ..\..

echo.
echo All services started!
echo - User Service: http://localhost:8001/api/users/
echo - Product Service: http://localhost:8002/api/products/
echo - Order Service: http://localhost:8003/api/orders/
echo - Recommender Service: http://localhost:8004/api/recommend/
echo.
pause
