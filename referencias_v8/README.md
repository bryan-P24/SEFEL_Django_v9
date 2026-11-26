# SEFEL Ingeniería & Construcción — v7 · Sitio + Intranet Supabase

**Versión unificada:** incluye v6 completa y el parche de eliminación de cotización QA. No es necesario descargar el parche por separado.

## Estado actual — 19/11/2026

- Proyecto de Supabase: `sefel-web` (`jxnzolkwexymmtsypnix`), con la base, servicios, Storage, RLS y cuatro Edge Functions desplegadas.
- **La v7 se entrega con `config.js` en modo `live`** para consultar Supabase e iniciar sesión con la cuenta administradora ya creada. La contraseña se valida con Supabase Auth; no se almacena en el frontend.
- En la base ya existen dos solicitudes ficticias: **SEF-000002** (eliminar) y **SEF-000003** (actualizar). La primera tiene una política RLS que permite eliminar únicamente ese ID y solo para un administrador autorizado. La segunda permite cambiar estado y fechas; no tiene permiso de eliminación.
- **Formulario público en modo live:** todavía necesita configurar Cloudflare Turnstile, `ACCESS_HASH_SECRET` y `ALLOWED_ORIGINS`; sin ello la Edge Function `submit-request` rechazará el envío por seguridad. Gmail y el despacho de correos siguen pendientes.
- El botón **Eliminar prueba** solo se muestra al administrador al abrir **Detalle** de SEF-000002. Pide confirmación. Una vez eliminado, no volverá a aparecer. No se habilita borrado masivo ni eliminación general de solicitudes.

## Ejecutar en el computador (v7)

1. Descomprime el ZIP; entra en la carpeta `SEFEL_Conectado_Supabase_v7`.
2. Ejecuta `python -m http.server 8000` (en Windows también puedes usar `py -m http.server 8000`).
3. Visita `http://localhost:8000` y entra en **Intranet** con tu cuenta de Supabase Auth.
4. En **Solicitudes**, pulsa **Actualizar**. Abre **Detalle** del folio SEF-000002 para eliminarlo o del SEF-000003 para editar su estado.
5. No es necesario copiar `app.js` del parche: ya está integrado en el sitio principal y en `_public_dist`.

Si quieres ensayar la UI sin Supabase, puedes cambiar temporalmente `mode: 'live'` por `mode: 'demo'`, pero **las cotizaciones reales no aparecerán en modo demo** y los datos quedarán en el navegador.

## Notas de instalación y documentación

El resto de este README describe decisiones y pasos de desarrollo de entregas anteriores. Se conservan para trazabilidad, pero **el proyecto de Supabase ya existe, Auth ya tiene un administrador y las Edge Functions ya se desplegaron**. No ejecutes la migración inicial sobre ese mismo proyecto ni vuelvas a desplegar funciones sin revisar las diferencias entre código fuente y funciones activas.

## 3. Arquitectura real adoptada

```text
CLIENTE / NAVEGADOR                   SUPABASE (backend)
Sitio público ──── submit-request ──► PostgreSQL: empresa, cliente,
 Formulario + adjuntos                     solicitud, archivo, notificación
                   │                    └── Storage privado: adjuntos
                   └── notificación pendiente ── mail-worker ─► Gmail API

ADMINISTRADOR
Supabase Auth ── JWT ──► RLS PostgreSQL (solicitudes, CMS, proyectos)
                  └──► Storage para portafolio / carpetas
                  └──► admin-project-code → hash de código

CLIENTE CON CÓDIGO
Carpeta virtual ─ project-access ─► límite de intentos en PostgreSQL
                           └────► URL firmada 5 min: Storage privado
```

**Decisión para resolver la inconsistencia tecnológica del Informe 2:** se adopta **frontend HTML/CSS/JS + Supabase PostgreSQL, Auth, Storage y Edge Functions**. El Informe 2 también describe Django/SQLite, Next.js, Zod, n8n y Netlify en apartados de planificación distintos. Para evitar dos backends que compitan, esta versión **no incluye Django ni SQLite**. Netlify es una opción de hosting del frontend (no un framework). El envío de correo se hace directamente desde una función de servidor por **Gmail API OAuth 2.0**, sin WhatsApp, Meta API ni necesidad de n8n. Registra y valida formalmente esta decisión de arquitectura en el informe final y con la contraparte.

## 4. Configuración para modo LIVE (paso a paso)

### A. Crear el proyecto y la base de datos

1. Crea un proyecto nuevo en [Supabase](https://supabase.com/) destinado a la evaluación. No uses una base de datos productiva de clientes para esta demostración.
2. Instala y autentica [Supabase CLI](https://supabase.com/docs/guides/local-development/cli/getting-started) y vincula tu proyecto:

   ```bash
   supabase login
   supabase link --project-ref TU_PROJECT_REF
   supabase db push
   ```

   La migración `supabase/migrations/202611170001_initial.sql` crea servicios, clientes, empresas, solicitudes, historial, notificaciones, proyectos, códigos, fotos/documentos y tablas auxiliares de fase 2. También aplica RLS, políticas de Storage, funciones de integridad, índices y validaciones.

3. En **Authentication → Users** crea manualmente **dos usuarios de prueba** con correos propios y contraseñas robustas. **No hay contraseñas predefinidas en el código.**
4. En el editor SQL de Supabase registra los perfiles autorizados (sustituye los correos y UUID por los de `auth.users`):

   ```sql
   select id, email from auth.users;

   insert into public.administrador (id, nombre, correo, rol, activo)
   select id, 'Administrador de prueba', email, 'administrador', true
   from auth.users where email = 'admin-prueba@ejemplo.cl';

   insert into public.administrador (id, nombre, correo, rol, activo)
   select id, 'Consulta de prueba', email, 'consulta', true
   from auth.users where email = 'consulta-prueba@ejemplo.cl';
   ```

   El rol `consulta` puede **leer** los antecedentes y no puede cambiar estados ni publicar. El rol `administrador` puede gestionar. Supabase Auth lleva el inicio de sesión; RLS verifica los permisos en el servidor.

### B. Configurar Gmail API para los correos

1. En [Google Cloud Console](https://console.cloud.google.com/) habilita **Gmail API**, configura una pantalla de consentimiento OAuth y crea un cliente OAuth 2.0 autorizado para la cuenta de correo emisora.
2. Solicita únicamente el scope **`https://www.googleapis.com/auth/gmail.send`** y obtiene un **refresh token** de esa cuenta en un flujo OAuth autorizado. Puedes usar un flujo OAuth propio o el [OAuth Playground de Google](https://developers.google.com/oauthplayground/) con **Use your own OAuth credentials**.
3. Usa la **misma cuenta o un alias de envío autorizado** como `GMAIL_FROM`. Coloca el correo del administrador en `ADMIN_EMAIL`.
4. Guarda `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REFRESH_TOKEN`, `GMAIL_FROM` y `ADMIN_EMAIL` **solo en Supabase Edge Functions → Secrets**. Nunca dentro de `config.js`, del HTML ni del repositorio.
5. Para cuentas OAuth en modo *Testing*, Google puede caducar el refresh token de forma anticipada. Para una operación sostenida configura apropiadamente el proyecto OAuth. El servicio registra los reintentos y los errores de Gmail.

Gmail API envía los mensajes de confirmación voluntaria al cliente y de urgencia al administrador. No se utiliza el número de teléfono para avisos. La tabla `notificacion` guarda **pendiente → procesando → enviada/fallida**. La solicitud se guarda **antes** de intentar el correo. Si no se configura `ADMIN_EMAIL`, una solicitud urgente también se guarda; el problema queda registrado como notificación fallida.

### C. Secretos de Supabase y despliegue de funciones

1. Copia `.env.example` a un archivo **privado** llamado `supabase/.env.local`.
2. Completa, al menos, `SUPABASE_URL`, `SUPABASE_SECRET_KEY` (o la clave legacy `SUPABASE_SERVICE_ROLE_KEY`, temporalmente), `ALLOWED_ORIGINS`, `ACCESS_HASH_SECRET`, `MAIL_DISPATCH_SECRET`, `ADMIN_EMAIL` y secretos Gmail.
3. Genera `ACCESS_HASH_SECRET` y `MAIL_DISPATCH_SECRET` como **dos secretos distintos**, de al menos 32 bytes aleatorios cada uno. Ejemplo con Python:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

4. Sube las variables sin publicarlas:

   ```bash
   supabase secrets set --env-file supabase/.env.local
   supabase functions deploy submit-request
   supabase functions deploy project-access
   supabase functions deploy admin-project-code
   supabase functions deploy mail-worker
   ```

   Las cuatro funciones se declaran en `supabase/config.toml` con `verify_jwt=false` **porque aplican autenticación propia según el tipo de operación**: pública con validación, CAPTCHA y límite de solicitudes; intranet con JWT real y rol activo; mensajería con secreto interno. No desactives las verificaciones escritas dentro de las funciones.

### D. Envío automático/reintentos y CAPTCHA

- Configura una **tarea programada cada 1 minuto** para invocar `mail-worker` con el header `x-internal-secret` que coincida con `MAIL_DISPATCH_SECRET`. Hay un ejemplo en `scripts/configurar_cron.sql`. Puede ejecutarse con Supabase Cron + Vault + pg_net. Al enviar una solicitud también se intenta ejecutar la función sin bloquear la respuesta; el cron permite recuperar pendientes y reintentos.
- Para que el formulario esté expuesto públicamente, configura [Cloudflare Turnstile](https://developers.cloudflare.com/turnstile/) y establece `REQUIRE_TURNSTILE=true` junto con `TURNSTILE_SECRET` en Supabase; coloca `turnstileSiteKey` en `config.js`. Además hay un límite de **5 envíos por hora por IP** registrado en el servidor. Los controles anti-spam son un complemento; ajusta umbrales según uso real.
- `ALLOWED_ORIGINS` debe incluir **exactamente** el dominio HTTPS publicado y los orígenes locales que uses para probar. No uses `*` en producción.

### E. Conectar y publicar el frontend

Edita `config.js`:

```js
window.SEFEL_CONFIG = {
  mode: 'live',
  supabaseUrl: 'https://TU_PROJECT_REF.supabase.co',
  publishableKey: 'sb_publishable_TU_CLAVE_PUBLICA',
  turnstileSiteKey: 'TU_CLAVE_PUBLICA_TURNSTILE'
};
```

La **publishable key sí puede estar en el navegador**: el servidor protege datos mediante RLS. Nunca uses `sb_secret`, `service_role` o credenciales Gmail en este archivo.

Construye el directorio seguro de despliegue:

```bash
bash scripts/build_public.sh
```

Publica **solo `_public_dist`** en un hosting estático HTTPS, por ejemplo **Netlify** (directorio de publicación `_public_dist`, sin build adicional). El script copia exclusivamente `index.html`, `styles.css`, `app.js`, `config.js`, los recursos públicos `assets/logo-sefel.png`, `assets/favicon.png` y un archivo de encabezados de seguridad, y evita subir migraciones, scripts privados o archivos `.env`. Vuelve a ejecutar el script cada vez que cambies el frontend. Mantén SQL y Edge Functions en el repositorio de desarrollo.

## 5. Seguridad incluida y limitaciones importantes

- **Autenticación:** Supabase Auth; ningún usuario o contraseña administrativa incrustada.
- **Autorización:** RLS en PostgreSQL, políticas de Storage, verificación del rol en funciones privadas.
- **Validación:** navegador **y servidor**; RUT chileno con dígito verificador; comuna obligatoria; consentimiento obligatorio.
- **Archivos:** JPG/PNG/PDF de hasta 10 MB por archivo, 3 archivos y 18 MB por solicitud. Se comprueba la cabecera real en la función de solicitud. Buckets `adjuntos` y `proyectos` son privados.
- **Carpeta:** código de 20 caracteres aleatorios, HMAC-SHA256 almacenado en base de datos, caducidad 90 días y bloqueo de 15 minutos tras 3 intentos fallidos según identificador IP. Los documentos se entregan con URL firmada por 5 minutos y solo si son visibles para ese cliente.
- **Portafolio:** la publicación solo se permite con `autoriza_publicacion=true`; portada en un bucket público separado del bucket privado de los proyectos.
- **Correo:** envío diferido y registro persistente de estados y reintentos. La entrega de correo requiere un OAuth de Gmail válido y que el destinatario pueda recibirlo.
- **Respaldos:** `scripts/backup_postgres.sh` crea un dump y lo envía a un bucket **S3 externo** usando `DATABASE_URL` y `S3_BUCKET`, con comprobación de estructura. No se ejecuta automáticamente hasta configurar servidor/CI y una tarea diaria; la **restauración real de prueba** debe realizarse periódicamente en otra base, pues verificar el listado no sustituye restaurar.
- **Disponibilidad 99 %:** es un objetivo RNF; no puede acreditarse sin un hosting operativo y monitorización mensual.

**Pendiente antes de ponerlo en producción:** obtener autorización de SEFEL para logo/fotografías y publicación, conectar un proyecto real de Supabase, probar Gmail con credenciales reales, activar Turnstile, ejecutar pruebas de RLS y Storage, configurar y comprobar el cron y backups externos, hacer una restauración de prueba, revisar políticas de privacidad, habilitar monitoreo, y realizar pruebas de rendimiento (50 usuarios concurrentes) en entorno de pruebas. La lógica de rate limiting por IP depende de encabezados de IP confiables aportados por el proxy de despliegue y debe verificarse allí.

## 6. Pruebas y evidencia

**Pruebas unitarias puras, ejecutadas localmente:**

```bash
node --experimental-strip-types --test tests/validaciones.test.mjs
```

**Prueba de interfaz de demostración** (requiere Python, Playwright y Chromium; incluye 390, 820 y 1280 px):

```bash
python tests/ui-smoke.py
python tests/brand_ui.py
```

El archivo `MATRIZ_Y_PRUEBAS.md` incluye una matriz actualizada con IDs del Informe 2 y casos de prueba/evidencia pendientes de integración. Los tests incluidos **no prueban la conexión real** con Supabase ni garantizan el envío de Gmail; esas pruebas deben ejecutarse después del despliegue.

## 7. Estructura de archivos

```text
index.html                       Interfaz pública + intranet
styles.css                       Diseño responsivo con identidad de marca oficial
assets/logo-sefel.png           Logo facilitado por el usuario (márgenes recortados)
assets/favicon.png              Icono recortado de la marca oficial
app.js                           Flujos de interfaz y conexión a Supabase
config.js                        Configuración pública (por defecto demo)
.env.example                     Nombres de secretos privados
supabase/config.toml             Ajustes de Edge Functions
supabase/migrations/*.sql        Esquema, índices, RLS y Storage
supabase/functions/_shared/      Validaciones, hash, utilidades
supabase/functions/submit-request/       Captura y persistencia de cotizaciones
supabase/functions/project-access/      Verificación de código y archivos privados
supabase/functions/admin-project-code/  Generación de código exclusivo
supabase/functions/mail-worker/         Envíos automáticos de Gmail y reintentos
scripts/configurar_cron.sql      Ejemplo de programación cada 1 minuto
scripts/build_public.sh         Crea despliegue estático sin archivos de backend
scripts/backup_postgres.sh       Respaldo externo S3
MATRIZ_Y_PRUEBAS.md             Trazabilidad y plan de prueba
tests/                         Pruebas unitarias y E2E de interfaz, navegación y marca
```

### Nota sobre los identificadores del Informe 2

En la **tabla principal 4.1** el correo urgente es `RF-07`, la confirmación por correo `RF-08` y la carpeta virtual `RF-09`. En otros apartados del Informe 2 se utilizan los números `RF-06/07/08` para esos tres flujos. Para mantener trazabilidad coherente, **esta versión utiliza los IDs originales de la matriz 4.1** y deja registrada la contradicción en `MATRIZ_Y_PRUEBAS.md`. Confirmar con el equipo antes de corregir el documento de entrega.

## 8. Cambios de marca y contenido (v5)

La **página 16** del dossier corporativo prescribe `#C62828` rojo SEFEL, `#171717` negro carbón, `#8A8A8A` gris acero y `#FFFFFF` blanco. El sitio usa esos colores en navegación, acciones, encabezados, superficies y etiquetas, con tipografía sans serif.

El logotipo se extrajo del archivo `LOGO.jpeg` proporcionado por el equipo, conservando su identidad sin redibujarlo. El recurso público se almacena en `assets/logo-sefel.png`, y el símbolo se usa en `assets/favicon.png`. Ambos se copian automáticamente mediante `bash scripts/build_public.sh`.

Nueva vista **Sobre nosotros** accesible en menú principal, en el inicio y en el pie, con la información del dossier: historia (página 3), misión, visión, propósito y valores (página 3), proceso comercial (página 4), contacto oficial (páginas 2 y 18) y lema (página 3). Se mantiene separada de los módulos de cotizaciones, intranet y carpeta para no alterar el procesamiento de datos. No se prometen funciones ni servicios adicionales al alcance original.

Se deben obtener permisos de publicación para fotos de proyectos y marcas reales antes de desplegar un sitio público. En modo demo no se utilizan datos reales de clientes.
