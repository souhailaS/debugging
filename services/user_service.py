from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
from db_config import get_db_connection, init_db_pool
from tracing_config import setup_tracing

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.DEBUG)

init_db_pool()
setup_tracing(app, "user-service")


def get_user_from_db(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        return user
    finally:
        cursor.close()
        conn.close()


def calculate_discount(user_id, order_total, quantity=1, items=None):
    user = get_user_from_db(user_id)
    if not user:
        return 0

    discount = 0

    if quantity >= 3 and items:
        sorted_items = sorted(items, key=lambda x: x['price'])
        free_count = quantity // 3

        for i in range(free_count):
            discount += sorted_items[i]['price']

    logging.debug(f"Calculated discount for {user_id}: ${discount:.2f} on ${order_total:.2f}")
    return discount


@app.route('/users/<user_id>', methods=['GET'])
def get_user(user_id):
    user = get_user_from_db(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user)


@app.route('/users', methods=['GET'])
def list_users():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
        return jsonify(users)
    finally:
        cursor.close()
        conn.close()


@app.route('/users/<user_id>/discount', methods=['POST'])
def get_discount(user_id):
    data = request.get_json()
    order_total = data.get('order_total', 0)
    quantity = data.get('quantity', 1)
    items = data.get('items', [])


    discount = calculate_discount(user_id, order_total, quantity, items)

    return jsonify({
        "user_id": user_id,
        "order_total": order_total,
        "quantity": quantity,
        "discount": discount,
        "final_price": order_total - discount
    })


@app.route('/discount-codes/validate', methods=['POST'])
def validate_discount_code():
    data = request.get_json()
    code = data.get('code', '').strip().upper()
    user_id = data.get('user_id')

    if not code:
        return jsonify({"error": "Discount code is required"}), 400

    if not user_id:
        return jsonify({"error": "User ID is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM discount_codes WHERE code = %s AND active = TRUE", (code,))
        discount_code = cursor.fetchone()

        if not discount_code:
            return jsonify({"error": "Invalid or expired discount code"}), 404

        cursor.execute("SELECT * FROM used_discount_codes WHERE user_id = %s AND code = %s", (user_id, code))
        already_used = cursor.fetchone()

        if already_used:
            return jsonify({"error": "You have already used this discount code"}), 400

        return jsonify({
            "code": discount_code['code'],
            "discount_percent": float(discount_code['discount_percent']),
            "description": discount_code['description']
        })
    finally:
        cursor.close()
        conn.close()


@app.route('/discount-codes/mark-used', methods=['POST'])
def mark_discount_code_used():
    data = request.get_json()
    code = data.get('code', '').strip().upper()
    user_id = data.get('user_id')

    if not code or not user_id:
        return jsonify({"error": "Code and user ID are required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO used_discount_codes (user_id, code) VALUES (%s, %s)", (user_id, code))
        conn.commit()
        return jsonify({"success": True})
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        cursor.close()
        conn.close()


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "user-service"})


if __name__ == '__main__':
    print("Starting User Service on port 5001...")
    app.run(host='0.0.0.0', port=5001, debug=True, use_reloader=False)
