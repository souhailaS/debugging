#!/bin/bash
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

if ! command -v mysql &> /dev/null; then
    echo "Error: MySQL is not installed"
    echo "Please install MySQL: brew install mysql (macOS) or apt-get install mysql-server (Linux)"
    exit 1
fi

mkdir -p logs
mysql -u ecommerce_user -pecommerce_pass -e "USE ecommerce;" 2>/dev/null

if [ $? -ne 0 ]; then
    echo "Database 'ecommerce' not found or user doesn't have access. Creating database..."

    mysql -u root -e "SELECT 1;" 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "Running init.sql as root user..."
        mysql -u root < init.sql
    else
        echo "Trying with root password..."
        mysql -u root -p < init.sql
    fi

    if [ $? -eq 0 ]; then
        echo "Database created successfully!"
    else
        echo "Error: Failed to create database."
        echo "Please run manually: mysql -u root -p < init.sql"
        exit 1
    fi
else
    echo "Database 'ecommerce' exists and is accessible"
fi

echo ""

python3 services/user_service.py > logs/user_service.log 2>&1 &
USER_PID=$!

python3 services/inventory_service.py > logs/inventory_service.log 2>&1 &
INVENTORY_PID=$!

python3 services/notification_service.py > logs/notification_service.log 2>&1 &
NOTIFICATION_PID=$!

python3 services/order_service.py > logs/order_service.log 2>&1 &
ORDER_PID=$!

python3 services/payment_service.py > logs/payment_service.log 2>&1 &
PAYMENT_PID=$!

sleep 3

python3 api_gateway.py > logs/gateway.log 2>&1 &
GATEWAY_PID=$!

echo "$USER_PID $INVENTORY_PID $NOTIFICATION_PID $ORDER_PID $PAYMENT_PID $GATEWAY_PID" > .service_pids

echo "Services running:"
# echo "  - User Service:         http://localhost:5001 (PID: $USER_PID)"
# echo "  - Inventory Service:    http://localhost:5002 (PID: $INVENTORY_PID)"
# echo "  - Notification Service: http://localhost:5003 (PID: $NOTIFICATION_PID)"
# echo "  - Order Service:        http://localhost:5004 (PID: $ORDER_PID)"
# echo "  - Payment Service:      http://localhost:5005 (PID: $PAYMENT_PID)"
# echo "  - API Gateway:          http://localhost:5010 (PID: $GATEWAY_PID)"
# echo ""

