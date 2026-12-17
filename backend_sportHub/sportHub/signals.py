from datetime import datetime
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver


@receiver(user_logged_in)
def guardar_datos_sesion(sender, request, user, **kwargs):
    request.session['rol'] = user.get_rol_display()
    request.session['fecha_login'] = datetime.now().strftime('%d/%m/%Y %H:%M')