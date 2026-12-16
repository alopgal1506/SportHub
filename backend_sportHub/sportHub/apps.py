from django.apps import AppConfig
from django.db.models.signals import post_migrate


PERMISOS_GRUPOS = {
    'clientes': [
        'view_pista', 'view_polideportivo',
        'view_incidencia', 'add_incidencia',
        'view_notificacion',
    ],
    'trabajadores': [
        'view_pista', 'view_polideportivo',
        'view_incidencia',
        'view_resuelve', 'add_resuelve', 'change_resuelve',
        'view_notificacion',
    ],
    # El administrado no puede resolver incidencias
    'administradores': 'TODOS',
}


def crear_grupos(sender, **kwargs):
    from django.contrib.auth.models import Group, Permission

    permisos_app = Permission.objects.filter(content_type__app_label='sportHub')
    for nombre, codenames in PERMISOS_GRUPOS.items():
        grupo, _ = Group.objects.get_or_create(name=nombre)
        if codenames == 'TODOS':
            permisos = permisos_app.exclude(codename__in=['add_resuelve'])
        else:
            permisos = permisos_app.filter(codename__in=codenames)
        grupo.permissions.set(permisos)


class SporthubConfig(AppConfig):
    name = 'sportHub'

    def ready(self):
        post_migrate.connect(crear_grupos, sender=self)
