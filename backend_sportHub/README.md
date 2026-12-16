# SportHub

Aplicación Django para gestionar polideportivos, pistas, incidencias y los usuarios que las usan.
Esta entrega añade **sesiones, autenticación y permisos**.

## Puesta en marcha

```bash
python -m venv myvenv
source myvenv/bin/activate          # En Windows: myvenv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py generar_datos      # (opcional) datos de prueba
python manage.py runserver
```

> Al cambiar el modelo de usuario (`AUTH_USER_MODEL = 'sportHub.Usuario'`, que hereda de `AbstractUser`)
> hay que partir de una base de datos nueva. Si ves errores al migrar: borra `db.sqlite3` y la migración
> `sportHub/migrations/0001_initial.py`, y ejecuta `makemigrations` + `migrate` otra vez.
> Los grupos de permisos se crean solos al migrar (señal `post_migrate` en `sportHub/apps.py`).

### Usuarios de prueba (creados con `generar_datos`)

Contraseña de todos: **`SportHub2026!`**

| Usuario        | Tipo           | Notas                                                         |
|----------------|----------------|---------------------------------------------------------------|
| `admin`        | Administrador  | Superusuario: también entra en `/admin/`. Ya gestiona un polideportivo |
| `admin2`       | Administrador  | Sin polideportivo y con 2 direcciones libres (para probar "Crear polideportivo") |
| `cliente1`     | Cliente        |                                                               |
| `trabajador1`  | Trabajador     |                                                               |

---

## Tipos de usuario y funcionalidades

Hay **dos tipos de usuario que se registran** (Cliente y Trabajador) más el **Administrador**, que no se registra:
se crea con `createsuperuser` o desde el panel de administración. Cada tipo es un modelo
(`Cliente`, `Trabajador`, `Administrador`) que hereda de `Usuario`, y tiene un grupo de permisos
(`clientes`, `trabajadores`, `administradores`).

### 1. Cliente  (grupo `clientes`)
Usuario que usa las instalaciones. Se registra con **fecha de nacimiento** (mínimo 16 años) y **tipo de abono**.

| Puede                                                           | Permiso necesario                         |
|-----------------------------------------------------------------|-------------------------------------------|
| Consultar pistas: disponibles por polideportivo, por tipo/estado, precios (Ejercicios 1, 3 y 6) | `view_pista` |
| Consultar polideportivos, listarlos y buscarlos (Ejercicio 2)   | `view_polideportivo`                      |
| Consultar incidencias por texto y por año (Ejercicios 4 y 5)    | `view_incidencia`                         |
| **Reportar una incidencia** (queda asociada a él)               | `add_incidencia`                          |
| Listar y buscar incidencias: **sólo las que él ha reportado**   | `view_incidencia`                         |
| Ver **sus** notificaciones (no las de otros)                    | `view_notificacion`                       |
| Cambiar su contraseña                                           | estar logueado                            |

### 2. Trabajador  (grupo `trabajadores`)
Personal del polideportivo. Se registra con **puesto, fecha de contratación, código de descuento y descuento** (activo).

| Puede                                                           | Permiso necesario                         |
|-----------------------------------------------------------------|-------------------------------------------|
| Consultar pistas, polideportivos e incidencias (Ejercicios 1-6) | `view_pista`, `view_polideportivo`, `view_incidencia` |
| Ver las incidencias sin resolver (Ejercicio 7)                  | `view_resuelve`                           |
| **Resolver una incidencia** (el trabajador es el de la sesión; el select sólo ofrece las incidencias que aún no ha resuelto) | `add_resuelve` |
| Listar y buscar resoluciones: **sólo las suyas**                | `view_resuelve`                           |
| Editar **sus** resoluciones (no las de otros)                   | `change_resuelve`                         |
| Ver **sus** notificaciones                                      | `view_notificacion`                       |
| Cambiar su contraseña                                           | estar logueado                            |

### Administrador  (grupo `administradores`, o superusuario)
Puede todo lo anterior salvo resolver incidencias, y además:
crear/editar/eliminar **direcciones, polideportivos, incidencias, usuarios y trabajadores**,
ver y buscar usuarios y trabajadores (Ejercicios 9 y 10), ver las notificaciones de cualquier usuario y
probar las páginas de error. Al crear un polideportivo, el administrador es el de la sesión y sólo puede elegir direcciones creadas por él que estén libres.

### ¿Y sin iniciar sesión?
Sólo se puede ver la portada, **registrarse**, **iniciar sesión** y **recuperar la contraseña**. El resto de URLs redirigen al login.

---

## Cómo se ha implementado cada punto

| Requisito | Dónde está |
|-----------|-----------|
| **Dos tipos de usuario diferenciados** | `models.py`: `Usuario(AbstractUser)` con campo `rol`, y `Cliente`, `Trabajador` y `Administrador` heredando de él. Grupos y permisos en `apps.py` (`PERMISOS_GRUPOS`). |
| **Permisos y login en cada vista** | `views.py`: todas las vistas llevan `@login_required` + `@permission_required(..., raise_exception=True)` (sin sesión → login; sin permiso → página 403). Excepciones públicas: `index`, `registro`, login y recuperar contraseña. Comprobaciones de propiedad (notificaciones, resoluciones) con `PermissionDenied`. |
| **Permisos y login en cada template** | Cada plantilla envuelve su contenido en `{% if request.user.is_authenticated and perms.sportHub.xxx %}`, con avisos de "inicia sesión" / "sin permiso"; el menú (`nav.html`) y los botones Editar/Eliminar de las listas sólo aparecen con el permiso. |
| **4+ variables de sesión en la cabecera** | `views.guardar_variables_sesion()` guarda `nombre_usuario`, `rol_usuario`, `email_usuario`, `fecha_login` y `paginas_visitadas` (contador en `middleware.py`). Se muestran en `base.html` y se eliminan en `logout_personalizado`. |
| **Registro por tipo de usuario con validaciones** | `forms.RegistroForm` (hereda de `UserCreationForm`): DNI con letra correcta, teléfono, nombres sin números, correo/usuario/DNI únicos, contraseña validada. Según el rol se piden y validan unos campos u otros (cliente: nacimiento y abono; trabajador: puesto, contratación, código y descuento) y se crea el modelo y el grupo que corresponde. Vista `registro`, plantilla `registration/signup.html`. |
| **Login y logout** | `LoginPersonalizado` (sobre `LoginView`) y `logout_personalizado` (POST), en `/accounts/login/` y `/accounts/logout/`. Tras registrarse el usuario entra directamente. |
| **Select ManyToOne que depende del usuario** | `ResuelveForm(trabajador=...)`: el select de incidencias sólo muestra las que ese trabajador aún no ha resuelto. `PolideportivoCrearForm(administrador=...)`: el select de direcciones sólo muestra las creadas por ese administrador y sin polideportivo. |
| **Formularios de crear con el usuario de la sesión** | `crear_incidencia` → `request.user.incidencias_reportadas.add(...)`; `crear_resolver_incidencia` → `idUsuario` = trabajador de la sesión; `crear_polideportivo` → `idUsuario` = administrador de la sesión; `crear_direccion` → `creado_por` = `request.user`. |
| **Búsqueda filtrada por el usuario logueado** | `buscar_incidencias` (un cliente sólo busca entre las que ha reportado) y `buscar_resoluciones` (un trabajador sólo busca entre las suyas; desaparece el select de trabajador). También `lista_incidencias` y `lista_resuelve`. |
| **Reinicio de contraseña** | URLs de `django.contrib.auth.urls` (`/accounts/password_reset/` ...) con plantillas en `templates/registration/`. Ver abajo. |

### Reinicio de contraseña sin enviar emails

En `settings.py` está configurado el backend de correo de **consola**:

```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

Django no envía el correo: lo **imprime en la terminal donde corre `runserver`**, y ahí aparece el enlace.

1. Entra en `http://127.0.0.1:8000/accounts/password_reset/` (enlace "¿Has olvidado tu contraseña?" del login).
2. Escribe el correo de un usuario registrado (p. ej. el de `cliente1`: míralo en el panel `/admin/`).
3. Copia de la terminal el enlace `http://127.0.0.1:8000/accounts/reset/<uid>/<token>/` y ábrelo en el navegador.
4. Elige la nueva contraseña.

(Si el correo no existe, Django no envía nada y no avisa, por seguridad.)

## Tests

```bash
python manage.py test sportHub
```

Comprueban los permisos de cada tipo de usuario, el registro y sus validaciones, la sesión y el logout,
los selects y búsquedas filtrados por usuario y el reinicio de contraseña.
