import uuid
import datetime
import sqlalchemy as sa
from typing import Optional, List
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), sa.ForeignKey("source_documents.id"), nullable=False, index=True)
    chunk_index: Mapped[int] = mapped_column(sa.Integer, nullable=False)
    text: Mapped[str] = mapped_column(sa.Text, nullable=False)
    # Embedding stored as an array of floats; migrations may prefer Postgres `vector` type.
    embedding: Mapped[Optional[List[float]]] = mapped_column(ARRAY(sa.Float), nullable=True)
    # Optionally store a lightweight search vector as text for migration population.
    search_text: Mapped[Optional[str]] = mapped_column(sa.Text, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(sa.DateTime(timezone=True), server_default=sa.func.now())

    __table_args__ = (
        sa.Index("ix_document_chunks_source_chunk_idx", "source_document_id", "chunk_index"),
    )

    def __repr__(self) -> str:  # pragma: no cover - simple repr
        return f"<DocumentChunk {self.source_document_id}#{self.chunk_index} id={self.id}>"
