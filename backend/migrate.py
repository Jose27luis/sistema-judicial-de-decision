#!/usr/bin/env python3
"""
Script de migración de base de datos
Ejecuta las migraciones SQL pendientes
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import pymysql

# Cargar variables de entorno
load_dotenv()

def get_db_connection():
    """Obtener conexión a la base de datos"""
    # Parsear DATABASE_URL
    database_url = os.getenv('DATABASE_URL')

    if not database_url:
        print("❌ Error: DATABASE_URL no está configurada")
        sys.exit(1)

    # Formato: mysql+pymysql://user:password@host:port/database
    try:
        # Remover el prefijo mysql+pymysql://
        url = database_url.replace('mysql+pymysql://', '')

        # Separar credenciales y host
        auth, host_db = url.split('@')
        user, password = auth.split(':')
        host_port, database = host_db.split('/')

        if ':' in host_port:
            host, port = host_port.split(':')
            port = int(port)
        else:
            host = host_port
            port = 3306

        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

        print(f"✓ Conectado a la base de datos: {database}")
        return connection

    except Exception as e:
        print(f"❌ Error al conectar a la base de datos: {e}")
        sys.exit(1)


def execute_migration(connection, migration_file):
    """Ejecutar un archivo de migración SQL"""
    try:
        with open(migration_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        # Dividir por sentencias (separadas por ;)
        statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]

        with connection.cursor() as cursor:
            for statement in statements:
                # Ignorar comentarios y líneas vacías
                if statement.startswith('--') or statement.startswith('/*'):
                    continue

                if statement.strip():
                    cursor.execute(statement)

            connection.commit()

        print(f"✓ Migración ejecutada: {migration_file.name}")
        return True

    except Exception as e:
        print(f"❌ Error al ejecutar migración {migration_file.name}: {e}")
        connection.rollback()
        return False


def main():
    """Función principal"""
    print("=" * 60)
    print("Sistema de Migraciones - Sistema Legal")
    print("=" * 60)

    # Directorio de migraciones
    migrations_dir = Path(__file__).parent / 'migrations'

    if not migrations_dir.exists():
        print(f"❌ Directorio de migraciones no encontrado: {migrations_dir}")
        sys.exit(1)

    # Obtener todos los archivos .sql
    migration_files = sorted(migrations_dir.glob('*.sql'))

    if not migration_files:
        print("ℹ No hay migraciones para ejecutar")
        return

    print(f"\nEncontradas {len(migration_files)} migraciones:")
    for mf in migration_files:
        print(f"  - {mf.name}")

    # Confirmar ejecución
    response = input("\n¿Deseas ejecutar estas migraciones? (s/n): ")
    if response.lower() != 's':
        print("❌ Migraciones canceladas")
        return

    # Conectar a la base de datos
    connection = get_db_connection()

    try:
        # Ejecutar cada migración
        print("\nEjecutando migraciones...\n")
        success_count = 0

        for migration_file in migration_files:
            if execute_migration(connection, migration_file):
                success_count += 1

        print("\n" + "=" * 60)
        print(f"✓ Migraciones completadas: {success_count}/{len(migration_files)}")
        print("=" * 60)

    finally:
        connection.close()
        print("\n✓ Conexión cerrada")


if __name__ == "__main__":
    main()
