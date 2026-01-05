from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database.connection import get_db
from app.models.user import User
from app.models.family_case import FamilyCase, FamilyCaseType, CaseStatus, CustodyVerdict
from app.schemas.family_case import (
    FamilyCaseCreate,
    FamilyCaseUpdate,
    FamilyCaseResponse,
    FamilyCaseAssignJudge,
    FamilyCaseVerdict,
    SimilarCaseRequest,
    SimilarCaseResponse,
    VerdictSuggestion,
    CaseStatistics
)
from app.api.deps import get_current_user
from app.services.inference_engine import get_inference_engine

router = APIRouter()


@router.get("/", response_model=List[FamilyCaseResponse])
def get_all_cases(
    skip: int = 0,
    limit: int = 100,
    case_type: Optional[FamilyCaseType] = None,
    status: Optional[CaseStatus] = None,
    is_historical: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener todos los casos (con filtros opcionales)
    """
    query = db.query(FamilyCase)

    # Aplicar filtros
    if case_type:
        query = query.filter(FamilyCase.case_type == case_type)
    if status:
        query = query.filter(FamilyCase.status == status)
    if is_historical is not None:
        query = query.filter(FamilyCase.is_historical == is_historical)

    # Si es juez, solo ver sus casos asignados (excepto históricos)
    if current_user.role == "juez":
        query = query.filter(
            (FamilyCase.judge_id == current_user.id) |
            (FamilyCase.is_historical == True)
        )

    cases = query.offset(skip).limit(limit).all()
    return cases


@router.get("/{case_id}", response_model=FamilyCaseResponse)
def get_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener un caso específico por ID
    """
    case = db.query(FamilyCase).filter(FamilyCase.id == case_id).first()

    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso no encontrado"
        )

    # Verificar permisos (jueces solo pueden ver sus casos)
    if current_user.role == "juez" and case.judge_id != current_user.id and not case.is_historical:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para ver este caso"
        )

    return case


@router.post("/", response_model=FamilyCaseResponse, status_code=status.HTTP_201_CREATED)
def create_case(
    case_data: FamilyCaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Crear un nuevo caso
    Solo admin y abogados pueden crear casos
    """
    if current_user.role not in ["admin", "abogado"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para crear casos"
        )

    # Verificar que el número de caso sea único
    existing_case = db.query(FamilyCase).filter(
        FamilyCase.case_number == case_data.case_number
    ).first()

    if existing_case:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe un caso con este número"
        )

    # Crear caso
    new_case = FamilyCase(
        **case_data.model_dump(),
        status=CaseStatus.PENDIENTE,
        is_historical=False
    )

    db.add(new_case)
    db.commit()
    db.refresh(new_case)

    return new_case


@router.put("/{case_id}", response_model=FamilyCaseResponse)
def update_case(
    case_id: int,
    case_update: FamilyCaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Actualizar un caso existente
    """
    case = db.query(FamilyCase).filter(FamilyCase.id == case_id).first()

    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso no encontrado"
        )

    # Verificar permisos
    if current_user.role == "juez" and case.judge_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para actualizar este caso"
        )

    # Actualizar campos
    update_data = case_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(case, field, value)

    db.commit()
    db.refresh(case)

    return case


@router.post("/{case_id}/assign-judge", response_model=FamilyCaseResponse)
def assign_judge(
    case_id: int,
    assignment: FamilyCaseAssignJudge,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Asignar un juez a un caso (manual)
    Solo admin puede asignar jueces
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo administradores pueden asignar jueces"
        )

    case = db.query(FamilyCase).filter(FamilyCase.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso no encontrado"
        )

    # Verificar que el juez existe y tiene rol de juez
    judge = db.query(User).filter(User.id == assignment.judge_id).first()
    if not judge or judge.role != "juez":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario no es un juez válido"
        )

    case.judge_id = assignment.judge_id
    case.status = CaseStatus.EN_ANALISIS

    db.commit()
    db.refresh(case)

    return case


@router.post("/{case_id}/auto-assign-judge", response_model=FamilyCaseResponse)
def auto_assign_judge(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Asignar automáticamente un juez a un caso
    Selecciona al juez con menos casos activos
    Solo admin puede usar esta funcionalidad
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo administradores pueden asignar jueces automáticamente"
        )

    case = db.query(FamilyCase).filter(FamilyCase.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso no encontrado"
        )

    # Obtener todos los jueces
    judges = db.query(User).filter(User.role == "juez", User.is_active == True).all()

    if not judges:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No hay jueces disponibles en el sistema"
        )

    # Contar casos activos por juez
    judge_workload = []
    for judge in judges:
        active_cases = db.query(FamilyCase).filter(
            FamilyCase.judge_id == judge.id,
            FamilyCase.status.in_([CaseStatus.PENDIENTE, CaseStatus.EN_ANALISIS])
        ).count()
        judge_workload.append({
            "judge": judge,
            "active_cases": active_cases
        })

    # Ordenar por carga de trabajo (menos casos primero)
    judge_workload.sort(key=lambda x: x["active_cases"])

    # Asignar al juez con menos carga
    selected_judge = judge_workload[0]["judge"]

    case.judge_id = selected_judge.id
    case.status = CaseStatus.EN_ANALISIS

    db.commit()
    db.refresh(case)

    return case


@router.post("/batch-auto-assign", response_model=List[FamilyCaseResponse])
def batch_auto_assign_judges(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Asignar automáticamente jueces a todos los casos pendientes sin asignar
    Distribuye la carga de manera equitativa entre los jueces disponibles
    Solo admin puede usar esta funcionalidad
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo administradores pueden asignar jueces automáticamente"
        )

    # Obtener casos pendientes sin juez asignado
    unassigned_cases = db.query(FamilyCase).filter(
        FamilyCase.judge_id.is_(None),
        FamilyCase.status == CaseStatus.PENDIENTE,
        FamilyCase.is_historical == False
    ).all()

    if not unassigned_cases:
        return []

    # Obtener todos los jueces activos
    judges = db.query(User).filter(User.role == "juez", User.is_active == True).all()

    if not judges:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No hay jueces disponibles en el sistema"
        )

    # Contar casos activos por juez
    judge_workload = {}
    for judge in judges:
        active_cases = db.query(FamilyCase).filter(
            FamilyCase.judge_id == judge.id,
            FamilyCase.status.in_([CaseStatus.PENDIENTE, CaseStatus.EN_ANALISIS])
        ).count()
        judge_workload[judge.id] = active_cases

    # Asignar casos usando round-robin con balance de carga
    assigned_cases = []
    for case in unassigned_cases:
        # Encontrar juez con menor carga actual
        min_workload_judge_id = min(judge_workload, key=judge_workload.get)

        # Asignar caso
        case.judge_id = min_workload_judge_id
        case.status = CaseStatus.EN_ANALISIS

        # Actualizar carga del juez
        judge_workload[min_workload_judge_id] += 1

        assigned_cases.append(case)

    db.commit()

    # Refrescar todos los casos asignados
    for case in assigned_cases:
        db.refresh(case)

    return assigned_cases


@router.post("/{case_id}/verdict", response_model=FamilyCaseResponse)
def submit_verdict(
    case_id: int,
    verdict: FamilyCaseVerdict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Emitir sentencia en un caso
    Solo el juez asignado puede emitir sentencia
    """
    case = db.query(FamilyCase).filter(FamilyCase.id == case_id).first()

    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso no encontrado"
        )

    # Verificar que es el juez asignado
    if current_user.role != "juez" or case.judge_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo el juez asignado puede emitir sentencia"
        )

    # Actualizar sentencia
    case.verdict_custody = verdict.verdict_custody
    case.verdict_alimony = verdict.verdict_alimony
    case.verdict_visitation = verdict.verdict_visitation
    case.verdict_reasoning = verdict.verdict_reasoning
    case.verdict_confidence = verdict.verdict_confidence
    case.status = CaseStatus.RESUELTO
    case.resolution_date = datetime.now()

    db.commit()
    db.refresh(case)

    return case


@router.get("/judge/my-cases", response_model=List[FamilyCaseResponse])
def get_my_cases(
    status: Optional[CaseStatus] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener casos asignados al juez actual
    """
    if current_user.role != "juez":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo jueces pueden acceder a esta funcionalidad"
        )

    query = db.query(FamilyCase).filter(
        FamilyCase.judge_id == current_user.id,
        FamilyCase.is_historical == False
    )

    if status:
        query = query.filter(FamilyCase.status == status)

    cases = query.all()
    return cases


@router.get("/statistics/general", response_model=CaseStatistics)
def get_case_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener estadísticas generales de casos
    """
    total_cases = db.query(FamilyCase).count()
    pending_cases = db.query(FamilyCase).filter(FamilyCase.status == CaseStatus.PENDIENTE).count()
    in_analysis_cases = db.query(FamilyCase).filter(FamilyCase.status == CaseStatus.EN_ANALISIS).count()
    resolved_cases = db.query(FamilyCase).filter(FamilyCase.status == CaseStatus.RESUELTO).count()

    # Casos por tipo
    by_type = {}
    for case_type in FamilyCaseType:
        count = db.query(FamilyCase).filter(FamilyCase.case_type == case_type).count()
        by_type[case_type.value] = count

    # Casos por custodia
    by_verdict_custody = {}
    for custody in CustodyVerdict:
        count = db.query(FamilyCase).filter(FamilyCase.verdict_custody == custody).count()
        by_verdict_custody[custody.value] = count

    # Promedio de días de resolución
    resolved = db.query(FamilyCase).filter(
        FamilyCase.status == CaseStatus.RESUELTO,
        FamilyCase.resolution_date.isnot(None)
    ).all()

    if resolved:
        total_days = sum([(case.resolution_date - case.filing_date).days for case in resolved])
        average_resolution_days = total_days / len(resolved)
    else:
        average_resolution_days = 0

    # Promedio de pensión
    alimony_cases = db.query(FamilyCase).filter(FamilyCase.verdict_alimony.isnot(None)).all()
    if alimony_cases:
        average_alimony = sum([case.verdict_alimony for case in alimony_cases]) / len(alimony_cases)
    else:
        average_alimony = 0

    return CaseStatistics(
        total_cases=total_cases,
        pending_cases=pending_cases,
        in_analysis_cases=in_analysis_cases,
        resolved_cases=resolved_cases,
        by_type=by_type,
        by_verdict_custody=by_verdict_custody,
        average_resolution_days=round(average_resolution_days, 2),
        average_alimony=round(average_alimony, 2)
    )


@router.post("/analyze/similar-cases", response_model=List[SimilarCaseResponse])
def find_similar_cases(
    request: SimilarCaseRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Encontrar casos similares basándose en las variables del caso
    Útil para análisis y toma de decisiones
    """
    if current_user.role not in ["juez", "admin", "abogado"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para usar esta funcionalidad"
        )

    engine = get_inference_engine(db)
    similar_cases = engine.find_similar_cases(
        case_type=request.case_type,
        case_variables=request.case_variables,
        limit=request.limit
    )

    return similar_cases


@router.post("/analyze/suggest-verdict", response_model=VerdictSuggestion)
def suggest_verdict(
    request: SimilarCaseRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener sugerencia de sentencia basada en casos históricos similares
    Solo para jueces
    """
    if current_user.role != "juez":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo jueces pueden acceder a esta funcionalidad"
        )

    engine = get_inference_engine(db)
    suggestion = engine.suggest_verdict(
        case_type=request.case_type,
        case_variables=request.case_variables,
        num_similar_cases=request.limit
    )

    return suggestion
