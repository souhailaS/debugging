from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
import time
import threading
import random
from tracing_config import setup_tracing

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.DEBUG)

setup_tracing(app, "payment-service")

payment_transactions = {}
transaction_counter = 0
counter_lock = threading.Lock()

connection_pool = {"active_connections": 0, "max_connections": 3}


def process_payment_async(transaction_id, amount):
    global transaction_counter

    time.sleep(random.uniform(0.05, 0.1))

    current_count = transaction_counter
    time.sleep(0.05)
    transaction_counter = current_count + 1

    payment_transactions[transaction_id]["status"] = "completed"
    payment_transactions[transaction_id]["transaction_number"] = transaction_counter

    logging.info(f"Payment {transaction_id} completed")


def validate_with_bank(card_number):
    if connection_pool["active_connections"] >= connection_pool["max_connections"]:
        logging.debug("Waiting for available connection...")
        while connection_pool["active_connections"] >= connection_pool["max_connections"]:
            time.sleep(0.1)

    connection_pool["active_connections"] += 1

    try:
        time.sleep(random.uniform(0.5, 1.5))
        return True

    finally:
        connection_pool["active_connections"] -= 1


@app.route('/payments/process', methods=['POST'])
def process_payment():
    data = request.get_json()
    order_id = data.get('order_id')
    amount = data.get('amount')
    card_number = data.get('card_number', '4111111111111111')

    if not order_id or not amount:
        return jsonify({"error": "Missing required fields"}), 400

    transaction_id = f"TXN{int(time.time() * 1000)}"

    payment_transactions[transaction_id] = {
        "id": transaction_id,
        "order_id": order_id,
        "amount": amount,
        "status": "pending",
        "timestamp": time.time()
    }

    logging.info(f"Processing payment {transaction_id} for order {order_id}")

    is_valid = validate_with_bank(card_number)

    if not is_valid:
        payment_transactions[transaction_id]["status"] = "failed"
        return jsonify({"error": "Invalid card"}), 400

    thread = threading.Thread(
        target=process_payment_async,
        args=(transaction_id, amount)
    )
    thread.start()

    return jsonify({
        "transaction_id": transaction_id,
        "status": "processing",
        "message": "Payment is being processed"
    }), 202


@app.route('/payments/<transaction_id>', methods=['GET'])
def get_payment_status(transaction_id):
    transaction = payment_transactions.get(transaction_id)

    if not transaction:
        return jsonify({"error": "Transaction not found"}), 404

    return jsonify(transaction)


@app.route('/payments/stats', methods=['GET'])
def get_stats():
    completed = [t for t in payment_transactions.values() if t["status"] == "completed"]

    transaction_numbers = [t.get("transaction_number", 0) for t in completed]

    return jsonify({
        "total_transactions": len(payment_transactions),
        "completed": len(completed),
        "current_counter": transaction_counter,
        "transaction_numbers": transaction_numbers,
        "has_duplicates": len(transaction_numbers) != len(set(transaction_numbers)),
        "connection_pool": connection_pool
    })


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "payment-service"})


if __name__ == '__main__':
    print("Starting Payment Service on port 5005...")
    app.run(host='0.0.0.0', port=5005, debug=True, threaded=True, use_reloader=False)
