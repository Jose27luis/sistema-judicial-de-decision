from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.family_case import FamilyCaseType, CaseStatus, CustodyVerdict


# Schema base
class FamilyCaseBase(BaseModel):
    case_number: str = Field(..., description="Número único del caso")
    case_type: FamilyCaseType = Field(..., description="Tipo de caso")
    plaintiff_name: str = Field(..., description="Nombre del demandante")
    defendant_name: str = Field(..., description="Nombre del demandado")
    description: str = Field(..., description="Descripción del caso")
    case_variables: Optional[Dict[str, Any]] = Field(None, description="Variables del caso en formato JSON")
    evidences: Optional[List[str]] = Field(None, description="Lista de evidencias presentadas")


# Schema para crear un caso
class FamilyCaseCreate(FamilyCaseBase):
    filing_date: datetime = Field(..., description="Fecha de presentación")
    judge_id: Optional[int] = Field(None, description="ID del juez asignado")


# Schema para actualizar un caso
class FamilyCaseUpdate(BaseModel):
    status: Optional[CaseStatus] = None
    description: Optional[str] = None
    case_variables: Optional[Dict[str, Any]] = None
    evidences: Optional[List[str]] = None
    judge_id: Optional[int] = None
    verdict_custody: Optional[CustodyVerdict] = None
    verdict_alimony: Optional[float] = None
    verdict_visitation: Optional[str] = None
    verdict_reasoning: Optional[str] = None
    verdict_confidence: Optional[float] = None
    resolution_date: Optional[datetime] = None


# Schema para asignar un juez
class FamilyCaseAssignJudge(BaseModel):
    judge_id: int = Field(..., description="ID del juez a asignar")


# Schema para emitir sentencia
class FamilyCaseVerdict(BaseModel):
    verdict_custody: Optional[CustodyVerdict] = Field(None, description="Decisión de custodia")
    verdict_alimony: Optional[float] = Field(None, description="Monto de pensión alimenticia")
    verdict_visitation: Optional[str] = Field(None, description="Régimen de visitas")
    verdict_reasoning: str = Field(..., description="Razonamiento legal de la sentencia")
    verdict_confidence: float = Field(..., ge=0, le=1, description="Nivel de confianza (0-1)")


# Schema de respuesta completa
class FamilyCaseResponse(FamilyCaseBase):
    id: int
    status: CaseStatus
    judge_id: Optional[int] = None
    verdict_custody: Optional[CustodyVerdict] = None
    verdict_alimony: Optional[float] = None
    verdict_visitation: Optional[str] = None
    verdict_reasoning: Optional[str] = None
    verdict_confidence: Optional[float] = None
    is_historical: bool
    filing_date: datetime
    resolution_date: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Schema para análisis de casos similares
class SimilarCaseRequest(BaseModel):
    case_type: FamilyCaseType = Field(..., description="Tipo de caso")
    case_variables: Dict[str, Any] = Field(..., description="Variables del caso a analizar")
    limit: int = Field(5, ge=1, le=20, description="Número máximo de casos similares a retornar")


# Schema para respuesta de casos similares
class SimilarCaseResponse(BaseModel):
    case: FamilyCaseResponse
    similarity_score: float = Field(..., ge=0, le=1, description="Puntuación de similitud (0-1)")
    matching_variables: List[str] = Field(..., description="Variables que coinciden")


# Schema para sugerencia de sentencia
class VerdictSuggestion(BaseModel):
    suggested_custody: Optional[CustodyVerdict] = None
    suggested_alimony: Optional[float] = None
    suggested_visitation: Optional[str] = None
    reasoning: str = Field(..., description="Razonamiento basado en casos similares")
    confidence: float = Field(..., ge=0, le=1, description="Nivel de confianza")
    similar_cases: List[SimilarCaseResponse] = Field(..., description="Casos similares considerados")
    case_count: int = Field(..., description="Número de casos históricos analizados")


# Schema para estadísticas
class CaseStatistics(BaseModel):
    total_cases: int
    pending_cases: int
    in_analysis_cases: int
    resolved_cases: int
    by_type: Dict[str, int]
    by_verdict_custody: Dict[str, int]
    average_resolution_days: float
    average_alimony: float
