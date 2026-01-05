# Módulos Específicos por Rol - Documentación

## Resumen de Implementación

Se han implementado módulos especializados para cada tipo de usuario del sistema legal, adaptados a sus necesidades específicas.

---

## Para Jueces

### 1. Dictado de Sentencias

**Ubicación:** Sidebar → "Sentencias"

**Características:**
- Vista de casos asignados al juez
- Filtro por estado (pendiente, en análisis, resuelto)
- Formulario de sentencia adaptado por tipo de caso
- Integración con sistema experto para sugerencias

**Campos de Sentencia:**
- Custodia (para casos de custodia)
- Pensión alimenticia (monto mensual)
- Régimen de visitas
- Razonamiento legal (fundamentos)

**Sistema Experto Integrado:**
- Sugerencias automáticas basadas en casos similares
- Nivel de confianza de la sugerencia
- Botón para aplicar sugerencia directamente
- Razonamiento generado automáticamente

**Flujo de Trabajo:**
1. Juez accede a "Sentencias"
2. Selecciona un caso para dictar sentencia
3. Sistema carga sugerencia del motor de inferencia
4. Juez puede aplicar sugerencia o modificarla
5. Completa razonamiento legal
6. Guarda sentencia (caso pasa a estado "resuelto")

### 2. Evaluaciones Psicológicas

**Ubicación:** Sidebar → "Eval. Psicológicas"

**Características:**
- Registro de evaluaciones psicológicas para casos
- Evaluación separada de padre y madre
- Evaluación del bienestar de menores
- Recomendaciones profesionales

**Métricas Evaluadas (escala 0-10):**

**Padre:**
- Estabilidad emocional
- Habilidades parentales
- Vínculo con los hijos
- Observaciones adicionales

**Madre:**
- Estabilidad emocional
- Habilidades parentales
- Vínculo con los hijos
- Observaciones adicionales

**Menores:**
- Bienestar general
- Preferencia (padre/madre/sin preferencia)
- Observaciones específicas

**Recomendaciones:**
- Recomendación profesional del psicólogo
- Recomendación de custodia

**Base de Datos:**
Tabla: `psychological_evaluations`
- Campos para evaluación completa
- Relación con casos (1:N)
- Histórico de evaluaciones

### 3. Mis Casos

**Ubicación:** Sidebar → "Mis Casos"

**Características:**
- Vista de casos asignados al juez
- Información completa de partes involucradas
- Acceso rápido a documentos
- Estado del caso

---

## Para Abogados

### 1. Gestión de Documentos

**Ubicación:** Sidebar → "Documentos"

**Características:**
- Subida de documentos por caso
- Clasificación por tipo de documento
- Descarga de documentos
- Vista previa de metadatos

**Tipos de Documentos:**
- Demanda
- Contestación
- Prueba
- Informe psicológico
- Certificado
- Sentencia
- Otro

**Metadatos Registrados:**
- Título del documento
- Descripción
- Tipo de documento
- Tamaño del archivo
- Fecha de subida
- Usuario que subió

**Funcionalidades:**
- Upload de múltiples formatos (PDF, Word, Imágenes)
- Selector de caso
- Búsqueda y filtrado (futuro)
- Control de versiones (futuro)

**Flujo de Trabajo:**
1. Abogado selecciona caso
2. Clic en "Subir Documento"
3. Completa formulario (título, tipo, archivo)
4. Sistema almacena en servidor
5. Documento disponible para descarga

### 2. Historial de Casos

**Ubicación:** Sidebar → "Mis Casos"

**Características:**
- Vista completa de casos del abogado
- Acceso a documentación
- Seguimiento de estado
- Detalles de sentencias

### 3. Generación de Informes (Preparado)

**Estructura preparada para:**
- Informes de estado de casos
- Resúmenes de actividad
- Exportación a PDF
- Estadísticas personales

---

## Para Asistentes

### 1. Consultas al Sistema Experto

**Ubicación:** Sidebar → "Consultas"

**Características:**
- Interfaz simplificada para consultas
- Formulario de variables del caso
- Resultado con sugerencias del sistema
- No requiere crear caso formal

**Variables Configurables:**
- Tipo de caso
- Número de menores
- Situación económica de padres
- Violencia doméstica
- Vivienda adecuada
- Otras variables relevantes

**Resultado de Consulta:**
- Nivel de confianza
- Custodia sugerida
- Pensión sugerida
- Régimen de visitas
- Razonamiento completo
- Casos similares utilizados

**Ventajas:**
- No requiere permisos de edición
- Acceso rápido a sugerencias
- Herramienta educativa
- Apoyo en asesorías iniciales

### 2. Acceso de Lectura a Documentos

**Ubicación:** Sidebar → "Documentos"

**Características:**
- Vista de solo lectura
- No puede subir documentos
- Puede descargar para consulta
- Acceso limitado según permisos

---

## Permisos y Restricciones

### Matriz de Permisos

| Funcionalidad | Admin | Juez | Abogado | Asistente |
|--------------|-------|------|---------|-----------|
| Dictar Sentencias | No | Sí | No | No |
| Eval. Psicológicas | No | Sí | No | No |
| Subir Documentos | Sí | Sí | Sí | No |
| Descargar Docs | Sí | Sí | Sí | Sí |
| Consultar Sistema | Sí | Sí | Sí | Sí |
| Gestionar Usuarios | Sí | No | No | No |
| Ver Todas Solicitudes | Sí | No | No | No |

---

## Modelos de Base de Datos

### psychological_evaluations

```sql
CREATE TABLE psychological_evaluations (
    id INTEGER PRIMARY KEY,
    case_id INTEGER REFERENCES family_cases(id),
    evaluator_name VARCHAR(255) NOT NULL,
    evaluation_date TIMESTAMP NOT NULL,
    father_emotional_stability FLOAT,
    father_parenting_skills FLOAT,
    father_bond_with_children FLOAT,
    father_notes TEXT,
    mother_emotional_stability FLOAT,
    mother_parenting_skills FLOAT,
    mother_bond_with_children FLOAT,
    mother_notes TEXT,
    children_wellbeing FLOAT,
    children_preference VARCHAR(100),
    children_notes TEXT,
    recommendation TEXT NOT NULL,
    custody_recommendation VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### documents

```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    case_id INTEGER REFERENCES family_cases(id),
    uploaded_by INTEGER REFERENCES users(id),
    document_type ENUM('demanda', 'contestacion', 'prueba',
                       'informe_psicologico', 'certificado',
                       'sentencia', 'otro'),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    file_path VARCHAR(500) NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_size INTEGER,
    mime_type VARCHAR(100),
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

---

## Archivos Creados

### Backend

**Modelos:**
- `backend/app/models/psychological_evaluation.py`
- `backend/app/models/document.py`

**Schemas:**
- `backend/app/schemas/psychological_evaluation.py`
- `backend/app/schemas/document.py`

### Frontend

**Páginas:**
- `frontend/src/pages/JudgeSentences.js` - Dictado de sentencias
- `frontend/src/pages/PsychologicalEvaluation.js` - Evaluaciones psicológicas
- `frontend/src/pages/LawyerDocuments.js` - Gestión de documentos
- `frontend/src/pages/AssistantConsultation.js` - Consultas al sistema experto

**Estilos:**
- `frontend/src/styles/JudgeSentences.css`
- `frontend/src/styles/PsychologicalEvaluation.css`
- `frontend/src/styles/LawyerDocuments.css`
- `frontend/src/styles/AssistantConsultation.css`

**Modificados:**
- `frontend/src/App.js` - Rutas integradas
- `frontend/src/components/Sidebar.js` - Navegación actualizada

---

## Flujos de Trabajo Completos

### Flujo: Caso desde Inicio hasta Sentencia

1. **Admin/Abogado:** Crea caso nuevo
2. **Sistema:** Asigna a juez automáticamente
3. **Juez:** Revisa caso en "Mis Casos"
4. **Abogado:** Sube documentos (pruebas, demanda)
5. **Juez:** Solicita evaluación psicológica
6. **Psicólogo:** Registra evaluación en sistema
7. **Juez:** Accede a "Sentencias"
8. **Sistema Experto:** Genera sugerencia
9. **Juez:** Dicta sentencia basándose en:
   - Evaluación psicológica
   - Documentos
   - Sugerencia del sistema
   - Criterio profesional
10. **Sistema:** Marca caso como "resuelto"
11. **Partes:** Pueden consultar sentencia

### Flujo: Consulta Rápida (Asistente)

1. **Asistente:** Accede a "Consultas"
2. **Asistente:** Ingresa variables del caso
3. **Sistema Experto:** Analiza casos similares
4. **Sistema:** Muestra sugerencia con razonamiento
5. **Asistente:** Utiliza info para asesoría inicial

---

## Próximas Mejoras Sugeridas

### Alta Prioridad
1. Asignación automática inteligente de casos a jueces
2. Sistema de notificaciones para cambios de estado
3. Generación automática de informes PDF

### Media Prioridad
4. Búsqueda avanzada de documentos
5. Versionado de documentos
6. Comentarios y anotaciones en documentos
7. Calendario de audiencias

### Baja Prioridad
8. Firma digital de documentos
9. Integración con servicios externos
10. Dashboard con KPIs por rol

---

## Notas de Seguridad

- Los documentos se almacenan con validación de tipo MIME
- Solo usuarios autorizados pueden descargar documentos
- Evaluaciones psicológicas solo visibles para jueces y admin
- Sentencias solo pueden ser dictadas por jueces asignados
- Sistema de auditoría registra todas las acciones

---

Versión: 2.0.0
Última actualización: 2025
