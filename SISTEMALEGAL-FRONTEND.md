# Sistema Legal Familia - Frontend Angular

## 📋 Documentación Técnica del Frontend

### Stack Tecnológico
- **Angular 17.0.0** - Framework SPA
- **TypeScript 5.2.2** - Lenguaje tipado
- **RxJS 7.8.0** - Programación reactiva
- **SCSS** - Estilos con variables CSS

---

## 🎨 Diseño y Tema

### Dark Mode con Gradientes Púrpura/Azul

#### Paleta de Colores

**Fondos:**
```scss
--bg-primary: #0a0b1e      // Fondo principal muy oscuro
--bg-secondary: #131428    // Fondo secundario
--bg-tertiary: #1a1b36     // Fondo terciario
--bg-card: #1e1f3a         // Fondo de tarjetas
```

**Gradientes:**
```scss
--gradient-primary: linear-gradient(135deg, #667eea 0%, #764ba2 100%)   // Púrpura principal
--gradient-secondary: linear-gradient(135deg, #667eea 0%, #f093fb 100%) // Púrpura-Rosa
--gradient-accent: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)    // Azul cyan
--gradient-dark: linear-gradient(135deg, #1e1f3a 0%, #2d2e4a 100%)      // Fondo oscuro
```

**Colores de Acento:**
```scss
--purple-500: #667eea
--purple-600: #5568d3
--purple-700: #4453bb
--blue-500: #4facfe
--blue-600: #3d8fd9
```

**Texto:**
```scss
--text-primary: #e4e4e7    // Texto principal
--text-secondary: #a1a1aa  // Texto secundario
--text-muted: #71717a      // Texto apagado
```

**Bordes y Sombras:**
```scss
--border-color: #27283d
--border-light: #3f4158

--shadow-purple: 0 10px 25px -5px rgba(102, 126, 234, 0.3)
--shadow-blue: 0 10px 25px -5px rgba(79, 172, 254, 0.3)
```

#### Clases CSS Disponibles

**Contenedores:**
```html
<div class="container">...</div>
<div class="card">...</div>
<div class="card-gradient">...</div>
```

**Botones:**
```html
<button class="btn btn-primary">Primario</button>
<button class="btn btn-secondary">Secundario</button>
<button class="btn btn-outline">Outline</button>
```

**Inputs:**
```html
<input type="text" class="input-field" placeholder="Email">
```

**Badges:**
```html
<span class="badge badge-purple">Púrpura</span>
<span class="badge badge-blue">Azul</span>
<span class="badge badge-success">Éxito</span>
```

**Texto con Gradiente:**
```html
<h1 class="gradient-text">Título con Gradiente</h1>
```

**Animaciones:**
```html
<div class="animate-fade-in">...</div>
<div class="animate-slide-up">...</div>
```

---

## 📁 Estructura del Proyecto

```
frontend/src/app/
├── core/
│   ├── models/
│   │   ├── caso-legal.model.ts        # Modelo de caso legal
│   │   ├── usuario.model.ts           # Modelo de usuario
│   │   ├── regla.model.ts             # Modelo de regla
│   │   ├── hecho.model.ts             # Modelo de hecho legal
│   │   └── resultado-analisis.model.ts # Modelo de resultado
│   │
│   └── services/
│       ├── auth.service.ts            # Servicio de autenticación
│       ├── sistema-experto.service.ts # Servicio del sistema experto
│       └── casos.service.ts           # Servicio de casos
│
├── features/
│   ├── auth/
│   ├── analisis-caso/
│   ├── historial/
│   └── dashboard/
│
└── shared/
    ├── components/
    └── pipes/
```

---

## 📦 Modelos (Interfaces TypeScript)

### Usuario (`usuario.model.ts`)

```typescript
export interface Usuario {
  id: number;
  email: string;
  nombre: string;
  rol: 'admin' | 'abogado' | 'juez';
  created_at: string;
}

export interface UsuarioCreate {
  email: string;
  nombre: string;
  password: string;
  rol?: 'admin' | 'abogado' | 'juez';
}

export interface UsuarioLogin {
  email: string;
  password: string;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
}
```

### Caso Legal (`caso-legal.model.ts`)

```typescript
export interface CasoLegal {
  id: number;
  nombre_caso: string;
  hechos: string[];
  resultado: ResultadoAnalisis;
  created_at: string;
}
```

### Resultado de Análisis (`resultado-analisis.model.ts`)

```typescript
export interface ResultadoAnalisis {
  hechos_iniciales: string[];
  hechos_finales: string[];
  tipos_caso: string[];
  medidas_recomendadas: string[];
  reglas_usadas: string[];
  explicaciones: string[];
  conclusiones_legales: string[];
}
```

### Regla (`regla.model.ts`)

```typescript
export interface Regla {
  if: string[];
  then: string;
  exp: string;
}
```

### Hecho (`hecho.model.ts`)

```typescript
export interface Hecho {
  nombre: string;
  descripcion: string;
  seleccionado?: boolean;
}

export interface HechosResponse {
  hechos: string[];
  total: number;
  descripciones: { [key: string]: string };
}
```

---

## 🔧 Servicios Angular

### AuthService (`auth.service.ts`)

**Responsabilidad:** Gestión de autenticación y estado del usuario

**Métodos:**

```typescript
register(userData: UsuarioCreate): Observable<Usuario>
// Registrar nuevo usuario

login(credentials: UsuarioLogin): Observable<AuthToken>
// Login y obtener token JWT

getCurrentUser(): Observable<Usuario>
// Obtener datos del usuario actual

logout(): void
// Cerrar sesión

getToken(): string | null
// Obtener token almacenado

isAuthenticated(): boolean
// Verificar si está autenticado
```

**Estado Reactivo:**
```typescript
currentUser$: Observable<Usuario | null>
// Observable del usuario actual
```

**Almacenamiento:**
- Token: `localStorage.getItem('access_token')`
- Usuario: `localStorage.getItem('current_user')`

### SistemaExpertoService (`sistema-experto.service.ts`)

**Responsabilidad:** Interacción con el motor de inferencia

**Métodos:**

```typescript
analizarCaso(hechos: string[]): Observable<ResultadoAnalisis>
// Analizar caso con hechos seleccionados

obtenerReglas(): Observable<Regla[]>
// Listar todas las reglas del sistema

obtenerHechos(): Observable<HechosResponse>
// Obtener hechos legales disponibles

obtenerEstadisticas(): Observable<any>
// Estadísticas de uso de reglas

obtenerCasosPrueba(): Observable<any[]>
// Obtener casos de prueba predefinidos
```

### CasosService (`casos.service.ts`)

**Responsabilidad:** Gestión de casos guardados

**Métodos:**

```typescript
guardarCaso(nombre_caso: string, hechos: string[], resultado: any): Observable<CasoLegal>
// Guardar caso analizado

obtenerMisCasos(): Observable<CasoLegal[]>
// Listar casos del usuario autenticado

obtenerCaso(id: number): Observable<CasoLegal>
// Obtener caso por ID

eliminarCaso(id: number): Observable<void>
// Eliminar caso
```

---

## 🌐 Configuración de Entorno

### Development (`environment.ts`)
```typescript
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8000/api/v1'
};
```

### Production (`environment.prod.ts`)
```typescript
export const environment = {
  production: true,
  apiUrl: 'https://api.sistemalegal.com/api/v1'
};
```

---

## 🔐 Interceptores HTTP

### AuthInterceptor (`auth.interceptor.ts`)

**Responsabilidad:** Añadir token JWT automáticamente a las peticiones HTTP

**Implementación:**
```typescript
import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { AuthService } from '../services/auth.service';

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const authService = inject(AuthService);
  const token = authService.getToken();

  if (token) {
    const cloned = req.clone({
      headers: req.headers.set('Authorization', `Bearer ${token}`)
    });
    return next(cloned);
  }

  return next(req);
};
```

**Configuración en `app.config.ts`:**
```typescript
import { ApplicationConfig } from '@angular/core';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { authInterceptor } from './core/interceptors/auth.interceptor';

export const appConfig: ApplicationConfig = {
  providers: [
    provideHttpClient(
      withInterceptors([authInterceptor])
    )
  ]
};
```

---

## 🛡️ Guards

### AuthGuard (`auth.guard.ts`)

**Responsabilidad:** Proteger rutas que requieren autenticación

**Implementación:**
```typescript
import { inject } from '@angular/core';
import { Router, CanActivateFn } from '@angular/router';
import { AuthService } from '../services/auth.service';

export const authGuard: CanActivateFn = (route, state) => {
  const authService = inject(AuthService);
  const router = inject(Router);

  if (authService.isAuthenticated()) {
    return true;
  }

  router.navigate(['/login']);
  return false;
};
```

**Uso en rutas:**
```typescript
{
  path: 'analizar',
  loadComponent: () => import('./features/analisis-caso/analisis-caso.component'),
  canActivate: [authGuard]
}
```

---

## 🎯 Componentes Principales

### 1. Login Component (`login.component.ts`)

**Ruta:** `/login`

**Funcionalidad:**
- Formulario reactivo de login
- Validación de email y contraseña
- Mensajes de error personalizados
- Redirección automática al dashboard después de login exitoso
- Link a registro

**Diseño:**
- Card con gradiente púrpura
- Input fields dark mode
- Botón principal con efecto hover
- Animación fade-in

**Código clave:**
```typescript
onSubmit() {
  if (this.loginForm.invalid) return;

  this.authService.login(this.loginForm.value).subscribe({
    next: () => this.router.navigate(['/dashboard']),
    error: (err) => this.error = 'Email o contraseña incorrectos'
  });
}
```

### 2. Register Component (`register.component.ts`)

**Ruta:** `/register`

**Funcionalidad:**
- Formulario de registro completo
- Selección de rol (abogado/juez)
- Validación de campos (nombre, email, contraseña)
- Mensaje de éxito con redirección automática
- Link a login

**Campos:**
- Nombre completo (mínimo 3 caracteres)
- Email (validación de formato)
- Contraseña (mínimo 6 caracteres)
- Rol: abogado | juez

### 3. Análisis de Caso Component (`analisis-caso.component.ts`)

**Ruta:** `/analizar` (requiere autenticación)

**Funcionalidad:**
- Carga dinámica de hechos legales desde API
- Checkboxes personalizados con estilo dark
- Análisis en tiempo real del caso
- Visualización de resultados:
  - Tipos de caso (badges púrpuras)
  - Medidas recomendadas (badges azules)
  - Reglas aplicadas
  - Explicaciones detalladas paso a paso
- Opción para guardar caso con nombre personalizado
- Botón limpiar para resetear selección

**Hechos Legales:**
- violencia - Presencia de violencia familiar
- pruebas - Existencia de pruebas documentales
- incumplimiento_pension - Incumplimiento de pensión alimentaria
- padres_separados - Estado de separación de los padres
- hijos_menores - Presencia de hijos menores de edad
- divorcio - Proceso de divorcio en curso o finalizado
- recursos_economicos - Disponibilidad de recursos económicos
- peligro_menor - Situación de peligro para menores

**Diseño:**
- Grid de 2 columnas (panel de hechos | panel de resultados)
- Scroll personalizado
- Animaciones slide-up
- Responsive (1 columna en móviles)

### 4. Historial Component (`historial.component.ts`)

**Ruta:** `/historial` (requiere autenticación)

**Funcionalidad:**
- Lista de casos guardados del usuario autenticado
- Grid responsivo de tarjetas
- Vista detallada en modal
- Botón eliminar con confirmación
- Fecha formateada en español
- Contador de hechos por caso

**Modal de Detalle:**
- Hechos del caso
- Tipos de caso identificados
- Medidas recomendadas
- Reglas aplicadas
- Explicaciones completas
- Botones: Cerrar | Eliminar

**Diseño:**
- Cards con hover effect
- Modal con backdrop blur
- Botón delete con icono ×
- Empty state cuando no hay casos
- Loading spinner

---

## 🚀 Flujo de Usuario

### 1. Registro/Login
```
Usuario → Formulario → AuthService.login() → Guardar token → Navegar a /dashboard
```

### 2. Analizar Caso
```
Usuario selecciona hechos → SistemaExpertoService.analizarCaso() →
Mostrar resultado → Opción guardar → CasosService.guardarCaso()
```

### 3. Ver Historial
```
Usuario → /historial → CasosService.obtenerMisCasos() →
Listar casos → Click en caso → Ver detalle
```

---

## 📊 Ejemplo de Uso de Servicios

### Analizar un Caso

```typescript
// En el componente
export class AnalisisCasoComponent {
  hechosSeleccionados: string[] = ['violencia', 'pruebas', 'hijos_menores'];
  resultado: ResultadoAnalisis | null = null;

  constructor(private sistemaExpertoService: SistemaExpertoService) {}

  analizarCaso() {
    this.sistemaExpertoService.analizarCaso(this.hechosSeleccionados)
      .subscribe({
        next: (resultado) => {
          this.resultado = resultado;
          console.log('Tipos de caso:', resultado.tipos_caso);
          console.log('Medidas:', resultado.medidas_recomendadas);
        },
        error: (error) => {
          console.error('Error al analizar:', error);
        }
      });
  }
}
```

### Guardar Caso

```typescript
guardarCaso() {
  if (!this.resultado) return;

  this.casosService.guardarCaso(
    'Caso de Violencia Familiar',
    this.hechosSeleccionados,
    this.resultado
  ).subscribe({
    next: (caso) => {
      console.log('Caso guardado:', caso.id);
    },
    error: (error) => {
      console.error('Error al guardar:', error);
    }
  });
}
```

---

## 🎨 Guía de Estilos

### Estructura de Componente

```scss
// componente.component.scss

.componente-container {
  padding: 2rem;

  .header {
    background: var(--gradient-primary);
    padding: 1.5rem;
    border-radius: var(--radius-lg);

    h1 {
      color: white;
      margin: 0;
    }
  }

  .content {
    margin-top: 2rem;

    .card {
      // Usa estilos globales
    }
  }
}
```

### Responsive Design

```scss
@media (max-width: 768px) {
  .componente-container {
    padding: 1rem;

    .header h1 {
      font-size: 1.5rem;
    }
  }
}
```

---

## 🧪 Testing

### Test de Servicio

```typescript
describe('AuthService', () => {
  let service: AuthService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
      providers: [AuthService]
    });

    service = TestBed.inject(AuthService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  it('should login successfully', () => {
    const mockCredentials = {
      email: 'test@test.com',
      password: 'test123'
    };

    const mockResponse = {
      access_token: 'fake-token',
      token_type: 'bearer'
    };

    service.login(mockCredentials).subscribe(response => {
      expect(response.access_token).toBe('fake-token');
    });

    const req = httpMock.expectOne(`${environment.apiUrl}/auth/login`);
    expect(req.request.method).toBe('POST');
    req.flush(mockResponse);
  });
});
```

---

## 📱 Instalación y Ejecución

### Instalar Dependencias
```bash
cd frontend
npm install
```

### Desarrollo
```bash
npm start
# o
ng serve
```

Aplicación disponible en: http://localhost:4200

### Build Producción
```bash
npm run build
# o
ng build --configuration production
```

Archivos generados en: `/dist`

---

## 🔗 Endpoints Consumidos

| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| POST | `/auth/register` | Registro | No |
| POST | `/auth/login` | Login | No |
| GET | `/auth/me` | Usuario actual | Sí |
| POST | `/casos/analizar` | Analizar caso | Sí |
| POST | `/casos/guardar` | Guardar caso | Sí |
| GET | `/casos/mis-casos` | Listar casos | Sí |
| GET | `/casos/{id}` | Obtener caso | Sí |
| DELETE | `/casos/{id}` | Eliminar caso | Sí |
| GET | `/reglas` | Listar reglas | No |
| GET | `/hechos` | Listar hechos | No |

---

## 🐛 Solución de Problemas

### Error: "CORS blocked"
- Verificar que el backend tenga configurado CORS
- URL correcta en `environment.ts`

### Error: "Token invalid"
- Verificar que el token no haya expirado
- Renovar login

### Estilos no se aplican
- Verificar que `styles.scss` esté importado en `angular.json`
- Limpiar caché del navegador

---

---

## 📋 Rutas de la Aplicación

**Configuración en `app.routes.ts`:**

```typescript
export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () => import('./features/auth/login/login.component')
  },
  {
    path: 'register',
    loadComponent: () => import('./features/auth/register/register.component')
  },
  {
    path: 'analizar',
    loadComponent: () => import('./features/analisis-caso/analisis-caso.component'),
    canActivate: [authGuard]
  },
  {
    path: 'historial',
    loadComponent: () => import('./features/historial/historial.component'),
    canActivate: [authGuard]
  },
  {
    path: '',
    redirectTo: '/login',
    pathMatch: 'full'
  }
];
```

**Rutas Públicas:**
- `/login` - Inicio de sesión
- `/register` - Registro de usuario

**Rutas Privadas (requieren autenticación):**
- `/analizar` - Análisis de casos
- `/historial` - Historial de casos guardados

---

## 🔄 Arquitectura Standalone Components

Este proyecto usa **Angular 17 Standalone Components** (sin NgModules):

**Ventajas:**
- ✅ Sin módulos, importación directa de componentes
- ✅ Lazy loading automático con `loadComponent()`
- ✅ Código más limpio y mantenible
- ✅ Mejor tree-shaking

**Bootstrap en `main.ts`:**
```typescript
import { bootstrapApplication } from '@angular/platform-browser';
import { AppComponent } from './app/app.component';
import { appConfig } from './app/app.config';

bootstrapApplication(AppComponent, appConfig)
  .catch((err) => console.error(err));
```

**Configuración en `app.config.ts`:**
```typescript
export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes),
    provideHttpClient(withInterceptors([authInterceptor]))
  ]
};
```

---

## ✅ Checklist de Implementación Completada

### Backend
- [x] Sistema experto con motor de inferencia
- [x] Autenticación JWT
- [x] CRUD de casos guardados
- [x] Endpoints de reglas y hechos
- [x] Base de datos PostgreSQL
- [x] Migraciones y modelos

### Frontend
- [x] Diseño dark mode con gradientes púrpura/azul
- [x] Componente de Login
- [x] Componente de Register
- [x] Componente de Análisis de Casos
- [x] Componente de Historial
- [x] Servicios (Auth, SistemaExperto, Casos)
- [x] Guards de autenticación
- [x] Interceptor HTTP para JWT
- [x] Rutas configuradas con lazy loading
- [x] Modelos TypeScript completos
- [x] Estilos responsive

---

**Última actualización:** Octubre 2025
**Versión:** 1.0.0
**Sin emoticonos - Diseño profesional**
