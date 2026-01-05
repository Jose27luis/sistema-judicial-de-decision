#!/usr/bin/env python3
"""
Script para ejecutar la migración 002: Agregar tablas de documentos y evaluaciones psicológicas
"""

import os
import sys
from pathlib import Path

# Agregar el directorio raíz al path
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

from app.database.connection import engine
from sqlalchemy import text

def run_migration():
    """Ejecutar el script de migración SQL"""

    migration_file = current_dir / "migrations" / "002_add_documents_and_evaluations.sql"

    if not migration_file.exists():
        print(f"[ERROR] No se encontro el archivo de migracion: {migration_file}")
        return False

    print("[INFO] Ejecutando migracion 002: Documentos y Evaluaciones Psicologicas")
    print("=" * 70)

    try:
        # Leer el archivo SQL
        with open(migration_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        # Dividir en statements individuales
        statements = [s.strip() for s in sql_content.split(';') if s.strip() and not s.strip().startswith('--')]

        with engine.connect() as connection:
            for i, statement in enumerate(statements, 1):
                # Saltar comentarios y SELECT de verificación
                if statement.upper().startswith('SELECT'):
                    continue

                if statement.strip():
                    print(f"Ejecutando statement {i}/{len(statements)}...")
                    try:
                        connection.execute(text(statement))
                        connection.commit()
                    except Exception as e:
                        # Si la tabla ya existe, ignorar el error
                        if "already exists" in str(e).lower() or "duplicate" in str(e).lower():
                            print(f"  [WARNING] Tabla ya existe, omitiendo...")
                        else:
                            raise

        print("=" * 70)
        print("[SUCCESS] Migracion completada exitosamente")
        print()
        print("Tablas creadas:")
        print("  - psychological_evaluations")
        print("  - documents")
        print()
        print("[INFO] Asegurate de crear el directorio para archivos:")
        print("   backend/uploads/documents/")

        # Crear directorio de uploads si no existe
        uploads_dir = current_dir / "uploads" / "documents"
        uploads_dir.mkdir(parents=True, exist_ok=True)
        print(f"[SUCCESS] Directorio de uploads creado: {uploads_dir}")

        return True

    except Exception as e:
        print(f"[ERROR] Error al ejecutar la migracion: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_migration()
    sys.exit(0 if success else 1)
