from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(50),
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        server_default="",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default="1",
    )

    role: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default="member",
    )