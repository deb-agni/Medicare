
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
    "/patients",
    tags=["Patients"],
    response_model=list[PatientResponse],
    status_code=status.HTTP_200_OK
)
def get_patients(db: Session = Depends(get_db)):

    statement = select(PatientModel)

    patients = db.scalars(statement).all()

    return patients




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




@router.put(
    "/patients/{patient_id}",
    tags=["Patients"],
    response_model=PatientResponse,
    status_code=status.HTTP_200_OK
)
def update_patient(
    patient_id: int,
    patient: PatientCreate,
    db: Session = Depends(get_db)
):

    # Find the existing patient
    db_patient = db.get(PatientModel, patient_id)

    # Check whether the patient exists
    if db_patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )

    # Update the patient's information
    db_patient.full_name = patient.full_name
    db_patient.age = patient.age
    db_patient.email = patient.email

    try:
        # Save the updated information
        db.commit()

        # Refresh the database object
        db.refresh(db_patient)

    except IntegrityError:
        # Undo the failed transaction
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A patient with this email already exists."
        )

    return db_patient





@router.delete(
    "/patients/{patient_id}",
    tags=["Patients"],
    status_code=status.HTTP_200_OK
)
def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db)
):

    # Find the existing patient
    db_patient = db.get(PatientModel, patient_id)

    # Check whether the patient exists
    if db_patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )

    # Delete the patient
    db.delete(db_patient)

    # Save the deletion permanently
    db.commit()

    return {
        "message": "Patient deleted successfully",
        "patient_id": patient_id
    }
