
from pydantic import BaseModel, Field, ConfigDict


class PatientCreate(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    age: int = Field(
        ge=1,
        le=120
    )

    email: str = Field(
        min_length=5,
        max_length=150,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )


class PatientResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    age: int
    email: str
