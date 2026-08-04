from uuid import uuid4

from sqlalchemy import String, BigInteger, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import TimestampMixin


class Document(Base, TimestampMixin):
    __tablename__ = "documents"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    filename: Mapped[str] = mapped_column(String(255))

    stored_filename: Mapped[str] = mapped_column(String(255))

    object_key: Mapped[str] = mapped_column(String(500))

    bucket_name: Mapped[str] = mapped_column(String(100))

    content_type: Mapped[str] = mapped_column(String(100))

    file_size: Mapped[int] = mapped_column(BigInteger)

    status: Mapped[str] = mapped_column(
        String(30),
        default="UPLOADED",
    )

    uploaded_by: Mapped[UUID] = mapped_column(
        ForeignKey("users.id")
    )