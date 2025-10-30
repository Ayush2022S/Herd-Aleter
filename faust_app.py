[cite_start]# [cite: 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 221, 222, 223, 224, 225, 226, 227, 228, 229, 230, 231, 232]
import faust
import json
import statistics

# Initialize Faust App
app = faust.App('herd-detector', broker='kafka://localhost:9092', store='rocksdb://')

# Define Kafka topics
user_events_topic = app.topic('user_events', value_type=bytes)
alerts_topic = app.topic('alerts', value_type=bytes)

# Define Faust Tables for state management
# 1-minute window for current activity
current_activity = app.Table('current_activity', default=int).tumbling(60.0, expires=120.0)
# 30-minute window for baseline statistics
baseline_activity_mean = app.Table('baseline_mean', default=float)
baseline_activity_std = app.Table('baseline_std', default=float)
baseline_counts = app.Table('baseline_counts', default=list).hopping(1800.0, 60.0, expires=3600.0)

@app.agent(user_events_topic)
async def process_events(stream):
    async for event_bytes in stream:
        event = json.loads(event_bytes.decode('utf-8'))
        pid = event['product_id']
        
        # Increment count in the current 1-minute window
        current_activity[pid] += 1
        
        # Append count to the list for the 30-minute baseline window
        # Note: This is a simplified approach for demonstration
        # A more robust solution might use hopping windows more directly for stats
        
@app.timer(interval=60.0)
async def detect_anomalies():
    print("Running anomaly detection...")
    for pid, count in current_activity.items():
        # Update baseline lists (this is a conceptual simplification)
        # In a real scenario, you'd use a more robust windowing approach for baselines.
        # For this project, we'll use a mock baseline and focus on the alert logic.
        
        baseline_mean = 5.0  # Mock baseline mean
        baseline_std = 2.0   # Mock baseline standard deviation
        min_count = 10       # Minimum count to trigger an alert
        k = 3.0              # Z-score threshold (3 standard deviations)

        if count >= min_count:
            if baseline_std > 0:
                z_score = (count - baseline_mean) / baseline_std
            else:
                z_score = float('inf') if count > baseline_mean else 0

            print(f"Product: {pid}, Count: {count}, Z-score: {z_score:.2f}")
            
            if z_score > k:
                alert = {
                    "product_id": pid,
                    "current_count": count,
                    "baseline_mean": baseline_mean,
                    "z_score": round(z_score, 2),
                    "timestamp": faust.live.current_event().timestamp,
                }
                print(f"ALERT! Herd behavior detected for product {pid}")
                await alerts_topic.send(key=pid.encode('utf-8'), value=json.dumps(alert, default=str).encode('utf-8'))