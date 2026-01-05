from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey, Float, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.connection import Base
import enum


class FamilyCaseType(str, enum.Enum):
    DIVORCIO = "divorcio"
    CUSTODIA = "custodia"
    PENSION_ALIMENTICIA = "pension_alimenticia"
    REGIMEN_VISITAS = "regimen_visitas"
    VIOLENCIA_DOMESTICA = "violencia_domestica"
    ADOPCION = "adopcion"
    RECONOCIMIENTO_PATERNIDAD = "reconocimiento_paternidad"


class CaseStatus(str, enum.Enum):
    PENDIENTE = "pendiente"
    EN_ANALISIS = "en_analisis"
    RESUELTO = "resuelto"
    ARCHIVADO = "archivado"


class CustodyVerdict(str, enum.Enum):
    MADRE = "madre"
    PADRE = "padre"
    COMPARTIDA = "compartida"
    TERCERO = "tercero"


class FamilyCase(Base):
    __tablename__ = "family_cases"

    id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String(50), unique=True, nullable=False, index=True)
    case_type = Column(Enum(FamilyCaseType), nullable=False)
    status = Column(Enum(CaseStatus), default=CaseStatus.PENDIENTE, nullable=False)

    # Partes involucradas
    plaintiff_name = Column(String(255), nullable=False)  # Demandante
    defendant_name = Column(String(255), nullable=False)  # Demandado

    # Descripción del caso
    description = Column(Text, nullable=False)

    # Variables del caso (almacenadas como JSON para flexibilidad)
    case_variables = Column(JSON, nullable=True)
    # Ejemplo: {
    #   "num_menores": 2,
    #   "edades_menores": [5, 8],
    #   "situacion_economica_padre": "estable",
    #   "situacion_economica_madre": "estable",
    #   "antecedentes_violencia": false,
    #   "duracion_matrimonio": 10,
    #   ...
    # }

    # Evidencias presentadas
    evidences = Column(JSON, nullable=True)
    # Ejemplo: ["Informe psicológico", "Certificado ingresos", ...]

    # Asignación
    judge_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Sentencia (para casos históricos o resueltos)
    verdict_custody = Column(Enum(CustodyVerdict), nullable=True)
    verdict_alimony = Column(Float, nullable=True)  # Monto de pensión
    verdict_visitation = Column(String(255), nullable=True)  # Régimen de visitas
    verdict_reasoning = Column(Text, nullable=True)  # Razonamiento legal
    verdict_confidence = Column(Float, nullable=True)  # Nivel de confianza (0-1)

    # Si es un caso histórico (para entrenamiento)
    is_historical = Column(Boolean, default=False)

    # Fechas
    filing_date = Column(DateTime(timezone=True), nullable=False)
    resolution_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    judge = relationship("User", foreign_keys=[judge_id], backref="family_cases")
