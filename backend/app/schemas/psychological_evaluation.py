from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PsychologicalEvaluationBase(BaseModel):
    case_id: int
    evaluator_name: str
    evaluation_date: datetime
    father_emotional_stability: Optional[float] = None
    father_parenting_skills: Optional[float] = None
    father_bond_with_children: Optional[float] = None
    father_notes: Optional[str] = None
    mother_emotional_stability: Optional[float] = None
    mother_parenting_skills: Optional[float] = None
    mother_bond_with_children: Optional[float] = None
    mother_notes: Optional[str] = None
    children_wellbeing: Optional[float] = None
    children_preference: Optional[str] = None
    children_notes: Optional[str] = None
    recommendation: str
    custody_recommendation: Optional[str] = None


class PsychologicalEvaluationCreate(PsychologicalEvaluationBase):
    pass


class PsychologicalEvaluationUpdate(BaseModel):
    evaluator_name: Optional[str] = None
    evaluation_date: Optional[datetime] = None
    father_emotional_stability: Optional[float] = None
    father_parenting_skills: Optional[float] = None
    father_bond_with_children: Optional[float] = None
    father_notes: Optional[str] = None
    mother_emotional_stability: Optional[float] = None
    mother_parenting_skills: Optional[float] = None
    mother_bond_with_children: Optional[float] = None
    mother_notes: Optional[str] = None
    children_wellbeing: Optional[float] = None
    children_preference: Optional[str] = None
    children_notes: Optional[str] = None
    recommendation: Optional[str] = None
    custody_recommendation: Optional[str] = None


class PsychologicalEvaluationResponse(PsychologicalEvaluationBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
