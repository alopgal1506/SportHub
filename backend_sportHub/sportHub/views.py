from django.shortcuts import render, redirect, get_object_or_404
from django.shortcuts import redirect, render
from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.db.models import Avg, Max, Min, Count
from django.views.defaults import page_not_found
from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.http import Http404
from django.contrib.auth.decorators import login_required, permission_required

from datetime import datetime
from .models import Pista, Polideportivo, Notificacion,Cliente, Resuelve, Trabajador,Usuario, Administrador, Direccion, Incidencia

from .models import Pista, Polideportivo, Notificacion, Trabajador,Usuario, Administrador, Direccion, Incidencia, Resuelve

from django.db.models import Q
from django.db.models import Prefetch
from .forms import UsuarioForm, DireccionForm, PolideportivoForm, IncidenciaForm, TrabajadorForm, ResuelveForm, RegistroForm
from django.contrib import messages

from .forms import IncidenciaEliminarForm, PolideportivoEliminarForm, ResuelveEliminarForm,DireccionEliminarForm, TrabajadorEliminarForm, UsuarioEliminarForm

from .models import Pista, Polideportivo, Notificacion, Resuelve, Trabajador,Usuario, Administrador, Direccion, Incidencia
from django.db.models import Q
from django.db.models import Prefetch
from .forms import BusquedaAvanzadaDireccionForm, BusquedaAvanzadaIncidenciaForm, BusquedaAvanzadaPolideportivoForm, BusquedaAvanzadaResuelveForm, BusquedaAvanzadaTrabajadorForm, BusquedaAvanzadaUsuarioForm

def es_admin(user):
    return user.is_superuser or user.rol == Usuario.ADMINISTRADOR

# Create your views here.
def index(request):
    if "fecha_inicio" not in request.session:
        request.session["fecha_inicio"] = datetime.now().strftime('%d/%m/%Y %H:%M')

    return render(request, 'index.html')

    # Mostar todas las pistas disponibles de un polideportivo
@permission_required('sportHub.view_pista')
def pistasDisponibles(request, idPoli, nuevoEstado):
    pistas = Pista.objects.select_related("idPolideportivo").filter(idPolideportivo = idPoli, estado = nuevoEstado)
    return render(request,'pistasDisponibles.html',{'pistas':pistas})


"""
def pistasDisponibles(request, idPoli, nuevoEstado):
    pistas = Pista.objects.raw(
        "SELECT pista.*, polideportivo.nombre, usuario.nombreUsuario "
        "FROM sportHub_pista pista "
        "INNER JOIN sportHub_polideportivo polideportivo ON pista.idPolideportivo_id = polideportivo.idPolideportivo "
        "LEFT JOIN sportHub_usuario usuario ON pista.idUsuario_id = usuario.idUsuario "
        "WHERE pista.idPolideportivo_id = %s AND pista.estado = %s",
        [idPoli, nuevoEstado]
    )
    return render(request, 'pistasDisponibles.html', {'pistas': pistas})
"""

    #Mostrar todos los polideportivos que administra un administardor en una ciudad en concreto
@permission_required('sportHub.view_polideportivo')
def polideportivo(requets, idAdmin, nombreCiudad):
    polideportivo = Polideportivo.objects.select_related('idUsuario', 'idDireccion').filter(idUsuario = idAdmin, idDireccion__ciudad=nombreCiudad)
    return render(requets, 'polideportivo.html', {'polideportivo': polideportivo})

"""
def polideportivo(request, idAdmin, nombreCiudad):
    polideportivo = Polideportivo.objects.raw(
        "SELECT poli.*, admin.cargo, admin.nivelAcceso, usuario.nombreUsuario, "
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
@permission_required('sportHub.view_pista')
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
@permission_required('sportHub.view_pista')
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
@permission_required('sportHub.view_resuelve')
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
@permission_required('sportHub.view_pista')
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
@permission_required('sportHub.view_resuelve')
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
@permission_required('sportHub.view_notificacion')
def notificaciones_usuario(request, id):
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
@permission_required('sportHub.view_trabajador')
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
@permission_required('sportHub.view_trabajador')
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
@permission_required('sportHub.view_usuario')
def buscar_usuarios(request):

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaUsuarioForm(request.GET)

        if formulario.is_valid():
            mensaje_busqueda = "Se ha buscado por los siguientes valores:\n"
            QSusuarios = Usuario.objects.all()

            # Filtro por usuario logueado: solo los administradores ven a todos
            if not es_admin(request.user):
                QSusuarios = QSusuarios.filter(pk=request.user.pk)
                mensaje_busqueda += "Solo se muestran tus propios datos.\n"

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
            elif tipo == 'normal':
                QSusuarios = QSusuarios.filter(administrador__isnull=True, trabajador__isnull=True)
            if tipo:
                mensaje_busqueda += f"Tipo de usuario: {tipo}\n"

            if fecha_desde:
                QSusuarios = QSusuarios.filter(date_joined__date__gte=fecha_desde)
                mensaje_busqueda += f"Dado de alta desde: {fecha_desde.strftime('%d/%m/%Y')}\n"

            usuarios = QSusuarios.all()
            return render(request, 'resultado_busqueda_usuarios.html',
                          {'usuarios': usuarios, 'mensaje_busqueda': mensaje_busqueda})
    else:
        formulario = BusquedaAvanzadaUsuarioForm(None)

    return render(request, 'buscar_usuario.html', {'formulario': formulario})

@permission_required('sportHub.view_direccion')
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

@permission_required('sportHub.view_incidencia')
def buscar_incidencias(request):

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaIncidenciaForm(request.GET)

        if formulario.is_valid():
            mensaje_busqueda = "Se ha buscado por los siguientes valores:\n"
            QSincidencias = Incidencia.objects.all()
            if request.user.rol == Usuario.CLIENTE and not request.user.is_superuser:
                QSincidencias = QSincidencias.filter(reportada_por=request.user)
                mensaje_busqueda += "Solo se muestran las incidencias que has reportado.\n"
                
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

@permission_required('sportHub.view_resuelve')
def buscar_resoluciones(request):
    es_trabajador = request.user.rol == Usuario.TRABAJADOR and not request.user.is_superuser

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaResuelveForm(request.GET)
        if es_trabajador:
            formulario.fields['trabajador'].queryset = Trabajador.objects.filter(usuario=request.user)

        if formulario.is_valid():
            mensaje_busqueda = "Se ha buscado por los siguientes valores:\n"
            QSresoluciones = Resuelve.objects.select_related(
                'idUsuario__usuario', 'idIncidencia')

            # Filtro por usuario logueado
            if es_trabajador:
                QSresoluciones = QSresoluciones.filter(idUsuario__usuario=request.user)
                mensaje_busqueda += "Solo se muestran tus resoluciones.\n"

            texto = formulario.cleaned_data.get('texto')
            trabajador = formulario.cleaned_data.get('trabajador')
            fecha_desde = formulario.cleaned_data.get('fecha_desde')

            if texto:
                QSresoluciones = QSresoluciones.filter(observaciones__icontains=texto)
                mensaje_busqueda += f"Observaciones que contengan: {texto}\n"

            if trabajador is not None:
                QSresoluciones = QSresoluciones.filter(idUsuario=trabajador)
                mensaje_busqueda += f"Trabajador: {trabajador.usuario.username}\n"

            if fecha_desde is not None:
                QSresoluciones = QSresoluciones.filter(fecha_resolver__date__gte=fecha_desde)
                mensaje_busqueda += f"Resuelta desde: {fecha_desde.strftime('%d/%m/%Y')}\n"

            resoluciones = QSresoluciones.all()
            return render(request, 'resultado_busqueda_resoluciones.html',
                          {'resoluciones': resoluciones, 'mensaje_busqueda': mensaje_busqueda})
    else:
        formulario = BusquedaAvanzadaResuelveForm(None)
        if es_trabajador:
            formulario.fields['trabajador'].queryset = Trabajador.objects.filter(usuario=request.user)

    return render(request, 'buscar_resoluciones.html', {'formulario': formulario})

@permission_required('sportHub.view_polideportivo')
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

@permission_required('sportHub.view_trabajador')
def buscar_trabajadores(request):

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaTrabajadorForm(request.GET)

        if formulario.is_valid():
            mensaje_busqueda = "Se ha buscado por los siguientes valores:\n"
            QStrabajadores = Trabajador.objects.select_related('descuento', 'usuario')

            # Filtro por usuario logueado
            if request.user.rol == Usuario.TRABAJADOR and not request.user.is_superuser:
                QStrabajadores = QStrabajadores.filter(usuario=request.user)
                mensaje_busqueda += "Solo se muestran tus datos de trabajador.\n"

            texto = formulario.cleaned_data.get('texto')
            descuento_activo = formulario.cleaned_data.get('descuento_activo')
            fecha_desde = formulario.cleaned_data.get('fecha_contratacion_desde')

            if texto:
                QStrabajadores = QStrabajadores.filter(
                    Q(usuario__username__icontains=texto) | Q(usuario__first_name__icontains=texto) |
                    Q(usuario__last_name__icontains=texto) | Q(puesto__icontains=texto))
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

@permission_required('sportHub.add_usuario')
def crear_usuario(request):
    if request.method == 'POST':
        formulario = UsuarioForm(request.POST)
        if formulario.is_valid():
            formulario.instance.creado_por = request.user
            formulario.save()
            return redirect('index')
    else:
        formulario = UsuarioForm()
    return render(request, 'crear_usuario.html', {'formulario': formulario})

@permission_required('sportHub.add_direccion')
def crear_direccion(request):
    if request.method == 'POST':
        formulario = DireccionForm(request.POST)
        if formulario.is_valid():
            formulario.instance.creado_por = request.user
            formulario.save()
            return redirect('index')
    else:
        formulario = DireccionForm()
    return render(request, 'crear_direccion.html', {'formulario': formulario})

@permission_required('sportHub.add_polideportivo')
def crear_polideportivo(request):
    if request.method == 'POST':
        formulario = PolideportivoForm(request.POST)
        if formulario.is_valid():
            formulario.instance.creado_por = request.user
            formulario.save()
            return redirect('index')
    else:
        formulario = PolideportivoForm()
    return render(request, 'crear_polideportivo.html', {'formulario': formulario})

@permission_required('sportHub.add_incidencia')
def crear_incidencia(request):
    if request.method == 'POST':
        formulario = IncidenciaForm(request.POST)
        if formulario.is_valid():
            formulario.instance.creado_por = request.user
            formulario.save()
            return redirect('index')
    else:
        formulario = IncidenciaForm()
    return render(request, 'crear_incidencia.html', {'formulario': formulario})


@permission_required('sportHub.add_trabajador')
def crear_trabajador(request):
    if request.method == 'POST':
        formulario = TrabajadorForm(request.POST)
        if formulario.is_valid():
            formulario.instance.creado_por = request.user
            formulario.save()
            return redirect('index')
    else:
        formulario = TrabajadorForm()
    return render(request, 'crear_trabajador.html', {'formulario': formulario})


@permission_required('sportHub.add_resuelve')
def crear_resolver_incidencia(request):
    if request.method == 'POST':
        formulario = ResuelveForm(request.POST, request=request)
        if formulario.is_valid():
            formulario.instance.creado_por = request.user
            formulario.save()
            return redirect('index')
    else:
        formulario = ResuelveForm(request=request)
    return render(request, 'crear_resolver_incidencia.html', {'formulario': formulario})

@permission_required('sportHub.view_usuario')
def lista_usuarios(request):
    usuarios = Usuario.objects.all()
    return render(request, 'lista_usuarios.html', {'usuarios': usuarios})


@permission_required('sportHub.delete_usuario')
def usuario_eliminar(request, usuario_id):
    usuario = get_object_or_404(Usuario, pk=usuario_id)

    if request.method == 'POST':
        descripcion = str(usuario)
        usuario.delete()
        messages.success(request, f"Usuario eliminado correctamente: {descripcion}")
        return redirect('lista_usuarios')

    formulario = UsuarioEliminarForm(instance=usuario)
    return render(request, 'eliminar_usuario.html', {'formulario': formulario, 'usuario': usuario})

@permission_required('sportHub.view_direccion')
def lista_direcciones(request):
    direcciones = Direccion.objects.all()
    return render(request, 'lista_direcciones.html', {'direcciones': direcciones})


@permission_required('sportHub.delete_direccion')
def direccion_eliminar(request, direccion_id):
    direccion = get_object_or_404(Direccion, pk=direccion_id)

    if request.method == 'POST':
        descripcion = str(direccion)
        direccion.delete()
        messages.success(request, f"Dirección eliminada correctamente: {descripcion}")
        return redirect('lista_direcciones')

    formulario = DireccionEliminarForm(instance=direccion)
    return render(request, 'eliminar_direccion.html', {'formulario': formulario, 'direccion': direccion})

@permission_required('sportHub.view_resuelve')
def lista_resuelve(request):
    resoluciones = Resuelve.objects.select_related('idUsuario', 'idIncidencia')
    return render(request, 'lista_resuelve.html', {'resoluciones': resoluciones})


@permission_required('sportHub.delete_resuelve')
def resuelve_eliminar(request, resuelve_id):
    resuelve = get_object_or_404(Resuelve, pk=resuelve_id)

    if request.method == 'POST':
        descripcion = str(resuelve)
        resuelve.delete()
        messages.success(request, f"Resolución eliminada correctamente: {descripcion}")
        return redirect('lista_resuelve')

    formulario = ResuelveEliminarForm(instance=resuelve)
    return render(request, 'eliminar_resuelve.html', {'formulario': formulario, 'resuelve': resuelve})

@permission_required('sportHub.view_incidencia')
def lista_incidencias(request):
    incidencias = Incidencia.objects.order_by('-fecha')
    return render(request, 'lista_incidencias.html', {'incidencias': incidencias})


@permission_required('sportHub.delete_incidencia')
def incidencia_eliminar(request, incidencia_id):
    incidencia = get_object_or_404(Incidencia, pk=incidencia_id)

    if request.method == 'POST':
        descripcion = str(incidencia)
        incidencia.delete()
        messages.success(request, f"Incidencia eliminada correctamente: {descripcion}")
        return redirect('lista_incidencias')

    formulario = IncidenciaEliminarForm(instance=incidencia)
    return render(request, 'eliminar_incidencia.html', {'formulario': formulario, 'incidencia': incidencia})

@permission_required('sportHub.view_polideportivo')
def lista_polideportivos(request):
    polideportivos = Polideportivo.objects.select_related('idDireccion')
    return render(request, 'lista_polideportivos.html', {'polideportivos': polideportivos})


@permission_required('sportHub.delete_polideportivo')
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

@permission_required('sportHub.view_trabajador')
def lista_trabajadores(request):
    trabajadores = Trabajador.objects.all()
    return render(request, 'lista_trabajadores.html', {'trabajadores': trabajadores})


@permission_required('sportHub.delete_trabajador')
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
def actualizar_usuario(request, usuario_id):
    usuario = get_object_or_404(Usuario, pk=usuario_id)

    # Solo puede editar su propio perfil o el administrador
    es_propio = request.user.pk == usuario.pk
    if not es_propio and not request.user.has_perm('sportHub.change_usuario'):
        raise PermissionDenied

    if request.method == 'POST':
        formulario = UsuarioForm(request.POST, instance=usuario)

        # Un usuario sin permiso de gestión no puede cambiarse el rol
        if not request.user.has_perm('sportHub.change_usuario'):
            formulario.fields.pop('rol', None)

        if formulario.is_valid():
            formulario.save()
            return redirect('index')
    else:
        formulario = UsuarioForm(instance=usuario)
        if not request.user.has_perm('sportHub.change_usuario'):
            formulario.fields.pop('rol', None)

    return render(request, 'actualizar_usuario.html', {
        'formulario': formulario,
        'usuario': usuario
    })

@permission_required('sportHub.change_direccion')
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
    
@permission_required('sportHub.change_polideportivo')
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
    
@permission_required('sportHub.change_incidencia')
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

@permission_required('sportHub.change_trabajador')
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

@permission_required('sportHub.change_resuelve')
def actualizar_resolver(request, resolver_id):
    resolver = get_object_or_404(Resuelve, pk=resolver_id)

    if request.method == 'POST':
        formulario = ResuelveForm(request.POST, instance=resolver, request=request)
        if formulario.is_valid():
            formulario.save()
            return redirect('index')
    else:
        formulario = ResuelveForm(instance=resolver, request=request)

    return render(request, 'actualizar_resolver.html', {
        'formulario': formulario,
        'resolver': resolver
    })
    
def registrar_usuario(request):
    if request.method == 'POST':
        formulario = RegistroForm(request.POST)

        if formulario.is_valid():
            user = formulario.save()
            datos = formulario.cleaned_data
            rol = int(datos.get('rol'))

            if rol == Usuario.CLIENTE:
                Group.objects.get(name='Clientes').user_set.add(user)
                Cliente.objects.create(
                    usuario=user,
                    fecha_nacimiento=datos['fecha_nacimiento'],
                    deporte_favorito=datos['deporte_favorito'],
                )

            elif rol == Usuario.TRABAJADOR:
                Group.objects.get(name='Trabajadores').user_set.add(user)
                Trabajador.objects.create(
                    usuario=user,
                    puesto=datos['puesto'],
                    codigoDescuento=datos['codigoDescuento'],
                    fechaContratacion=datos['fechaContratacion'],
                    descuento=datos['descuento'],
                    creado_por=user,
                )

            login(request, user)
            return redirect('index')

    else:
        formulario = RegistroForm()

    return render(request, 'registration/signup.html', {
        'formulario': formulario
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

def probar_400(request):
    raise SuspiciousOperation("Prueba intencional del error 400")

def probar_403(request):
    raise PermissionDenied("Prueba intencional del error 403")

def probar_404(request):
    raise Http404("Prueba intencional del error 404")

def probar_500(request):
    resultado = 1 / 0  # Esto fuerza un error 500 
    return render(request, 'inicio.html')