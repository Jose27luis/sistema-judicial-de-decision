from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.document import DocumentType


class DocumentBase(BaseModel):
    case_id: int
    document_type: DocumentType
    title: str
    description: Optional[str] = None


class DocumentCreate(DocumentBase):
    file_path: str
    file_name: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None


class DocumentResponse(BaseModel):
    id: int
    case_id: int
    uploaded_by: int
    document_type: DocumentType
    title: str
    description: Optional[str] = None
    file_path: str
    file_name: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    upload_date: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DocumentWithUploaderResponse(DocumentResponse):
    uploader_name: str
    uploader_email: str

    class Config:
        from_attributes = True
