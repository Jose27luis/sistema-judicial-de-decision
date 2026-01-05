from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.connection import get_db
from app.schemas.request import RequestCreate, RequestResponse, RequestUpdate, RequestWithUserResponse
from app.repositories.request_repository import RequestRepository
from app.api.deps import get_current_user
from app.models.user import User, UserRole
from app.models.request import RequestStatus

router = APIRouter()


def verify_admin(current_user: User = Depends(get_current_user)):
    """Verificar que el usuario sea administrador"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos de administrador"
        )
    return current_user


@router.post("/", response_model=RequestResponse, status_code=status.HTTP_201_CREATED)
def create_request(
    request_data: RequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Crear nueva solicitud al administrador (todos los usuarios)
    """
    request_repo = RequestRepository(db)
    new_request = request_repo.create(current_user.id, request_data)
    return new_request


@router.get("/my-requests", response_model=List[RequestResponse])
def get_my_requests(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener mis solicitudes (usuario autenticado)
    """
    request_repo = RequestRepository(db)
    requests = request_repo.get_by_user(current_user.id, skip=skip, limit=limit)
    return requests


@router.get("/all", response_model=List[RequestWithUserResponse])
def get_all_requests(
    skip: int = 0,
    limit: int = 100,
    status_filter: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(verify_admin)
):
    """
    Obtener todas las solicitudes con información del usuario (solo administradores)
    Puede filtrar por estado: ?status_filter=pendiente
    """
    request_repo = RequestRepository(db)

    if status_filter:
        try:
            request_status = RequestStatus(status_filter.lower())
            requests = request_repo.get_by_status(request_status, skip=skip, limit=limit)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Estado inválido. Estados válidos: pendiente, en_revision, aprobada, rechazada"
            )
    else:
        requests = request_repo.get_all(skip=skip, limit=limit)

    # Mapear a RequestWithUserResponse
    response_data = []
    for req in requests:
        response_data.append({
            **req.__dict__,
            "user_email": req.user.email,
            "user_name": req.user.full_name or req.user.username,
            "user_role": req.user.role.value
        })

    return response_data


@router.get("/{request_id}", response_model=RequestResponse)
def get_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener solicitud por ID
    Los usuarios solo pueden ver sus propias solicitudes
    Los admins pueden ver todas
    """
    request_repo = RequestRepository(db)
    request_obj = request_repo.get_by_id(request_id)

    if not request_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Solicitud no encontrada"
        )

    # Verificar permisos: admin o propietario de la solicitud
    if current_user.role != UserRole.ADMIN and request_obj.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para ver esta solicitud"
        )

    return request_obj


@router.put("/{request_id}", response_model=RequestResponse)
def update_request(
    request_id: int,
    request_data: RequestUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(verify_admin)
):
    """
    Actualizar solicitud - responder o cambiar estado (solo administradores)
    """
    request_repo = RequestRepository(db)

    updated_request = request_repo.update(request_id, request_data)

    if not updated_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Solicitud no encontrada"
        )

    return updated_request


@router.delete("/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(verify_admin)
):
    """
    Eliminar solicitud (solo administradores)
    """
    request_repo = RequestRepository(db)

    success = request_repo.delete(request_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Solicitud no encontrada"
        )

    return None
