-- Migración 001: Agregar foto de perfil y tabla de solicitudes
-- Fecha: 2025-10-05

-- 1. Agregar columna profile_picture a la tabla users
ALTER TABLE users
ADD COLUMN profile_picture VARCHAR(500) NULL AFTER full_name;

-- 2. Crear tabla de solicitudes (requests)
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

    -- Foreign key
    CONSTRAINT fk_request_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,

    -- Índices
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Verificar que la tabla users tenga los campos correctos
-- Si necesitas recrear la tabla users desde cero, usa esto (solo si es necesario):
/*
DROP TABLE IF EXISTS requests;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    username VARCHAR(100) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NULL,
    profile_picture VARCHAR(500) NULL,
    role ENUM('admin', 'juez', 'abogado', 'asistente') NOT NULL DEFAULT 'asistente',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_email (email),
    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
*/

-- Mensaje de confirmación
SELECT 'Migración 001 completada exitosamente' AS resultado;
