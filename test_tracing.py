#!/usr/bin/env python3
import requests
import time

API_BASE = "http://localhost:5010"

print("\nTesting OpenTelemetry -> Jaeger integration")
print("-" * 50)

# Test 1: Check Jaeger is running
print("\n1. Checking Jaeger is running...")
try:
    response = requests.get("http://localhost:16686", timeout=2)
    if response.status_code == 200:
        print("   Jaeger UI is accessible at http://localhost:16686")
    else:
        print("   WARNING: Jaeger returned status", response.status_code)
except Exception as e:
    print(f"   ERROR: Cannot reach Jaeger UI: {e}")
    print("   Run: docker run -d --name jaeger -p 16686:16686 -p 4318:4318 jaegertracing/all-in-one:latest")
    exit(1)

# Test 2: Check API Gateway is running
print("\n2. Checking API Gateway is running...")
try:
    response = requests.get(f"{API_BASE}/health", timeout=2)
    if response.status_code == 200:
        print("   API Gateway is running")
    else:
        print("   WARNING: API Gateway returned status", response.status_code)
except Exception as e:
    print(f"   ERROR: Cannot reach API Gateway: {e}")
    print("   Run: python3 api_gateway.py")
    exit(1)

# Test 3: Generate test traffic
print("\n3. Generating test traffic...")
test_requests = [
    ("GET", f"{API_BASE}/api/products", "List products"),
    ("GET", f"{API_BASE}/api/products/prod001", "Get product"),
    ("GET", f"{API_BASE}/health", "Health check"),
]

for method, url, description in test_requests:
    try:
        response = requests.request(method, url, timeout=5)
        print(f"   {description}: {response.status_code}")
    except Exception as e:
        print(f"   {description}: ERROR - {e}")

# Wait for traces to be exported
print("\n4. Waiting for traces to be exported to Jaeger...")
time.sleep(3)

# Test 4: Check Jaeger API for traces
print("\n5. Checking Jaeger for traces...")
try:
    # Query Jaeger API for services
    response = requests.get("http://localhost:16686/api/services", timeout=5)
    if response.status_code == 200:
        services = response.json().get('data', [])
        print(f"   Found {len(services)} services in Jaeger:")
        for service in services:
            print(f"     - {service}")

        if len(services) > 0:
            print("\n   SUCCESS: Jaeger is receiving traces!")
            print("\n   Next steps:")
            print("   1. Open http://localhost:16686")
            print("   2. Select 'api-gateway' from Service dropdown")
            print("   3. Click 'Find Traces'")
            print("   4. Click on any trace to see details")
        else:
            print("\n   WARNING: No services found in Jaeger yet")
            print("   Make sure services are instrumented and running")
    else:
        print(f"   ERROR: Jaeger API returned status {response.status_code}")
except Exception as e:
    print(f"   ERROR: Cannot query Jaeger API: {e}")

print("\n" + "-" * 50)
print("Test complete\n")
