#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script simple para ejecutar la migracion directamente
"""
import os
import sys
from dotenv import load_dotenv
import pymysql

# Configurar encoding en Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

load_dotenv()

# Parsear DATABASE_URL
database_url = os.getenv('DATABASE_URL', 'mysql+pymysql://root:75318092@localhost:3306/sistema_legal')
url = database_url.replace('mysql+pymysql://', '')
auth, host_db = url.split('@')
user, password = auth.split(':')
host_port, database = host_db.split('/')
host, port = host_port.split(':') if ':' in host_port else (host_port, '3306')

print("Conectando a la base de datos...")
connection = pymysql.connect(
    host=host,
    port=int(port),
    user=user,
    password=password,
    database=database,
    charset='utf8mb4'
)

try:
    with connection.cursor() as cursor:
        print("Agregando columna profile_picture...")
        try:
            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN profile_picture VARCHAR(500) NULL AFTER full_name
            """)
            print("[OK] Columna profile_picture agregada")
        except pymysql.err.OperationalError as e:
            if "Duplicate column name" in str(e):
                print("[INFO] La columna profile_picture ya existe")
            else:
                raise

        print("\nCreando tabla requests...")
        cursor.execute("""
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
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        print("[OK] Tabla requests creada")

        connection.commit()
        print("\n[EXITO] Migracion completada exitosamente!")

        # Verificar
        print("\nVerificando cambios...")
        cursor.execute("DESCRIBE users")
        columns = [row[0] for row in cursor.fetchall()]
        if 'profile_picture' in columns:
            print("[OK] Columna profile_picture verificada")

        cursor.execute("SHOW TABLES LIKE 'requests'")
        if cursor.fetchone():
            print("[OK] Tabla requests verificada")

except Exception as e:
    print(f"[ERROR] Error: {e}")
    connection.rollback()
finally:
    connection.close()
    print("\nConexion cerrada")
