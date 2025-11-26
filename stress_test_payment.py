#!/usr/bin/env python3
import requests
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

API_BASE = "http://localhost:5010"
PAYMENT_ENDPOINT = f"{API_BASE}/api/payments/process"
STATS_ENDPOINT = f"{API_BASE}/api/payments/stats"

def send_payment_request(payment_number):
    try:
        response = requests.post(
            PAYMENT_ENDPOINT,
            json={
                "order_id": f"ORD{payment_number:04d}",
                "amount": 99.99,
                "card_number": "4111111111111111"
            },
            timeout=10
        )

        if response.ok:
            data = response.json()
            print(f"Payment {payment_number}: {data.get('transaction_id')}")
            return {"success": True, "transaction_id": data.get('transaction_id')}
        else:
            print(f"Payment {payment_number} failed: {response.status_code}")
            return {"success": False, "error": response.text}

    except Exception as e:
        print(f"Payment {payment_number} error: {e}")
        return {"success": False, "error": str(e)}

def check_payment_stats():
    try:
        response = requests.get(STATS_ENDPOINT, timeout=5)
        if response.ok:
            stats = response.json()
            print("\nPayment Statistics:")
            print(f"Total: {stats.get('total_transactions')}")
            print(f"Completed: {stats.get('completed')}")
            print(f"Counter: {stats.get('current_counter')}")
            print(f"Has Duplicates: {stats.get('has_duplicates')}")

            transaction_numbers = stats.get('transaction_numbers', [])
            if transaction_numbers:
                sorted_nums = sorted(transaction_numbers)
                print(f"Transaction Numbers: {sorted_nums}")

                seen = {}
                duplicates = []
                for num in transaction_numbers:
                    if num in seen:
                        duplicates.append(num)
                    seen[num] = seen.get(num, 0) + 1

                expected_range = set(range(1, stats['current_counter'] + 1))
                actual_set = set(transaction_numbers)
                missing = expected_range - actual_set

                if duplicates:
                    print("\nRACE CONDITION DETECTED - Duplicates")
                    print(f"Duplicates: {set(duplicates)}")
                    for num in set(duplicates):
                        print(f"  Number {num} appears {seen[num]} times")
                elif missing:
                    print("\nRACE CONDITION DETECTED - Lost Updates")
                    print(f"Counter reached: {stats['current_counter']}")
                    print(f"Completed transactions: {stats['completed']}")
                    print(f"Missing transaction numbers: {len(missing)}")
                    print(f"Missing: {sorted(list(missing))[:20]}{'...' if len(missing) > 20 else ''}")
                else:
                    print("\nNo duplicates or missing numbers found")

            return stats
    except Exception as e:
        print(f"Error: {e}")
        return None

def stress_test(num_payments=10, num_threads=5):
    print(f"\nSending {num_payments} payments with {num_threads} threads")
    start_time = time.time()
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = [executor.submit(send_payment_request, i) for i in range(1, num_payments + 1)]

        results = []
        for future in as_completed(futures):
            result = future.result()
            results.append(result)

    print("\nWaiting for async processing...")
    time.sleep(5)

    elapsed_time = time.time() - start_time

    print(f"Completed in {elapsed_time:.2f}s")
    stats = check_payment_stats()
    return stats

if __name__ == "__main__":
    import sys
    num_payments = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    num_threads = int(sys.argv[2]) if len(sys.argv) > 2 else 10

    print("\nPayment Race Condition Test")
    print("Bug: services/payment_service.py:24-26")

    stats = stress_test(num_payments, num_threads)

    if stats:
        has_duplicates = stats.get('has_duplicates', False)
        counter_mismatch = stats.get('current_counter', 0) != stats.get('completed', 0)

        if has_duplicates or counter_mismatch:
            print("\nRACE CONDITION CONFIRMED")
            # print("Fix: Use counter_lock")
        else:
            print("\nNo race condition detected")
