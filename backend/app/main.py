
from fastapi import FastAPI
from app.routers import health, patients, auth

app = FastAPI(
    title="Medicare API",
    description="Backend API for the Medicare healthcare platform",
    version="1.0.0"
)

app.include_router(health.router)
app.include_router(patients.router)
app.include_router(auth.router)


@app.get("/", tags=["General"])
def home():
    return {
        "message": "Welcome to Medicare!",
        "status": "Backend is running successfully"
    }
