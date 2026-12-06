from django.urls import path,  re_path
from . import views


urlpatterns = [
   path('', views.index, name='index'),
   path('pistas/disponibles/<int:idPoli>/<str:nuevoEstado>/', views.pistasDisponibles, name='pistasDisponibles'),
   path('polideportivo/<int:idAdmin>/<str:nombreCiudad>/', views.polideportivo, name='polideportivo'),
   path('pistas/<str:nuevoTipo>/<str:nuevoEstado>/', views.pistasFiltradas, name='pistasFiltradas'),
   path('incidencia/<str:texto>/', views.pistasConIncidencias, name='pistasConIncidencias'),
   re_path(r'^incidencias/ano/(\d{4})/$', views.incidenciasPorAno, name='incidenciasPorAno'),
   path('precios/', views.listaPrecios, name='listaPrecios'),
   path('incidencias/sin-resolver/', views.incidencias_sin_resolver, name='incidencias_sin_resolver'),
   path('notificaciones/<int:id>/', views.notificaciones_usuario, name='notificaciones_usuario'),
   path('trabajadores/descuento/', views.trabajadores_descuento, name='trabajadores_descuento'),
   path('trabajadores/incidencias/', views.trabajadores_incidencias, name='trabajadores_incidencias'),
   path('lista_usuarios/', views.lista_usuarios, name='lista_usuarios'),
   path('eliminar/usuario/<int:usuario_id>/', views.usuario_eliminar, name='usuario_eliminar'),
   path('lista_direcciones/', views.lista_direcciones, name='lista_direcciones'),
   path('eliminar/direccion/<int:direccion_id>/', views.direccion_eliminar, name='direccion_eliminar'),
   path('lista_resuelve/', views.lista_resuelve, name='lista_resuelve'),
   path('eliminar/resuelve/<int:resuelve_id>/', views.resuelve_eliminar, name='resuelve_eliminar'),
   path('lista_incidencias/', views.lista_incidencias, name='lista_incidencias'),
   path('eliminar/incidencia/<int:incidencia_id>/', views.incidencia_eliminar, name='incidencia_eliminar'),
   path('lista_polideportivos/', views.lista_polideportivos, name='lista_polideportivos'),
   path('eliminar/polideportivo/<int:polideportivo_id>/', views.polideportivo_eliminar, name='polideportivo_eliminar'),
   path('lista_trabajadores/', views.lista_trabajadores, name='lista_trabajadores'),
   path('eliminar/trabajador/<int:trabajador_id>/', views.trabajador_eliminar, name='trabajador_eliminar'),
   path('probar-400/', views.probar_400, name='probar_400'),
   path('probar-403/', views.probar_403, name='probar_403'),
   path('probar-404/', views.probar_404, name='probar_404'),
   path('probar-500/', views.probar_500, name='probar_500'),
]