# backend/app/api/deps.py

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from ..database import get_db
from ..config import get_settings
from ..models.benutzer import Benutzer, Rolle

settings = get_settings()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Benutzer:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Nicht authentifiziert",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(Benutzer).get(user_id)
    if user is None or not user.aktiv:
        raise credentials_exception

    return user


def require_rolle(*erlaubte_rollen: Rolle):
    """Dependency-Factory: Prüft Rolle."""

    async def check_rolle(
        user: Benutzer = Depends(get_current_user),
    ) -> Benutzer:
        if user.rolle not in erlaubte_rollen:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Rolle '{user.rolle.value}' nicht berechtigt. "
                    f"Benötigt: {[r.value for r in erlaubte_rollen]}"
                ),
            )
        return user

    return check_rolle


def require_abteilung_oder_zentrale(
    fachabteilung_id: int,
    user: Benutzer = Depends(get_current_user),
) -> Benutzer:
    """Prüft ob User zur Abteilung gehört ODER Zentrale ist."""
    if user.rolle in (Rolle.ZENTRALE_PLANUNG, Rolle.ADMIN):
        return user
    if user.fachabteilung_id != fachabteilung_id:
        raise HTTPException(
            403, "Kein Zugriff auf diese Fachabteilung"
        )
    return user