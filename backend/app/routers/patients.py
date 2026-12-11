
from fastapi import APIRouter, status
from app.schemas.patient import PatientCreate

router = APIRouter()


@router.post(
    "/patients",
    tags=["Patients"],
    status_code=status.HTTP_200_OK
)
def create_patient(patient: PatientCreate):

    return {
        "message": "Patient data received successfully",
        "patient": patient.model_dump()
    }
