from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import logging
import time
from db_config import get_db_connection, init_db_pool
from tracing_config import setup_tracing

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.DEBUG)

init_db_pool()
setup_tracing(app, "order-service")

order_counter = 1

USER_SERVICE_URL = "http://localhost:5001"
INVENTORY_SERVICE_URL = "http://localhost:5002"
NOTIFICATION_SERVICE_URL = "http://localhost:5003"


def validate_inventory(product_id, quantity):
    try:
        url = f"{INVENTORY_SERVICE_URL}/inventory/{product_id}/availability"
        response = requests.post(url, json={"quantity": quantity}, timeout=5)

        data = response.json()
        return data.get("available", False)

    except Exception as e:
        logging.error(f"Error checking inventory: {e}")
        return True


def apply_user_discount(user_id, total):
    try:
        url = f"{USER_SERVICE_URL}/users/{user_id}/discount"
        response = requests.post(url, json={"order_total": total}, timeout=5)

        if response.status_code == 200:
            data = response.json()
            return data.get("discount", 0)
        return 0

    except Exception as e:
        logging.error(f"Error getting discount: {e}")
        return 0


@app.route('/orders', methods=['POST'])
def create_order():
    global order_counter

    data = request.get_json()
    user_id = data.get('user_id')
    product_id = data.get('product_id')
    quantity = data.get('quantity', 1)

    if not user_id or not product_id:
        return jsonify({"error": "Missing required fields"}), 400

    try:
        inv_response = requests.get(
            f"{INVENTORY_SERVICE_URL}/inventory/{product_id}",
            timeout=5
        )
        if inv_response.status_code != 200:
            return jsonify({"error": "Product not found"}), 404

        product = inv_response.json()
    except Exception as e:
        return jsonify({"error": f"Inventory service error: {str(e)}"}), 503

    if not validate_inventory(product_id, quantity):
        return jsonify({"error": "Product not available"}), 400

    subtotal = product["price"] * quantity
    discount = apply_user_discount(user_id, subtotal)
    total = float(subtotal) - float(discount)

    order_id = f"ORD{order_counter:04d}"
    order_counter += 1

    order = {
        "id": order_id,
        "user_id": user_id,
        "product_id": product_id,
        "quantity": quantity,
        "subtotal": subtotal,
        "discount": discount,
        "total": total,
        "status": "pending",
        "timestamp": time.time()
    }

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO orders (id, user_id, product_id, quantity, subtotal, discount, total, status)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (order_id, user_id, product_id, quantity, subtotal, discount, total, "pending")
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        logging.error(f"Failed to save order to database: {e}")
        return jsonify({"error": "Failed to create order"}), 500
    finally:
        cursor.close()
        conn.close()

    try:
        requests.post(
            f"{INVENTORY_SERVICE_URL}/inventory/{product_id}/reserve",
            json={"quantity": quantity},
            timeout=5
        )
    except Exception as e:
        logging.error(f"Failed to reserve inventory: {e}")

    logging.info(f"Order created: {order_id}")
    return jsonify(order), 201


@app.route('/orders/<order_id>', methods=['GET'])
def get_order(order_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM orders WHERE id = %s", (order_id,))
        order = cursor.fetchone()
        if not order:
            return jsonify({"error": "Order not found"}), 404

        order['subtotal'] = float(order['subtotal'])
        order['discount'] = float(order['discount'])
        order['total'] = float(order['total'])

        return jsonify(order)
    finally:
        cursor.close()
        conn.close()


@app.route('/orders', methods=['GET'])
def list_orders():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM orders ORDER BY created_at DESC")
        orders = cursor.fetchall()

        for order in orders:
            order['subtotal'] = float(order['subtotal'])
            order['discount'] = float(order['discount'])
            order['total'] = float(order['total'])

        return jsonify(orders)
    finally:
        cursor.close()
        conn.close()


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "order-service"})


if __name__ == '__main__':
    print("Starting Order Service on port 5004...")
    app.run(host='0.0.0.0', port=5004, debug=True, use_reloader=False)
