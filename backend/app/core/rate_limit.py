from datetime import datetime, timedelta, timezone
from hashlib import sha256

from fastapi import HTTPException, Request
from sqlalchemy import case, delete
from sqlalchemy.dialects.postgresql import insert as postgresql_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from app.models.auth_rate_limit import AuthRateLimitBucket


def enforce_rate_limit(
    request: Request,
    db: Session,
    action: str,
    attempts: int,
    window: timedelta,
) -> None:
    client_ip = request.client.host if request.client else "unknown"
    key = sha256(f"{action}:{client_ip}".encode("utf-8")).hexdigest()
    now = datetime.now(timezone.utc)
    reset_before = now - window
    dialect = db.get_bind().dialect.name

    if dialect == "postgresql":
        insert = postgresql_insert
    elif dialect == "sqlite":
        insert = sqlite_insert
    else:
        raise RuntimeError(f"Unsupported rate-limit database: {dialect}")

    statement = insert(AuthRateLimitBucket).values(
        key=key,
        window_started_at=now,
        attempts=1,
    )
    expired_window = AuthRateLimitBucket.window_started_at <= reset_before
    statement = statement.on_conflict_do_update(
        index_elements=[AuthRateLimitBucket.key],
        set_={
            "window_started_at": case(
                (expired_window, now),
                else_=AuthRateLimitBucket.window_started_at,
            ),
            "attempts": case(
                (expired_window, 1),
                else_=AuthRateLimitBucket.attempts + 1,
            ),
        },
    ).returning(AuthRateLimitBucket.attempts)

    attempt_count = db.scalar(statement)
    db.execute(
        delete(AuthRateLimitBucket).where(
            AuthRateLimitBucket.window_started_at < now - timedelta(days=1)
        )
    )
    db.commit()

    if attempt_count is not None and attempt_count > attempts:
        raise HTTPException(
            status_code=429,
            detail="Too many attempts. Please try again later.",
            headers={"Retry-After": str(int(window.total_seconds()))},
        )
