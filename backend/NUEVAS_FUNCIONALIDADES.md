# Nuevas Funcionalidades Implementadas

## Resumen de Implementación

Se han implementado todas las funcionalidades faltantes para completar el sistema legal:

---

## 1. ✅ Evaluaciones Psicológicas (CRUD Completo)

**Archivo:** `app/api/v1/endpoints/psychological_evaluations.py`

### Endpoints:
- `GET /api/v1/psychological-evaluations/` - Listar todas las evaluaciones
- `GET /api/v1/psychological-evaluations/{evaluation_id}` - Obtener evaluación específica
- `GET /api/v1/psychological-evaluations/case/{case_id}` - Evaluaciones de un caso
- `POST /api/v1/psychological-evaluations/` - Crear evaluación
- `PUT /api/v1/psychological-evaluations/{evaluation_id}` - Actualizar evaluación
- `DELETE /api/v1/psychological-evaluations/{evaluation_id}` - Eliminar evaluación (solo admin)

### Permisos:
- **Jueces y Abogados:** Pueden crear y actualizar evaluaciones de sus casos
- **Admin:** Acceso completo incluyendo eliminación
- **Asistentes:** Solo lectura

---

## 2. ✅ Gestión de Documentos con Upload/Download

**Archivo:** `app/api/v1/endpoints/documents.py`

### Endpoints:
- `GET /api/v1/documents/` - Listar documentos
- `GET /api/v1/documents/{document_id}` - Información de documento
- `GET /api/v1/documents/case/{case_id}` - Documentos de un caso
- `POST /api/v1/documents/upload` - Subir documento (multipart/form-data)
- `GET /api/v1/documents/{document_id}/download` - Descargar documento
- `PUT /api/v1/documents/{document_id}` - Actualizar metadatos
- `DELETE /api/v1/documents/{document_id}` - Eliminar documento (solo admin)

### Permisos:
- **Abogados:** Pueden subir y descargar documentos
- **Jueces:** Pueden subir y descargar documentos de sus casos
- **Asistentes:** ❌ Solo pueden ver la lista (NO descargar)
- **Admin:** Acceso completo

### Almacenamiento:
Los archivos se guardan en: `uploads/documents/case_{case_id}/`

---

## 3. ✅ Asignación Automática de Casos

**Archivo:** `app/api/v1/endpoints/family_cases.py` (actualizado)

### Nuevos Endpoints:

#### Asignación Individual Automática
```
POST /api/v1/family-cases/{case_id}/auto-assign-judge
```
- Asigna automáticamente al juez con **menos casos activos**
- Solo para administradores

#### Asignación en Lote
```
POST /api/v1/family-cases/batch-auto-assign
```
- Asigna **todos los casos pendientes** sin juez
- Distribuye equitativamente usando **round-robin con balance de carga**
- Solo para administradores

### Algoritmo:
1. Cuenta casos activos por juez
2. Selecciona juez con menor carga
3. Asigna caso y actualiza contador
4. Repite para siguiente caso

---

## 4. ✅ Generación de Informes PDF

**Archivos:**
- `app/services/report_generator.py` - Servicio de generación
- `app/api/v1/endpoints/reports.py` - Endpoints

### Endpoints:

#### Informe de Caso Individual
```
GET /api/v1/reports/case/{case_id}/pdf
```
Genera PDF con:
- Información general del caso
- Variables del caso
- Evaluaciones psicológicas
- Lista de documentos
- Sentencia (si existe)

#### Informe de Estadísticas
```
GET /api/v1/reports/statistics/pdf
```
Genera PDF con:
- Resumen general
- Casos por tipo
- Custodia otorgada
- Promedios de resolución y pensión

#### Informe de Mis Casos
```
GET /api/v1/reports/my-cases/pdf
```
- Para Jueces: Sus casos asignados
- Para Abogados: Todos los casos del sistema

### Permisos:
- **Abogados y Jueces:** Pueden generar informes de sus casos
- **Admin:** Puede generar todos los informes
- **Asistentes:** ❌ No pueden generar informes PDF

### Tecnología:
- Librería: **ReportLab**
- Formato: PDF/A4
- Estilo: Profesional con tablas y colores

---

## 5. ✅ Permisos de Solo Lectura para Asistentes

**Implementado en:** `app/api/v1/endpoints/documents.py`

### Restricciones para Asistentes:

#### ✅ PERMITIDO:
- Ver lista de documentos con metadatos
- Ver información de documento específico
- Ver lista de casos
- Ver evaluaciones psicológicas
- Consultar sistema experto

#### ❌ NO PERMITIDO:
- Subir documentos (error 403)
- Descargar archivos (error 403)
- Crear o modificar casos
- Generar informes PDF
- Eliminar contenido

### Mensaje de Error:
```
"Los asistentes no tienen permisos para descargar documentos. Solo pueden ver la lista."
```

---

## 6. ✅ Sistema de Ayuda para Asistentes

**Archivo:** `app/api/v1/endpoints/assistant_help.py`

### Endpoints:

#### Base de Conocimiento
```
GET /api/v1/help/topics - Listar todos los temas
GET /api/v1/help/topics/{topic_id} - Obtener tema específico
POST /api/v1/help/search - Buscar en la ayuda
GET /api/v1/help/categories - Listar categorías
```

#### Temas Disponibles:
1. **Tipos de Casos** - Explicación de cada tipo
2. **Estados de Casos** - Flujo de estados
3. **Tipos de Custodia** - Opciones de custodia
4. **Sistema Experto** - Cómo usar el CBR
5. **Gestión de Documentos** - Subir/descargar
6. **Evaluaciones Psicológicas** - Cómo crear evaluaciones
7. **Generación de Informes** - Tipos de informes
8. **Rol de Asistente** - Permisos y restricciones
9. **Búsqueda de Casos** - Filtros disponibles

#### Plantillas de Documentación
```
GET /api/v1/help/templates
```
Plantillas disponibles:
- Resumen de Caso
- Notas de Evaluación Psicológica
- Resumen de Sentencia

#### Guía Rápida por Rol
```
GET /api/v1/help/quick-guide
```
Devuelve guía personalizada según el rol del usuario.

---

## Instalación de Nuevas Dependencias

```bash
cd backend
pip install -r requirements.txt
```

Nueva dependencia agregada:
- `reportlab==4.0.7` - Para generación de PDFs

---

## Estructura de Directorios Actualizada

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── psychological_evaluations.py ✨ NUEVO
│   │       │   ├── documents.py ✨ NUEVO
│   │       │   ├── reports.py ✨ NUEVO
│   │       │   ├── assistant_help.py ✨ NUEVO
│   │       │   └── family_cases.py (actualizado)
│   │       └── router.py (actualizado)
│   └── services/
│       └── report_generator.py ✨ NUEVO
├── uploads/ ✨ NUEVO
│   └── documents/
│       └── case_{id}/
└── requirements.txt (actualizado)
```

---

## Testing

### Probar Upload de Documentos
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer {token}" \
  -F "case_id=1" \
  -F "document_type=prueba" \
  -F "title=Prueba de concepto" \
  -F "file=@documento.pdf"
```

### Probar Generación de PDF
```bash
curl -X GET "http://localhost:8000/api/v1/reports/case/1/pdf" \
  -H "Authorization: Bearer {token}" \
  --output informe_caso_1.pdf
```

### Probar Asignación Automática
```bash
curl -X POST "http://localhost:8000/api/v1/family-cases/1/auto-assign-judge" \
  -H "Authorization: Bearer {token}"
```

---

## Resumen de Funcionalidades por Rol

### 🔵 Para Jueces:
- ✅ Sentencias - Dictar y gestionar sentencias
- ✅ Evaluación psicológica de casos
- ✅ Asignación automática de casos (por admin)

### 🟢 Para Abogados:
- ✅ Gestión de documentos (upload/download)
- ✅ Historial completo de casos
- ✅ Generación de informes PDF

### 🟡 Para Asistentes:
- ✅ Consultas al sistema experto
- ✅ Acceso de solo lectura a documentos
- ✅ Ayuda en documentación

### 🔴 Para Admin:
- ✅ Todas las funcionalidades
- ✅ Asignación automática (individual y lote)
- ✅ Gestión completa del sistema

---

## Endpoints Completos del Sistema

### Autenticación
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`

### Usuarios
- `GET /api/v1/users/`
- `GET /api/v1/users/me`
- `GET /api/v1/users/{user_id}`
- `PUT /api/v1/users/{user_id}`
- `DELETE /api/v1/users/{user_id}`

### Casos de Familia
- `GET /api/v1/family-cases/`
- `GET /api/v1/family-cases/{case_id}`
- `POST /api/v1/family-cases/`
- `PUT /api/v1/family-cases/{case_id}`
- `POST /api/v1/family-cases/{case_id}/assign-judge` (manual)
- `POST /api/v1/family-cases/{case_id}/auto-assign-judge` ✨ NUEVO
- `POST /api/v1/family-cases/batch-auto-assign` ✨ NUEVO
- `POST /api/v1/family-cases/{case_id}/verdict`
- `GET /api/v1/family-cases/judge/my-cases`
- `GET /api/v1/family-cases/statistics/general`
- `POST /api/v1/family-cases/analyze/similar-cases`
- `POST /api/v1/family-cases/analyze/suggest-verdict`

### Evaluaciones Psicológicas ✨ NUEVO
- `GET /api/v1/psychological-evaluations/`
- `GET /api/v1/psychological-evaluations/{evaluation_id}`
- `GET /api/v1/psychological-evaluations/case/{case_id}`
- `POST /api/v1/psychological-evaluations/`
- `PUT /api/v1/psychological-evaluations/{evaluation_id}`
- `DELETE /api/v1/psychological-evaluations/{evaluation_id}`

### Documentos ✨ NUEVO
- `GET /api/v1/documents/`
- `GET /api/v1/documents/{document_id}`
- `GET /api/v1/documents/case/{case_id}`
- `POST /api/v1/documents/upload`
- `GET /api/v1/documents/{document_id}/download`
- `PUT /api/v1/documents/{document_id}`
- `DELETE /api/v1/documents/{document_id}`

### Informes y Reportes ✨ NUEVO
- `GET /api/v1/reports/case/{case_id}/pdf`
- `GET /api/v1/reports/statistics/pdf`
- `GET /api/v1/reports/my-cases/pdf`

### Ayuda y Documentación ✨ NUEVO
- `GET /api/v1/help/topics`
- `GET /api/v1/help/topics/{topic_id}`
- `POST /api/v1/help/search`
- `GET /api/v1/help/categories`
- `GET /api/v1/help/templates`
- `GET /api/v1/help/quick-guide`

---

## Próximos Pasos

1. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Reiniciar el servidor:**
   ```bash
   python main.py
   ```

3. **Verificar endpoints:**
   - Acceder a `http://localhost:8000/docs`
   - Ver la documentación Swagger actualizada

4. **Probar funcionalidades:**
   - Subir un documento
   - Generar un informe PDF
   - Usar la ayuda del sistema
   - Probar asignación automática

---

## Notas Importantes

- Las evaluaciones psicológicas requieren que el caso exista previamente
- Los documentos se almacenan físicamente en el servidor
- Los informes PDF se generan en tiempo real
- La asignación automática considera solo jueces activos
- Los asistentes tienen acceso restringido por diseño

---

¡Todas las funcionalidades están implementadas y listas para usar! 🎉
