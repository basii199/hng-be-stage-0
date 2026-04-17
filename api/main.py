from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
import requests

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def heath_check():
    return {"status": "success", "message": "Server is up."}


@app.get("/api/classify")
async def classify_name(name: str | None = None):

    if name is None:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"status": "error", "message": "'name' field is required"},
        )

    if any(char.isdigit() for char in name):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={
                "status": "error",
                "message": "'name' field must not contain digits",
            },
        )

    url = f"https://api.genderize.io/?name={name}"

    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    is_confident = data["probability"] >= 0.7 and data["count"] >= 100
    no_prediction = data["gender"] is None or data["count"] == 0

    if no_prediction:
        return {
            "status": "error",
            "message": "No prediction available for the provided name",
        }

    return {
        "status": "success",
        "data": {
            "name": name,
            "gender": data["gender"],
            "probability": data["probability"],
            "sample_size": data["count"],
            "is_confident": is_confident,
            "processed_at": datetime.now(timezone.utc).isoformat(),
        },
    }
