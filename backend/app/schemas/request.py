from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.request import RequestStatus, RequestType


# Schema base
class RequestBase(BaseModel):
    request_type: RequestType
    subject: str
    description: str


# Schema para crear solicitud
class RequestCreate(RequestBase):
    pass


# Schema para actualizar solicitud (solo admin)
class RequestUpdate(BaseModel):
    status: Optional[RequestStatus] = None
    admin_response: Optional[str] = None


# Schema de respuesta
class RequestResponse(RequestBase):
    id: int
    user_id: int
    status: RequestStatus
    admin_response: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    responded_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Schema de respuesta con información del usuario
class RequestWithUserResponse(RequestResponse):
    user_email: str
    user_name: str
    user_role: str

    class Config:
        from_attributes = True
