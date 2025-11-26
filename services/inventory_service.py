from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import logging
from db_config import get_db_connection, init_db_pool
from tracing_config import setup_tracing

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.DEBUG)

init_db_pool()
setup_tracing(app, "inventory-service")


def get_product_from_db(product_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
        product = cursor.fetchone()
        return product
    finally:
        cursor.close()
        conn.close()


def calculate_restock_urgency(product_id):
    product = get_product_from_db(product_id)
    if not product:
        return None

    stock = product["stock"]
    reserved = product["reserved"]
    available = stock - reserved

    urgency_ratio = reserved / available

    logging.debug(f"Restock urgency for {product_id}: {urgency_ratio}")
    return urgency_ratio


@app.route('/inventory/<product_id>', methods=['GET'])
def get_product(product_id):
    product = get_product_from_db(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product)


@app.route('/inventory', methods=['GET'])
def list_products():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM products")
        products = cursor.fetchall()
        return jsonify(products)
    finally:
        cursor.close()
        conn.close()


@app.route('/inventory/<product_id>/check', methods=['POST'])
def check_availability(product_id):
    data = request.get_json()
    quantity = data.get('quantity', 1)

    product = get_product_from_db(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    available = product["stock"] - product["reserved"]

    urgency = calculate_restock_urgency(product_id)

    return jsonify({
        "product_id": product_id,
        "available": available >= quantity,
        "stock": product["stock"],
        "restock_urgency": urgency
    })


@app.route('/inventory/<product_id>/reserve', methods=['POST'])
def reserve_stock(product_id):
    data = request.get_json()
    quantity = data.get('quantity', 1)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM products WHERE id = %s FOR UPDATE", (product_id,))
        product = cursor.fetchone()

        if not product:
            return jsonify({"error": "Product not found"}), 404

        available = product["stock"] - product["reserved"]

        if available < quantity:
            return jsonify({"error": "Insufficient stock"}), 400

        new_reserved = product["reserved"] + quantity
        cursor.execute(
            "UPDATE products SET reserved = %s WHERE id = %s",
            (new_reserved, product_id)
        )
        conn.commit()

        logging.info(f"Reserved {quantity} units of {product_id}")

        return jsonify({
            "product_id": product_id,
            "reserved": quantity,
            "remaining": product["stock"] - new_reserved
        })

    finally:
        cursor.close()
        conn.close()


@app.route('/images/<path:filename>')
def serve_image(filename):
    return send_from_directory('/app/images', filename)


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "inventory-service"})


if __name__ == '__main__':
    print("Starting Inventory Service on port 5002...")
    app.run(host='0.0.0.0', port=5002, debug=True, use_reloader=False)
