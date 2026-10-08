from fastapi.security import OAuth2PasswordRequestForm
from ..oauth2 import create_access_token
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, schemas, database, utils # Added utils here

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):

    # 1. Check for existing email
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2. Hash the password
    hashed_pwd = utils.hash_password(user.password)

    # 3. Create the user with the HASHED password, not the plain one
    new_user = models.User(
        email=user.email,
        password_hash=hashed_pwd,
        role="student"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@router.post("/login", status_code=status.HTTP_200_OK)
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    # OAuth2PasswordRequestForm automatically looks for 'username' and 'password' from the Swagger UI
    # In our system, the 'username' field will accept the user's email

    if len(user_credentials.username) > 254:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")

    if len(user_credentials.password.encode('utf-8')) > 72:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")

    user = db.query(models.User).filter(models.User.email == user_credentials.username).first()

    if not user or not utils.verify_password(user_credentials.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")

    # Generate the JWT Token
    access_token = create_access_token(data={"user_id": user.id, "role": user.role})

    return {"access_token": access_token, "token_type": "bearer"}

from ..oauth2 import get_current_user

@router.get("/me", response_model=schemas.AuthMeResponse)
def get_me(current_user: models.User = Depends(get_current_user), db: Session = Depends(database.get_db)):
    roll_number = None
    if current_user.role == "student":
        profile = db.query(models.StudentProfile).filter(models.StudentProfile.user_id == current_user.id).first()
        if profile:
            roll_number = profile.roll_number

    return schemas.AuthMeResponse(
        user_id=current_user.id,
        email=current_user.email,
        role=current_user.role,
        roll_number=roll_number
    )
