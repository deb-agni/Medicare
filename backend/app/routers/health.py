
from fastapi import APIRouter

# Create a router for health-related endpoints
router = APIRouter()


@router.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "application": "Medicare"
    }
