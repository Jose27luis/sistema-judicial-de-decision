from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
from datetime import datetime
import mimetypes

from app.database.connection import get_db
from app.models.user import User
from app.models.document import Document, DocumentType
from app.models.family_case import FamilyCase
from app.schemas.document import (
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
    DocumentWithUploaderResponse
)
from app.api.deps import get_current_user
from app.core.config import settings

router = APIRouter()

# Directorio para almacenar documentos
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "../../../../../uploads/documents")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/", response_model=List[DocumentResponse])
def get_all_documents(
    skip: int = 0,
    limit: int = 100,
    case_id: Optional[int] = None,
    document_type: Optional[DocumentType] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener todos los documentos
    Asistentes solo pueden listar documentos (sin descargar)
    """
    query = db.query(Document)

    if case_id:
        query = query.filter(Document.case_id == case_id)

    if document_type:
        query = query.filter(Document.document_type == document_type)

    # Si es juez, solo ver documentos de sus casos
    if current_user.role == "juez":
        query = query.join(FamilyCase).filter(
            (FamilyCase.judge_id == current_user.id) |
            (FamilyCase.is_historical == True)
        )

    documents = query.offset(skip).limit(limit).all()
    return documents


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener información de un documento específico por ID
    """
    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado"
        )

    # Verificar permisos
    case = db.query(FamilyCase).filter(FamilyCase.id == document.case_id).first()
    if current_user.role == "juez" and case.judge_id != current_user.id and not case.is_historical:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para ver este documento"
        )

    return document


@router.get("/case/{case_id}", response_model=List[DocumentResponse])
def get_documents_by_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener todos los documentos de un caso específico
    """
    # Verificar que el caso existe
    case = db.query(FamilyCase).filter(FamilyCase.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso no encontrado"
        )

    # Verificar permisos
    if current_user.role == "juez" and case.judge_id != current_user.id and not case.is_historical:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para ver los documentos de este caso"
        )

    documents = db.query(Document).filter(Document.case_id == case_id).all()
    return documents


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    case_id: int,
    document_type: DocumentType,
    title: str,
    description: Optional[str] = None,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Subir un nuevo documento
    Solo abogados y admin pueden subir documentos
    Asistentes NO pueden subir documentos
    """
    if current_user.role not in ["abogado", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para subir documentos. Solo abogados y administradores."
        )

    # Verificar que el caso existe
    case = db.query(FamilyCase).filter(FamilyCase.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso no encontrado"
        )

    # Crear directorio para el caso si no existe
    case_dir = os.path.join(UPLOAD_DIR, f"case_{case_id}")
    os.makedirs(case_dir, exist_ok=True)

    # Generar nombre único para el archivo
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(case_dir, unique_filename)

    # Guardar archivo
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al guardar el archivo: {str(e)}"
        )

    # Obtener información del archivo
    file_size = os.path.getsize(file_path)
    mime_type = mimetypes.guess_type(file.filename)[0] or "application/octet-stream"

    # Crear registro en la base de datos
    new_document = Document(
        case_id=case_id,
        uploaded_by=current_user.id,
        document_type=document_type,
        title=title,
        description=description,
        file_path=file_path,
        file_name=file.filename,
        file_size=file_size,
        mime_type=mime_type
    )

    db.add(new_document)
    db.commit()
    db.refresh(new_document)

    return new_document


@router.get("/{document_id}/download")
async def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Descargar un documento
    Asistentes NO pueden descargar documentos (solo lectura de metadatos)
    """
    if current_user.role == "asistente":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Los asistentes no tienen permisos para descargar documentos. Solo pueden ver la lista."
        )

    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado"
        )

    # Verificar permisos
    case = db.query(FamilyCase).filter(FamilyCase.id == document.case_id).first()
    if current_user.role == "juez" and case.judge_id != current_user.id and not case.is_historical:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para descargar este documento"
        )

    # Verificar que el archivo existe
    if not os.path.exists(document.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El archivo físico no se encuentra en el servidor"
        )

    return FileResponse(
        path=document.file_path,
        filename=document.file_name,
        media_type=document.mime_type or "application/octet-stream"
    )


@router.put("/{document_id}", response_model=DocumentResponse)
def update_document(
    document_id: int,
    document_update: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Actualizar metadatos de un documento
    Solo el que lo subió o admin puede actualizar
    """
    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado"
        )

    # Verificar permisos
    if current_user.role != "admin" and document.uploaded_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para actualizar este documento"
        )

    # Actualizar campos
    update_data = document_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(document, field, value)

    db.commit()
    db.refresh(document)

    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Eliminar un documento
    Solo admin puede eliminar documentos
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo administradores pueden eliminar documentos"
        )

    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Documento no encontrado"
        )

    # Eliminar archivo físico
    try:
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
    except Exception as e:
        print(f"Error al eliminar archivo físico: {str(e)}")

    # Eliminar registro de la base de datos
    db.delete(document)
    db.commit()

    return None
