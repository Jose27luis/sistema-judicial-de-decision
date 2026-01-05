from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.connection import Base
import enum


class DocumentType(str, enum.Enum):
    DEMANDA = "demanda"
    CONTESTACION = "contestacion"
    PRUEBA = "prueba"
    INFORME_PSICOLOGICO = "informe_psicologico"
    CERTIFICADO = "certificado"
    SENTENCIA = "sentencia"
    OTRO = "otro"


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("family_cases.id"), nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    document_type = Column(Enum(DocumentType), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    file_path = Column(String(500), nullable=False)  # Ruta del archivo
    file_name = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=True)  # Tamaño en bytes
    mime_type = Column(String(100), nullable=True)  # application/pdf, image/jpeg, etc

    # Metadatos
    upload_date = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    case = relationship("FamilyCase", backref="documents")
    uploader = relationship("User", backref="uploaded_documents")
