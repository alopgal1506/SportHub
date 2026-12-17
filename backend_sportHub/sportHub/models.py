from datetime import date, time
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser

class Usuario(AbstractUser):
    ADMINISTRADOR = 1
    CLIENTE = 2
    TRABAJADOR = 3
    ROLES = ((ADMINISTRADOR, 'administrador'), (CLIENTE, 'cliente'), (TRABAJADOR, 'trabajador'))

    idUsuario = models.AutoField(primary_key=True)
    rol = models.PositiveSmallIntegerField(choices=ROLES, default=ADMINISTRADOR)
    email = models.EmailField(unique=True)
    dni = models.CharField(max_length=9, unique=True, null=True, blank=True)
    telefono = models.IntegerField(null=True, blank=True)
    notificaciones = models.ManyToManyField('Notificacion', related_name='destinatarios', blank=True)
    incidencias_reportadas = models.ManyToManyField('Incidencia', related_name='reportada_por', blank=True)
    creado_por = models.ForeignKey('Usuario', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')

    def __str__(self):
        return f"{self.username} ({self.first_name} {self.last_name})"


class Administrador(models.Model):
    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    cargo = models.CharField(max_length=50)
    nivelAcceso = models.IntegerField(
        default=1,
        choices=[(1, "Básico"), (2, "Medio"), (3, "Total")]
    )
    fechaNombramiento = models.DateField(default=date.today)

    def __str__(self):
        return f"{self.usuario} - Cargo: {self.cargo}"
    
class Cliente(models.Model):
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE)
    fecha_nacimiento = models.DateField()
    deporte_favorito = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return str(self.usuario)
        
class Trabajador(models.Model):
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE)
    codigoDescuento = models.CharField(max_length=20, unique=True)
    puesto = models.CharField(max_length=50)
    fechaContratacion = models.DateField()
    descuento = models.ForeignKey('Descuento', on_delete=models.CASCADE, related_name='trabajadores')
    incidencias_resueltas = models.ManyToManyField(
        'Incidencia', through='Resuelve', related_name='resolutores', blank=True)
    creado_por = models.ForeignKey('Usuario', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    
    def __str__(self):
        return f"{self.usuario} - Puesto: {self.puesto}"


class Descuento(models.Model):
    idDescuento = models.AutoField(primary_key=True)
    porcentaje = models.DecimalField(max_digits=5, decimal_places=2)
    codigo = models.CharField(max_length=20, unique=True)
    fechaInicio = models.DateField(default=date.today)
    fechaFin = models.DateField(null=True, blank=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"Descuento {self.codigo}: {self.porcentaje}%"


class Direccion(models.Model):
    idDireccion = models.AutoField(primary_key=True)
    codigoPostal = models.IntegerField()
    ciudad = models.CharField(max_length=50)
    provincia = models.CharField(max_length=50, blank=True)
    calleNumero = models.TextField()
    creado_por = models.ForeignKey('Usuario', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')


    def __str__(self):
        return f"{self.calleNumero}, {self.codigoPostal} {self.ciudad}"


class Notificacion(models.Model):
    TIPOS = [
        ("RESER", "Reserva"),
        ("ANUL", "Anular"),
        ("REGIST", "Registrado"),
    ]
    idNotificacion = models.AutoField(primary_key=True)
    tipo = models.CharField(max_length=50, choices=TIPOS, default="RESER")
    mensaje = models.TextField()
    fecha_envio = models.DateTimeField(default=timezone.now)
    leida = models.BooleanField(default=False)
    fecha_lectura = models.DateTimeField(null=True, blank=True)

    def marcar_leida(self):
        self.leida = True
        self.fecha_lectura = timezone.now()
        self.save()

    def __str__(self):
        return f"[{self.tipo}] {self.mensaje[:40]}"


class Sistema_Control(models.Model):
    idSistema_Control = models.AutoField(primary_key=True)
    num_serie = models.IntegerField(default=0, db_column='numero_serie')
    direccion_IP = models.GenericIPAddressField()
    modelo_fabricante = models.CharField(max_length=6)
    fecha_instalacion = models.DateField(default=date.today)
    creado_por = models.ForeignKey('Usuario', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')


    def __str__(self):
        return f"Sistema {self.modelo_fabricante} (serie {self.num_serie}, IP {self.direccion_IP})"


class Polideportivo(models.Model):
    idPolideportivo = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50)
    descripcion = models.TextField(blank=True)
    hora_apertura = models.TimeField(default=time(9, 0))
    hora_cierre = models.TimeField(default=time(22, 0))
    # 1:1  Gestiona 
    idUsuario = models.OneToOneField(Administrador, on_delete=models.CASCADE, related_name='polideportivo')
    # 1:1  Localiza
    idDireccion = models.OneToOneField(Direccion, on_delete=models.CASCADE, related_name='polideportivo')
    creado_por = models.ForeignKey('Usuario', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    def __str__(self):
        return f"{self.nombre} ({self.hora_apertura:%H:%M}-{self.hora_cierre:%H:%M})"


class Incidencia(models.Model):
    idIncidencia = models.AutoField(primary_key=True)
    titulo = models.CharField(max_length=100)
    descripcion = models.TextField()
    num_pista = models.IntegerField()
    fecha = models.DateTimeField(default=timezone.now)
    creado_por = models.ForeignKey('Usuario', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')

    def __str__(self):
        return f"Incidencia {self.idIncidencia}: {self.titulo} (pista {self.num_pista})"


class Pista(models.Model):
    ESTADOS = [
        ("DISP", "Disponible"),
        ("OCUP", "Ocupada"),
        ("MANT", "Mantenimiento"),
    ]
    idPista = models.AutoField(primary_key=True)
    tipo = models.CharField(max_length=50)
    estado = models.CharField(max_length=20, choices=ESTADOS, default="DISP")
    metro = models.DecimalField(max_digits=6, decimal_places=2)
    precioHora = models.DecimalField(max_digits=6, decimal_places=2, default=10)
    # 1:N  Reserva 
    idUsuario = models.ForeignKey(
        Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='pistas_reservadas'
    )
    # 1:N  Contiene 
    idPolideportivo = models.ForeignKey(Polideportivo, on_delete=models.CASCADE, related_name='pistas')
    # 1:1  Pertenece 
    idSistema_Control = models.OneToOneField(Sistema_Control, on_delete=models.CASCADE, related_name='pista')
    # N:M  Registra 
    incidencias = models.ManyToManyField(Incidencia, related_name='pistas', blank=True)

    def __str__(self):
        return f"Pista {self.idPista}: {self.tipo} ({self.get_estado_display()})"


class Resuelve(models.Model):
    idUsuario = models.ForeignKey(Trabajador, on_delete=models.CASCADE)
    idIncidencia = models.ForeignKey(Incidencia, on_delete=models.CASCADE)
    fecha_resolver = models.DateTimeField(default=timezone.now)
    observaciones = models.TextField(blank=True)
    creado_por = models.ForeignKey('Usuario', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')

    def __str__(self):
        return f"{self.idUsuario.usuario.username} resolvió la incidencia {self.idIncidencia_id}"
        