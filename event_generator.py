[cite_start]# [cite: 270]
import requests
import json
import time
import random
import uuid

COLLECTOR_URL = "http://localhost:3000/track"
PRODUCTS = [f"product_{i}" for i in range(10)]

def generate_event(product_id, event_type="view_product"):
    return {
        "event_id": str(uuid.uuid4()),
        "event_type": event_type,
        "user_id": f"anon-{random.randint(1000, 9999)}",
        "session_id": f"sess-{random.randint(100000, 999999)}",
        "product_id": product_id,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

def send_event(event):
    try:
        requests.post(COLLECTOR_URL, json=event, timeout=1)
    except requests.exceptions.RequestException as e:
        print(f"Could not send event: {e}")

def simulate_baseline_traffic(duration_seconds=60, rate=5):
    print(f"Simulating baseline traffic ({rate} events/sec) for {duration_seconds} seconds...")
    end_time = time.time() + duration_seconds
    while time.time() < end_time:
        for _ in range(rate):
            product = random.choice(PRODUCTS)
            event = generate_event(product)
            send_event(event)
        time.sleep(1)
    print("Baseline simulation finished.")

def simulate_spike(product_id, num_events=100, duration_seconds=10):
    print(f"--- Simulating SPIKE for {product_id}: {num_events} events in {duration_seconds} seconds ---")
    start_time = time.time()
    for i in range(num_events):
        event = generate_event(product_id, event_type="add_to_cart")
        send_event(event)
        # Distribute events over the duration
        time.sleep(duration_seconds / num_events)
    print(f"--- Spike simulation finished in {time.time() - start_time:.2f} seconds ---")

if __name__ == "__main__":
    while True:
        simulate_baseline_traffic(rate=2)
        
        # Pick a random product to spike
        spiked_product = random.choice(PRODUCTS)
        simulate_spike(spiked_product, num_events=50, duration_seconds=20)
        
        print("\nWaiting for 60 seconds before next cycle...\n")
        time.sleep(60)