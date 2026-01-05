from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.connection import get_db
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.repositories.user_repository import UserRepository
from app.api.deps import get_current_user
from app.models.user import User, UserRole

router = APIRouter()


def verify_admin(current_user: User = Depends(get_current_user)):
    """Verificar que el usuario sea administrador"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos de administrador"
        )
    return current_user


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(verify_admin)
):
    """
    Crear nuevo usuario (solo administradores)
    Los administradores pueden crear usuarios con cualquier rol: admin, juez, abogado, asistente
    """
    user_repo = UserRepository(db)

    # Verificar si el email ya existe
    if user_repo.get_by_email(user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )

    # Verificar si el username ya existe
    if user_repo.get_by_username(user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El username ya está registrado"
        )

    # Validar que el rol sea válido
    valid_roles = [UserRole.ADMIN, UserRole.JUEZ, UserRole.ABOGADO, UserRole.ASISTENTE]
    if user_data.role not in valid_roles:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Rol inválido. Roles permitidos: {', '.join([r.value for r in valid_roles])}"
        )

    # Crear usuario
    new_user = user_repo.create(user_data)
    return new_user


@router.get("/", response_model=List[UserResponse])
def get_all_users(
    skip: int = 0,
    limit: int = 100,
    role: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(verify_admin)
):
    """
    Obtener todos los usuarios (solo administradores)
    Puede filtrar por rol: ?role=juez, ?role=abogado, ?role=asistente, ?role=admin
    """
    user_repo = UserRepository(db)

    # Si se especifica un rol, filtrar por ese rol
    if role:
        try:
            user_role = UserRole(role.lower())
            users = user_repo.get_by_role(user_role, skip=skip, limit=limit)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Rol inválido. Roles válidos: admin, juez, abogado, asistente"
            )
    else:
        users = user_repo.get_all(skip=skip, limit=limit)

    return users


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(verify_admin)
):
    """
    Obtener usuario por ID (solo administradores)
    """
    user_repo = UserRepository(db)
    user = user_repo.get_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    return user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(verify_admin)
):
    """
    Actualizar usuario (solo administradores)
    """
    user_repo = UserRepository(db)

    updated_user = user_repo.update(user_id, user_data)

    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    return updated_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(verify_admin)
):
    """
    Eliminar usuario (solo administradores)
    """
    user_repo = UserRepository(db)

    success = user_repo.delete(user_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    return None
