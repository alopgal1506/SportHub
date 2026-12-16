class ContadorPaginasMiddleware:
    """Variable de sesión 'paginas_visitadas': cuenta las páginas que visita
    el usuario logueado. Se muestra en la cabecera y desaparece al hacer logout."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ruta = request.path
        if (request.user.is_authenticated
                and request.method == 'GET'
                and not ruta.startswith(('/static/', '/__debug__/'))):
            request.session['paginas_visitadas'] = request.session.get('paginas_visitadas', 0) + 1
        return self.get_response(request)
