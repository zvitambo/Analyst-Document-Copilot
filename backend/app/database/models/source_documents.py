import uuid
import datetime
import sqlalchemy as sa
from typing import Optional
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class SourceDocument(Base):
    __tablename__ = "source_documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    accession: Mapped[str] = mapped_column(sa.String(128), nullable=False, index=True)
    company: Mapped[str] = mapped_column(sa.String(128), nullable=False, index=True)
    filing_type: Mapped[str] = mapped_column(sa.String(32), nullable=False)
    filing_date: Mapped[Optional[datetime.date]] = mapped_column(sa.Date, nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(sa.Text, nullable=True)
    local_path: Mapped[Optional[str]] = mapped_column(sa.Text, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(sa.DateTime(timezone=True), server_default=sa.func.now())

    def __repr__(self) -> str:  # pragma: no cover - simple repr
        return f"<SourceDocument {self.company} {self.accession}>"
