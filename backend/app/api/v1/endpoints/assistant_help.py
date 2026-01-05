from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from app.database.connection import get_db
from app.models.user import User
from app.models.family_case import FamilyCaseType, CaseStatus, CustodyVerdict
from app.api.deps import get_current_user

router = APIRouter()


class HelpTopic(BaseModel):
    """Tema de ayuda"""
    id: str
    title: str
    description: str
    content: str
    category: str
    keywords: List[str]


class HelpSearchRequest(BaseModel):
    """Request para búsqueda de ayuda"""
    query: str


class DocumentationTemplate(BaseModel):
    """Template de documentación"""
    id: str
    name: str
    description: str
    template: str
    variables: List[str]


# Base de conocimiento de ayuda
HELP_DATABASE = {
    "case_types": HelpTopic(
        id="case_types",
        title="Tipos de Casos",
        description="Información sobre los diferentes tipos de casos familiares",
        content="""
        El sistema maneja los siguientes tipos de casos:

        1. DIVORCIO: Disolución del vínculo matrimonial
        2. CUSTODIA: Determinación de custodia de menores
        3. PENSIÓN ALIMENTICIA: Determinación de monto de pensión
        4. RÉGIMEN DE VISITAS: Establecimiento de régimen de visitas
        5. VIOLENCIA DOMÉSTICA: Casos de violencia familiar
        6. ADOPCIÓN: Procesos de adopción
        7. RECONOCIMIENTO DE PATERNIDAD: Reconocimiento legal de paternidad
        """,
        category="Casos",
        keywords=["tipo", "caso", "divorcio", "custodia", "pensión", "visitas", "adopción"]
    ),
    "case_status": HelpTopic(
        id="case_status",
        title="Estados de Casos",
        description="Información sobre los estados de los casos",
        content="""
        Los casos pueden tener los siguientes estados:

        1. PENDIENTE: Caso recién creado, sin juez asignado
        2. EN ANÁLISIS: Caso asignado a un juez, en proceso de análisis
        3. RESUELTO: Caso con sentencia emitida
        4. ARCHIVADO: Caso archivado (inactivo)

        Para cambiar el estado de un caso, debe realizarse una acción correspondiente
        (asignar juez, emitir sentencia, etc.)
        """,
        category="Casos",
        keywords=["estado", "pendiente", "análisis", "resuelto", "archivado"]
    ),
    "custody_types": HelpTopic(
        id="custody_types",
        title="Tipos de Custodia",
        description="Información sobre los tipos de custodia",
        content="""
        Los tipos de custodia que puede otorgar el sistema son:

        1. MADRE: Custodia otorgada a la madre
        2. PADRE: Custodia otorgada al padre
        3. COMPARTIDA: Custodia compartida entre ambos padres
        4. TERCERO: Custodia otorgada a un tercero (familiar, tutor, etc.)

        La decisión de custodia se basa en el interés superior del menor,
        considerando factores como estabilidad emocional, económica,
        y el vínculo con los menores.
        """,
        category="Custodia",
        keywords=["custodia", "madre", "padre", "compartida", "menor"]
    ),
    "expert_system": HelpTopic(
        id="expert_system",
        title="Sistema Experto",
        description="Cómo funciona el sistema experto de inferencia",
        content="""
        El sistema experto utiliza Razonamiento Basado en Casos (CBR) para:

        1. Encontrar casos históricos similares
        2. Sugerir sentencias basadas en precedentes
        3. Calcular confianza de las sugerencias

        El sistema analiza variables como:
        - Número de menores
        - Situación económica de los padres
        - Estabilidad emocional
        - Antecedentes de violencia
        - Disponibilidad de tiempo
        - Vivienda adecuada
        - Apoyo familiar

        Para usar el sistema experto, vaya a "Analizar Caso" en el menú.
        """,
        category="Sistema Experto",
        keywords=["experto", "inferencia", "análisis", "sugerencia", "casos similares", "CBR"]
    ),
    "documents": HelpTopic(
        id="documents",
        title="Gestión de Documentos",
        description="Cómo gestionar documentos en el sistema",
        content="""
        El sistema permite gestionar diferentes tipos de documentos:

        - Demanda
        - Contestación
        - Prueba
        - Informe Psicológico
        - Certificado
        - Sentencia
        - Otro

        PERMISOS:
        - Abogados: Pueden subir y descargar documentos
        - Jueces: Pueden subir y descargar documentos de sus casos
        - Asistentes: Solo pueden VER la lista de documentos (no descargar)
        - Admin: Acceso completo

        Para subir un documento, vaya al caso y seleccione "Subir Documento".
        """,
        category="Documentos",
        keywords=["documento", "subir", "descargar", "archivo", "pdf", "prueba"]
    ),
    "psychological_eval": HelpTopic(
        id="psychological_eval",
        title="Evaluaciones Psicológicas",
        description="Información sobre evaluaciones psicológicas",
        content="""
        Las evaluaciones psicológicas son informes profesionales que evalúan:

        PARA CADA PADRE:
        - Estabilidad emocional (0-10)
        - Habilidades parentales (0-10)
        - Vínculo con los menores (0-10)
        - Notas adicionales

        PARA LOS MENORES:
        - Bienestar general (0-10)
        - Preferencia (padre/madre/sin preferencia)
        - Notas adicionales

        RECOMENDACIONES:
        - Recomendación general del psicólogo
        - Custodia recomendada (madre/padre/compartida)

        Las evaluaciones pueden ser creadas por abogados, jueces o admin.
        """,
        category="Evaluaciones",
        keywords=["evaluación", "psicológica", "psicólogo", "menor", "padre", "madre"]
    ),
    "reports": HelpTopic(
        id="reports",
        title="Generación de Informes",
        description="Cómo generar informes PDF",
        content="""
        El sistema puede generar informes PDF en los siguientes formatos:

        1. INFORME DE CASO INDIVIDUAL:
           - Información general del caso
           - Variables del caso
           - Evaluaciones psicológicas
           - Documentos adjuntos
           - Sentencia (si existe)

        2. INFORME DE ESTADÍSTICAS:
           - Resumen general del sistema
           - Casos por tipo
           - Custodia otorgada
           - Promedios de resolución y pensión

        3. INFORME DE MIS CASOS:
           - Lista de casos asignados (jueces)
           - Lista de todos los casos (abogados)

        Para generar un informe, vaya a la sección de informes en el menú.
        """,
        category="Informes",
        keywords=["informe", "reporte", "pdf", "estadísticas", "descargar"]
    ),
    "assistant_role": HelpTopic(
        id="assistant_role",
        title="Rol de Asistente",
        description="Qué puede hacer un asistente en el sistema",
        content="""
        Como ASISTENTE, puedes:

        ✅ PERMITIDO:
        - Ver lista de casos
        - Ver detalles de casos
        - Ver lista de documentos (metadatos)
        - Consultar el sistema experto
        - Buscar casos similares
        - Ver evaluaciones psicológicas
        - Acceder a esta ayuda

        ❌ NO PERMITIDO:
        - Crear o modificar casos
        - Subir documentos
        - Descargar archivos
        - Crear evaluaciones psicológicas
        - Emitir sentencias
        - Asignar jueces
        - Generar informes PDF

        Tu rol es de consulta y apoyo, sin capacidad de modificación.
        """,
        category="Permisos",
        keywords=["asistente", "permisos", "rol", "acceso", "permitido"]
    ),
    "search_cases": HelpTopic(
        id="search_cases",
        title="Búsqueda de Casos",
        description="Cómo buscar y filtrar casos",
        content="""
        Para buscar casos puedes usar los siguientes filtros:

        1. Por TIPO DE CASO:
           - Divorcio, Custodia, Pensión, etc.

        2. Por ESTADO:
           - Pendiente, En Análisis, Resuelto, Archivado

        3. Por HISTÓRICO:
           - Casos históricos (para entrenamiento)
           - Casos actuales

        4. BÚSQUEDA DE TEXTO:
           - Por número de caso
           - Por nombre de demandante
           - Por nombre de demandado

        PARA JUECES: Solo verás tus casos asignados y casos históricos.
        PARA OTROS ROLES: Verás todos los casos del sistema.
        """,
        category="Búsqueda",
        keywords=["buscar", "filtrar", "casos", "encontrar", "search"]
    )
}


@router.get("/topics", response_model=List[HelpTopic])
def get_help_topics(
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """
    Obtener todos los temas de ayuda disponibles
    """
    topics = list(HELP_DATABASE.values())

    if category:
        topics = [t for t in topics if t.category.lower() == category.lower()]

    return topics


@router.get("/topics/{topic_id}", response_model=HelpTopic)
def get_help_topic(
    topic_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Obtener un tema de ayuda específico
    """
    if topic_id not in HELP_DATABASE:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tema de ayuda no encontrado"
        )

    return HELP_DATABASE[topic_id]


@router.post("/search", response_model=List[HelpTopic])
def search_help(
    request: HelpSearchRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Buscar en la base de conocimiento
    """
    query = request.query.lower()
    results = []

    for topic in HELP_DATABASE.values():
        # Buscar en título, descripción, contenido y keywords
        if (query in topic.title.lower() or
            query in topic.description.lower() or
            query in topic.content.lower() or
            any(query in keyword.lower() for keyword in topic.keywords)):
            results.append(topic)

    return results


@router.get("/categories")
def get_help_categories(
    current_user: User = Depends(get_current_user)
):
    """
    Obtener todas las categorías de ayuda disponibles
    """
    categories = set()
    for topic in HELP_DATABASE.values():
        categories.add(topic.category)

    return {"categories": sorted(list(categories))}


@router.get("/templates", response_model=List[DocumentationTemplate])
def get_documentation_templates(
    current_user: User = Depends(get_current_user)
):
    """
    Obtener plantillas de documentación
    Para ayudar a los asistentes a crear documentos consistentes
    """
    if current_user.role not in ["asistente", "abogado", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para acceder a las plantillas"
        )

    templates = [
        DocumentationTemplate(
            id="case_summary",
            name="Resumen de Caso",
            description="Plantilla para crear resumen de caso",
            template="""
RESUMEN DE CASO N° {{case_number}}

Tipo: {{case_type}}
Demandante: {{plaintiff_name}}
Demandado: {{defendant_name}}
Fecha de Presentación: {{filing_date}}

DESCRIPCIÓN:
{{description}}

VARIABLES CLAVE:
- Número de menores: {{num_menores}}
- Situación económica padre: {{situacion_economica_padre}}
- Situación económica madre: {{situacion_economica_madre}}
- Antecedentes de violencia: {{antecedentes_violencia}}

ESTADO ACTUAL: {{status}}
            """,
            variables=["case_number", "case_type", "plaintiff_name", "defendant_name",
                      "filing_date", "description", "num_menores", "situacion_economica_padre",
                      "situacion_economica_madre", "antecedentes_violencia", "status"]
        ),
        DocumentationTemplate(
            id="eval_notes",
            name="Notas de Evaluación",
            description="Plantilla para notas de evaluación psicológica",
            template="""
NOTAS DE EVALUACIÓN PSICOLÓGICA
Caso N° {{case_number}}
Evaluador: {{evaluator_name}}
Fecha: {{evaluation_date}}

EVALUACIÓN DEL PADRE:
- Estabilidad Emocional: {{father_emotional_stability}}/10
- Habilidades Parentales: {{father_parenting_skills}}/10
- Vínculo con Menores: {{father_bond_with_children}}/10
Notas: {{father_notes}}

EVALUACIÓN DE LA MADRE:
- Estabilidad Emocional: {{mother_emotional_stability}}/10
- Habilidades Parentales: {{mother_parenting_skills}}/10
- Vínculo con Menores: {{mother_bond_with_children}}/10
Notas: {{mother_notes}}

EVALUACIÓN DE LOS MENORES:
- Bienestar General: {{children_wellbeing}}/10
- Preferencia: {{children_preference}}
Notas: {{children_notes}}

RECOMENDACIÓN:
{{recommendation}}

CUSTODIA RECOMENDADA: {{custody_recommendation}}
            """,
            variables=["case_number", "evaluator_name", "evaluation_date",
                      "father_emotional_stability", "father_parenting_skills", "father_bond_with_children",
                      "father_notes", "mother_emotional_stability", "mother_parenting_skills",
                      "mother_bond_with_children", "mother_notes", "children_wellbeing",
                      "children_preference", "children_notes", "recommendation", "custody_recommendation"]
        ),
        DocumentationTemplate(
            id="verdict_summary",
            name="Resumen de Sentencia",
            description="Plantilla para resumen de sentencia",
            template="""
RESUMEN DE SENTENCIA
Caso N° {{case_number}}
Fecha de Resolución: {{resolution_date}}
Juez: {{judge_name}}

CUSTODIA OTORGADA: {{verdict_custody}}
PENSIÓN ALIMENTICIA: ${{verdict_alimony}} mensuales
RÉGIMEN DE VISITAS: {{verdict_visitation}}

RAZONAMIENTO:
{{verdict_reasoning}}

NIVEL DE CONFIANZA: {{verdict_confidence}}%
            """,
            variables=["case_number", "resolution_date", "judge_name", "verdict_custody",
                      "verdict_alimony", "verdict_visitation", "verdict_reasoning", "verdict_confidence"]
        )
    ]

    return templates


@router.get("/quick-guide")
def get_quick_guide(
    current_user: User = Depends(get_current_user)
):
    """
    Obtener guía rápida basada en el rol del usuario
    """
    guides = {
        "asistente": {
            "title": "Guía Rápida para Asistentes",
            "welcome": "Como asistente, tu rol es de consulta y apoyo al equipo legal.",
            "key_functions": [
                "Ver lista de casos y sus detalles",
                "Consultar el sistema experto para casos similares",
                "Ver metadatos de documentos (no descargar)",
                "Acceder a evaluaciones psicológicas",
                "Usar plantillas de documentación"
            ],
            "restrictions": [
                "No puedes crear o modificar casos",
                "No puedes subir o descargar archivos",
                "No puedes generar informes PDF",
                "No puedes emitir sentencias"
            ],
            "tips": [
                "Usa el sistema experto para ayudar en la investigación de casos",
                "Busca casos similares para entender precedentes",
                "Utiliza las plantillas para documentar información"
            ]
        },
        "abogado": {
            "title": "Guía Rápida para Abogados",
            "welcome": "Como abogado, tienes acceso completo al sistema para gestionar casos.",
            "key_functions": [
                "Crear y modificar casos",
                "Subir y descargar documentos",
                "Crear evaluaciones psicológicas",
                "Generar informes PDF",
                "Consultar el sistema experto",
                "Ver estadísticas del sistema"
            ],
            "workflow": [
                "1. Crear nuevo caso con toda la información",
                "2. Subir documentos relacionados",
                "3. Solicitar/registrar evaluaciones psicológicas",
                "4. Esperar asignación de juez",
                "5. Generar informes cuando sea necesario"
            ]
        },
        "juez": {
            "title": "Guía Rápida para Jueces",
            "welcome": "Como juez, eres responsable de analizar y emitir sentencias.",
            "key_functions": [
                "Ver casos asignados",
                "Consultar el sistema experto para sugerencias",
                "Revisar evaluaciones psicológicas",
                "Emitir sentencias",
                "Generar informes de casos",
                "Crear evaluaciones psicológicas"
            ],
            "workflow": [
                "1. Revisar caso asignado",
                "2. Analizar variables y documentos",
                "3. Consultar sistema experto para precedentes",
                "4. Revisar evaluaciones psicológicas",
                "5. Emitir sentencia fundamentada"
            ]
        },
        "admin": {
            "title": "Guía Rápida para Administradores",
            "welcome": "Como administrador, tienes control total del sistema.",
            "key_functions": [
                "Gestionar usuarios del sistema",
                "Asignar jueces a casos (manual y automático)",
                "Ver todas las estadísticas",
                "Eliminar casos, documentos y evaluaciones",
                "Acceso completo a todas las funcionalidades"
            ],
            "admin_tools": [
                "Asignación automática de casos",
                "Asignación en lote",
                "Gestión de usuarios",
                "Limpieza y mantenimiento de datos"
            ]
        }
    }

    role = current_user.role
    if role not in guides:
        role = "asistente"

    return guides[role]
