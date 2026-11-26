import argparse
from getpass import getpass

from pydantic import EmailStr, TypeAdapter
from sqlalchemy import select, update

from app.core.auth import hash_password
from app.database.base import Base
from app.database.session import SessionLocal
from app.models.base import TenantOwned
from app.models.user import User


def provision_owner(email: str) -> None:
    normalized_email = str(TypeAdapter(EmailStr).validate_python(email)).lower()
    password = getpass("Owner password (minimum 12 characters): ")
    confirmation = getpass("Confirm owner password: ")
    if password != confirmation:
        raise ValueError("Passwords do not match.")
    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")
    assignment_confirmation = input(
        "Type the owner email to assign all unowned legacy records: "
    ).strip().lower()
    if assignment_confirmation != normalized_email:
        print("No changes made.")
        return

    owned_models = [
        mapper.class_
        for mapper in Base.registry.mappers
        if issubclass(mapper.class_, TenantOwned)
    ]

    with SessionLocal.begin() as db:
        existing_user = db.scalar(
            select(User).where(User.email == normalized_email)
        )
        if existing_user is not None:
            raise ValueError("An account already exists for that email.")

        owner = User(
            email=normalized_email,
            password_hash=hash_password(password),
            is_verified=True,
        )
        db.add(owner)
        db.flush()

        assigned_rows = 0
        for model in owned_models:
            result = db.execute(
                update(model)
                .where(model.owner_id.is_(None))
                .values(owner_id=owner.id)
            )
            assigned_rows += result.rowcount or 0

    print(
        f"Owner account created. Assigned {assigned_rows} legacy records "
        "to that account."
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Provision the explicitly designated owner account."
    )
    parser.add_argument("command", choices=["provision-owner"])
    parser.add_argument("--email", required=True)
    args = parser.parse_args()

    if args.command == "provision-owner":
        provision_owner(args.email)


if __name__ == "__main__":
    main()
