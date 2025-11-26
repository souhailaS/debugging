from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import logging
import time
from tracing_config import setup_tracing

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.DEBUG)

setup_tracing(app, "notification-service")

NOTIFICATIONS_DB = {}
notification_counter = 1

USER_SERVICE_URL = "http://localhost:5001"


def get_user_details(user_id):
    try:
        time.sleep(0.5)

        response = requests.get(f"{USER_SERVICE_URL}/users/{user_id}", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        logging.error(f"Error fetching user {user_id}: {e}")
        return None


@app.route('/notifications/send-batch', methods=['POST'])
def send_batch_notifications():
    data = request.get_json()
    user_ids = data.get('user_ids', [])
    message = data.get('message', '')
    send_to_all = data.get('all', False)

    if send_to_all:
        try:
            response = requests.get(f"{USER_SERVICE_URL}/users", timeout=10)
            if response.status_code == 200:
                all_users = response.json()
                user_ids = [user['id'] for user in all_users]
                logging.info(f"Sending to all {len(user_ids)} users")
            else:
                return jsonify({"error": "Failed to fetch all users"}), 503
        except Exception as e:
            return jsonify({"error": f"Failed to fetch users: {str(e)}"}), 503

    if not user_ids or not message:
        return jsonify({"error": "Missing required fields"}), 400

    start_time = time.time()
    notifications = []

    for user_id in user_ids:
        user = get_user_details(user_id)

        if user:
            notification = create_notification(user_id, user['email'], message)
            notifications.append(notification)
        else:
            logging.warning(f"Could not send notification to {user_id}")

    elapsed_time = time.time() - start_time

    logging.info(f"Sent {len(notifications)} notifications in {elapsed_time:.2f}s")

    return jsonify({
        "sent": len(notifications),
        "failed": len(user_ids) - len(notifications),
        "notifications": notifications,
        "elapsed_time": elapsed_time
    })


@app.route('/notifications/send', methods=['POST'])
def send_notification():
    data = request.get_json()
    user_id = data.get('user_id')
    message = data.get('message', '')

    if not user_id or not message:
        return jsonify({"error": "Missing required fields"}), 400

    user = get_user_details(user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    notification = create_notification(user_id, user['email'], message)

    return jsonify(notification), 201


def create_notification(user_id, email, message):
    global notification_counter

    notification_id = f"NOTIF{notification_counter:04d}"
    notification_counter += 1

    notification = {
        "id": notification_id,
        "user_id": user_id,
        "email": email,
        "message": message,
        "status": "sent",
        "timestamp": time.time()
    }

    NOTIFICATIONS_DB[notification_id] = notification
    logging.info(f"Notification sent to {email}: {message}")

    return notification


@app.route('/notifications', methods=['GET'])
def list_notifications():
    return jsonify(list(NOTIFICATIONS_DB.values()))


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "notification-service"})


if __name__ == '__main__':
    print("Starting Notification Service on port 5003...")
    app.run(host='0.0.0.0', port=5003, debug=True, use_reloader=False)
