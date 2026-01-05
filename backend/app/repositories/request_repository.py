from sqlalchemy.orm import Session, joinedload
from typing import Optional, List
from datetime import datetime
from app.models.request import Request, RequestStatus
from app.schemas.request import RequestCreate, RequestUpdate


class RequestRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, request_id: int) -> Optional[Request]:
        """Obtener solicitud por ID"""
        return self.db.query(Request).filter(Request.id == request_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Request]:
        """Obtener todas las solicitudes con información del usuario"""
        return (
            self.db.query(Request)
            .options(joinedload(Request.user))
            .order_by(Request.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Request]:
        """Obtener solicitudes de un usuario"""
        return (
            self.db.query(Request)
            .filter(Request.user_id == user_id)
            .order_by(Request.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_status(self, status: RequestStatus, skip: int = 0, limit: int = 100) -> List[Request]:
        """Obtener solicitudes por estado con información del usuario"""
        return (
            self.db.query(Request)
            .options(joinedload(Request.user))
            .filter(Request.status == status)
            .order_by(Request.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create(self, user_id: int, request_data: RequestCreate) -> Request:
        """Crear nueva solicitud"""
        db_request = Request(
            user_id=user_id,
            request_type=request_data.request_type,
            subject=request_data.subject,
            description=request_data.description,
        )
        self.db.add(db_request)
        self.db.commit()
        self.db.refresh(db_request)
        return db_request

    def update(self, request_id: int, request_data: RequestUpdate) -> Optional[Request]:
        """Actualizar solicitud (solo admin)"""
        db_request = self.get_by_id(request_id)
        if not db_request:
            return None

        update_data = request_data.model_dump(exclude_unset=True)

        # Si se está respondiendo, marcar fecha de respuesta
        if "admin_response" in update_data and update_data["admin_response"]:
            update_data["responded_at"] = datetime.utcnow()

        for field, value in update_data.items():
            setattr(db_request, field, value)

        self.db.commit()
        self.db.refresh(db_request)
        return db_request

    def delete(self, request_id: int) -> bool:
        """Eliminar solicitud"""
        db_request = self.get_by_id(request_id)
        if not db_request:
            return False

        self.db.delete(db_request)
        self.db.commit()
        return True
