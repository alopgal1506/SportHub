from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (Usuario, Administrador, Cliente, Descuento, Trabajador, Direccion, Notificacion,
                     Sistema_Control, Polideportivo, Incidencia, Pista, Resuelve)


class UsuarioAdmin(UserAdmin):
    """Admin de usuarios (con contraseña cifrada). Cada tipo de usuario añade sus campos."""
    campos_extra = ()

    fieldsets = UserAdmin.fieldsets + (
        ('SportHub', {'fields': ('rol', 'dni', 'telefono', 'fechaAlta', 'notificaciones', 'incidencias_reportadas')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('SportHub', {'fields': ('email', 'dni', 'telefono')}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'rol', 'is_staff')
    list_filter = UserAdmin.list_filter + ('rol',)


class AdministradorAdmin(UsuarioAdmin):
    fieldsets = UsuarioAdmin.fieldsets + (('Administrador', {'fields': ('cargo', 'nivelAcceso', 'fechaNombramiento')}),)


class ClienteAdmin(UsuarioAdmin):
    fieldsets = UsuarioAdmin.fieldsets + (('Cliente', {'fields': ('fechaNacimiento', 'tipoAbono')}),)


class TrabajadorAdmin(UsuarioAdmin):
    fieldsets = UsuarioAdmin.fieldsets + (
        ('Trabajador', {'fields': ('codigoDescuento', 'puesto', 'fechaContratacion', 'descuento')}),
    )


admin.site.register(Usuario, UsuarioAdmin)
admin.site.register(Administrador, AdministradorAdmin)
admin.site.register(Cliente, ClienteAdmin)
admin.site.register(Trabajador, TrabajadorAdmin)
admin.site.register(Descuento)
admin.site.register(Direccion)
admin.site.register(Notificacion)
admin.site.register(Sistema_Control)
admin.site.register(Polideportivo)
admin.site.register(Incidencia)
admin.site.register(Pista)
admin.site.register(Resuelve)
