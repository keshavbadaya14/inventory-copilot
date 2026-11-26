import hashlib
import logging
import secrets
import smtplib
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.core.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.core.rate_limit import enforce_rate_limit
from app.database.session import get_db
from app.models.email_verification_token import EmailVerificationToken
from app.models.password_reset_token import PasswordResetToken
from app.models.user import User
from app.schemas.auth import (
    AuthMessageResponse,
    AuthTokenResponse,
    EmailTokenRequest,
    LoginRequest,
    PasswordResetConfirmRequest,
    PasswordResetRequest,
    RegisterRequest,
    ResendVerificationRequest,
    UserResponse,
)
from app.services.email_service import (
    send_password_reset_email,
    send_verification_email,
)


router = APIRouter(prefix="/auth", tags=["Authentication"])
logger = logging.getLogger(__name__)


def _token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _new_verification_token(db: Session, user: User) -> str:
    db.execute(
        update(EmailVerificationToken)
        .where(
            EmailVerificationToken.user_id == user.id,
            EmailVerificationToken.consumed_at.is_(None),
        )
        .values(consumed_at=func.now())
    )
    token = secrets.token_urlsafe(32)
    db.add(
        EmailVerificationToken(
            user_id=user.id,
            token_hash=_token_digest(token),
            expires_at=datetime.now(timezone.utc)
            + timedelta(minutes=settings.email_verification_token_minutes),
        )
    )
    db.commit()
    return token


def _new_password_reset_token(db: Session, user: User) -> str:
    db.execute(
        update(PasswordResetToken)
        .where(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.consumed_at.is_(None),
        )
        .values(consumed_at=func.now())
    )
    token = secrets.token_urlsafe(32)
    db.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=_token_digest(token),
            expires_at=datetime.now(timezone.utc)
            + timedelta(minutes=settings.password_reset_token_minutes),
        )
    )
    db.commit()
    return token


def _send_verification_email(email: str, token: str) -> None:
    try:
        send_verification_email(email, token)
    except (RuntimeError, OSError, smtplib.SMTPException) as error:
        logger.exception("Could not send account verification email.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Verification email could not be sent. Please try again later.",
        ) from error


def _send_password_reset_email(email: str, token: str) -> None:
    try:
        send_password_reset_email(email, token)
    except (RuntimeError, OSError, smtplib.SMTPException) as error:
        logger.exception("Could not send password reset email.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Password reset email could not be sent. Please try again later.",
        ) from error


@router.post(
    "/register",
    response_model=AuthMessageResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def register(
    request: Request,
    payload: RegisterRequest,
    db: Session = Depends(get_db),
) -> AuthMessageResponse:
    enforce_rate_limit(
        request,
        db,
        "register",
        attempts=5,
        window=timedelta(hours=1),
    )
    email = str(payload.email).strip().lower()
    user = db.scalar(select(User).where(User.email == email))

    if user is not None and user.is_verified:
        return AuthMessageResponse(
            message="If the address can be registered, a verification email will be sent."
        )

    if user is None:
        user = User(
            email=email,
            password_hash=hash_password(payload.password),
        )
        db.add(user)
        db.flush()

    token = _new_verification_token(db, user)
    _send_verification_email(user.email, token)
    return AuthMessageResponse(
        message="If the address can be registered, a verification email will be sent."
    )


@router.post(
    "/verify-email",
    response_model=AuthMessageResponse,
)
def verify_email(
    request: Request,
    payload: EmailTokenRequest,
    db: Session = Depends(get_db),
) -> AuthMessageResponse:
    enforce_rate_limit(
        request,
        db,
        "verify-email",
        attempts=10,
        window=timedelta(hours=1),
    )
    verification = db.execute(
        select(EmailVerificationToken, User)
        .join(User, User.id == EmailVerificationToken.user_id)
        .where(
            EmailVerificationToken.token_hash == _token_digest(payload.token),
            EmailVerificationToken.consumed_at.is_(None),
            EmailVerificationToken.expires_at > func.now(),
        )
    ).first()
    if verification is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification link is invalid or expired.",
        )

    token_record, user = verification
    token_record.consumed_at = datetime.now(timezone.utc)
    user.is_verified = True
    db.commit()
    return AuthMessageResponse(message="Email verified. You can now sign in.")


@router.post(
    "/verification/resend",
    response_model=AuthMessageResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def resend_verification(
    request: Request,
    payload: ResendVerificationRequest,
    db: Session = Depends(get_db),
) -> AuthMessageResponse:
    enforce_rate_limit(
        request,
        db,
        "resend-verification",
        attempts=3,
        window=timedelta(hours=1),
    )
    email = str(payload.email).strip().lower()
    user = db.scalar(
        select(User).where(
            User.email == email,
            User.is_verified.is_(False),
            User.is_active.is_(True),
        )
    )
    if user is not None:
        token = _new_verification_token(db, user)
        _send_verification_email(user.email, token)

    return AuthMessageResponse(
        message="If an unverified account exists, a verification email will be sent."
    )


@router.post(
    "/password-reset/request",
    response_model=AuthMessageResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def request_password_reset(
    request: Request,
    payload: PasswordResetRequest,
    db: Session = Depends(get_db),
) -> AuthMessageResponse:
    enforce_rate_limit(
        request,
        db,
        "password-reset-request",
        attempts=3,
        window=timedelta(hours=1),
    )
    email = str(payload.email).strip().lower()
    user = db.scalar(
        select(User).where(
            User.email == email,
            User.is_active.is_(True),
            User.is_verified.is_(True),
        )
    )
    if user is not None:
        token = _new_password_reset_token(db, user)
        _send_password_reset_email(user.email, token)

    return AuthMessageResponse(
        message="If an active account exists for this address, a reset email will be sent."
    )


@router.post(
    "/password-reset/confirm",
    response_model=AuthMessageResponse,
)
def confirm_password_reset(
    request: Request,
    payload: PasswordResetConfirmRequest,
    db: Session = Depends(get_db),
) -> AuthMessageResponse:
    enforce_rate_limit(
        request,
        db,
        "password-reset-confirm",
        attempts=10,
        window=timedelta(hours=1),
    )
    reset = db.execute(
        select(PasswordResetToken, User)
        .join(User, User.id == PasswordResetToken.user_id)
        .where(
            PasswordResetToken.token_hash == _token_digest(payload.token),
            PasswordResetToken.consumed_at.is_(None),
            PasswordResetToken.expires_at > func.now(),
            User.is_active.is_(True),
            User.is_verified.is_(True),
        )
    ).first()
    if reset is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password reset link is invalid or expired.",
        )

    token_record, user = reset
    token_record.consumed_at = datetime.now(timezone.utc)
    user.password_hash = hash_password(payload.password)
    user.auth_version += 1
    db.commit()
    return AuthMessageResponse(message="Password reset. You can now sign in.")


@router.post(
    "/login",
    response_model=AuthTokenResponse,
)
def login(
    request: Request,
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    enforce_rate_limit(
        request,
        db,
        "login",
        attempts=10,
        window=timedelta(minutes=15),
    )
    email = str(payload.email).strip().lower()
    user = db.scalar(select(User).where(User.email == email))
    if (
        user is None
        or not user.is_active
        or not user.is_verified
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect, or the account is not verified.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token, expires_in = create_access_token(
        user.id,
        user.auth_version,
    )
    return AuthTokenResponse(
        access_token=access_token,
        expires_in=expires_in,
        user=UserResponse(id=user.id, email=user.email),
    )


@router.get("/me", response_model=UserResponse)
def get_me(user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse(id=user.id, email=user.email)
