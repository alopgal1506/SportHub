import re
from datetime import date, timedelta

from django.contrib.auth.models import Group
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import (Usuario, Administrador, Cliente, Trabajador, Descuento, Direccion, Polideportivo,
                     Incidencia, Resuelve)
from .views import VARIABLES_SESION

PASSWORD = 'SportHub2026!'


class BaseTest(TestCase):
    """Crea un administrador, un cliente y un trabajador de prueba (con sus grupos)."""

    @classmethod
    def setUpTestData(cls):
        # post_migrate ya crea los grupos al preparar la BD de tests
        cls.descuento = Descuento.objects.create(porcentaje=10, codigo='DESC-1')
        cls.admin = Administrador.objects.create_user(
            username='admin1', password=PASSWORD, email='admin1@x.com', first_name='Ana', last_name='Admin',
            dni='12345678Z', cargo='Jefe')
        cls.admin.groups.add(Group.objects.get(name='administradores'))
        cls.admin2 = Administrador.objects.create_user(
            username='admin2', password=PASSWORD, email='admin2@x.com', first_name='Beto', last_name='Admin',
            dni='00000001R', cargo='Jefe')
        cls.admin2.groups.add(Group.objects.get(name='administradores'))
        cls.cliente = Cliente.objects.create_user(
            username='cli1', password=PASSWORD, email='cli1@x.com', first_name='Carlos', last_name='Cliente',
            dni='00000002W', fechaNacimiento=date(2000, 1, 1))
        cls.cliente.groups.add(Group.objects.get(name='clientes'))
        cls.cliente2 = Cliente.objects.create_user(
            username='cli2', password=PASSWORD, email='cli2@x.com', first_name='Clara', last_name='Cliente',
            dni='00000003A', fechaNacimiento=date(2001, 1, 1))
        cls.cliente2.groups.add(Group.objects.get(name='clientes'))
        cls.trabajador = Trabajador.objects.create_user(
            username='trab1', password=PASSWORD, email='trab1@x.com', first_name='Tomás', last_name='Trabajador',
            dni='00000004G', codigoDescuento='TRAB-1', puesto='Monitor',
            fechaContratacion=date(2020, 1, 1), descuento=cls.descuento)
        cls.trabajador.groups.add(Group.objects.get(name='trabajadores'))

    def entrar(self, usuario):
        self.assertTrue(self.client.login(username=usuario.username, password=PASSWORD))


class RolesYGruposTest(BaseTest):
    def test_roles_distintos(self):
        self.assertEqual(self.admin.rol, Usuario.ADMINISTRADOR)
        self.assertEqual(self.cliente.rol, Usuario.CLIENTE)
        self.assertEqual(self.trabajador.rol, Usuario.TRABAJADOR)

    def test_permisos_por_grupo(self):
        cli = Usuario.objects.get(pk=self.cliente.pk)
        trab = Usuario.objects.get(pk=self.trabajador.pk)
        self.assertTrue(cli.has_perm('sportHub.add_incidencia'))
        self.assertFalse(cli.has_perm('sportHub.add_resuelve'))
        self.assertFalse(cli.has_perm('sportHub.add_direccion'))
        self.assertTrue(trab.has_perm('sportHub.add_resuelve'))
        self.assertFalse(trab.has_perm('sportHub.add_incidencia'))
        self.assertFalse(trab.has_perm('sportHub.delete_usuario'))


class AccesoVistasTest(BaseTest):
    def test_anonimo_redirige_a_login(self):
        for nombre in ['listaPrecios', 'lista_usuarios', 'crear_incidencia', 'crear_direccion',
                       'buscar_incidencias', 'incidencias_sin_resolver']:
            r = self.client.get(reverse(nombre))
            self.assertEqual(r.status_code, 302, nombre)
            self.assertIn(reverse('login'), r.url, nombre)

    def test_publicas(self):
        for nombre in ['index', 'login', 'registro', 'password_reset']:
            self.assertEqual(self.client.get(reverse(nombre)).status_code, 200, nombre)

    def test_cliente(self):
        self.entrar(self.cliente)
        self.assertEqual(self.client.get(reverse('listaPrecios')).status_code, 200)
        self.assertEqual(self.client.get(reverse('crear_incidencia')).status_code, 200)
        for nombre in ['crear_direccion', 'lista_usuarios', 'incidencias_sin_resolver', 'trabajadores_incidencias',
                       'buscar_usuarios', 'crear_polideportivo', 'probar_404']:
            self.assertEqual(self.client.get(reverse(nombre)).status_code, 403, nombre)

    def test_trabajador(self):
        self.entrar(self.trabajador)
        for nombre in ['incidencias_sin_resolver', 'crear_resolver_incidencia', 'buscar_resoluciones', 'listaPrecios']:
            self.assertEqual(self.client.get(reverse(nombre)).status_code, 200, nombre)
        for nombre in ['crear_incidencia', 'crear_direccion', 'lista_usuarios', 'trabajadores_descuento']:
            self.assertEqual(self.client.get(reverse(nombre)).status_code, 403, nombre)

    def test_administrador(self):
        self.entrar(self.admin)
        for nombre in ['lista_usuarios', 'crear_direccion', 'buscar_usuarios', 'trabajadores_incidencias',
                       'lista_trabajadores', 'crear_polideportivo']:
            self.assertEqual(self.client.get(reverse(nombre)).status_code, 200, nombre)

    def test_notificaciones_solo_propias(self):
        self.entrar(self.cliente)
        self.assertEqual(self.client.get(reverse('notificaciones_usuario', args=[self.cliente.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('notificaciones_usuario', args=[self.cliente2.pk])).status_code, 403)

    def test_menu_segun_tipo(self):
        self.entrar(self.cliente)
        html = self.client.get(reverse('index')).content.decode()
        self.assertIn('Reportar incidencia', html)
        self.assertNotIn('Crear dirección', html)
        self.assertNotIn('Resolver incidencia', html)
        self.client.logout()
        self.entrar(self.trabajador)
        html = self.client.get(reverse('index')).content.decode()
        self.assertIn('Resolver incidencia', html)
        self.assertNotIn('Reportar incidencia', html)


class SesionLoginLogoutTest(BaseTest):
    def test_login_guarda_variables_en_sesion_y_cabecera(self):
        r = self.client.post(reverse('login'), {'username': 'cli1', 'password': PASSWORD})
        self.assertRedirects(r, reverse('index'))
        sesion = self.client.session
        for variable in VARIABLES_SESION:
            self.assertIn(variable, sesion)
        self.assertGreaterEqual(len(VARIABLES_SESION), 4)
        html = self.client.get(reverse('listaPrecios')).content.decode()
        self.assertIn('Carlos Cliente', html)
        self.assertIn('cliente', html)
        self.assertIn('cli1@x.com', html)

    def test_logout_elimina_variables(self):
        self.client.post(reverse('login'), {'username': 'cli1', 'password': PASSWORD})
        self.client.get(reverse('index'))
        self.assertGreaterEqual(self.client.session['paginas_visitadas'], 1)
        r = self.client.post(reverse('logout'))
        self.assertRedirects(r, reverse('index'))
        for variable in VARIABLES_SESION:
            self.assertNotIn(variable, self.client.session)
        self.assertEqual(self.client.get(reverse('listaPrecios')).status_code, 302)

    def test_login_incorrecto(self):
        r = self.client.post(reverse('login'), {'username': 'cli1', 'password': 'mal'})
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('nombre_usuario', self.client.session)

    def test_logout_por_get_no_permitido(self):
        self.entrar(self.cliente)
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)


class RegistroTest(BaseTest):
    def datos_comunes(self, **extra):
        d = {'username': 'nuevo', 'first_name': 'Nuevo', 'last_name': 'Usuario', 'email': 'nuevo@x.com',
             'dni': '12345678Z', 'telefono': '612345678', 'password1': PASSWORD, 'password2': PASSWORD}
        d.update(extra)
        return d

    def datos_cliente(self, **extra):
        datos = self.datos_comunes(rol=Usuario.CLIENTE, fechaNacimiento='1999-05-05', tipoAbono='PRE')
        datos.update(extra)
        return datos

    def datos_trabajador(self, **extra):
        datos = self.datos_comunes(rol=Usuario.TRABAJADOR, puesto='Monitor', fechaContratacion='2022-01-01',
                                   codigoDescuento='NUEVO-1', descuento=self.descuento.pk)
        datos.update(extra)
        return datos

    def test_registro_cliente(self):
        # dni 12345678Z ya lo tiene admin1 -> usamos otro válido
        r = self.client.post(reverse('registro'), self.datos_cliente(dni='87654321X'))
        self.assertRedirects(r, reverse('index'))
        u = Cliente.objects.get(username='nuevo')
        self.assertEqual(u.rol, Usuario.CLIENTE)
        self.assertEqual(u.tipoAbono, 'PRE')
        self.assertTrue(u.groups.filter(name='clientes').exists())
        self.assertFalse(Trabajador.objects.filter(pk=u.pk).exists())
        self.assertTrue(u.check_password(PASSWORD))
        # entra directamente y se guardan las variables de sesión
        self.assertEqual(self.client.session['rol_usuario'], 'cliente')

    def test_registro_trabajador(self):
        r = self.client.post(reverse('registro'), self.datos_trabajador(dni='87654321X'))
        self.assertRedirects(r, reverse('index'))
        u = Trabajador.objects.get(username='nuevo')
        self.assertEqual(u.rol, Usuario.TRABAJADOR)
        self.assertEqual(u.puesto, 'Monitor')
        self.assertTrue(u.groups.filter(name='trabajadores').exists())
        self.assertFalse(Cliente.objects.filter(pk=u.pk).exists())

    def test_no_se_puede_registrar_administrador(self):
        r = self.client.post(reverse('registro'), self.datos_comunes(rol=Usuario.ADMINISTRADOR, dni='87654321X'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('rol', r.context['formulario'].errors)

    def test_validaciones_comunes(self):
        r = self.client.post(reverse('registro'), self.datos_cliente(dni='12345678A', telefono='123'))
        errores = r.context['formulario'].errors
        self.assertIn('dni', errores)          # letra incorrecta
        self.assertIn('telefono', errores)
        r = self.client.post(reverse('registro'), self.datos_cliente(dni='12345678Z'))   # DNI repetido
        self.assertIn('dni', r.context['formulario'].errors)
        r = self.client.post(reverse('registro'), self.datos_cliente(dni='87654321X', email='cli1@x.com'))
        self.assertIn('email', r.context['formulario'].errors)
        r = self.client.post(reverse('registro'), self.datos_cliente(dni='87654321X', password2='otra'))
        self.assertIn('password2', r.context['formulario'].errors)

    def test_validaciones_cliente(self):
        reciente = (date.today() - timedelta(days=365 * 10)).isoformat()
        r = self.client.post(reverse('registro'), self.datos_cliente(dni='87654321X', fechaNacimiento=reciente))
        self.assertIn('fechaNacimiento', r.context['formulario'].errors)
        datos = self.datos_cliente(dni='87654321X')
        del datos['fechaNacimiento']
        r = self.client.post(reverse('registro'), datos)
        self.assertIn('fechaNacimiento', r.context['formulario'].errors)

    def test_validaciones_trabajador(self):
        datos = self.datos_trabajador(dni='87654321X', puesto='Monitor 2')
        r = self.client.post(reverse('registro'), datos)
        self.assertIn('puesto', r.context['formulario'].errors)
        datos = self.datos_trabajador(dni='87654321X', codigoDescuento='TRAB-1')   # repetido
        r = self.client.post(reverse('registro'), datos)
        self.assertIn('codigoDescuento', r.context['formulario'].errors)
        datos = self.datos_trabajador(dni='87654321X')
        del datos['descuento']
        r = self.client.post(reverse('registro'), datos)
        self.assertIn('descuento', r.context['formulario'].errors)

    def test_logueado_no_puede_registrarse(self):
        self.entrar(self.cliente)
        self.assertRedirects(self.client.get(reverse('registro')), reverse('index'))


class CrearConUsuarioDeSesionTest(BaseTest):
    def test_incidencia_queda_asociada_al_usuario(self):
        self.entrar(self.cliente)
        r = self.client.post(reverse('crear_incidencia'), {
            'titulo': 'Red rota', 'descripcion': 'La red de la pista 3 está rota', 'num_pista': 3,
            'fecha': (timezone.now() - timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M')})
        self.assertRedirects(r, reverse('index'))
        inc = Incidencia.objects.get(titulo='Red rota')
        self.assertEqual(list(inc.reportada_por.all()), [Usuario.objects.get(pk=self.cliente.pk)])

    def test_direccion_guarda_creador(self):
        self.entrar(self.admin)
        r = self.client.post(reverse('crear_direccion'), {
            'codigoPostal': 41001, 'ciudad': 'Sevilla', 'provincia': 'Sevilla', 'calleNumero': 'Calle Sierpes 1'})
        self.assertRedirects(r, reverse('index'))
        self.assertEqual(Direccion.objects.get(ciudad='Sevilla').creado_por_id, self.admin.pk)

    def test_polideportivo_usa_admin_de_sesion_y_select_filtrado(self):
        propia = Direccion.objects.create(codigoPostal=41001, ciudad='A', calleNumero='x', creado_por=self.admin)
        ajena = Direccion.objects.create(codigoPostal=41002, ciudad='B', calleNumero='y', creado_por=self.admin2)
        self.entrar(self.admin)
        r = self.client.get(reverse('crear_polideportivo'))
        queryset = r.context['formulario'].fields['idDireccion'].queryset
        self.assertIn(propia, queryset)
        self.assertNotIn(ajena, queryset)
        self.assertNotIn('idUsuario', r.context['formulario'].fields)   # no se elige: sale de la sesión
        r = self.client.post(reverse('crear_polideportivo'), {
            'nombre': 'Poli Norte', 'descripcion': 'x', 'hora_apertura': '09:00', 'hora_cierre': '22:00',
            'idDireccion': propia.pk})
        self.assertRedirects(r, reverse('index'))
        self.assertEqual(Polideportivo.objects.get(nombre='Poli Norte').idUsuario_id, self.admin.pk)
        # la dirección ajena no se puede usar
        self.client.logout()
        self.entrar(self.admin2)
        r = self.client.post(reverse('crear_polideportivo'), {
            'nombre': 'Poli Sur', 'descripcion': 'x', 'hora_apertura': '09:00', 'hora_cierre': '22:00',
            'idDireccion': propia.pk})
        self.assertEqual(r.status_code, 200)
        self.assertIn('idDireccion', r.context['formulario'].errors)

    def test_resolver_usa_trabajador_de_sesion_y_select_filtrado(self):
        fecha = timezone.now() - timedelta(days=5)
        resuelta = Incidencia.objects.create(titulo='Ya resuelta', descripcion='x' * 12, num_pista=1, fecha=fecha)
        pendiente = Incidencia.objects.create(titulo='Pendiente', descripcion='x' * 12, num_pista=2, fecha=fecha)
        Resuelve.objects.create(idUsuario=self.trabajador, idIncidencia=resuelta)
        self.entrar(self.trabajador)
        r = self.client.get(reverse('crear_resolver_incidencia'))
        queryset = r.context['formulario'].fields['idIncidencia'].queryset
        self.assertIn(pendiente, queryset)
        self.assertNotIn(resuelta, queryset)
        self.assertNotIn('idUsuario', r.context['formulario'].fields)
        r = self.client.post(reverse('crear_resolver_incidencia'), {
            'idIncidencia': pendiente.pk, 'fecha_resolver': timezone.now().strftime('%Y-%m-%dT%H:%M'),
            'observaciones': 'Arreglada la red'})
        self.assertRedirects(r, reverse('index'))
        self.assertTrue(Resuelve.objects.filter(idUsuario=self.trabajador, idIncidencia=pendiente).exists())

    def test_admin_no_trabajador_no_puede_resolver(self):
        self.entrar(self.admin)       # tiene el permiso (grupo) pero no es trabajador
        # el grupo administradores no incluye add_resuelve
        self.assertEqual(self.client.get(reverse('crear_resolver_incidencia')).status_code, 403)


class BusquedasFiltradasPorUsuarioTest(BaseTest):
    def test_cliente_solo_busca_sus_incidencias(self):
        fecha = timezone.now() - timedelta(days=2)
        mia = Incidencia.objects.create(titulo='Foco roto en pista', descripcion='x' * 12, num_pista=1, fecha=fecha)
        otra = Incidencia.objects.create(titulo='Foco roto en vestuario', descripcion='x' * 12, num_pista=2, fecha=fecha)
        self.cliente.incidencias_reportadas.add(mia)
        self.cliente2.incidencias_reportadas.add(otra)
        self.entrar(self.cliente)
        r = self.client.get(reverse('buscar_incidencias'), {'texto': 'Foco'})
        self.assertEqual(list(r.context['incidencias']), [mia])
        # el administrador ve todas
        self.client.logout()
        self.entrar(self.admin)
        r = self.client.get(reverse('buscar_incidencias'), {'texto': 'Foco'})
        self.assertEqual(set(r.context['incidencias']), {mia, otra})

    def test_trabajador_solo_busca_sus_resoluciones(self):
        otro = Trabajador.objects.create_user(
            username='trab2', password=PASSWORD, email='t2@x.com', dni='00000005N', codigoDescuento='TRAB-2',
            puesto='Limpieza', fechaContratacion=date(2020, 1, 1), descuento=self.descuento)
        fecha = timezone.now() - timedelta(days=2)
        i1 = Incidencia.objects.create(titulo='Incidencia uno', descripcion='x' * 12, num_pista=1, fecha=fecha)
        i2 = Incidencia.objects.create(titulo='Incidencia dos', descripcion='x' * 12, num_pista=2, fecha=fecha)
        mia = Resuelve.objects.create(idUsuario=self.trabajador, idIncidencia=i1, observaciones='arreglado ya')
        Resuelve.objects.create(idUsuario=otro, idIncidencia=i2, observaciones='arreglado ya')
        self.entrar(self.trabajador)
        r = self.client.get(reverse('buscar_resoluciones'), {'texto': 'arreglado'})
        self.assertEqual(list(r.context['resoluciones']), [mia])
        self.assertNotIn('trabajador', self.client.get(reverse('buscar_resoluciones')).context['formulario'].fields)
        r = self.client.get(reverse('lista_resuelve'))
        self.assertEqual(list(r.context['resoluciones']), [mia])


class ReinicioPasswordTest(BaseTest):
    def test_flujo_completo(self):
        r = self.client.post(reverse('password_reset'), {'email': 'cli1@x.com'})
        self.assertRedirects(r, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
        enlace = re.search(r'http://testserver(/accounts/reset/\S+)', mail.outbox[0].body).group(1)
        r = self.client.get(enlace, follow=True)
        self.assertEqual(r.status_code, 200)
        url_form = r.redirect_chain[-1][0]
        r = self.client.post(url_form, {'new_password1': 'OtraClave2026!x', 'new_password2': 'OtraClave2026!x'})
        self.assertRedirects(r, reverse('password_reset_complete'))
        self.assertTrue(self.client.login(username='cli1', password='OtraClave2026!x'))

    def test_correo_inexistente_no_envia(self):
        self.client.post(reverse('password_reset'), {'email': 'nadie@x.com'})
        self.assertEqual(len(mail.outbox), 0)
