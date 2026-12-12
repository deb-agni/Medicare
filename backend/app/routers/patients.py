
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas.patient import PatientCreate, PatientResponse
from app.models import Patient as PatientModel
from app.database.session import get_db

from sqlalchemy import select


router = APIRouter()


@router.post(
    "/patients",
    tags=["Patients"],
    status_code=status.HTTP_201_CREATED,
    response_model=PatientResponse
)
def create_patient(
    patient: PatientCreate,
    db: Session = Depends(get_db)
):

    # Convert validated input into a database model
    db_patient = PatientModel(**patient.model_dump())

    # Add the patient to the database session
    db.add(db_patient)

    try:
        # Save the record permanently
        db.commit()

        # Retrieve the generated database values
        db.refresh(db_patient)

    except IntegrityError:
        # Undo the failed transaction
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A patient with this email already exists."
        )

    return db_patient





@router.get(
    "/patients/{patient_id}",
    tags=["Patients"],
    response_model=PatientResponse,
    status_code=status.HTTP_200_OK
)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db)
):

    statement = select(PatientModel).where(
        PatientModel.id == patient_id
    )

    patient = db.scalars(statement).first()

    if patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )

    return patient

