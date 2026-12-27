from datetime import datetime
from sqlalchemy import String, Float, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Colis(Base):
    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str] = mapped_column(String(500))
    poids: Mapped[float] = mapped_column(Float)

    statut: Mapped[str] = mapped_column(String(20), default="créé")
    priorite: Mapped[str] = mapped_column(String(20), default="normale")

    ville_destination: Mapped[str] = mapped_column(String(100))

    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id"), nullable=True
    )

    id_client_expediteur: Mapped[int] = mapped_column(
        ForeignKey("clients_expediteurs.id")
    )

    id_destinataire: Mapped[int] = mapped_column(
        ForeignKey("destinataires.id")
    )

    id_zone: Mapped[int] = mapped_column(ForeignKey("zones.id"))

    chemin_preuve_livraison: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    historiques = relationship(
        "HistoriqueLivraison",
        back_populates="colis",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )