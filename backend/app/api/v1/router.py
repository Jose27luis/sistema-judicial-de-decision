from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    users,
    requests,
    family_cases,
    psychological_evaluations,
    documents,
    reports,
    assistant_help
)

api_router = APIRouter()

# Incluir routers de endpoints
api_router.include_router(auth.router, prefix="/auth", tags=["Autenticación"])
api_router.include_router(users.router, prefix="/users", tags=["Usuarios"])
api_router.include_router(requests.router, prefix="/requests", tags=["Solicitudes"])
api_router.include_router(family_cases.router, prefix="/family-cases", tags=["Casos de Familia"])
api_router.include_router(psychological_evaluations.router, prefix="/psychological-evaluations", tags=["Evaluaciones Psicológicas"])
api_router.include_router(documents.router, prefix="/documents", tags=["Documentos"])
api_router.include_router(reports.router, prefix="/reports", tags=["Informes y Reportes"])
api_router.include_router(assistant_help.router, prefix="/help", tags=["Ayuda y Documentación"])
