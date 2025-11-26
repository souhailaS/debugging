import os
import mysql.connector
from mysql.connector import pooling
import time
import logging

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'ecommerce_user'),
    'password': os.getenv('DB_PASSWORD', 'ecommerce_pass'),
    'database': os.getenv('DB_NAME', 'ecommerce'),
    'pool_name': 'mypool',
    'pool_size': 5
}

connection_pool = None

def init_db_pool(max_retries=10):
    global connection_pool

    for attempt in range(max_retries):
        try:
            connection_pool = pooling.MySQLConnectionPool(**DB_CONFIG)
            logging.info("Database connection pool initialized")
            return connection_pool
        except mysql.connector.Error as err:
            logging.warning(f"Database connection attempt {attempt + 1} failed: {err}")
            if attempt < max_retries - 1:
                time.sleep(2)
            else:
                logging.error("Failed to connect to database after all retries")
                raise

def get_db_connection():
    global connection_pool
    if connection_pool is None:
        init_db_pool()
    return connection_pool.get_connection()
