import enum
from datetime import datetime, timedelta

from sqlalchemy import Boolean, DateTime, Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.shared.models.base import UUIDTimestampMixin

# Délai après lequel un code_user recherché par un tiers expire (voir
# UserService.get_by_code et UserRead.code_expires_at).
CODE_SEARCH_EXPIRES_AFTER = timedelta(minutes=1)


class UserRole(str, enum.Enum):
    admin = "admin"
    user = "user"


class GenderEnum(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"


class Register(Base, UUIDTimestampMixin):
    __tablename__ = "register"

    register_first_name: Mapped[str] = mapped_column(String(120), nullable=False)
    register_last_name: Mapped[str] = mapped_column(String(120), nullable=False)
    register_email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    register_phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    register_gender: Mapped[GenderEnum | None] = mapped_column(
        Enum(GenderEnum, values_callable=lambda obj: [e.value for e in obj], name="gender_enum"),
        nullable=True,
    )
    register_hashed_password: Mapped[str] = mapped_column(String(255), nullable=True)
    
    email_token: Mapped[str | None] = mapped_column(String(512),nullable=True)
    code_verification: Mapped[str | None] = mapped_column(String(20), nullable=True, unique=True)
    register_email_sent : Mapped[bool] = mapped_column(Boolean,nullable=False,default=False)
    verified_after_register : Mapped[bool] = mapped_column(Boolean,nullable=False,default=False)
    
