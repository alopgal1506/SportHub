from datetime import datetime


class VariablesSesionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Ignoramos la debug toolbar y los estáticos para no inflar el contador
        if not request.path.startswith(('/__debug__/', '/static/')):
            if 'fecha_inicio' not in request.session:
                request.session['fecha_inicio'] = datetime.now().strftime('%d/%m/%Y %H:%M')
            request.session['visitas'] = request.session.get('visitas', 0) + 1
        return self.get_response(request)