"""
Q6 - Real-time Agent Log Viewer (WebSocket)
============================================
Backend that streams mock agent logs via WebSocket.

Run with:
  pip install fastapi uvicorn websockets
  uvicorn main:app --reload --port 6000
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import random
from datetime import datetime

app = FastAPI(title="Agent Log Streamer")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock log messages per agent
AGENT_LOGS = {
    "Agent Alpha": [
        "Task started: data ingestion",
        "Fetching records from source API",
        "Processing batch 1 of 5",
        "Processing batch 2 of 5",
        "Batch 3 failed — retrying",
        "Batch 3 retry succeeded",
        "All batches processed",
        "Writing results to storage",
        "Task completed successfully",
        "Idle — waiting for next job",
    ],
    "Agent Beta": [
        "Model training started",
        "Loading training dataset",
        "Epoch 1/10 — loss: 0.842",
        "Epoch 2/10 — loss: 0.721",
        "Epoch 3/10 — loss: 0.605",
        "WARNING: validation loss increasing",
        "Applying early stopping",
        "Model saved to checkpoint",
        "Evaluation complete — accuracy: 91.3%",
        "Training pipeline finished",
    ],
    "Agent Gamma": [
        "Report generation triggered",
        "Querying database for metrics",
        "ERROR: database timeout — retrying",
        "Database connection restored",
        "Aggregating weekly stats",
        "Generating PDF report",
        "Uploading report to S3",
        "Sending notification email",
        "Report delivered successfully",
        "Agent returning to idle state",
    ],
}

LEVEL_COLORS = {
    "INFO": "info",
    "WARNING": "warning",
    "ERROR": "error",
    "SUCCESS": "success",
}

def get_log_level(message: str) -> str:
    msg = message.upper()
    if "ERROR" in msg: return "ERROR"
    if "WARNING" in msg or "WARN" in msg: return "WARNING"
    if "SUCCESS" in msg or "COMPLETE" in msg or "SAVED" in msg or "DELIVERED" in msg: return "SUCCESS"
    return "INFO"


@app.websocket("/ws/logs")
async def websocket_logs(websocket: WebSocket):
    await websocket.accept()
    agents = list(AGENT_LOGS.keys())
    indices = {agent: 0 for agent in agents}

    try:
        while True:
            # Pick a random agent to emit a log from
            agent = random.choice(agents)
            idx = indices[agent]
            messages = AGENT_LOGS[agent]

            if idx < len(messages):
                message = messages[idx]
                indices[agent] += 1
            else:
                # Cycle back
                indices[agent] = 0
                message = messages[0]

            log_entry = {
                "agent": agent,
                "message": message,
                "level": get_log_level(message),
                "timestamp": datetime.utcnow().strftime("%H:%M:%S"),
            }

            await websocket.send_json(log_entry)
            await asyncio.sleep(random.uniform(0.8, 2.0))

    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")


@app.get("/")
def health():
    return {"status": "Log streamer running", "websocket": "ws://localhost:6000/ws/logs"}