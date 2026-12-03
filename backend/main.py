
from fastapi import FastAPI

# Create a FastAPI application
app = FastAPI(
    title="Medicare API",
    description="Backend API for the Medicare healthcare platform",
    version="1.0.0"
)


# Root endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to Medicare!",
        "status": "Backend is running successfully"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Medicare"
    }
