
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select

from app.database.session import get_db
from app.models import User as UserModel
from app.schemas.user import UserCreate, UserResponse
from app.core.security import hash_password


from app.schemas.user import UserLogin, TokenResponse
from app.core.security import verify_password, create_access_token


from app.core.dependencies import get_current_user

router = APIRouter()


@router.post(
    "/register",
    tags=["Authentication"],
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):

    # Normalize the email address
    email = user.email.strip().lower()

    # Check whether the email already exists
    statement = select(UserModel).where(
        UserModel.email == email
    )

    existing_user = db.scalars(statement).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered"
        )

    # Hash the password
    hashed_password = hash_password(user.password)

    # Create the database user
    db_user = UserModel(
        email=email,
        hashed_password=hashed_password
    )

    db.add(db_user)

    try:
        db.commit()
        db.refresh(db_user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered"
        )

    return db_user



@router.post(
    "/login",
    tags=["Authentication"],
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
def login_user(
    user: UserLogin,
    db: Session = Depends(get_db)
):
    email = user.email.strip().lower()

    statement = select(UserModel).where(
        UserModel.email == email
    )

    db_user = db.scalars(statement).first()

    if not db_user or not verify_password(
        user.password,
        db_user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not db_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )

    access_token = create_access_token(
        user_id=db_user.id,
        role=db_user.role
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }



@router.get(
    "/me",
    tags=["Authentication"],
    response_model=UserResponse
)
def get_my_profile(
    current_user: UserModel = Depends(get_current_user)
):
    return current_user
