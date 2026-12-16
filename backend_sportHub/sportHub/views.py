from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.db.models import Avg, Max, Min, Count, Q, Prefetch
from django.http import Http404
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Pista, Polideportivo, Notificacion, Resuelve, Trabajador, Usuario, Administrador, Cliente, Direccion, Incidencia
from .forms import (RegistroForm, UsuarioForm, DireccionForm, PolideportivoForm, PolideportivoCrearForm,
                    IncidenciaForm, TrabajadorForm, ResuelveForm)
from .forms import (IncidenciaEliminarForm, PolideportivoEliminarForm, ResuelveEliminarForm,
                    DireccionEliminarForm, TrabajadorEliminarForm, UsuarioEliminarForm)
from .forms import (BusquedaAvanzadaDireccionForm, BusquedaAvanzadaIncidenciaForm, BusquedaAvanzadaPolideportivoForm,
                    BusquedaAvanzadaResuelveForm, BusquedaAvanzadaTrabajadorForm, BusquedaAvanzadaUsuarioForm)


# ---------------------------------------------------------------------------
# SESIÓN, REGISTRO, LOGIN Y LOGOUT
# ---------------------------------------------------------------------------
# Variables que guardamos en la sesión al entrar y que se muestran SIEMPRE en la
# cabecera (base.html). Se eliminan todas al hacer logout.
VARIABLES_SESION = ['nombre_usuario', 'rol_usuario', 'email_usuario', 'fecha_login', 'paginas_visitadas']


def guardar_variables_sesion(request, usuario):
    request.session['nombre_usuario'] = f"{usuario.first_name} {usuario.last_name}".strip() or usuario.username
    request.session['rol_usuario'] = usuario.get_rol_display()
    request.session['email_usuario'] = usuario.email
    request.session['fecha_login'] = timezone.now().strftime('%d/%m/%Y %H:%M')
    request.session['paginas_visitadas'] = 0


class LoginPersonalizado(LoginView):
    """Login de Django (registration/login.html) + variables de sesión."""

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        guardar_variables_sesion(self.request, self.request.user)
        messages.success(self.request, f"Bienvenido, {self.request.user.username}")
        return respuesta


@require_POST
@login_required
def logout_personalizado(request):
    # Eliminamos explícitamente las variables de la sesión y cerramos la sesión
    for variable in VARIABLES_SESION:
        request.session.pop(variable, None)
    logout(request)
    return redirect('index')


def registro(request):
    # Un usuario ya logueado no necesita registrarse
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        formulario = RegistroForm(request.POST)
        if formulario.is_valid():
            usuario = formulario.save()          # crea Cliente o Trabajador según el rol
            login(request, usuario)              # entra directamente tras registrarse
            guardar_variables_sesion(request, usuario)
            messages.success(request, "Registro completado correctamente")
            return redirect('index')
    else:
        formulario = RegistroForm()

    return render(request, 'registration/signup.html', {'formulario': formulario})


# ---------------------------------------------------------------------------
# VISTAS
# Todas (salvo index, registro y login) exigen estar logueado y tener el permiso
# correspondiente: login_required + permission_required (403 si no lo tiene).
# ---------------------------------------------------------------------------
# Create your views here.
def index(request):
    return render(request, 'index.html')

    # Mostar todas las pistas disponibles de un polideportivo
@login_required
@permission_required('sportHub.view_pista', raise_exception=True)
def pistasDisponibles(request, idPoli, nuevoEstado):
    pistas = Pista.objects.select_related("idPolideportivo").filter(idPolideportivo = idPoli, estado = nuevoEstado)
    return render(request,'pistasDisponibles.html',{'pistas':pistas})


"""
def pistasDisponibles(request, idPoli, nuevoEstado):
    pistas = Pista.objects.raw(
        "SELECT pista.*, polideportivo.nombre, usuario.username "
        "FROM sportHub_pista pista "
        "INNER JOIN sportHub_polideportivo polideportivo ON pista.idPolideportivo_id = polideportivo.idPolideportivo "
        "LEFT JOIN sportHub_usuario usuario ON pista.idUsuario_id = usuario.idUsuario "
        "WHERE pista.idPolideportivo_id = %s AND pista.estado = %s",
        [idPoli, nuevoEstado]
    )
    return render(request, 'pistasDisponibles.html', {'pistas': pistas})
"""

    #Mostrar todos los polideportivos que administra un administardor en una ciudad en concreto
@login_required
@permission_required('sportHub.view_polideportivo', raise_exception=True)
def polideportivo(requets, idAdmin, nombreCiudad):
    polideportivo = Polideportivo.objects.select_related('idUsuario', 'idDireccion').filter(idUsuario = idAdmin, idDireccion__ciudad=nombreCiudad)
    return render(requets, 'polideportivo.html', {'polideportivo': polideportivo})

"""
def polideportivo(request, idAdmin, nombreCiudad):
    polideportivo = Polideportivo.objects.raw(
        "SELECT poli.*, admin.cargo, admin.nivelAcceso, usuario.username, "
        "direccion.ciudad, direccion.calleNumero, direccion.codigoPostal "
        "FROM sportHub_polideportivo poli "
        "INNER JOIN sportHub_administrador admin ON poli.idUsuario_id = admin.usuario_ptr_id "
        "INNER JOIN sportHub_usuario usuario ON admin.usuario_ptr_id = usuario.idUsuario "
        "INNER JOIN sportHub_direccion direccion ON poli.idDireccion_id = direccion.idDireccion "
        "WHERE poli.idUsuario_id = %s AND direccion.ciudad = %s",
        [idAdmin, nombreCiudad]
    )
    return render(request, 'polideportivo.html', {'polideportivo': polideportivo})
"""

    #Pistas filtradas por tipo y estado
@login_required
@permission_required('sportHub.view_pista', raise_exception=True)
def pistasFiltradas(request, nuevoTipo ,nuevoEstado):
    pistas = Pista.objects.filter(tipo=nuevoTipo,estado=nuevoEstado)
    return render(request,'pistasFiltradas.html', {'pistas':pistas})


"""
    def pistasFiltradas(request, nuevoTipo, nuevoEstado):
    pistas = Pista.objects.raw(
        "SELECT * FROM Pista WHERE tipo = %s AND estado = %s",
        [nuevoTipo, nuevoEstado]
    )
    return render(request, 'pistasFiltradas.html', {'pistas': pistas})
"""
    # Incidencias cuyo titulo o descripcion contenga el texto con sus vistas
@login_required
@permission_required('sportHub.view_incidencia', raise_exception=True)
def pistasConIncidencias(request, texto):
    incidencia = Pista.objects.prefetch_related('incidencias').filter(Q(incidencias__titulo__icontains=texto) | Q(incidencias__descripcion__icontains=texto) )
    return render(request, 'pistasConIncidencias.html', {'incidencia': incidencia, 'texto': texto})


"""
def pistasConIncidencias(request, texto):
    incidencia = Pista.objects.raw(
        "SELECT DISTINCT pista.* "
        "FROM sportHub_pista pista "
        "INNER JOIN sportHub_pista_incidencias pi ON pista.idPista = pi.pista_id "
        "INNER JOIN sportHub_incidencia inc ON pi.incidencia_id = inc.idIncidencia "
        "WHERE inc.titulo LIKE '%%' || %s || '%%' "
        "OR inc.descripcion LIKE '%%' || %s || '%%'",
        [texto, texto]
    )
    return render(request, 'pistasConIncidencias.html', {'incidencia': incidencia, 'texto': texto})
"""
    # Incidencia en un año en concreto
@login_required
@permission_required('sportHub.view_incidencia', raise_exception=True)
def incidenciasPorAno(request, ano):
    incidencias = Incidencia.objects.filter(fecha__year=ano).prefetch_related(Prefetch('pistas', queryset=Pista.objects.select_related('idPolideportivo', 'idSistema_Control', 'idUsuario'))).order_by('-fecha')
    return render(request, 'incidenciasPorAno.html', {'incidencias': incidencias,'ano': ano})
"""
    def incidenciasPorAno(request, ano):
    incidencias = Incidencia.objects.raw(
        "SELECT * FROM Incidencia WHERE YEAR(fecha) = %s ORDER BY fecha DESC",
        [ano]
    )
    return render(request, 'incidenciasPorAno.html', {'incidencias': incidencias, 'ano': ano})
    
"""

    # Precio AVG, MAX, MIN y el count de las pistas
@login_required
@permission_required('sportHub.view_pista', raise_exception=True)
def listaPrecios(request):
    precio = Pista.objects.aggregate(Avg("precioHora"), Max("precioHora"), Min("precioHora"), Count("idPista"))
    media = precio["precioHora__avg"]
    maximo = precio["precioHora__max"]
    minimo = precio["precioHora__min"]
    total = precio["idPista__count"]
    return render(request, 'listaPrecios.html', {"media": media,"maximo": maximo,"minimo": minimo,"total": total,})

"""
    SELECT 
    AVG(precioHora) AS media,
    MAX(precioHora) AS maximo,
    MIN(precioHora) AS minimo,
    COUNT(idPista) AS total
    FROM Pista;
"""


    # Incidencias que ningun trabajdor ha resuelto
@login_required
@permission_required('sportHub.view_resuelve', raise_exception=True)
def incidencias_sin_resolver(request):
    incidencias = Incidencia.objects.filter(resolutores__isnull=True)

    return render(request, 'incidencias_sin_resolver.html', {
        'incidencias': incidencias
    })
    
"""
    def incidencias_sin_resolver(request):
    incidencias = Incidencia.objects.raw(
        "SELECT * FROM Incidencia WHERE idIncidencia NOT IN (SELECT idIncidencia_id FROM Resuelve)"
    )

    return render(request, 'incidencias_sin_resolver.html', {
        'incidencias': incidencias
    })
"""
    # Notificaciones de un usuario ordenadas por fecha y solo salen los 5 primeros regisros
@login_required
@permission_required('sportHub.view_notificacion', raise_exception=True)
def notificaciones_usuario(request, id):
    # Cada usuario sólo puede ver SUS notificaciones (el administrador puede ver las de todos)
    if id != request.user.pk and not request.user.es_administrador:
        raise PermissionDenied("No puedes ver las notificaciones de otro usuario")
    notificaciones = Notificacion.objects.filter(destinatarios__idUsuario=id).order_by('-fecha_envio')[:5]
    return render(request, 'notificaciones_usuario.html', {
        'notificaciones': notificaciones
    })
   
"""
    def notificaciones_usuario(request, id):
    notificaciones = Notificacion.objects.raw(
        "SELECT Notificacion.* FROM Notificacion "
        "INNER JOIN Usuario_notificaciones ON Notificacion.idNotificacion = Usuario_notificaciones.notificacion_id "
        "WHERE Usuario_notificaciones.usuario_id = %s "
        "ORDER BY fecha_envio DESC",
        "LIMIT 5",
        [id]
    )

    return render(request, 'notificaciones_usuario.html', {
        'notificaciones': notificaciones
    })
"""
 
    # Trabajadores que tienen un descuento del 15 % y las incidencias que han ressuelto
@login_required
@permission_required('sportHub.view_trabajador', raise_exception=True)
def trabajadores_descuento(request):
    trabajadores = Trabajador.objects.filter(descuento__porcentaje__lt=15).prefetch_related('incidencias_resueltas')

    return render(request, 'trabajadores_descuento.html', {
        'trabajadores': trabajadores
    })
    
"""
    def trabajadores_descuento(request):
    trabajadores = Trabajador.objects.raw(
        "SELECT Usuario.* FROM Usuario "
        "INNER JOIN Trabajador ON Usuario.idUsuario = Trabajador.usuario_ptr_id "
        "INNER JOIN Descuento ON Trabajador.descuento_id = Descuento.idDescuento "
        "WHERE Descuento.porcentaje < %s",
        [15]
    )

    return render(request, 'trabajadores_descuento.html', {
        'trabajadores': trabajadores
    })
"""

    # Mostrar los trabajadores y las incidencias que han resuelto
@login_required
@permission_required('sportHub.view_trabajador', raise_exception=True)
def trabajadores_incidencias(request):
    trabajadores = Trabajador.objects.prefetch_related('incidencias_resueltas')

    return render(request, 'trabajadores_incidencias.html', {
        'trabajadores': trabajadores
    })
    
"""
def trabajadores_incidencias(request):
    trabajadores = Trabajador.objects.raw(
        "SELECT Usuario.* FROM Usuario "
        "INNER JOIN Trabajador ON Usuario.idUsuario = Trabajador.usuario_ptr_id "
        "INNER JOIN Resuelve ON Trabajador.usuario_ptr_id = Resuelve.idUsuario_id"
    )

    return render(request, 'trabajadores_incidencias.html', {
        'trabajadores': trabajadores
    })   

"""
@login_required
@permission_required('sportHub.view_usuario', raise_exception=True)
def buscar_usuarios(request):

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaUsuarioForm(request.GET)

        if formulario.is_valid():
            mensaje_busqueda = "Se ha buscado por los siguientes valores:\n"
            QSusuarios = Usuario.objects.all()

            texto = formulario.cleaned_data.get('texto')
            tipo = formulario.cleaned_data.get('tipo')
            fecha_desde = formulario.cleaned_data.get('fecha_alta_desde')

            if texto:
                QSusuarios = QSusuarios.filter(
                    Q(username__icontains=texto) | Q(first_name__icontains=texto) |
                    Q(last_name__icontains=texto) | Q(email__icontains=texto))
                mensaje_busqueda += f"Nombre, apellidos, usuario o correo que contenga: {texto}\n"

            if tipo == 'administrador':
                QSusuarios = QSusuarios.filter(administrador__isnull=False)
            elif tipo == 'trabajador':
                QSusuarios = QSusuarios.filter(trabajador__isnull=False)
            elif tipo == 'cliente':
                QSusuarios = QSusuarios.filter(cliente__isnull=False)
            if tipo:
                mensaje_busqueda += f"Tipo de usuario: {tipo}\n"

            if fecha_desde:
                QSusuarios = QSusuarios.filter(fechaAlta__gte=fecha_desde)
                mensaje_busqueda += f"Dado de alta desde: {fecha_desde.strftime('%d/%m/%Y')}\n"

            usuarios = QSusuarios.all()
            return render(request, 'resultado_busqueda_usuarios.html',
                          {'usuarios': usuarios, 'mensaje_busqueda': mensaje_busqueda})
    else:
        formulario = BusquedaAvanzadaUsuarioForm(None)

    return render(request, 'buscar_usuario.html', {'formulario': formulario})

@login_required
@permission_required('sportHub.view_direccion', raise_exception=True)
def buscar_direcciones(request):

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaDireccionForm(request.GET)

        if formulario.is_valid():
            mensaje_busqueda = "Se ha buscado por los siguientes valores:\n"
            QSdirecciones = Direccion.objects.all()

            ciudad = formulario.cleaned_data.get('ciudad')
            provincia = formulario.cleaned_data.get('provincia')
            codigo_postal = formulario.cleaned_data.get('codigo_postal')

            if ciudad:
                QSdirecciones = QSdirecciones.filter(ciudad__icontains=ciudad)
                mensaje_busqueda += f"Ciudad que contenga: {ciudad}\n"

            if provincia:
                QSdirecciones = QSdirecciones.filter(provincia__icontains=provincia)
                mensaje_busqueda += f"Provincia que contenga: {provincia}\n"

            if codigo_postal is not None:
                QSdirecciones = QSdirecciones.filter(codigoPostal=codigo_postal)
                mensaje_busqueda += f"Código postal: {codigo_postal}\n"

            direcciones = QSdirecciones.all()
            return render(request, 'resultado_busqueda_direcciones.html',
                          {'direcciones': direcciones, 'mensaje_busqueda': mensaje_busqueda})
    else:
        formulario = BusquedaAvanzadaDireccionForm(None)

    return render(request, 'buscar_direcciones.html', {'formulario': formulario})

@login_required
@permission_required('sportHub.view_incidencia', raise_exception=True)
def buscar_incidencias(request):

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaIncidenciaForm(request.GET)

        if formulario.is_valid():
            mensaje_busqueda = "Se ha buscado por los siguientes valores:\n"
            QSincidencias = Incidencia.objects.all()

            # Un cliente sólo busca entre las incidencias que ÉL ha reportado
            if request.user.es_cliente:
                QSincidencias = QSincidencias.filter(reportada_por=request.user)
                mensaje_busqueda += "Sólo tus incidencias reportadas\n"

            texto = formulario.cleaned_data.get('texto')
            num_pista = formulario.cleaned_data.get('num_pista')
            fecha_desde = formulario.cleaned_data.get('fecha_desde')

            if texto:
                QSincidencias = QSincidencias.filter(
                    Q(titulo__icontains=texto) | Q(descripcion__icontains=texto))
                mensaje_busqueda += f"Título o descripción que contengan: {texto}\n"

            if num_pista is not None:
                QSincidencias = QSincidencias.filter(num_pista=num_pista)
                mensaje_busqueda += f"Número de pista: {num_pista}\n"

            if fecha_desde is not None:
                QSincidencias = QSincidencias.filter(fecha__gte=fecha_desde)
                mensaje_busqueda += f"Fecha desde: {fecha_desde.strftime('%d/%m/%Y %H:%M')}\n"

            incidencias = QSincidencias.all()
            return render(request, 'resultado_busqueda_incidencias.html',
                          {'incidencias': incidencias, 'mensaje_busqueda': mensaje_busqueda})
    else:
        formulario = BusquedaAvanzadaIncidenciaForm(None)

    return render(request, 'buscar_incidencias.html', {'formulario': formulario})

@login_required
@permission_required('sportHub.view_resuelve', raise_exception=True)
def buscar_resoluciones(request):

    # Un trabajador sólo puede buscar entre SUS resoluciones
    solo_propias = request.user.es_trabajador

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaResuelveForm(request.GET, solo_propias=solo_propias)

        if formulario.is_valid():
            mensaje_busqueda = "Se ha buscado por los siguientes valores:\n"
            QSresoluciones = Resuelve.objects.select_related('idUsuario', 'idIncidencia')

            if solo_propias:
                QSresoluciones = QSresoluciones.filter(idUsuario=request.user.pk)
                mensaje_busqueda += "Sólo tus resoluciones\n"

            texto = formulario.cleaned_data.get('texto')
            trabajador = formulario.cleaned_data.get('trabajador')
            fecha_desde = formulario.cleaned_data.get('fecha_desde')

            if texto:
                QSresoluciones = QSresoluciones.filter(observaciones__icontains=texto)
                mensaje_busqueda += f"Observaciones que contengan: {texto}\n"

            if trabajador is not None:
                QSresoluciones = QSresoluciones.filter(idUsuario=trabajador)
                mensaje_busqueda += f"Trabajador: {trabajador.username}\n"

            if fecha_desde is not None:
                QSresoluciones = QSresoluciones.filter(fecha_resolver__date__gte=fecha_desde)
                mensaje_busqueda += f"Resuelta desde: {fecha_desde.strftime('%d/%m/%Y')}\n"

            resoluciones = QSresoluciones.all()
            return render(request, 'resultado_busqueda_resoluciones.html',
                          {'resoluciones': resoluciones, 'mensaje_busqueda': mensaje_busqueda})
    else:
        formulario = BusquedaAvanzadaResuelveForm(None, solo_propias=solo_propias)

    return render(request, 'buscar_resoluciones.html', {'formulario': formulario})

@login_required
@permission_required('sportHub.view_polideportivo', raise_exception=True)
def buscar_polideportivos(request):

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaPolideportivoForm(request.GET)

        if formulario.is_valid():
            mensaje_busqueda = "Se ha buscado por los siguientes valores:\n"
            QSpolideportivos = Polideportivo.objects.select_related('idUsuario', 'idDireccion')

            texto = formulario.cleaned_data.get('texto')
            hora_apertura = formulario.cleaned_data.get('hora_apertura')
            hora_cierre = formulario.cleaned_data.get('hora_cierre')

            if texto:
                QSpolideportivos = QSpolideportivos.filter(
                    Q(nombre__icontains=texto) | Q(descripcion__icontains=texto))
                mensaje_busqueda += f"Nombre o descripción que contengan: {texto}\n"

            if hora_apertura is not None:
                QSpolideportivos = QSpolideportivos.filter(hora_apertura__gte=hora_apertura)
                mensaje_busqueda += f"Hora de apertura desde: {hora_apertura.strftime('%H:%M')}\n"

            if hora_cierre is not None:
                QSpolideportivos = QSpolideportivos.filter(hora_cierre__lte=hora_cierre)
                mensaje_busqueda += f"Hora de cierre hasta: {hora_cierre.strftime('%H:%M')}\n"

            polideportivos = QSpolideportivos.all()
            return render(request, 'resultado_busqueda_polideportivos.html',
                          {'polideportivos': polideportivos, 'mensaje_busqueda': mensaje_busqueda})
    else:
        formulario = BusquedaAvanzadaPolideportivoForm(None)

    return render(request, 'buscar_polideportivos.html', {'formulario': formulario})

@login_required
@permission_required('sportHub.view_trabajador', raise_exception=True)
def buscar_trabajadores(request):

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaTrabajadorForm(request.GET)

        if formulario.is_valid():
            mensaje_busqueda = "Se ha buscado por los siguientes valores:\n"
            QStrabajadores = Trabajador.objects.select_related('descuento')

            texto = formulario.cleaned_data.get('texto')
            descuento_activo = formulario.cleaned_data.get('descuento_activo')
            fecha_desde = formulario.cleaned_data.get('fecha_contratacion_desde')

            if texto:
                QStrabajadores = QStrabajadores.filter(
                    Q(username__icontains=texto) | Q(first_name__icontains=texto) |
                    Q(last_name__icontains=texto) | Q(puesto__icontains=texto))
                mensaje_busqueda += f"Usuario, nombre, apellidos o puesto que contengan: {texto}\n"

            if descuento_activo is not None:
                QStrabajadores = QStrabajadores.filter(descuento__activo=descuento_activo)
                mensaje_busqueda += f"Descuento activo: {'Sí' if descuento_activo else 'No'}\n"

            if fecha_desde is not None:
                QStrabajadores = QStrabajadores.filter(fechaContratacion__gte=fecha_desde)
                mensaje_busqueda += f"Contratado desde: {fecha_desde.strftime('%d/%m/%Y')}\n"

            trabajadores = QStrabajadores.all()
            return render(request, 'resultado_busqueda_trabajadores.html',
                          {'trabajadores': trabajadores, 'mensaje_busqueda': mensaje_busqueda})
    else:
        formulario = BusquedaAvanzadaTrabajadorForm(None)

    return render(request, 'buscar_trabajadores.html', {'formulario': formulario})

@login_required
@permission_required('sportHub.add_direccion', raise_exception=True)
def crear_direccion(request):

    if request.method == 'POST':
        formulario = DireccionForm(request.POST)

        if formulario.is_valid():
            direccion = formulario.save(commit=False)
            direccion.creado_por = request.user        # usuario de la sesión
            direccion.save()
            messages.success(request, "Dirección creada correctamente")
            return redirect('index')

    else:
        formulario = DireccionForm()

    return render(request, 'crear_direccion.html', {'formulario': formulario})

@login_required
@permission_required('sportHub.add_polideportivo', raise_exception=True)
def crear_polideportivo(request):
    # El polideportivo lo gestiona el administrador que lo crea (usuario de la sesión)
    administrador = request.user.get_administrador()
    if administrador is None:
        messages.error(request, "Tu cuenta no tiene perfil de administrador de polideportivo")
        return redirect('index')

    if request.method == 'POST':
        formulario = PolideportivoCrearForm(request.POST, administrador=administrador)

        if formulario.is_valid():
            polideportivo = formulario.save(commit=False)
            polideportivo.idUsuario = administrador
            polideportivo.save()
            messages.success(request, "Polideportivo creado correctamente")
            return redirect('index')

    else:
        formulario = PolideportivoCrearForm(administrador=administrador)

    return render(request, 'crear_polideportivo.html', {'formulario': formulario})

@login_required
@permission_required('sportHub.add_incidencia', raise_exception=True)
def crear_incidencia(request):

    if request.method == 'POST':
        formulario = IncidenciaForm(request.POST)

        if formulario.is_valid():
            incidencia = formulario.save()
            # Relación "Reporta": la incidencia queda asociada al usuario de la sesión
            request.user.incidencias_reportadas.add(incidencia)
            messages.success(request, "Incidencia reportada correctamente")
            return redirect('index')

    else:
        formulario = IncidenciaForm()

    return render(request, 'crear_incidencia.html', {'formulario': formulario})

@login_required
@permission_required('sportHub.add_resuelve', raise_exception=True)
def crear_resolver_incidencia(request):
    # Sólo un trabajador resuelve incidencias, y el trabajador es el usuario de la sesión
    trabajador = request.user.get_trabajador()
    if trabajador is None:
        messages.error(request, "Sólo los trabajadores pueden resolver incidencias")
        return redirect('index')

    if request.method == 'POST':
        formulario = ResuelveForm(request.POST, trabajador=trabajador)

        if formulario.is_valid():
            resolucion = formulario.save(commit=False)
            resolucion.idUsuario = trabajador
            resolucion.save()
            messages.success(request, "Incidencia marcada como resuelta")
            return redirect('index')

    else:
        # El select de incidencias sólo ofrece las que este trabajador aún no ha resuelto
        formulario = ResuelveForm(trabajador=trabajador)

    return render(request, 'crear_resolver_incidencia.html', {'formulario': formulario})


@login_required
@permission_required('sportHub.view_usuario', raise_exception=True)
def lista_usuarios(request):
    usuarios = Usuario.objects.all()
    return render(request, 'lista_usuarios.html', {'usuarios': usuarios})


@login_required
@permission_required('sportHub.delete_usuario', raise_exception=True)
def usuario_eliminar(request, usuario_id):
    usuario = get_object_or_404(Usuario, pk=usuario_id)

    if usuario.pk == request.user.pk:
        messages.error(request, "No puedes eliminar tu propia cuenta")
        return redirect('lista_usuarios')

    if request.method == 'POST':
        descripcion = str(usuario)
        usuario.delete()
        messages.success(request, f"Usuario eliminado correctamente: {descripcion}")
        return redirect('lista_usuarios')

    formulario = UsuarioEliminarForm(instance=usuario)
    return render(request, 'eliminar_usuario.html', {'formulario': formulario, 'usuario': usuario})

@login_required
@permission_required('sportHub.view_direccion', raise_exception=True)
def lista_direcciones(request):
    direcciones = Direccion.objects.all()
    return render(request, 'lista_direcciones.html', {'direcciones': direcciones})


@login_required
@permission_required('sportHub.delete_direccion', raise_exception=True)
def direccion_eliminar(request, direccion_id):
    direccion = get_object_or_404(Direccion, pk=direccion_id)

    if request.method == 'POST':
        descripcion = str(direccion)
        direccion.delete()
        messages.success(request, f"Dirección eliminada correctamente: {descripcion}")
        return redirect('lista_direcciones')

    formulario = DireccionEliminarForm(instance=direccion)
    return render(request, 'eliminar_direccion.html', {'formulario': formulario, 'direccion': direccion})

@login_required
@permission_required('sportHub.view_resuelve', raise_exception=True)
def lista_resuelve(request):
    resoluciones = Resuelve.objects.select_related('idUsuario', 'idIncidencia')
    # Un trabajador sólo ve sus propias resoluciones
    if request.user.es_trabajador:
        resoluciones = resoluciones.filter(idUsuario=request.user.pk)
    return render(request, 'lista_resuelve.html', {'resoluciones': resoluciones})


@login_required
@permission_required('sportHub.delete_resuelve', raise_exception=True)
def resuelve_eliminar(request, resuelve_id):
    resuelve = get_object_or_404(Resuelve, pk=resuelve_id)

    if request.method == 'POST':
        descripcion = str(resuelve)
        resuelve.delete()
        messages.success(request, f"Resolución eliminada correctamente: {descripcion}")
        return redirect('lista_resuelve')

    formulario = ResuelveEliminarForm(instance=resuelve)
    return render(request, 'eliminar_resuelve.html', {'formulario': formulario, 'resuelve': resuelve})

@login_required
@permission_required('sportHub.view_incidencia', raise_exception=True)
def lista_incidencias(request):
    incidencias = Incidencia.objects.order_by('-fecha')
    # Un cliente sólo ve las incidencias que él ha reportado
    if request.user.es_cliente:
        incidencias = incidencias.filter(reportada_por=request.user)
    return render(request, 'lista_incidencias.html', {'incidencias': incidencias})


@login_required
@permission_required('sportHub.delete_incidencia', raise_exception=True)
def incidencia_eliminar(request, incidencia_id):
    incidencia = get_object_or_404(Incidencia, pk=incidencia_id)

    if request.method == 'POST':
        descripcion = str(incidencia)
        incidencia.delete()
        messages.success(request, f"Incidencia eliminada correctamente: {descripcion}")
        return redirect('lista_incidencias')

    formulario = IncidenciaEliminarForm(instance=incidencia)
    return render(request, 'eliminar_incidencia.html', {'formulario': formulario, 'incidencia': incidencia})

@login_required
@permission_required('sportHub.view_polideportivo', raise_exception=True)
def lista_polideportivos(request):
    polideportivos = Polideportivo.objects.select_related('idDireccion')
    return render(request, 'lista_polideportivos.html', {'polideportivos': polideportivos})


@login_required
@permission_required('sportHub.delete_polideportivo', raise_exception=True)
def polideportivo_eliminar(request, polideportivo_id):
    polideportivo = get_object_or_404(Polideportivo, pk=polideportivo_id)

    if request.method == 'POST':
        descripcion = str(polideportivo)
        polideportivo.delete()
        messages.success(request, f"Polideportivo eliminado correctamente: {descripcion}")
        return redirect('lista_polideportivos')

    formulario = PolideportivoEliminarForm(instance=polideportivo)
    return render(request, 'eliminar_polideportivo.html',
                  {'formulario': formulario, 'polideportivo': polideportivo})

@login_required
@permission_required('sportHub.view_trabajador', raise_exception=True)
def lista_trabajadores(request):
    trabajadores = Trabajador.objects.all()
    return render(request, 'lista_trabajadores.html', {'trabajadores': trabajadores})


@login_required
@permission_required('sportHub.delete_trabajador', raise_exception=True)
def trabajador_eliminar(request, trabajador_id):
    trabajador = get_object_or_404(Trabajador, pk=trabajador_id)

    if request.method == 'POST':
        descripcion = str(trabajador)
        trabajador.delete()
        messages.success(request, f"Trabajador eliminado correctamente: {descripcion}")
        return redirect('lista_trabajadores')

    formulario = TrabajadorEliminarForm(instance=trabajador)
    return render(request, 'eliminar_trabajador.html',
                  {'formulario': formulario, 'trabajador': trabajador})

@login_required
@permission_required('sportHub.change_usuario', raise_exception=True)
def actualizar_usuario(request, usuario_id):
    usuario = get_object_or_404(Usuario, pk=usuario_id)

    if request.method == 'POST':
        formulario = UsuarioForm(request.POST, instance=usuario)

        if formulario.is_valid():
            formulario.save()
            return redirect('index')
    else:
        formulario = UsuarioForm(instance=usuario)

    return render(request, 'actualizar_usuario.html', {
    'formulario': formulario,
    'usuario': usuario
})

@login_required
@permission_required('sportHub.change_direccion', raise_exception=True)
def actualizar_direccion(request, direccion_id):
    direccion = get_object_or_404(Direccion, pk=direccion_id)

    if request.method == 'POST':
        formulario = DireccionForm(request.POST, instance=direccion)

        if formulario.is_valid():
            formulario.save()
            return redirect('index')
    else:
        formulario = DireccionForm(instance=direccion)

    return render(request, 'actualizar_direccion.html', {
    'formulario': formulario,
    'direccion': direccion
})
    
@login_required
@permission_required('sportHub.change_polideportivo', raise_exception=True)
def actualizar_polideportivo(request, polideportivo_id):
    polideportivo = get_object_or_404(Polideportivo, pk=polideportivo_id)

    if request.method == 'POST':
        formulario = PolideportivoForm(request.POST, instance=polideportivo)
        if formulario.is_valid():
            formulario.save()
            return redirect('index')
    else:
        formulario = PolideportivoForm(instance=polideportivo)

    return render(request, 'actualizar_polideportivo.html', {
        'formulario': formulario,
        'polideportivo': polideportivo
    })
    
@login_required
@permission_required('sportHub.change_incidencia', raise_exception=True)
def actualizar_incidencia(request, incidencia_id):
    incidencia = get_object_or_404(Incidencia, pk=incidencia_id)

    if request.method == 'POST':
        formulario = IncidenciaForm(request.POST, instance=incidencia)
        if formulario.is_valid():
            formulario.save()
            return redirect('index')
    else:
        formulario = IncidenciaForm(instance=incidencia)

    return render(request, 'actualizar_incidencia.html', {
        'formulario': formulario,
        'incidencia': incidencia
    })

@login_required
@permission_required('sportHub.change_trabajador', raise_exception=True)
def actualizar_trabajador(request, trabajador_id):
    trabajador = get_object_or_404(Trabajador, pk=trabajador_id)

    if request.method == 'POST':
        formulario = TrabajadorForm(request.POST, instance=trabajador)
        if formulario.is_valid():
            formulario.save()
            return redirect('index')
    else:
        formulario = TrabajadorForm(instance=trabajador)

    return render(request, 'actualizar_trabajador.html', {
        'formulario': formulario,
        'trabajador': trabajador
    })

@login_required
@permission_required('sportHub.change_resuelve', raise_exception=True)
def actualizar_resolver(request, resolver_id):
    resolver = get_object_or_404(Resuelve, pk=resolver_id)

    # Un trabajador sólo puede modificar SUS resoluciones; el administrador cualquiera
    if request.user.es_trabajador:
        if resolver.idUsuario_id != request.user.pk:
            raise PermissionDenied("Sólo puedes editar tus propias resoluciones")
        trabajador = request.user.get_trabajador()
    else:
        trabajador = None

    if request.method == 'POST':
        formulario = ResuelveForm(request.POST, instance=resolver, trabajador=trabajador)
        if formulario.is_valid():
            formulario.save()
            return redirect('index')
    else:
        formulario = ResuelveForm(instance=resolver, trabajador=trabajador)

    return render(request, 'actualizar_resolver.html', {
        'formulario': formulario,
        'resolver': resolver
    })

    
def mi_error_400(request,exception=None):
    return render(request, 'errores/400.html',None,None,400)

def mi_error_403(request,exception=None):
    return render(request, 'errores/403.html',None,None,403)

def mi_error_404(request,exception=None):
    return render(request, 'errores/404.html',None,None,404)

def mi_error_500(request):
    return render(request, 'errores/500.html',None,None,500)


# VISTAS TEMPORALES PARA PROBAR LOS ERRORES

@login_required
@permission_required('sportHub.view_administrador', raise_exception=True)
def probar_400(request):
    raise SuspiciousOperation("Prueba intencional del error 400")

@login_required
@permission_required('sportHub.view_administrador', raise_exception=True)
def probar_403(request):
    raise PermissionDenied("Prueba intencional del error 403")

@login_required
@permission_required('sportHub.view_administrador', raise_exception=True)
def probar_404(request):
    raise Http404("Prueba intencional del error 404")

@login_required
@permission_required('sportHub.view_administrador', raise_exception=True)
def probar_500(request):
    resultado = 1 / 0  # Esto fuerza un error 500 
    return render(request, 'inicio.html')
