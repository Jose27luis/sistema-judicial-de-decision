# Sistema de Solicitudes - Documentación

## Descripción General

El Sistema de Solicitudes permite a los usuarios enviar peticiones, reportes y sugerencias al administrador del sistema, y recibir respuestas de manera organizada.

---

## Funcionalidades Implementadas

### 1. Para Usuarios (Todos los Roles)

#### Enviar Solicitud
- **Ubicación:** Sidebar → "Enviar Solicitud"
- **Formulario incluye:**
  - Tipo de solicitud (soporte técnico, cambio de rol, acceso al sistema, reporte de error, sugerencia, otro)
  - Asunto
  - Descripción detallada

#### Mis Solicitudes
- **Ubicación:** Sidebar → "Mis Solicitudes"
- **Características:**
  - Ver historial completo de solicitudes enviadas
  - Estadísticas rápidas (total, pendientes, en revisión, aprobadas, rechazadas)
  - Indicador visual de solicitudes respondidas
  - Vista detallada de cada solicitud con respuesta del administrador

#### Notificaciones
- **Ubicación:** Campana en el header (esquina superior derecha)
- **Características:**
  - Notificación automática cuando el admin responde una solicitud
  - Contador de notificaciones no leídas
  - Actualización automática cada 30 segundos
  - Vista rápida de notificaciones recientes

### 2. Para Administradores

#### Ver Solicitudes
- **Ubicación:** Sidebar → "Ver Solicitudes"
- **Características:**
  - Vista completa de todas las solicitudes recibidas
  - Filtros por estado (todas, pendientes, en revisión, aprobadas, rechazadas)
  - Información del usuario (nombre, email, rol)
  - Gestión de solicitudes:
    - Ver detalles completos
    - Cambiar estado
    - Responder a usuarios
    - Registrar fecha de respuesta automáticamente

---

## Estados de Solicitudes

| Estado | Descripción | Color |
|--------|-------------|-------|
| Pendiente | Solicitud recién creada, sin revisar | Amarillo |
| En Revisión | Solicitud en proceso de análisis | Azul |
| Aprobada | Solicitud aprobada y resuelta | Verde |
| Rechazada | Solicitud rechazada o no procedente | Rojo |

---

## Tipos de Solicitudes

1. **Soporte Técnico** - Problemas técnicos o de funcionamiento
2. **Cambio de Rol** - Solicitud de cambio de permisos
3. **Acceso al Sistema** - Solicitud de acceso a módulos
4. **Reporte de Error** - Reportar bugs o errores
5. **Sugerencia** - Propuestas de mejora
6. **Otro** - Otras solicitudes no clasificadas

---

## Endpoints API

### Usuarios

#### Crear solicitud
```
POST /api/v1/requests/
```
Body:
```json
{
  "request_type": "soporte_tecnico",
  "subject": "Error al cargar casos",
  "description": "Descripción detallada del problema..."
}
```

#### Obtener mis solicitudes
```
GET /api/v1/requests/my-requests
```

#### Obtener solicitud específica
```
GET /api/v1/requests/{request_id}
```

### Administradores

#### Obtener todas las solicitudes
```
GET /api/v1/requests/all
```

#### Filtrar por estado
```
GET /api/v1/requests/all?status_filter=pendiente
```

#### Actualizar solicitud (responder)
```
PUT /api/v1/requests/{request_id}
```
Body:
```json
{
  "status": "aprobada",
  "admin_response": "Tu solicitud ha sido aprobada..."
}
```

#### Eliminar solicitud
```
DELETE /api/v1/requests/{request_id}
```

---

## Flujo de Trabajo

### Flujo Usuario

1. Usuario hace clic en "Enviar Solicitud"
2. Completa el formulario con tipo, asunto y descripción
3. Envía la solicitud
4. La solicitud aparece en "Mis Solicitudes" con estado "Pendiente"
5. Usuario recibe notificación cuando hay respuesta
6. Usuario revisa la respuesta en "Mis Solicitudes"

### Flujo Administrador

1. Admin accede a "Ver Solicitudes"
2. Filtra solicitudes por estado (ej: "Pendientes")
3. Selecciona una solicitud para revisar
4. Lee los detalles de la solicitud
5. Cambia el estado según corresponda
6. Escribe una respuesta al usuario
7. Guarda los cambios
8. El usuario recibe notificación automáticamente

---

## Notificaciones

### Cómo funcionan

- **Actualización automática:** Cada 30 segundos se verifica si hay nuevas respuestas
- **Indicador visual:** Badge rojo con número de notificaciones no leídas
- **Notificación por respuesta:** Se crea una notificación cuando el admin responde
- **Marcar como leídas:** Al hacer clic en "Marcar como leídas" se limpia el contador

### Tipos de notificaciones

1. **Respuesta a solicitud** - Cuando el admin responde a tu solicitud
   - Título: "Respuesta a tu solicitud"
   - Mensaje: "Tu solicitud '[asunto]' ha sido respondida"
   - Timestamp: Fecha/hora de la respuesta

---

## Interfaz de Usuario

### Componentes Principales

1. **AdminRequests.js** - Panel de administración de solicitudes
2. **MyRequests.js** - Vista de solicitudes del usuario
3. **RequestForm.js** - Formulario para enviar solicitudes
4. **NotificationBell.js** - Campana de notificaciones

### Estilos CSS

- **AdminRequests.css** - Estilos del panel de admin
- **MyRequests.css** - Estilos de solicitudes del usuario
- **NotificationBell.css** - Estilos de notificaciones

---

## Base de Datos

### Tabla: requests

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | ID único |
| user_id | Integer | ID del usuario (FK) |
| request_type | Enum | Tipo de solicitud |
| subject | String(255) | Asunto |
| description | Text | Descripción detallada |
| status | Enum | Estado (pendiente/en_revision/aprobada/rechazada) |
| admin_response | Text | Respuesta del administrador |
| created_at | DateTime | Fecha de creación |
| updated_at | DateTime | Fecha de actualización |
| responded_at | DateTime | Fecha de respuesta |

### Relaciones

- **users.id → requests.user_id** (Un usuario puede tener muchas solicitudes)
- Cascade delete: Si se elimina un usuario, se eliminan sus solicitudes

---

## Permisos

### Usuario Regular (juez, abogado, asistente)
- Crear solicitudes
- Ver sus propias solicitudes
- Recibir notificaciones de respuestas

### Administrador
- Ver todas las solicitudes
- Filtrar solicitudes por estado
- Responder solicitudes
- Cambiar estado de solicitudes
- Eliminar solicitudes

---

## Mejoras Futuras Recomendadas

1. **Notificaciones por Email**
   - Enviar email cuando hay respuesta
   - Configuración de preferencias de notificación

2. **Archivos Adjuntos**
   - Permitir adjuntar imágenes o documentos
   - Soporte para capturas de pantalla

3. **Búsqueda Avanzada**
   - Buscar solicitudes por palabra clave
   - Filtros combinados (tipo + estado + fecha)

4. **Chat en Tiempo Real**
   - Conversación bidireccional
   - WebSockets para actualización instantánea

5. **Plantillas de Respuestas**
   - Respuestas predefinidas para casos comunes
   - Editor de plantillas para admin

6. **Estadísticas**
   - Dashboard con métricas de solicitudes
   - Tiempo promedio de respuesta
   - Tipos de solicitudes más comunes

---

## Solución de Problemas

### Las notificaciones no aparecen
- Verificar que el backend esté corriendo
- Revisar la consola del navegador para errores
- Confirmar que el token JWT es válido

### Error al enviar solicitud
- Verificar que todos los campos estén completos
- Revisar la conexión con el servidor
- Verificar permisos del usuario

### Admin no puede ver todas las solicitudes
- Confirmar que el usuario tiene rol "admin"
- Verificar endpoint /requests/all en el backend
- Revisar logs del servidor

---

## Mantenimiento

### Limpiar solicitudes antiguas (opcional)
```sql
DELETE FROM requests
WHERE status IN ('aprobada', 'rechazada')
AND responded_at < NOW() - INTERVAL 90 DAY;
```

### Backup de solicitudes importantes
```sql
SELECT * FROM requests
WHERE status = 'pendiente'
OR created_at > NOW() - INTERVAL 30 DAY;
```

---

## Testing

### Casos de prueba recomendados

1. **Crear solicitud como usuario**
   - Verificar que aparece en "Mis Solicitudes"
   - Estado inicial debe ser "Pendiente"

2. **Responder como admin**
   - Cambiar estado y agregar respuesta
   - Verificar que se registra responded_at

3. **Notificaciones**
   - Verificar que aparece notificación
   - Contador debe incrementar
   - Marcar como leída debe funcionar

4. **Filtros de admin**
   - Probar cada filtro de estado
   - Verificar conteo correcto

---

Versión: 1.0.0
Última actualización: 2025
