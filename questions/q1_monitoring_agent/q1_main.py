"""
Q1 - API Monitoring Agent
==========================
Polls a public API at a configurable interval, detects conditions,
logs events, and exposes status via REST API.

Run with:
  pip install fastapi uvicorn requests
  uvicorn main:app --reload --port 7000
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import threading
import time
from datetime import datetime
from typing import Optional
import json

app = FastAPI(title="API Monitoring Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────
# IN-MEMORY STORE
# ─────────────────────────────────────────
agent_config = {
    "api_url": "https://api.coindesk.com/v1/bpi/currentprice.json",
    "poll_interval": 30,        # seconds
    "condition_field": "bpi.USD.rate_float",
    "condition_operator": ">",
    "condition_value": 50000,
    "is_running": False,
    "last_polled": None,
    "last_value": None,
}

event_logs = []          # list of detected events
poll_history = []        # list of all poll results
agent_thread = None
stop_flag = threading.Event()


# ─────────────────────────────────────────
# HELPER — get nested value from dict
# ─────────────────────────────────────────
def get_nested(data: dict, path: str):
    keys = path.split(".")
    val = data
    for key in keys:
        if isinstance(val, dict):
            val = val.get(key)
        else:
            return None
    return val


# ─────────────────────────────────────────
# CONDITION CHECKER
# ─────────────────────────────────────────
def check_condition(value, operator: str, threshold) -> bool:
    try:
        value = float(str(value).replace(",", ""))
        threshold = float(threshold)
        if operator == ">":  return value > threshold
        if operator == "<":  return value < threshold
        if operator == "==": return value == threshold
        if operator == ">=": return value >= threshold
        if operator == "<=": return value <= threshold
    except Exception:
        pass
    return False


# ─────────────────────────────────────────
# POLLING AGENT LOOP
# ─────────────────────────────────────────
def polling_loop():
    while not stop_flag.is_set():
        try:
            response = requests.get(agent_config["api_url"], timeout=8)
            data = response.json()
            now = datetime.utcnow().isoformat()
            agent_config["last_polled"] = now

            value = get_nested(data, agent_config["condition_field"])
            agent_config["last_value"] = value

            poll_record = {
                "timestamp": now,
                "value": value,
                "status": "ok",
                "condition_met": False
            }

            # Check condition
            if check_condition(value, agent_config["condition_operator"], agent_config["condition_value"]):
                event = {
                    "timestamp": now,
                    "message": f"Condition met: {agent_config['condition_field']} {agent_config['condition_operator']} {agent_config['condition_value']}",
                    "value": value,
                    "api_url": agent_config["api_url"]
                }
                event_logs.append(event)
                poll_record["condition_met"] = True
                print(f"[EVENT] {event['message']} | Value: {value}")

            poll_history.append(poll_record)
            if len(poll_history) > 50:
                poll_history.pop(0)

        except Exception as e:
            now = datetime.utcnow().isoformat()
            agent_config["last_polled"] = now
            poll_history.append({"timestamp": now, "status": "error", "error": str(e)})
            print(f"[ERROR] Poll failed: {e}")

        stop_flag.wait(agent_config["poll_interval"])


# ─────────────────────────────────────────
# MODELS
# ─────────────────────────────────────────
class ConfigUpdate(BaseModel):
    api_url: Optional[str] = None
    poll_interval: Optional[int] = None
    condition_field: Optional[str] = None
    condition_operator: Optional[str] = None
    condition_value: Optional[float] = None


# ─────────────────────────────────────────
# ENDPOINTS
# ─────────────────────────────────────────
@app.get("/status")
def get_status():
    return {
        "is_running": agent_config["is_running"],
        "last_polled": agent_config["last_polled"],
        "last_value": agent_config["last_value"],
        "config": agent_config,
        "total_events": len(event_logs),
        "total_polls": len(poll_history)
    }

@app.post("/start")
def start_agent():
    global agent_thread, stop_flag
    if agent_config["is_running"]:
        return {"message": "Agent is already running."}
    stop_flag.clear()
    agent_config["is_running"] = True
    agent_thread = threading.Thread(target=polling_loop, daemon=True)
    agent_thread.start()
    return {"message": "Agent started."}

@app.post("/stop")
def stop_agent():
    agent_config["is_running"] = False
    stop_flag.set()
    return {"message": "Agent stopped."}

@app.put("/config")
def update_config(update: ConfigUpdate):
    if update.api_url:        agent_config["api_url"] = update.api_url
    if update.poll_interval:  agent_config["poll_interval"] = update.poll_interval
    if update.condition_field: agent_config["condition_field"] = update.condition_field
    if update.condition_operator: agent_config["condition_operator"] = update.condition_operator
    if update.condition_value is not None: agent_config["condition_value"] = update.condition_value
    return {"message": "Config updated.", "config": agent_config}

@app.get("/events")
def get_events():
    return {"events": event_logs[-20:]}

@app.get("/polls")
def get_polls():
    return {"polls": poll_history[-20:]}

@app.get("/")
def health():
    return {"status": "Monitoring Agent API running"}