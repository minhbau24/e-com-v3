@echo off
REM Start all microservices for e-com-v3
REM Run this script from the project root: c:\project\e-com-v3

echo ============================================
echo   E-Commerce Platform - Starting Services
echo ============================================

echo.
echo [1/4] Starting User Service on port 8001...
start "user-service" cmd /k "cd /d c:\project\e-com-v3\services\user-service && conda activate django && python manage.py runserver 8001"

echo [2/4] Starting Product Service on port 8002...
start "product-service" cmd /k "cd /d c:\project\e-com-v3\services\product-service && conda activate django && python manage.py runserver 8002"

echo [3/4] Starting Order Service on port 8003...
start "order-service" cmd /k "cd /d c:\project\e-com-v3\services\order-service && conda activate django && python manage.py runserver 8003"

echo [4/4] Starting Recommender Service on port 8004...
start "recommender-service" cmd /k "cd /d c:\project\e-com-v3\services\recommender-service && conda activate django && python manage.py runserver 8004"

echo.
echo ============================================
echo   All services started!
echo   User:        http://localhost:8001
echo   Product:     http://localhost:8002
echo   Order:       http://localhost:8003
echo   Recommender: http://localhost:8004
echo ============================================
