# API REST de Tareas (Django REST Framework)

[![CI](https://github.com/Satoxehclim/APIRESTPT/actions/workflows/ci.yml/badge.svg)](https://github.com/Satoxehclim/APIRESTPT/actions/workflows/ci.yml)

API RESTful para la gestión de tareas (CRUD completo) construida con **Django** y **Django REST Framework**, protegida mediante autenticación básica HTTP (`BasicAuthentication`) y respuestas estrictamente en formato JSON.

## Características principales

- Operaciones CRUD completas sobre el recurso `/api/tareas/` (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`).
- Autenticación básica HTTP (`BasicAuthentication`) con permiso `IsAuthenticated` por defecto.
- Respuestas serializadas exclusivamente en JSON (`JSONRenderer`).
- Configuración externalizada mediante variables de entorno con valores seguros por defecto para desarrollo local.
- Suite de pruebas automatizadas con `APITestCase` de DRF e integración continua en GitHub Actions.
- Lista para ejecutarse de forma local (`venv`) o contenerizada con Docker y Docker Compose.

## Stack tecnológico

| Tecnología | Versión |
| --- | --- |
| Python | 3.12+ |
| Django | 5.2.8 |
| Django REST Framework | 3.16.1 |
| SQLite | Incluido en Python |
| Docker / Docker Compose | Opcional para ejecución en contenedor |

## Estructura del proyecto

```text
APIRESTPT/
├── .github/
│   └── workflows/
│       └── ci.yml           # Pipeline de CI (check, migraciones y tests)
├── core/
│   ├── asgi.py
│   ├── settings.py          # Configuración de Django y DRF con variables de entorno
│   ├── urls.py              # Enrutamiento principal (/admin/, /api/, /api-auth/)
│   └── wsgi.py
├── tareas/
│   ├── migrations/          # Migraciones de base de datos
│   ├── admin.py             # Registro del modelo Tarea en Django Admin
│   ├── apps.py
│   ├── models.py            # Modelo Tarea
│   ├── serializer.py        # TareaSerializer
│   ├── tests.py             # Pruebas automatizadas con APITestCase
│   └── views.py             # TareaViewSet (ModelViewSet)
├── .dockerignore
├── .env.example             # Plantilla de variables de entorno
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── manage.py
├── README.md
└── requirements.txt
```

## Variables de entorno

Puedes consultar el archivo `.env.example` como referencia. Todas las variables cuentan con valores por defecto seguros para desarrollo local:

| Variable | Descripción | Valor por defecto |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Clave secreta de Django (usar una clave aleatoria robusta en producción) | `django-insecure-dev-only-change-me` |
| `DJANGO_DEBUG` | Activa o desactiva el modo depuración (`True` / `False`) | `True` |
| `DJANGO_ALLOWED_HOSTS` | Lista de hosts permitidos separados por comas | `localhost,127.0.0.1` |
| `DJANGO_DB_PATH` | Ruta opcional para el archivo de base de datos SQLite | `db.sqlite3` (en la raíz del proyecto) |

## Instalación y ejecución

### Opción 1: Ejecución local (`venv`)

1. Clona el repositorio y entra al directorio:
   ```bash
   git clone https://github.com/Satoxehclim/APIRESTPT.git
   cd APIRESTPT
   ```
2. Crea y activa un entorno virtual:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   *(En Windows PowerShell: `.\venv\Scripts\Activate.ps1`)*
3. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. *(Opcional)* Crea tu archivo `.env` a partir de la plantilla y expórtalo en tu entorno si deseas personalizar la configuración:
   ```bash
   cp .env.example .env
   ```
5. Aplica las migraciones de base de datos:
   ```bash
   python manage.py migrate
   ```
6. Crea un usuario administrador para autenticarte contra la API:
   ```bash
   python manage.py createsuperuser
   ```
7. Inicia el servidor de desarrollo:
   ```bash
   python manage.py runserver
   ```

La API quedará disponible en `http://127.0.0.1:8000/api/tareas/`.

### Opción 2: Ejecución con Docker y Docker Compose

1. Construye y levanta el contenedor (las migraciones se aplican automáticamente al arrancar):
   ```bash
   docker compose up --build
   ```
2. En otra terminal, crea el superusuario dentro del contenedor para autenticarte contra la API:
   ```bash
   docker compose exec api python manage.py createsuperuser
   ```
3. Para detener los contenedores:
   ```bash
   docker compose down
   ```

## Endpoints de la API

Todos los endpoints de `/api/tareas/` requieren autenticación básica HTTP (`Authorization: Basic ...`). Si no se envían credenciales válidas, la API responde `401 Unauthorized`.

| Método | Endpoint | Descripción | Códigos de respuesta |
| --- | --- | --- | --- |
| `GET` | `/api/tareas/` | Lista todas las tareas | `200 OK`, `401 Unauthorized` |
| `POST` | `/api/tareas/` | Crea una nueva tarea | `201 Created`, `400 Bad Request`, `401 Unauthorized` |
| `GET` | `/api/tareas/<id>/` | Obtiene el detalle de una tarea | `200 OK`, `401 Unauthorized`, `404 Not Found` |
| `PUT` | `/api/tareas/<id>/` | Reemplaza todos los campos editables de una tarea | `200 OK`, `400 Bad Request`, `401 Unauthorized`, `404 Not Found` |
| `PATCH` | `/api/tareas/<id>/` | Actualiza parcialmente una tarea | `200 OK`, `400 Bad Request`, `401 Unauthorized`, `404 Not Found` |
| `DELETE` | `/api/tareas/<id>/` | Elimina una tarea | `204 No Content`, `401 Unauthorized`, `404 Not Found` |

### Esquema del recurso `Tarea`

```json
{
  "id": 1,
  "nombre": "Revisar documentación",
  "completada": false,
  "fecha_creacion": "2026-01-15T18:30:00.123456Z"
}
```

- `id` *(entero, solo lectura)*: identificador único autogenerado.
- `nombre` *(cadena, obligatorio, máx. 200 caracteres)*: título o descripción breve de la tarea.
- `completada` *(booleano, opcional, por defecto `false`)*: estado de finalización.
- `fecha_creacion` *(ISO 8601, solo lectura)*: fecha y hora de creación en UTC.

## Ejemplos de uso

### Usando `curl`

Reemplaza `tu_usuario:tu_password` con las credenciales creadas mediante `createsuperuser`.

**1. Listar todas las tareas (`GET`)**
```bash
curl -u tu_usuario:tu_password -X GET http://127.0.0.1:8000/api/tareas/
```

**2. Crear una nueva tarea (`POST`)**
```bash
curl -u tu_usuario:tu_password -X POST \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Revisar documentación", "completada": false}' \
  http://127.0.0.1:8000/api/tareas/
```

**3. Consultar el detalle de una tarea (`GET`)**
```bash
curl -u tu_usuario:tu_password -X GET http://127.0.0.1:8000/api/tareas/1/
```

**4. Actualizar parcialmente una tarea (`PATCH`)**
```bash
curl -u tu_usuario:tu_password -X PATCH \
  -H "Content-Type: application/json" \
  -d '{"completada": true}' \
  http://127.0.0.1:8000/api/tareas/1/
```

**5. Reemplazar una tarea completa (`PUT`)**
```bash
curl -u tu_usuario:tu_password -X PUT \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Documentación revisada", "completada": true}' \
  http://127.0.0.1:8000/api/tareas/1/
```

**6. Eliminar una tarea (`DELETE`)**
```bash
curl -u tu_usuario:tu_password -X DELETE http://127.0.0.1:8000/api/tareas/1/
```

### Usando Insomnia o Postman

1. En la pestaña **Auth**, selecciona **Basic Auth** e ingresa tu usuario y contraseña.
2. En **Headers**, incluye `Content-Type: application/json` para peticiones `POST`, `PUT` y `PATCH`.
3. Apunta tus peticiones a `http://127.0.0.1:8000/api/tareas/` o `http://127.0.0.1:8000/api/tareas/<id>/`.

## Pruebas automatizadas

Con el entorno virtual activado, ejecuta:

```bash
python manage.py check
python manage.py test --verbosity=2
```

O con Docker Compose:

```bash
docker compose run --rm api python manage.py test --verbosity=2
```
