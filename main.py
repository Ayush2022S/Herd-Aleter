[cite_start]# [cite: 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195]
import asyncio
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from aiokafka import AIOKafkaConsumer

app = FastAPI()
clients = set()

async def consume_alerts():
    consumer = AIOKafkaConsumer(
        'alerts',
        bootstrap_servers='localhost:9092',
        group_id='api-broadcaster',
        auto_offset_reset='earliest'
    )
    await consumer.start()
    try:
        async for msg in consumer:
            alert_data = json.loads(msg.value)
            print(f"Broadcasting alert: {alert_data}")
            # Use asyncio.gather to send to all clients concurrently
            await asyncio.gather(*[client.send_text(json.dumps(alert_data)) for client in clients])
    finally:
        await consumer.stop()

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(consume_alerts())

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.add(websocket)
    print(f"Client connected. Total clients: {len(clients)}")
    try:
        while True:
            await websocket.receive_text() # Keep connection alive
    except WebSocketDisconnect:
        clients.remove(websocket)
        print(f"Client disconnected. Total clients: {len(clients)}")

@app.get("/")
def read_root():
    return {"status": "API is running"}