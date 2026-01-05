# Sistema Legal Familia - Documentación Técnica

## 📋 Índice

1. [Arquitectura General](#arquitectura-general)
2. [Base de Datos](#base-de-datos)
3. [Autenticación y Seguridad](#autenticación-y-seguridad)
4. [Backend - FastAPI](#backend-fastapi)
5. [Frontend - Angular](#frontend-angular)
6. [Instalación y Configuración](#instalación-y-configuración)

---

## 1. Arquitectura General

### Stack Tecnológico

**Backend:**
- FastAPI 0.104.1 - Framework web asíncrono
- PostgreSQL - Base de datos relacional
- SQLAlchemy 2.0.23 - ORM
- JWT (python-jose) - Autenticación
- Bcrypt (passlib) - Hashing de contraseñas

**Frontend:**
- Angular 17.0.0 - Framework SPA
- TypeScript 5.2.2 - Lenguaje tipado
- RxJS 7.8.0 - Programación reactiva
- HttpClient - Consumo API REST

### Flujo de Datos

```
Usuario → Frontend (Angular) → API REST (FastAPI) → Base de Datos (PostgreSQL)
                 ↓
         Sistema Experto (Motor Inferencia)
                 ↓
            Resultado Análisis
```

---

## 2. Base de Datos

### Configuración PostgreSQL

**Conexión:**
```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/sistema_legal
```

### Modelos de Datos

#### Tabla: `usuarios`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer (PK) | ID único del usuario |
| email | String (Unique) | Email único |
| nombre | String | Nombre completo |
| password_hash | String | Hash bcrypt de contraseña |
| rol | Enum | Rol: admin, abogado, juez |
| created_at | DateTime | Fecha creación |
| updated_at | DateTime | Fecha actualización |

**Roles disponibles:**
- `admin` - Administrador del sistema
- `abogado` - Profesional legal
- `juez` - Magistrado judicial

#### Tabla: `casos_guardados`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer (PK) | ID único del caso |
| usuario_id | Integer (FK) | ID del usuario propietario |
| nombre_caso | String | Nombre descriptivo |
| hechos | JSON | Lista de hechos legales |
| resultado | JSON | Resultado del análisis |
| created_at | DateTime | Fecha creación |
| updated_at | DateTime | Fecha actualización |

**Relación:**
- Un usuario puede tener múltiples casos (1:N)
- Cascade delete: Si se elimina usuario, se eliminan sus casos

### Ejemplo de datos JSON

**Hechos:**
```json
["violencia", "pruebas", "hijos_menores", "padres_separados"]
```

**Resultado:**
```json
{
  "hechos_iniciales": ["violencia", "pruebas", "hijos_menores"],
  "hechos_finales": ["violencia", "pruebas", "medidas de protección", ...],
  "tipos_caso": ["MEDIDAS DE PROTECCIÓN", "PROCESO DE TENENCIA"],
  "medidas_recomendadas": ["PROTECCIÓN INTEGRAL FAMILIAR"],
  "reglas_usadas": ["R2", "R3", "R8"],
  "explicaciones": [...]
}
```

---

## 3. Autenticación y Seguridad

### JWT (JSON Web Tokens)

**Configuración:**
```env
SECRET_KEY=tu-clave-secreta-cambiar-en-produccion
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440  # 24 horas
```

### Proceso de Autenticación

1. **Registro de Usuario**
   - Email + contraseña → Backend
   - Hash de contraseña con bcrypt
   - Almacenar en BD
   - Retornar datos de usuario

2. **Login**
   - Email + contraseña → Backend
   - Verificar contraseña con bcrypt
   - Generar token JWT
   - Retornar token al cliente

3. **Acceso a Recursos Protegidos**
   - Cliente envía: `Authorization: Bearer {token}`
   - Backend valida token JWT
   - Extrae user_id, email, rol
   - Permite o deniega acceso

### Funciones de Seguridad

**`app/auth/security.py`**

| Función | Descripción |
|---------|-------------|
| `get_password_hash(password)` | Hashea contraseña con bcrypt |
| `verify_password(plain, hash)` | Verifica contraseña contra hash |
| `create_access_token(data)` | Genera token JWT |
| `decode_access_token(token)` | Decodifica y valida token |

### Guards y Permisos

**`app/auth/dependencies.py`**

- `get_current_user()` - Obtiene usuario autenticado
- `get_current_admin_user()` - Verifica rol admin

**Ejemplo de uso:**
```python
@router.get("/admin/dashboard")
async def admin_dashboard(
    current_user: User = Depends(get_current_admin_user)
):
    # Solo usuarios con rol admin pueden acceder
    return {"message": "Admin dashboard"}
```

---

## 4. Backend - FastAPI

### Estructura de Carpetas

```
backend/
├── app/
│   ├── core/
│   │   ├── config.py          # Configuración (DB, JWT, CORS)
│   │   └── sistema_experto.py # Motor de inferencia
│   ├── database/
│   │   ├── base.py            # Base declarativa SQLAlchemy
│   │   └── session.py         # Sesiones de BD
│   ├── models/
│   │   ├── user.py            # Modelo Usuario
│   │   └── caso_guardado.py   # Modelo CasoGuardado
│   ├── auth/
│   │   ├── security.py        # Funciones JWT y bcrypt
│   │   ├── schemas.py         # Schemas Pydantic auth
│   │   └── dependencies.py    # Guards autenticación
│   ├── api/v1/
│   │   ├── endpoints/
│   │   │   ├── auth.py        # Login, register
│   │   │   ├── casos.py       # Análisis de casos
│   │   │   ├── reglas.py      # Reglas del sistema
│   │   │   └── hechos.py      # Hechos legales
│   │   └── router.py          # Router principal v1
│   ├── schemas/               # Schemas Pydantic
│   ├── services/              # Lógica de negocio
│   └── data/                  # Datos de prueba
├── tests/                     # Tests unitarios
├── main.py                    # Punto de entrada
├── requirements.txt
└── .env
```

### Endpoints API

#### Autenticación

| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/auth/register` | Registrar usuario | No |
| POST | `/api/v1/auth/login` | Login y obtener token | No |
| GET | `/api/v1/auth/me` | Datos usuario actual | Sí |

#### Casos

| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/casos/analizar` | Analizar caso con hechos | Sí |
| POST | `/api/v1/casos/guardar` | Guardar caso analizado | Sí |
| GET | `/api/v1/casos/mis-casos` | Listar casos del usuario | Sí |
| GET | `/api/v1/casos/{id}` | Obtener caso por ID | Sí |
| DELETE | `/api/v1/casos/{id}` | Eliminar caso | Sí |
| GET | `/api/v1/casos/prueba` | Casos de prueba | No |

#### Reglas y Hechos

| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/reglas` | Listar reglas sistema | No |
| GET | `/api/v1/reglas/estadisticas` | Estadísticas de uso | Sí |
| GET | `/api/v1/hechos` | Hechos legales disponibles | No |

### Sistema Experto

**Hechos Legales:**
- `violencia` - Violencia familiar
- `pruebas` - Pruebas documentales
- `incumplimiento_pension` - Incumplimiento pensión
- `padres_separados` - Padres separados
- `hijos_menores` - Hijos menores
- `divorcio` - Divorcio en curso/finalizado
- `recursos_economicos` - Recursos económicos
- `peligro_menor` - Peligro para menores

**Reglas (IF-THEN):**

| ID | Condiciones | Conclusión |
|----|-------------|------------|
| R1 | incumplimiento_pension | demanda de alimentos |
| R2 | violencia + pruebas | medidas de protección |
| R3 | padres_separados + hijos_menores | proceso de tenencia |
| R4 | divorcio + hijos_menores | régimen de visitas |
| R5 | proceso de tenencia + recursos_economicos | tenencia favorable |
| R6 | régimen de visitas + violencia | visitas supervisadas |
| R7 | demanda de alimentos + recursos_economicos | pensión aumentada |
| R8 | medidas de protección + hijos_menores | protección integral familiar |
| R9 | peligro_menor + pruebas | medida cautelar urgente |
| R10 | violencia + hijos_menores | evaluación psicológica |
| R11 | tenencia favorable + violencia | tenencia restringida |
| R12 | divorcio + recursos_economicos | liquidación sociedad conyugal |

**Motor de Inferencia:** Forward Chaining

---

## 5. Frontend - Angular

### Estructura de Carpetas

```
frontend/src/app/
├── core/
│   ├── models/
│   │   ├── caso-legal.model.ts
│   │   ├── regla.model.ts
│   │   ├── hecho.model.ts
│   │   └── resultado-analisis.model.ts
│   ├── services/
│   │   ├── auth.service.ts
│   │   ├── sistema-experto.service.ts
│   │   └── casos.service.ts
│   ├── enums/
│   │   ├── tipo-caso.enum.ts
│   │   └── tipo-hecho.enum.ts
│   └── guards/
│       ├── auth.guard.ts
│       └── role.guard.ts
├── features/
│   ├── auth/
│   │   ├── login/
│   │   ├── register/
│   │   └── perfil/
│   ├── analisis-caso/
│   │   ├── components/
│   │   │   ├── formulario-hechos/
│   │   │   ├── resultado-analisis/
│   │   │   └── explicacion-reglas/
│   │   └── analisis-caso.component.ts
│   ├── casos-prueba/
│   ├── historial/
│   │   ├── mis-casos/
│   │   └── detalle-caso/
│   └── dashboard/
│       └── components/
│           ├── tabla-resultados/
│           └── estadisticas-reglas/
└── shared/
    ├── components/
    │   ├── header/
    │   ├── footer/
    │   └── loading-spinner/
    └── pipes/
```

### Servicios Principales

#### AuthService

```typescript
login(email: string, password: string): Observable<Token>
register(user: UserCreate): Observable<UserResponse>
logout(): void
getCurrentUser(): Observable<UserResponse>
isAuthenticated(): boolean
```

#### SistemaExpertoService

```typescript
analizarCaso(hechos: string[]): Observable<ResultadoAnalisis>
guardarCaso(nombre: string, resultado: any): Observable<CasoGuardado>
obtenerMisCasos(): Observable<CasoGuardado[]>
eliminarCaso(id: number): Observable<void>
```

### Guards de Rutas

**AuthGuard** - Protege rutas que requieren login
**RoleGuard** - Protege rutas por rol (admin, abogado, juez)

### Interceptores

**AuthInterceptor** - Añade token JWT a todas las peticiones:
```typescript
Authorization: Bearer {token}
```

---

## 6. Instalación y Configuración

### 1. Requisitos Previos

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Git

### 2. Configurar PostgreSQL

```bash
# Crear base de datos
psql -U postgres
CREATE DATABASE sistema_legal;
\q
```

### 3. Backend (FastAPI)

```bash
# Navegar a backend
cd backend

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar .env
cp .env.example .env
# Editar .env con tus configuraciones

# Crear tablas en BD
python -c "from app.database.base import Base; from app.database.session import engine; Base.metadata.create_all(bind=engine)"

# Ejecutar servidor
uvicorn main:app --reload
```

**Servidor corriendo en:** http://localhost:8000
**Documentación API:** http://localhost:8000/docs

### 4. Frontend (Angular)

```bash
# Navegar a frontend
cd frontend

# Instalar dependencias
npm install

# Configurar environment
# Editar src/environments/environment.ts

# Ejecutar servidor de desarrollo
npm start
# O: ng serve
```

**Aplicación corriendo en:** http://localhost:4200

### 5. Crear Usuario Admin

```bash
# En backend, ejecutar script Python
python scripts/create_admin.py
```

O usando la API:
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@sistema.com",
    "nombre": "Administrador",
    "password": "admin123",
    "rol": "admin"
  }'
```

### 6. Migraciones de BD (Alembic)

```bash
# Inicializar Alembic
cd backend
alembic init alembic

# Crear migración
alembic revision --autogenerate -m "Initial migration"

# Aplicar migración
alembic upgrade head
```

---

## 7. Variables de Entorno

### Backend (.env)

```env
# FastAPI
API_V1_PREFIX=/api/v1
PROJECT_NAME=Sistema Legal Familia API
VERSION=1.0.0
DEBUG=True

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:4200","http://localhost:8000"]

# PostgreSQL
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/sistema_legal

# JWT
SECRET_KEY=tu-clave-secreta-super-segura-cambiar-en-produccion-123456
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Server
HOST=0.0.0.0
PORT=8000
```

### Frontend (environment.ts)

```typescript
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8000/api/v1'
};
```

---

## 8. Testing

### Backend

```bash
# Tests unitarios
pytest

# Con coverage
pytest --cov=app tests/

# Test específico
pytest tests/test_auth.py
```

### Frontend

```bash
# Tests unitarios
npm test

# Tests e2e
npm run e2e

# Coverage
npm run test:coverage
```

---

## 9. Despliegue

### Backend (Producción)

```bash
# Usar gunicorn en lugar de uvicorn
pip install gunicorn

# Ejecutar con workers
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Frontend (Build)

```bash
# Build de producción
npm run build

# Archivos en /dist
# Servir con nginx, apache, etc.
```

---

## 10. Solución de Problemas

### Error: "Could not connect to PostgreSQL"
- Verificar que PostgreSQL está corriendo
- Verificar credenciales en DATABASE_URL
- Verificar firewall/puerto 5432

### Error: "JWT token invalid"
- Verificar SECRET_KEY coincide
- Token expirado (renovar login)
- Verificar headers de autorización

### Error: "CORS policy blocked"
- Añadir origen en BACKEND_CORS_ORIGINS
- Verificar que frontend usa puerto correcto

---

## 11. Recursos Adicionales

- **FastAPI Docs:** https://fastapi.tiangolo.com
- **Angular Docs:** https://angular.io/docs
- **SQLAlchemy:** https://docs.sqlalchemy.org
- **JWT:** https://jwt.io

---

**Última actualización:** Octubre 2025
**Versión:** 1.0.0
