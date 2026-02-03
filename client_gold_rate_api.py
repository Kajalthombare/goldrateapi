from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from datetime import datetime

app = FastAPI(title="Client Gold Rate Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

STORE = {
    "api_rate": None,
    "client_rate": None,
    "updated_at": None
}

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
def home():
    with open("static/index.html") as f:
        return f.read()

# 🔹 SYSTEM SETS API RATE (from your publisher script)
@app.post("/set-api-rate")
def set_api_rate(data: dict):
    rate = data.get("rate")
    if rate is None or rate <= 0:
        return {"error": "Invalid API rate"}

    STORE["api_rate"] = float(rate)
    STORE["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return {"message": "API rate updated", "api_rate": STORE["api_rate"]}

# 🔹 CLIENT OPTIONALLY SETS OVERRIDE RATE
@app.post("/set-client-rate")
def set_client_rate(data: dict):
    rate = data.get("rate")

    # Client chooses NOT to override
    if rate is None:
        STORE["client_rate"] = None
        return {"message": "Client using API rate"}

    STORE["client_rate"] = float(rate)
    STORE["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return {"message": "Client rate updated", "client_rate": STORE["client_rate"]}

# 🔹 GET FINAL RATE (used by your publisher script)
@app.get("/campaign-rate")
def get_campaign_rate():
    if STORE["api_rate"] is None:
        return {}

    return {
        "api_rate": STORE["api_rate"],
        "client_rate": STORE["client_rate"],
        "final_rate": STORE["client_rate"] or STORE["api_rate"],
        "updated_at": STORE["updated_at"]
    }
