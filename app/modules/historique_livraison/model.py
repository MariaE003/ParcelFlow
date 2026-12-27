from datetime import datetime
from sqlalchemy import String, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class HistoriqueLivraison(Base):
    __tablename__ = "historiques_livraison"

    id: Mapped[int] = mapped_column(primary_key=True)

    id_colis: Mapped[int] = mapped_column(
        ForeignKey("colis.id", ondelete="CASCADE")
    )

    statut: Mapped[str] = mapped_column(String(20))

    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    commentaire: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    colis = relationship("Colis", back_populates="historiques")