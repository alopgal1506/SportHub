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
   path('usuarios/editar/<int:usuario_id>/', views.actualizar_usuario, name='actualizar_usuario'),
   path('direccion/editar/<int:direccion_id>/', views.actualizar_direccion, name='actualizar_direccion'),
   path('polideportivo/editar/<int:polideportivo_id>/', views.actualizar_polideportivo, name='actualizar_polideportivo'),
   path('incidencia/editar/<int:incidencia_id>/', views.actualizar_incidencia, name='actualizar_incidencia'),
   path('trabajador/editar/<int:trabajador_id>/', views.actualizar_trabajador, name='actualizar_trabajador'),
   path('resolver/editar/<int:resolver_id>/', views.actualizar_resolver, name='actualizar_resolver'),   
   path('probar-400/', views.probar_400, name='probar_400'),
   path('probar-403/', views.probar_403, name='probar_403'),
   path('probar-404/', views.probar_404, name='probar_404'),
   path('probar-500/', views.probar_500, name='probar_500'),
]