"""
Script para crear el usuario administrador inicial del sistema
"""
from sqlalchemy.orm import Session
from app.database.connection import SessionLocal, engine, Base
from app.models.user import User, UserRole
from app.core.security import get_password_hash

def create_admin():
    """Crear usuario administrador"""

    # Crear todas las tablas si no existen
    print("Creando tablas en la base de datos...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tablas creadas exitosamente")

    # Crear sesión de base de datos
    db: Session = SessionLocal()

    try:
        # Verificar si ya existe un admin
        existing_admin = db.query(User).filter(User.username == "admin").first()

        if existing_admin:
            print("\n⚠ Ya existe un usuario administrador con username 'admin'")
            print(f"Email: {existing_admin.email}")
            print(f"Nombre: {existing_admin.full_name}")

            response = input("\n¿Deseas resetear la contraseña? (s/n): ").lower()

            if response == 's':
                new_password = input("Ingresa la nueva contraseña: ")
                existing_admin.hashed_password = get_password_hash(new_password)
                db.commit()
                print("\n✓ Contraseña actualizada exitosamente")
            else:
                print("\n✓ No se realizaron cambios")

            return

        # Solicitar datos del administrador
        print("\n" + "="*50)
        print("CREAR USUARIO ADMINISTRADOR")
        print("="*50)

        email = input("Email: ").strip()
        username = input("Username (por defecto 'admin'): ").strip() or "admin"
        full_name = input("Nombre completo: ").strip()
        password = input("Contraseña: ").strip()

        # Validar que no estén vacíos
        if not email or not password:
            print("\n✗ Error: Email y contraseña son obligatorios")
            return

        # Verificar si el email ya existe
        if db.query(User).filter(User.email == email).first():
            print(f"\n✗ Error: El email '{email}' ya está registrado")
            return

        # Verificar si el username ya existe
        if db.query(User).filter(User.username == username).first():
            print(f"\n✗ Error: El username '{username}' ya está registrado")
            return

        # Crear usuario administrador
        admin_user = User(
            email=email,
            username=username,
            full_name=full_name,
            hashed_password=get_password_hash(password),
            role=UserRole.ADMIN,
            is_active=True
        )

        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)

        print("\n" + "="*50)
        print("✓ ADMINISTRADOR CREADO EXITOSAMENTE")
        print("="*50)
        print(f"ID: {admin_user.id}")
        print(f"Email: {admin_user.email}")
        print(f"Username: {admin_user.username}")
        print(f"Nombre: {admin_user.full_name}")
        print(f"Rol: {admin_user.role.value}")
        print(f"Activo: {admin_user.is_active}")
        print("="*50)

        print("\n✓ Ahora puedes hacer login con estas credenciales")

    except Exception as e:
        print(f"\n✗ Error al crear administrador: {str(e)}")
        db.rollback()

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
