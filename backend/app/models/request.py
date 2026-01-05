from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.connection import Base
import enum


class RequestStatus(str, enum.Enum):
    PENDIENTE = "pendiente"
    EN_REVISION = "en_revision"
    APROBADA = "aprobada"
    RECHAZADA = "rechazada"


class RequestType(str, enum.Enum):
    SOPORTE_TECNICO = "soporte_tecnico"
    CAMBIO_ROL = "cambio_rol"
    ACCESO_SISTEMA = "acceso_sistema"
    REPORTE_ERROR = "reporte_error"
    SUGERENCIA = "sugerencia"
    OTRO = "otro"


class Request(Base):
    __tablename__ = "requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    request_type = Column(Enum(RequestType), nullable=False)
    subject = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(Enum(RequestStatus), default=RequestStatus.PENDIENTE, nullable=False)
    admin_response = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    responded_at = Column(DateTime(timezone=True), nullable=True)

    # Relación con User
    user = relationship("User", backref="requests")
