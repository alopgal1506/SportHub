from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Avg, Max, Min, Count
from django.views.defaults import page_not_found
from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.http import Http404

from .models import Pista, Polideportivo, Notificacion, Resuelve, Trabajador,Usuario, Administrador, Direccion, Incidencia

from .models import Pista, Polideportivo, Notificacion, Trabajador,Usuario, Administrador, Direccion, Incidencia, Resuelve

from django.db.models import Q
from django.db.models import Prefetch
from .forms import UsuarioForm, DireccionForm, PolideportivoForm, IncidenciaForm, TrabajadorForm, ResuelveForm
from django.contrib import messages

from .forms import IncidenciaEliminarForm, PolideportivoEliminarForm, ResuelveEliminarForm,DireccionEliminarForm, TrabajadorEliminarForm, UsuarioEliminarForm



# Create your views here.
def index(request):
    return render(request, 'index.html')

    # Mostar todas las pistas disponibles de un polideportivo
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

def crear_usuario(request):

    if request.method == 'POST':
        formulario = UsuarioForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect('index')

    else:
        formulario = UsuarioForm()

    return render(request, 'crear_usuario.html', {'formulario': formulario})

def crear_direccion(request):

    if request.method == 'POST':
        formulario = DireccionForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect('index')

    else:
        formulario = DireccionForm()

    return render(request, 'crear_direccion.html', {'formulario': formulario})

def crear_polideportivo(request):

    if request.method == 'POST':
        formulario = PolideportivoForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect('index')

    else:
        formulario = PolideportivoForm()

    return render(request, 'crear_polideportivo.html', {'formulario': formulario})

def crear_incidencia(request):

    if request.method == 'POST':
        formulario = IncidenciaForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect('index')

    else:
        formulario = IncidenciaForm()

    return render(request, 'crear_incidencia.html', {'formulario': formulario})

def crear_trabajador(request):

    if request.method == 'POST':
        formulario = TrabajadorForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect('index')

    else:
        formulario = TrabajadorForm()

    return render(request, 'crear_trabajador.html', {'formulario': formulario})

def crear_resolver_incidencia(request):

    if request.method == 'POST':
        formulario = ResuelveForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect('index')

    else:
        formulario = ResuelveForm()

    return render(request, 'crear_resolver_incidencia.html', {'formulario': formulario})


def lista_usuarios(request):
    usuarios = Usuario.objects.all()
    return render(request, 'lista_usuarios.html', {'usuarios': usuarios})


def usuario_eliminar(request, usuario_id):
    usuario = get_object_or_404(Usuario, pk=usuario_id)

    if request.method == 'POST':
        descripcion = str(usuario)
        usuario.delete()
        messages.success(request, f"Usuario eliminado correctamente: {descripcion}")
        return redirect('lista_usuarios')

    formulario = UsuarioEliminarForm(instance=usuario)
    return render(request, 'eliminar_usuario.html', {'formulario': formulario, 'usuario': usuario})

def lista_direcciones(request):
    direcciones = Direccion.objects.all()
    return render(request, 'lista_direcciones.html', {'direcciones': direcciones})


def direccion_eliminar(request, direccion_id):
    direccion = get_object_or_404(Direccion, pk=direccion_id)

    if request.method == 'POST':
        descripcion = str(direccion)
        direccion.delete()
        messages.success(request, f"Dirección eliminada correctamente: {descripcion}")
        return redirect('lista_direcciones')

    formulario = DireccionEliminarForm(instance=direccion)
    return render(request, 'eliminar_direccion.html', {'formulario': formulario, 'direccion': direccion})

def lista_resuelve(request):
    resoluciones = Resuelve.objects.select_related('idUsuario', 'idIncidencia')
    return render(request, 'lista_resuelve.html', {'resoluciones': resoluciones})


def resuelve_eliminar(request, resuelve_id):
    resuelve = get_object_or_404(Resuelve, pk=resuelve_id)

    if request.method == 'POST':
        descripcion = str(resuelve)
        resuelve.delete()
        messages.success(request, f"Resolución eliminada correctamente: {descripcion}")
        return redirect('lista_resuelve')

    formulario = ResuelveEliminarForm(instance=resuelve)
    return render(request, 'eliminar_resuelve.html', {'formulario': formulario, 'resuelve': resuelve})

def lista_incidencias(request):
    incidencias = Incidencia.objects.order_by('-fecha')
    return render(request, 'lista_incidencias.html', {'incidencias': incidencias})


def incidencia_eliminar(request, incidencia_id):
    incidencia = get_object_or_404(Incidencia, pk=incidencia_id)

    if request.method == 'POST':
        descripcion = str(incidencia)
        incidencia.delete()
        messages.success(request, f"Incidencia eliminada correctamente: {descripcion}")
        return redirect('lista_incidencias')

    formulario = IncidenciaEliminarForm(instance=incidencia)
    return render(request, 'eliminar_incidencia.html', {'formulario': formulario, 'incidencia': incidencia})

def lista_polideportivos(request):
    polideportivos = Polideportivo.objects.select_related('idDireccion')
    return render(request, 'lista_polideportivos.html', {'polideportivos': polideportivos})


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

def lista_trabajadores(request):
    trabajadores = Trabajador.objects.all()
    return render(request, 'lista_trabajadores.html', {'trabajadores': trabajadores})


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

def actualizar_resolver(request, resolver_id):
    resolver = get_object_or_404(Resuelve, pk=resolver_id)

    if request.method == 'POST':
        formulario = ResuelveForm(request.POST, instance=resolver)
        if formulario.is_valid():
            formulario.save()
            return redirect('index')
    else:
        formulario = ResuelveForm(instance=resolver)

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

def probar_400(request):
    raise SuspiciousOperation("Prueba intencional del error 400")

def probar_403(request):
    raise PermissionDenied("Prueba intencional del error 403")

def probar_404(request):
    raise Http404("Prueba intencional del error 404")

def probar_500(request):
    resultado = 1 / 0  # Esto fuerza un error 500 
    return render(request, 'inicio.html')
