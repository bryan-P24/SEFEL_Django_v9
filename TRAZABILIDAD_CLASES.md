# Adaptación directa del material entregado en clases

Se inspeccionaron los contenidos de los cuatro ZIP originales antes de realizar estos cambios.

## 1. GAIA_Evaluacion3

**Material observado**:
- `GAIA/settings.py`, `GAIA/urls.py`, `manage.py`: proyecto, configuración y rutas principales.
- Apps por sección: `core`, `nosotros`, `servicios`, `contacto`, `informacion`, `plantas`.
- `contacto/forms.py`: `forms.Form`, `CharField`, `EmailField`, `ChoiceField`, `BooleanField`, `clean_nombre`, `clean_telefono`, `ValidationError`.
- `contacto/views.py`: `request.POST or None`, `.is_valid()`, `render(request, plantilla, contexto)`.
- `plantas/models.py`: `models.Model`, `ForeignKey`, `ManyToManyField`, `Meta`, `__str__`.
- `plantas/views.py`: `Paginator`, filtros de GET, validación y `get_object_or_404`.
- `informacion/models.py` y `informacion/admin.py`: enlaces editables desde Django Admin; `context_processors.py`.

**En SEFEL v9**: `sefel/settings.py`, `sefel/urls.py`, `core/views.py`, `contacto/forms.py`, `cotizaciones/models.py`, `proyectos/models.py`, `informacion/{models,admin,views,context_processors}.py`.

## 2. OrderService

**Material observado**:
- `todoapp/models.py`: Modelo `Todo` con `ForeignKey(User)` y fechas.
- `todoapp/serializers.py`: `TodoSerializer(serializers.ModelSerializer)`.
- `todoapp/views.py`: `TodoListApiView(APIView)`, GET/POST, `permissions.IsAuthenticated`, `Response`, `status`.
- `todoapp/urls.py`: rutas para vista `.as_view()`.

**En SEFEL v9**: `cotizaciones/serializers.py`, `cotizaciones/views.py`, `cotizaciones/urls.py`. El usuario está autenticado con Supabase Auth, que es el sistema que ya utiliza la intranet; la API verifica ese token en lugar de abrir un sistema de cuentas paralelo.

## 3. mailtest

**Material observado**:
- `contact/views.py`: `from django.core.mail import send_mail` y función que intenta enviar un correo.
- `mailtest/settings.py`: `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_PORT`; ejemplo de Mailtrap.

**En SEFEL v9**: `correo/views.py` y opciones de correo por variables de entorno. No se reutilizan las credenciales de ejemplo. La ruta queda restringida a un administrador y al correo propio.

## 4. SEFEL_Conectado_Supabase_v8.zip

**Material observado**: los archivos internos todavía se nombran `SEFEL_Conectado_Supabase_v7`, pero contienen el sitio funcional previo: `index.html`, `styles.css`, `app.js`, `config.js`, assets, Supabase Edge Functions, migraciones y pruebas.

**En SEFEL v9**: se mantiene toda la interfaz y las funciones de Supabase; el Django Server sirve el HTML original como plantilla (`core/templates/core/index.html`) y sirve los assets desde `static/sefel`. Las carpetas `supabase/`, `scripts/` y `tests/` se conservan. `frontend_estatico/` es una copia de compatibilidad para hosting sin Python.

## Límites de esta adaptación

- Las cotizaciones del negocio **no** se migran a SQLite, porque ya están en Supabase.
- El login administrativo existente sigue siendo **Supabase Auth**.
- La tabla Django `EnlaceInformativo` es solo contenido adicional de administración Django y no copia datos sensibles.
- No se ha configurado Gmail/SMTP ni Turnstile ni se ha publicado Django; esos pasos requieren credenciales privadas y un host Python.
- No se han insertado datos ficticios ni alterado permisos de la base remota.
