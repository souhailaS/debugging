from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import requests
import logging
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'services'))
from tracing_config import setup_tracing

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})
logging.basicConfig(level=logging.INFO)

setup_tracing(app, "api-gateway")

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), 'frontend')

USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://localhost:5001")
INVENTORY_SERVICE_URL = os.getenv("INVENTORY_SERVICE_URL", "http://localhost:5002")
NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://localhost:5003")
ORDER_SERVICE_URL = os.getenv("ORDER_SERVICE_URL", "http://localhost:5004")
PAYMENT_SERVICE_URL = os.getenv("PAYMENT_SERVICE_URL", "http://localhost:5005")


@app.route('/health', methods=['GET'])
def health_check():
    services = {
        "user-service": f"{USER_SERVICE_URL}/health",
        "inventory-service": f"{INVENTORY_SERVICE_URL}/health",
        "notification-service": f"{NOTIFICATION_SERVICE_URL}/health",
        "order-service": f"{ORDER_SERVICE_URL}/health"
    }

    health_status = {}

    for service_name, url in services.items():
        try:
            response = requests.get(url, timeout=2)
            health_status[service_name] = {
                "status": "up" if response.status_code == 200 else "down",
                "response_time": response.elapsed.total_seconds()
            }
        except Exception as e:
            health_status[service_name] = {
                "status": "down",
                "error": str(e)
            }

    all_healthy = all(s["status"] == "up" for s in health_status.values())

    return jsonify({
        "gateway": "healthy",
        "services": health_status,
        "all_services_up": all_healthy
    }), 200 if all_healthy else 503


@app.route('/api/users/<user_id>', methods=['GET'])
def get_user(user_id):
    try:
        response = requests.get(f"{USER_SERVICE_URL}/users/{user_id}", timeout=5)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/products/<product_id>', methods=['GET'])
def get_product(product_id):
    try:
        response = requests.get(
            f"{INVENTORY_SERVICE_URL}/inventory/{product_id}",
            timeout=5
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/products', methods=['GET'])
def list_products():
    try:
        response = requests.get(f"{INVENTORY_SERVICE_URL}/inventory", timeout=5)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/orders', methods=['POST'])
def create_order():
    try:
        response = requests.post(
            f"{ORDER_SERVICE_URL}/orders",
            json=request.get_json(),
            timeout=10
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/orders/<order_id>', methods=['GET'])
def get_order(order_id):
    try:
        response = requests.get(f"{ORDER_SERVICE_URL}/orders/{order_id}", timeout=5)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/orders', methods=['GET'])
def list_orders():
    try:
        response = requests.get(f"{ORDER_SERVICE_URL}/orders", timeout=5)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/notifications/batch', methods=['POST'])
def send_batch_notifications():
    try:
        response = requests.post(
            f"{NOTIFICATION_SERVICE_URL}/notifications/send-batch",
            json=request.get_json(),
            timeout=30
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/users/<user_id>/discount', methods=['POST'])
def calculate_user_discount(user_id):
    try:
        response = requests.post(
            f"{USER_SERVICE_URL}/users/{user_id}/discount",
            json=request.get_json(),
            timeout=5
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/discount-codes/validate', methods=['POST'])
def validate_discount_code():
    try:
        response = requests.post(
            f"{USER_SERVICE_URL}/discount-codes/validate",
            json=request.get_json(),
            timeout=5
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/discount-codes/mark-used', methods=['POST'])
def mark_discount_used():
    try:
        response = requests.post(
            f"{USER_SERVICE_URL}/discount-codes/mark-used",
            json=request.get_json(),
            timeout=5
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/inventory/<product_id>/check', methods=['POST'])
def check_inventory(product_id):
    try:
        response = requests.post(
            f"{INVENTORY_SERVICE_URL}/inventory/{product_id}/check",
            json=request.get_json(),
            timeout=5
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/payments/process', methods=['POST'])
def process_payment():
    try:
        response = requests.post(
            f"{PAYMENT_SERVICE_URL}/payments/process",
            json=request.get_json(),
            timeout=10
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/api/payments/stats', methods=['GET'])
def payment_stats():
    try:
        response = requests.get(f"{PAYMENT_SERVICE_URL}/payments/stats", timeout=5)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 503


@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'shop.html')


@app.route('/<path:path>')
def serve_frontend(path):
    try:
        return send_from_directory(FRONTEND_DIR, path)
    except Exception as e:
        logging.error(f"Error serving {path}: {e}")
        return jsonify({"error": "File not found"}), 404


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5010))
    app.run(host='0.0.0.0', port=port, debug=True, use_reloader=False)
