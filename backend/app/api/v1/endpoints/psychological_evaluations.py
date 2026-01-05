from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database.connection import get_db
from app.models.user import User
from app.models.psychological_evaluation import PsychologicalEvaluation
from app.models.family_case import FamilyCase
from app.schemas.psychological_evaluation import (
    PsychologicalEvaluationCreate,
    PsychologicalEvaluationUpdate,
    PsychologicalEvaluationResponse
)
from app.api.deps import get_current_user

router = APIRouter()


@router.get("/", response_model=List[PsychologicalEvaluationResponse])
def get_all_evaluations(
    skip: int = 0,
    limit: int = 100,
    case_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener todas las evaluaciones psicológicas
    """
    query = db.query(PsychologicalEvaluation)

    if case_id:
        query = query.filter(PsychologicalEvaluation.case_id == case_id)

    evaluations = query.offset(skip).limit(limit).all()
    return evaluations


@router.get("/{evaluation_id}", response_model=PsychologicalEvaluationResponse)
def get_evaluation(
    evaluation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener una evaluación psicológica específica por ID
    """
    evaluation = db.query(PsychologicalEvaluation).filter(
        PsychologicalEvaluation.id == evaluation_id
    ).first()

    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evaluación psicológica no encontrada"
        )

    return evaluation


@router.get("/case/{case_id}", response_model=List[PsychologicalEvaluationResponse])
def get_evaluations_by_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener todas las evaluaciones psicológicas de un caso específico
    """
    # Verificar que el caso existe
    case = db.query(FamilyCase).filter(FamilyCase.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso no encontrado"
        )

    # Verificar permisos (jueces solo pueden ver evaluaciones de sus casos)
    if current_user.role == "juez" and case.judge_id != current_user.id and not case.is_historical:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para ver las evaluaciones de este caso"
        )

    evaluations = db.query(PsychologicalEvaluation).filter(
        PsychologicalEvaluation.case_id == case_id
    ).all()

    return evaluations


@router.post("/", response_model=PsychologicalEvaluationResponse, status_code=status.HTTP_201_CREATED)
def create_evaluation(
    evaluation_data: PsychologicalEvaluationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Crear una nueva evaluación psicológica
    Solo jueces y abogados pueden crear evaluaciones
    """
    if current_user.role not in ["juez", "abogado", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para crear evaluaciones psicológicas"
        )

    # Verificar que el caso existe
    case = db.query(FamilyCase).filter(FamilyCase.id == evaluation_data.case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso no encontrado"
        )

    # Si es juez, verificar que es su caso asignado
    if current_user.role == "juez" and case.judge_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No puede crear evaluaciones para casos que no tiene asignados"
        )

    # Crear evaluación
    new_evaluation = PsychologicalEvaluation(**evaluation_data.model_dump())

    db.add(new_evaluation)
    db.commit()
    db.refresh(new_evaluation)

    return new_evaluation


@router.put("/{evaluation_id}", response_model=PsychologicalEvaluationResponse)
def update_evaluation(
    evaluation_id: int,
    evaluation_update: PsychologicalEvaluationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Actualizar una evaluación psicológica existente
    """
    evaluation = db.query(PsychologicalEvaluation).filter(
        PsychologicalEvaluation.id == evaluation_id
    ).first()

    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evaluación psicológica no encontrada"
        )

    # Verificar permisos
    case = db.query(FamilyCase).filter(FamilyCase.id == evaluation.case_id).first()
    if current_user.role == "juez" and case.judge_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para actualizar esta evaluación"
        )

    if current_user.role not in ["juez", "abogado", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para actualizar evaluaciones psicológicas"
        )

    # Actualizar campos
    update_data = evaluation_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(evaluation, field, value)

    db.commit()
    db.refresh(evaluation)

    return evaluation


@router.delete("/{evaluation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_evaluation(
    evaluation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Eliminar una evaluación psicológica
    Solo admin puede eliminar evaluaciones
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo administradores pueden eliminar evaluaciones psicológicas"
        )

    evaluation = db.query(PsychologicalEvaluation).filter(
        PsychologicalEvaluation.id == evaluation_id
    ).first()

    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evaluación psicológica no encontrada"
        )

    db.delete(evaluation)
    db.commit()

    return None
