from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.connection import Base


class PsychologicalEvaluation(Base):
    __tablename__ = "psychological_evaluations"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("family_cases.id"), nullable=False)
    evaluator_name = Column(String(255), nullable=False)  # Nombre del psicólogo
    evaluation_date = Column(DateTime(timezone=True), nullable=False)

    # Evaluación de los padres
    father_emotional_stability = Column(Float, nullable=True)  # 0-10
    father_parenting_skills = Column(Float, nullable=True)  # 0-10
    father_bond_with_children = Column(Float, nullable=True)  # 0-10
    father_notes = Column(Text, nullable=True)

    mother_emotional_stability = Column(Float, nullable=True)  # 0-10
    mother_parenting_skills = Column(Float, nullable=True)  # 0-10
    mother_bond_with_children = Column(Float, nullable=True)  # 0-10
    mother_notes = Column(Text, nullable=True)

    # Evaluación de los menores
    children_wellbeing = Column(Float, nullable=True)  # 0-10
    children_preference = Column(String(100), nullable=True)  # padre/madre/sin preferencia
    children_notes = Column(Text, nullable=True)

    # Recomendaciones
    recommendation = Column(Text, nullable=False)
    custody_recommendation = Column(String(100), nullable=True)  # madre/padre/compartida

    # Metadatos
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relación
    case = relationship("FamilyCase", backref="psychological_evaluations")
