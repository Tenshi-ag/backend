import os
from collections.abc import Iterator
from datetime import UTC, datetime
from enum import StrEnum

from dotenv import load_dotenv
from sqlalchemy import create_engine, Enum, String
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

load_dotenv()
url = os.getenv("DATABASE_URL", "sqlite:///customers.db")
engine = create_engine(url)


class Status(StrEnum):
    ACTIVE = "ACTIVE"
    PENDING = "PENDING"
    BLOCKED = "BLOCKED"


class Base(DeclarativeBase):
    pass


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    status: Mapped[Status] = mapped_column(
        Enum(Status, create_constraint=True), default=Status.PENDING
    )
    created_at: Mapped[str] = mapped_column(
        default=lambda: (
            datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        )
    )


def session() -> Iterator[Session]:
    with Session(engine, expire_on_commit=False) as db:
        yield db
