# Instrucciones de Migración - Sistema Legal

## Cambios Realizados

Se han agregado las siguientes funcionalidades al sistema:

### Backend
1. **Foto de perfil**: Campo `profile_picture` en usuarios
2. **Sistema de solicitudes**: Tabla completa para gestionar solicitudes al administrador
3. **Endpoints mejorados**: Filtros por rol, gestión de solicitudes, etc.

### Frontend
1. **Sidebar dinámico**: Navegación adaptada al rol del usuario
2. **Perfil de usuario**: Edición completa con foto
3. **Formulario de solicitudes**: Para enviar solicitudes al admin
4. **Panel de administración**: CRUD completo de usuarios

---

## Paso 1: Actualizar la Base de Datos

### Opción A: Script Python (Más fácil)

```bash
cd backend
python run_migration.py
```

### Opción B: SQL Manual

Ejecuta este SQL en tu base de datos:

```sql
-- 1. Agregar columna para foto de perfil
ALTER TABLE users
ADD COLUMN profile_picture VARCHAR(500) NULL AFTER full_name;

-- 2. Crear tabla de solicitudes
CREATE TABLE IF NOT EXISTS requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    request_type ENUM('soporte_tecnico', 'cambio_rol', 'acceso_sistema', 'reporte_error', 'sugerencia', 'otro') NOT NULL,
    subject VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    status ENUM('pendiente', 'en_revision', 'aprobada', 'rechazada') NOT NULL DEFAULT 'pendiente',
    admin_response TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL ON UPDATE CURRENT_TIMESTAMP,
    responded_at TIMESTAMP NULL,

    CONSTRAINT fk_request_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

---

## Paso 2: Instalar Dependencias (si es necesario)

### Backend
```bash
cd backend
pip install pymysql python-dotenv
```

### Frontend
```bash
cd frontend
npm install
```

---

## Paso 3: Iniciar los Servidores

### Terminal 1 - Backend
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2 - Frontend
```bash
cd frontend
npm start
```

---

## Paso 4: Probar el Sistema

### 1. Crear usuario administrador (si no existe)

Opción A - Ejecutar script de inicialización:
```bash
cd backend
python -c "from app.core.init_db import init_db; init_db()"
```

Opción B - Crear manualmente en la base de datos:
```sql
INSERT INTO users (email, username, full_name, hashed_password, role, is_active)
VALUES (
    'admin@sistemalegal.com',
    'admin',
    'Administrador del Sistema',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5lE7zJQX5VQm6',  -- password: admin123
    'admin',
    1
);
```

### 2. Iniciar sesión

- URL: `http://localhost:5173`
- Usuario: `admin`
- Contraseña: `admin123`

### 3. Funcionalidades a probar

#### Como Administrador:
1. **Dashboard**: Ver información general
2. **Mi Perfil**: Editar información y subir foto
3. **Enviar Solicitud**: Crear una solicitud de prueba
4. **Gestión de Usuarios**:
   - Crear usuarios (juez, abogado, asistente, admin)
   - Editar usuarios existentes
   - Eliminar usuarios
   - Filtrar por rol

#### Como Usuario Normal (juez/abogado/asistente):
1. **Dashboard**: Ver información general
2. **Mi Perfil**: Editar información y foto
3. **Enviar Solicitud**: Enviar solicitudes al administrador
4. **Secciones específicas** (próximamente):
   - Juez: Casos y Sentencias
   - Abogado: Casos y Documentos
   - Asistente: Consultas y Documentos

---

## Estructura de Roles y Permisos

### Admin
- Crear, editar y eliminar usuarios
- Ver todas las solicitudes
- Responder solicitudes
- Acceso total al sistema

### Juez
- Gestionar sus casos
- Dictar sentencias
- Ver documentos del caso

### Abogado
- Gestionar sus casos
- Subir y gestionar documentos
- Comunicarse con el sistema

### Asistente
- Consultar casos
- Ayudar en documentación
- Acceso de lectura limitado

---

## Verificar que Todo Funciona

### Backend
```bash
# Verificar que el servidor está corriendo
curl http://localhost:8000/api/v1/docs
```

### Base de Datos
```sql
-- Verificar columna profile_picture
DESCRIBE users;

-- Verificar tabla requests
SHOW TABLES LIKE 'requests';

-- Ver usuarios
SELECT id, username, email, role FROM users;
```

### Frontend
- Abrir `http://localhost:5173`
- Verificar que el sidebar se muestra correctamente
- Verificar que la navegación funciona

---

## Próximas Funcionalidades a Desarrollar

1. **Ver Solicitudes (Admin)**: Panel para gestionar solicitudes recibidas
2. **Mis Solicitudes (Usuarios)**: Ver historial de solicitudes enviadas
3. **Sistema de Casos**: Gestión de casos legales
4. **Sistema de Documentos**: Subir y gestionar documentos
5. **Notificaciones**: Sistema de notificaciones en tiempo real
6. **Búsqueda avanzada**: Buscar casos, documentos, usuarios

---

## Solución de Problemas

### Error: "Duplicate column name 'profile_picture'"
La columna ya existe, puedes ignorar este error o verificar con:
```sql
DESCRIBE users;
```

### Error: "Table 'requests' already exists"
La tabla ya existe, está bien, puedes continuar.

### Error de conexión a MySQL
Verifica que MySQL esté corriendo y que las credenciales en `.env` sean correctas.

### Frontend no carga
1. Verifica que estás en el directorio correcto: `cd frontend`
2. Instala dependencias: `npm install`
3. Verifica el archivo `.env` tenga: `REACT_APP_API_URL=http://localhost:8000/api/v1`

---

## Contacto y Soporte

Para reportar problemas o sugerencias, usa el formulario de solicitudes dentro del sistema.
