from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.auth.enums import UserRole

class Utilisateur(Base):
    __tablename__ = "utilisateurs"
    id:Mapped[int] = mapped_column(Integer,primary_key=True,index=True)
    email: Mapped[str] = mapped_column(String(255),unique=True,index=True,nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255),nullable=False)
    role:Mapped[UserRole] = mapped_column(Enum(UserRole,name="user_role"),nullable=False)
    actif:Mapped[bool] = mapped_column(Boolean,default=True,nullable=False)
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda : datetime.now(timezone.utc),nullable=False)

    client_expediteur_id:Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("clients_expediteurs.id",ondelete="SET NULL"),
        nullable=True,
        unique=True,
    )
    livreur_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("livreurs.id", ondelete="SET NULL"),
        nullable=True,
        unique=True,
    )

    client_expediteur = relationship("ClientExpediteur",backref="utilisateur",uselist=False)
    livreur = relationship("Livreur",backref="utilisateur",uselist=False)