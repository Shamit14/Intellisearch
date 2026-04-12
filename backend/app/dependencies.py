import logging
from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.security import decode_access_token


logger = logging.getLogger(__name__)


# ─── OAuth2 Scheme ────────────────────────────────────────────────────────────

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# ─── Reusable DB Dependency ───────────────────────────────────────────────────

DbDependency = Annotated[Session, Depends(get_db)]


# ─── Get Current User ─────────────────────────────────────────────────────────


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], db: DbDependency
) -> User:
    email = decode_access_token(token)
    logger.debug("Resolved email from token: %s", email)

    user = db.query(User).filter(User.email == email).first()
    logger.debug("User lookup result: %s", user)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


# ─── Get Current Active User ──────────────────────────────────────────────────


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user"
        )
    return current_user


# ─── Get Current Admin User ───────────────────────────────────────────────────


async def get_current_admin_user(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> User:
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions"
        )
    return current_user


# ─── Reusable Type Annotations ───────────────────────────────────────────────

CurrentUser = Annotated[User, Depends(get_current_active_user)]
AdminUser = Annotated[User, Depends(get_current_admin_user)]
