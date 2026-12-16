import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import Group
from faker import Faker
from sportHub.models import *


class Command(BaseCommand):
    help = 'Generando datos usando Faker'

    def handle(self, *args, **kwargs):
        fake = Faker('es_ES')

        # Contraseña común de todos los usuarios de prueba (se guarda cifrada)
        PASSWORD = 'SportHub2026!'
        password_cifrada = make_password(PASSWORD)
        grupos = {nombre: Group.objects.get_or_create(name=nombre)[0]
                  for nombre in ('administradores', 'clientes', 'trabajadores')}

        def datos_usuario(username=None):
            return dict(
                username=username or fake.unique.user_name()[:20],
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                email=fake.unique.email(),
                dni=fake.unique.nif(),
                password=password_cifrada,
                telefono=random.randint(600000000, 699999999),
                fechaAlta=fake.date_between(start_date='-2y', end_date='today'),
            )

        # Crear 10 Administradores (el primero es "admin", superusuario del panel de Django)
        administradores = []
        for i in range(10):
            a = Administrador.objects.create(
                **datos_usuario('admin' if i == 0 else None),
                cargo=fake.job()[:50],
                nivelAcceso=random.choice([1, 2, 3]),
                fechaNombramiento=fake.date_between(start_date='-3y', end_date='today'),
                is_staff=(i == 0),
                is_superuser=(i == 0),
            )
            a.groups.add(grupos['administradores'])
            administradores.append(a)

        # Administrador sin polideportivo (sirve para probar "Crear polideportivo")
        admin2 = Administrador.objects.create(
            **datos_usuario('admin2'), cargo='Gestor de nuevas instalaciones', nivelAcceso=2)
        admin2.groups.add(grupos['administradores'])

        # Crear 10 Direcciones (cada una la crea un administrador)
        direcciones = []
        for i in range(10):
            d = Direccion.objects.create(
                codigoPostal=random.randint(10000, 52999),
                ciudad=fake.city(),
                provincia=random.choice(['Sevilla', 'Madrid', 'Barcelona', 'Valencia', 'Málaga']),
                calleNumero=fake.street_address(),
                creado_por=administradores[i],
            )
            direcciones.append(d)
        direcciones[0].ciudad = 'Tarragona'   # la usa el enlace "Ejercicio 2" del menú
        direcciones[0].save()
        # 2 direcciones libres creadas por admin2
        for _ in range(2):
            Direccion.objects.create(
                codigoPostal=random.randint(10000, 52999),
                ciudad=fake.city(),
                provincia=random.choice(['Sevilla', 'Madrid', 'Barcelona', 'Valencia', 'Málaga']),
                calleNumero=fake.street_address(),
                creado_por=admin2,
            )

        # Crear 10 Descuentos
        descuentos = []
        for _ in range(10):
            inicio = fake.date_between(start_date='-1y', end_date='today')
            d = Descuento.objects.create(
                porcentaje=random.randint(5, 50),
                codigo=fake.unique.bothify('DESC-????-####').upper(),
                fechaInicio=inicio,
                fechaFin=inicio + timedelta(days=random.randint(30, 365)),
                activo=(len(descuentos) % 3 != 2)   # algunos activos y otros no
            )
            descuentos.append(d)

        # Crear 10 Clientes (usuarios que reservan pistas y reportan incidencias)
        usuarios = []
        for i in range(10):
            c = Cliente.objects.create(
                **datos_usuario('cliente1' if i == 0 else None),
                fechaNacimiento=fake.date_of_birth(minimum_age=16, maximum_age=70),
                tipoAbono=random.choice(['BAS', 'PRE']),
            )
            c.groups.add(grupos['clientes'])
            usuarios.append(c)

        # Crear 10 Trabajadores
        trabajadores = []
        for i in range(10):
            t = Trabajador.objects.create(
                **datos_usuario('trabajador1' if i == 0 else None),
                codigoDescuento=fake.unique.bothify('TRAB-????-####').upper(),
                puesto=fake.job()[:50].replace('0', ''),
                fechaContratacion=fake.date_between(start_date='-5y', end_date='today'),
                descuento=random.choice(descuentos),
            )
            t.groups.add(grupos['trabajadores'])
            trabajadores.append(t)

        # Crear 10 Notificaciones
        tipos = ["RESER", "ANUL", "REGIST"]
        notificaciones = []
        for _ in range(10):
            leida = fake.boolean()
            n = Notificacion.objects.create(
                tipo=random.choice(tipos),
                mensaje=fake.sentence(nb_words=10),
                leida=leida,
                fecha_lectura=timezone.now() if leida else None
            )
            notificaciones.append(n)

        # Crear 10 Sistemas de Control
        sistemas = []
        for _ in range(10):
            s = Sistema_Control.objects.create(
                num_serie=random.randint(1000, 999999),
                direccion_IP=fake.ipv4(),
                modelo_fabricante=fake.bothify('???###').upper(),
                fecha_instalacion=fake.date_between(start_date='-3y', end_date='today')
            )
            sistemas.append(s)

        # Crear 10 Polideportivos 
        polideportivos = []
        for i in range(10):
            p = Polideportivo.objects.create(
                nombre='Polideportivo ' + fake.last_name(),
                descripcion=fake.text(max_nb_chars=150),
                idUsuario=administradores[i],
                idDireccion=direcciones[i]
            )
            polideportivos.append(p)

        # Crear 10 Pistas 
        pistas = []
        for i in range(10):
            p = Pista.objects.create(
                tipo=random.choice(["Tenis", "Pádel", "Baloncesto", "Fútbol sala"]),
                estado=random.choice(["DISP", "OCUP", "MANT"]),
                metro=random.randint(100, 4000) / 10,
                precioHora=random.randint(8, 30),
                idUsuario=random.choice(usuarios),
                idPolideportivo=random.choice(polideportivos),
                idSistema_Control=sistemas[i]
            )
            pistas.append(p)

        # Crear 10 Incidencias
        incidencias = []
        for _ in range(10):
            i = Incidencia.objects.create(
                descripcion=fake.text(max_nb_chars=200),
                num_pista=random.randint(1, 20),
                titulo=fake.sentence(nb_words=4)[:100]
            )
            incidencias.append(i)

        for u in usuarios:
            u.notificaciones.add(*random.sample(notificaciones, random.randint(1, 3)))

        for u in usuarios:
            u.incidencias_reportadas.add(*random.sample(incidencias, random.randint(1, 2)))

        for p in pistas:
            p.incidencias.add(*random.sample(incidencias, random.randint(1, 3)))

        # Tabla Resuelve 
        for _ in range(10):
            Resuelve.objects.create(
                idUsuario=random.choice(trabajadores),
                idIncidencia=random.choice(incidencias),
                observaciones=fake.sentence(nb_words=8)
            )

        self.stdout.write(self.style.SUCCESS('Datos generados correctamente'))
        self.stdout.write(f'Usuarios de prueba (contraseña {PASSWORD}): '
                          'admin / admin2 (administrador), cliente1 (cliente), trabajador1 (trabajador)')