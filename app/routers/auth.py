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

    # 3. Determine role ('tnp' if user selected TPO/admin, else 'student')
    target_role = "tnp" if (user.role and user.role.strip().lower() in ["tnp", "tpo", "admin"]) else "student"

    # Create the user with the HASHED password
    new_user = models.User(
        email=user.email,
        password_hash=hashed_pwd,
        role=target_role
    )

    db.add(new_user)
    db.flush()

    if user.roll_number and user.roll_number.strip():
        clean_roll = user.roll_number.strip().upper()
        master = db.query(models.TnPMasterData).filter(models.TnPMasterData.roll_number == clean_roll).first()
        if not master:
            master = models.TnPMasterData(
                roll_number=clean_roll,
                official_name=user.full_name.strip() if user.full_name and user.full_name.strip() else "Student",
                official_cgpa=float(user.cgpa) if user.cgpa is not None else 0.0,
                branch=user.branch.strip() if user.branch and user.branch.strip() else "General"
            )
            db.add(master)
            db.flush()

        profile = db.query(models.StudentProfile).filter(
            (models.StudentProfile.roll_number == clean_roll) | (models.StudentProfile.user_id == new_user.id)
        ).first()

        if profile:
            profile.user_id = new_user.id
            profile.roll_number = clean_roll
        else:
            profile = models.StudentProfile(
                user_id=new_user.id,
                roll_number=clean_roll,
                resume_text=None,
                skills=[],
                is_verified=False
            )
            db.add(profile)

    db.commit()
    try:
        db.refresh(new_user)
    except Exception:
        if not getattr(new_user, "created_at", None):
            from datetime import datetime, timezone
            new_user.created_at = datetime.now(timezone.utc)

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
    raw_role = (current_user.role or "").strip().lower()
    normalized_role = "tnp" if raw_role in ["tnp", "tpo", "admin"] else "student"

    if normalized_role == "student":
        profile = db.query(models.StudentProfile).filter(models.StudentProfile.user_id == current_user.id).first()
        if profile:
            roll_number = profile.roll_number

    return schemas.AuthMeResponse(
        user_id=current_user.id,
        email=current_user.email,
        role=normalized_role,
        roll_number=roll_number
    )
