# backend/app/api/routes/auth.py

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta

from ...database import get_db
from ...config import get_settings
from ...models.benutzer import Benutzer
from ..deps import get_current_user

router = APIRouter(prefix="/api/auth", tags=["Auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
settings = get_settings()


def create_token(user_id: int) -> str:
    expire = datetime.utcnow() + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    return jwt.encode(
        {"sub": user_id, "exp": expire},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


@router.post("/login")
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = (
        db.query(Benutzer)
        .filter(Benutzer.benutzername == form.username)
        .first()
    )

    if not user or not pwd_context.verify(form.password, user.passwort_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Benutzername oder Passwort falsch",
        )

    return {
        "access_token": create_token(user.id),
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "benutzername": user.benutzername,
            "rolle": user.rolle.value,
            "ausbilder_id": user.ausbilder_id,
            "fachabteilung_id": user.fachabteilung_id,
            "name": (
                user.ausbilder.voller_name
                if user.ausbilder else user.benutzername
            ),
        },
    }


@router.get("/me")
def get_me(user: Benutzer = Depends(get_current_user)):
    return {
        "id": user.id,
        "benutzername": user.benutzername,
        "rolle": user.rolle.value,
        "ausbilder_id": user.ausbilder_id,
        "fachabteilung_id": user.fachabteilung_id,
        "name": (
            user.ausbilder.voller_name
            if user.ausbilder else user.benutzername
        ),
    }