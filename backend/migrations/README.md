# Migraciones de Base de Datos

Este directorio contiene los scripts SQL para migrar la base de datos del Sistema Legal.

## Cómo ejecutar las migraciones

### Opción 1: Usar el script Python (Recomendado)

Desde el directorio `backend/`:

```bash
python migrate.py
```

El script:
- Lee todas las migraciones en orden
- Te pide confirmación antes de ejecutar
- Aplica cada migración automáticamente
- Muestra el progreso y errores

### Opción 2: Ejecutar SQL manualmente

Puedes ejecutar los archivos SQL directamente en MySQL:

```bash
mysql -u root -p sistema_legal < migrations/001_add_profile_picture_and_requests.sql
```

O desde MySQL Workbench / phpMyAdmin:
1. Abre el archivo SQL
2. Copia y pega el contenido
3. Ejecuta las queries

## Lista de Migraciones

### 001_add_profile_picture_and_requests.sql
**Descripción:** Agrega soporte para foto de perfil y sistema de solicitudes

**Cambios:**
- Agrega columna `profile_picture` a tabla `users`
- Crea tabla `requests` para solicitudes al administrador
- Agrega índices para mejorar el rendimiento

**Fecha:** 2025-10-05

## Estructura de la tabla `requests`

```sql
CREATE TABLE requests (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,                          -- Usuario que hace la solicitud
    request_type ENUM(...) NOT NULL,               -- Tipo de solicitud
    subject VARCHAR(255) NOT NULL,                 -- Asunto
    description TEXT NOT NULL,                     -- Descripción detallada
    status ENUM(...) DEFAULT 'pendiente',          -- Estado
    admin_response TEXT NULL,                      -- Respuesta del admin
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL,
    responded_at TIMESTAMP NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

## Tipos de solicitud disponibles

- `soporte_tecnico` - Soporte técnico
- `cambio_rol` - Solicitud de cambio de rol
- `acceso_sistema` - Problemas de acceso
- `reporte_error` - Reporte de errores
- `sugerencia` - Sugerencias de mejora
- `otro` - Otros temas

## Estados de solicitud

- `pendiente` - Recién creada, esperando revisión
- `en_revision` - El admin está revisando
- `aprobada` - Solicitud aprobada
- `rechazada` - Solicitud rechazada

## Verificar que las migraciones se aplicaron correctamente

```sql
-- Verificar que existe la columna profile_picture
DESCRIBE users;

-- Verificar que existe la tabla requests
SHOW TABLES LIKE 'requests';

-- Ver estructura de la tabla requests
DESCRIBE requests;

-- Contar solicitudes
SELECT COUNT(*) FROM requests;
```

## Notas Importantes

1. **Backup:** Siempre haz un backup de tu base de datos antes de ejecutar migraciones
2. **Orden:** Las migraciones deben ejecutarse en orden numérico
3. **No modificar:** No modifiques migraciones que ya fueron ejecutadas
4. **Nuevas migraciones:** Crea nuevos archivos con el siguiente número secuencial

## Rollback

Si necesitas revertir la migración 001:

```sql
-- Eliminar tabla requests
DROP TABLE IF EXISTS requests;

-- Eliminar columna profile_picture
ALTER TABLE users DROP COLUMN profile_picture;
```
