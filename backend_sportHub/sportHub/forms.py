from datetime import date

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from django.db.models import Q
from django.utils import timezone

from .models import Usuario, Cliente, Direccion, Descuento, Polideportivo, Incidencia, Trabajador, Resuelve


# ---------------------------------------------------------------------------
# Validaciones reutilizables (registro y edición de usuarios)
# ---------------------------------------------------------------------------
LETRAS_DNI = 'TRWAGMYFPDXBNJZSQVHLCKE'


def validar_dni(dni):
    """DNI = 8 cifras + letra correcta (módulo 23)."""
    dni = (dni or '').upper()
    if len(dni) != 9 or not dni[:8].isdigit() or not dni[8].isalpha():
        return 'El DNI debe tener 8 números y una letra (ej: 12345678Z)'
    if LETRAS_DNI[int(dni[:8]) % 23] != dni[8]:
        return 'La letra del DNI no es correcta'
    return None


def validar_telefono(telefono):
    if telefono is not None and not (600000000 <= telefono <= 999999999):
        return 'El teléfono debe tener 9 cifras y empezar por 6, 7, 8 o 9'
    return None


def validar_nombre_propio(valor):
    if valor and any(c.isdigit() for c in valor):
        return 'No puede contener números'
    return None


# ---------------------------------------------------------------------------
# REGISTRO (cliente / trabajador). El administrador no se registra.
# ---------------------------------------------------------------------------
class RegistroForm(UserCreationForm):
    ROLES_REGISTRO = [
        (Usuario.CLIENTE, 'Cliente'),
        (Usuario.TRABAJADOR, 'Trabajador'),
    ]

    rol = forms.ChoiceField(choices=ROLES_REGISTRO, label='Tipo de usuario')

    # Campos exclusivos del CLIENTE
    fechaNacimiento = forms.DateField(
        required=False, label='Fecha de nacimiento',
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
    )
    tipoAbono = forms.ChoiceField(
        required=False, label='Tipo de abono', choices=Cliente.TIPOS_ABONO,
    )

    # Campos exclusivos del TRABAJADOR
    puesto = forms.CharField(required=False, max_length=50, label='Puesto')
    fechaContratacion = forms.DateField(
        required=False, label='Fecha de contratación',
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
    )
    codigoDescuento = forms.CharField(required=False, max_length=20, label='Código de descuento')
    descuento = forms.ModelChoiceField(
        required=False, label='Descuento', queryset=Descuento.objects.filter(activo=True),
    )

    class Meta(UserCreationForm.Meta):
        model = Usuario
        fields = ['username', 'first_name', 'last_name', 'email', 'dni', 'telefono']
        labels = {
            'username': 'Nombre de usuario',
            'first_name': 'Nombre',
            'last_name': 'Apellidos',
            'email': 'Correo electrónico',
            'dni': 'DNI',
            'telefono': 'Teléfono',
        }

    # Campos obligatorios según el tipo de usuario
    CAMPOS_CLIENTE = ['fechaNacimiento', 'tipoAbono']
    CAMPOS_TRABAJADOR = ['puesto', 'fechaContratacion', 'codigoDescuento', 'descuento']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nombre in ['first_name', 'last_name', 'dni']:
            self.fields[nombre].required = True
        self.fields['descuento'].empty_label = 'Selecciona un descuento'

    def clean(self):
        super().clean()
        datos = self.cleaned_data
        rol = datos.get('rol')

        # --- Validaciones comunes
        error = validar_dni(datos.get('dni'))
        if datos.get('dni') and error:
            self.add_error('dni', error)
        elif datos.get('dni'):
            datos['dni'] = datos['dni'].upper()

        error = validar_telefono(datos.get('telefono'))
        if error:
            self.add_error('telefono', error)

        for campo in ['first_name', 'last_name']:
            error = validar_nombre_propio(datos.get(campo))
            if error:
                self.add_error(campo, error)

        # --- Validaciones según el tipo de usuario
        if rol == str(Usuario.CLIENTE):
            self._validar_cliente(datos)
        elif rol == str(Usuario.TRABAJADOR):
            self._validar_trabajador(datos)

        return datos

    def _validar_cliente(self, datos):
        for campo in self.CAMPOS_CLIENTE:
            if not datos.get(campo):
                self.add_error(campo, 'Este campo es obligatorio para los clientes')
        nacimiento = datos.get('fechaNacimiento')
        if nacimiento:
            hoy = date.today()
            edad = hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))
            if nacimiento > hoy:
                self.add_error('fechaNacimiento', 'La fecha de nacimiento no puede ser futura')
            elif edad < 16:
                self.add_error('fechaNacimiento', 'Debes tener al menos 16 años para registrarte')

    def _validar_trabajador(self, datos):
        for campo in self.CAMPOS_TRABAJADOR:
            if not datos.get(campo):
                self.add_error(campo, 'Este campo es obligatorio para los trabajadores')

        puesto = datos.get('puesto')
        if puesto and any(c.isdigit() for c in puesto):
            self.add_error('puesto', 'El puesto no puede contener números')

        contratacion = datos.get('fechaContratacion')
        if contratacion and contratacion > date.today():
            self.add_error('fechaContratacion', 'La fecha de contratación no puede ser futura')

        codigo = datos.get('codigoDescuento')
        if codigo:
            if len(codigo) < 4 or ' ' in codigo:
                self.add_error('codigoDescuento', 'El código debe tener al menos 4 caracteres y no contener espacios')
            elif Trabajador.objects.filter(codigoDescuento=codigo).exists():
                self.add_error('codigoDescuento', 'Ya existe un trabajador con ese código de descuento')

    def save(self, commit=True):
        """Crea el modelo que corresponde al tipo de usuario y le asigna su grupo."""
        datos = self.cleaned_data
        comunes = dict(
            username=datos['username'],
            first_name=datos['first_name'],
            last_name=datos['last_name'],
            email=datos['email'],
            dni=datos['dni'],
            telefono=datos.get('telefono'),
        )
        if datos['rol'] == str(Usuario.CLIENTE):
            usuario = Cliente(
                fechaNacimiento=datos['fechaNacimiento'],
                tipoAbono=datos['tipoAbono'],
                **comunes,
            )
            nombre_grupo = 'clientes'
        else:
            usuario = Trabajador(
                puesto=datos['puesto'],
                fechaContratacion=datos['fechaContratacion'],
                codigoDescuento=datos['codigoDescuento'],
                descuento=datos['descuento'],
                **comunes,
            )
            nombre_grupo = 'trabajadores'

        usuario.set_password(datos['password1'])
        usuario.save()
        grupo, _ = Group.objects.get_or_create(name=nombre_grupo)
        usuario.groups.add(grupo)
        return usuario


# ---------------------------------------------------------------------------
# Edición / baja de usuarios (administrador)
# ---------------------------------------------------------------------------
CAMPOS_USUARIO = ['username', 'first_name', 'last_name', 'email', 'dni', 'telefono', 'fechaAlta']
LABELS_USUARIO = {
    'username': 'Nombre de usuario',
    'first_name': 'Nombre',
    'last_name': 'Apellidos',
    'email': 'Correo Electrónico',
    'dni': 'DNI',
    'telefono': 'Número de teléfono',
    'fechaAlta': 'Fecha de Alta',
}


class UsuarioForm(forms.ModelForm):

    class Meta:
        model = Usuario
        fields = CAMPOS_USUARIO
        labels = LABELS_USUARIO
        widgets = {
            'fechaAlta': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def clean(self):
        super().clean()

        dni = self.cleaned_data.get('dni')
        error = validar_dni(dni)
        if dni and error:
            self.add_error('dni', error)

        error = validar_telefono(self.cleaned_data.get('telefono'))
        if error:
            self.add_error('telefono', error)

        # Comprobamos que no exista otro usuario con ese nombre de usuario / correo / DNI
        for campo, mensaje in [('username', 'Ya existe un usuario con ese nombre de usuario'),
                               ('email', 'Ya existe un usuario con ese correo'),
                               ('dni', 'Ya existe un usuario con ese DNI')]:
            valor = self.cleaned_data.get(campo)
            if valor and Usuario.objects.filter(**{campo: valor}).exclude(pk=self.instance.pk).exists():
                self.add_error(campo, mensaje)

        return self.cleaned_data


class UsuarioEliminarForm(forms.ModelForm):

    class Meta:
        model = Usuario
        fields = CAMPOS_USUARIO
        labels = LABELS_USUARIO
        widgets = {
            'fechaAlta': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.disabled = True

class DireccionForm(forms.ModelForm):

    class Meta:
        model = Direccion
        fields = [
            'codigoPostal',
            'ciudad',
            'provincia',
            'calleNumero',
        ]
        labels = {
            'codigoPostal': 'Código postal',
            'ciudad': 'Ciudad',
            'provincia': 'Provincia',
            'calleNumero': 'Calle y número',
        }
        widgets = {
            'calleNumero': forms.Textarea(attrs={'rows': 2}),
        }

    def clean(self):
        super().clean()

        codigoPostal = self.cleaned_data.get('codigoPostal')
        ciudad = self.cleaned_data.get('ciudad')
        provincia = self.cleaned_data.get('provincia')

        # Comprobamos que el código postal tenga 5 cifras
        if codigoPostal is not None and len(str(codigoPostal)) != 5:
            self.add_error('codigoPostal', 'El código postal debe tener 5 cifras')

        # Comprobamos que la ciudad no contenga números
        if ciudad and any(caracter.isdigit() for caracter in ciudad):
            self.add_error('ciudad', 'La ciudad no puede contener números')

        # Comprobamos que la provincia no contenga números
        if provincia and any(caracter.isdigit() for caracter in provincia):
            self.add_error('provincia', 'La provincia no puede contener números')

        return self.cleaned_data


class DireccionEliminarForm(forms.ModelForm):

    class Meta:
        model = Direccion
        fields = [
            'codigoPostal',
            'ciudad',
            'provincia',
            'calleNumero',
        ]
        labels = {
            'codigoPostal': 'Código postal',
            'ciudad': 'Ciudad',
            'provincia': 'Provincia',
            'calleNumero': 'Calle y número',
        }
        widgets = {
            'calleNumero': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.disabled = True

class PolideportivoForm(forms.ModelForm):

    class Meta:
        model = Polideportivo
        fields = [
            'nombre',
            'descripcion',
            'hora_apertura',
            'hora_cierre',
            'idUsuario',
            'idDireccion',
        ]
        labels = {
            'nombre': 'Nombre',
            'descripcion': 'Descripción',
            'hora_apertura': 'Hora de Apertura',
            'hora_cierre': 'Hora de Cierre',
            'idUsuario': 'Usuario',
            'idDireccion': 'Dirección',
        }
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 2}),
            'hora_apertura': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
            'hora_cierre': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
        }

    def clean(self):
        super().clean()

        nombre = self.cleaned_data.get('nombre')

        # Comprobamos que no exista otro polideportivo con ese nombre
        polideportivo = Polideportivo.objects.filter(nombre=nombre).first()
        if (not (polideportivo is None
                 or (not self.instance is None and polideportivo.pk == self.instance.pk))):
            self.add_error('nombre', 'Ya existe un polideportivo con ese nombre')

        return self.cleaned_data


class PolideportivoCrearForm(PolideportivoForm):
    """Crear polideportivo: el administrador sale de la SESIÓN (no se elige) y
    el select de direcciones sólo muestra las direcciones creadas por ese
    usuario que todavía no tienen polideportivo."""

    class Meta(PolideportivoForm.Meta):
        fields = ['nombre', 'descripcion', 'hora_apertura', 'hora_cierre', 'idDireccion']

    def __init__(self, *args, **kwargs):
        self.administrador = kwargs.pop('administrador')
        super().__init__(*args, **kwargs)
        self.fields['idDireccion'].queryset = Direccion.objects.filter(
            creado_por=self.administrador, polideportivo__isnull=True
        )
        self.fields['idDireccion'].empty_label = 'Selecciona una de tus direcciones'

    def clean(self):
        super().clean()
        # idUsuario es OneToOne: un administrador sólo puede gestionar un polideportivo
        if Polideportivo.objects.filter(idUsuario=self.administrador).exists():
            raise forms.ValidationError('Ya gestionas un polideportivo; un administrador sólo puede tener uno.')
        return self.cleaned_data


class PolideportivoEliminarForm(forms.ModelForm):

    class Meta:
        model = Polideportivo
        fields = [
            'nombre',
            'descripcion',
            'hora_apertura',
            'hora_cierre',
            'idUsuario',
            'idDireccion',
        ]
        labels = {
            'nombre': 'Nombre del polideportivo',
            'descripcion': 'Descripción',
            'hora_apertura': 'Hora de apertura',
            'hora_cierre': 'Hora de cierre',
            'idUsuario': 'Administrador',
            'idDireccion': 'Dirección',
        }
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'hora_apertura': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
            'hora_cierre': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.disabled = True

class IncidenciaForm(forms.ModelForm):

    class Meta:
        model = Incidencia
        fields = ['titulo', 'descripcion', 'num_pista', 'fecha']
        labels = {
            'titulo': 'Título',
            'descripcion': 'Descripción',
            'num_pista': 'Número de pista',
            'fecha': 'Fecha',
        }
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'fecha': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def clean(self):
        super().clean()

        titulo = self.cleaned_data.get('titulo')
        descripcion = self.cleaned_data.get('descripcion')
        num_pista = self.cleaned_data.get('num_pista')
        fecha = self.cleaned_data.get('fecha')

        # El título debe tener al menos 5 caracteres
        if titulo and len(titulo.strip()) < 5:
            self.add_error('titulo', 'El título debe tener al menos 5 caracteres')

        # La descripción debe tener al menos 10 caracteres
        if descripcion and len(descripcion.strip()) < 10:
            self.add_error('descripcion', 'La descripción debe tener al menos 10 caracteres')

        # El número de pista debe ser positivo
        if num_pista is not None and num_pista <= 0:
            self.add_error('num_pista', 'El número de pista debe ser mayor que 0')

        # La fecha no puede ser futura
        if fecha and fecha > timezone.now():
            self.add_error('fecha', 'La fecha no puede ser posterior a la actual')

        return self.cleaned_data


class IncidenciaEliminarForm(forms.ModelForm):

    class Meta:
        model = Incidencia
        fields = ['titulo', 'descripcion', 'num_pista', 'fecha']
        labels = {
            'titulo': 'Título',
            'descripcion': 'Descripción',
            'num_pista': 'Número de pista',
            'fecha': 'Fecha',
        }
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'fecha': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.disabled = True

class TrabajadorForm(forms.ModelForm):
    """Edición de un trabajador por el administrador (la contraseña no se toca aquí)."""

    class Meta:
        model = Trabajador
        fields = CAMPOS_USUARIO + ['codigoDescuento', 'puesto', 'fechaContratacion', 'descuento']
        labels = dict(LABELS_USUARIO, **{
            'codigoDescuento': 'Código de descuento',
            'puesto': 'Puesto',
            'fechaContratacion': 'Fecha de contratación',
            'descuento': 'Descuento',
        })
        widgets = {
            'fechaAlta': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'fechaContratacion': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def clean(self):
        super().clean()

        codigo = self.cleaned_data.get('codigoDescuento')
        puesto = self.cleaned_data.get('puesto')
        fecha = self.cleaned_data.get('fechaContratacion')
        fechaAlta = self.cleaned_data.get('fechaAlta')
        descuento = self.cleaned_data.get('descuento')

        dni = self.cleaned_data.get('dni')
        if dni and validar_dni(dni):
            self.add_error('dni', validar_dni(dni))

        error = validar_telefono(self.cleaned_data.get('telefono'))
        if error:
            self.add_error('telefono', error)

        # El código no puede estar repetido en otro trabajador
        if codigo:
            trabajadorCodigo = Trabajador.objects.filter(codigoDescuento=codigo).first()
            if trabajadorCodigo is not None and trabajadorCodigo.pk != self.instance.pk:
                self.add_error('codigoDescuento', 'Ya existe un trabajador con ese código de descuento')

        # El código debe tener al menos 4 caracteres y sin espacios
        if codigo and (len(codigo) < 4 or ' ' in codigo):
            self.add_error('codigoDescuento', 'El código debe tener al menos 4 caracteres y no contener espacios')

        # El puesto no puede contener números
        if puesto and any(c.isdigit() for c in puesto):
            self.add_error('puesto', 'El puesto no puede contener números')

        # La fecha de contratación no puede ser futura
        if fecha and fecha > date.today():
            self.add_error('fechaContratacion', 'La fecha de contratación no puede ser futura')

        # No puede contratarse antes de darse de alta como usuario
        if fecha and fechaAlta and fecha < fechaAlta:
            self.add_error('fechaContratacion', 'No puede ser anterior a la fecha de alta del usuario')

        # El descuento asignado debe estar activo (salvo que ya lo tuviera)
        if descuento and not descuento.activo and descuento.pk != self.instance.descuento_id:
            self.add_error('descuento', 'El descuento seleccionado no está activo')

        return self.cleaned_data


class TrabajadorEliminarForm(forms.ModelForm):

    class Meta:
        model = Trabajador
        fields = CAMPOS_USUARIO + ['codigoDescuento', 'puesto', 'fechaContratacion', 'descuento']
        labels = dict(LABELS_USUARIO, **{
            'codigoDescuento': 'Código de descuento',
            'puesto': 'Puesto',
            'fechaContratacion': 'Fecha de contratación',
            'descuento': 'Descuento aplicado',
        })
        widgets = {
            'fechaAlta': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'fechaContratacion': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.disabled = True

class ResuelveForm(forms.ModelForm):
    """Si se le pasa `trabajador` (el usuario de la sesión):
       - el campo Trabajador desaparece y se usa el de la sesión,
       - el select de incidencias sólo muestra las que ESE trabajador aún no ha resuelto."""

    class Meta:
        model = Resuelve
        fields = [
            'idUsuario',
            'idIncidencia',
            'fecha_resolver',
            'observaciones',
        ]
        labels = {
            'idUsuario': 'Trabajador',
            'idIncidencia': 'Incidencia',
            'fecha_resolver': 'Fecha resuelta',
            'observaciones': 'Observaciones',
        }
        widgets = {
            'fecha_resolver': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'observaciones': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        self.trabajador = kwargs.pop('trabajador', None)
        super().__init__(*args, **kwargs)
        if self.trabajador is not None:
            del self.fields['idUsuario']
            pendientes = Incidencia.objects.exclude(resolutores=self.trabajador)
            if self.instance.pk:
                # al editar también debe aparecer la incidencia ya elegida
                pendientes = Incidencia.objects.filter(
                    Q(pk=self.instance.idIncidencia_id) | ~Q(resolutores=self.trabajador)
                )
            self.fields['idIncidencia'].queryset = pendientes.distinct()
            self.fields['idIncidencia'].empty_label = 'Selecciona una incidencia pendiente'

    def clean(self):
        super().clean()

        trabajador = self.trabajador or self.cleaned_data.get('idUsuario')
        incidencia = self.cleaned_data.get('idIncidencia')
        fecha = self.cleaned_data.get('fecha_resolver')
        observaciones = self.cleaned_data.get('observaciones')

        # El trabajador no puede resolver dos veces la misma incidencia
        if trabajador and incidencia:
            repetida = Resuelve.objects.filter(
                idUsuario=trabajador, idIncidencia=incidencia
            ).exclude(pk=self.instance.pk).exists()
            if repetida:
                self.add_error('idIncidencia', 'Este trabajador ya ha resuelto esta incidencia')

        # La fecha de resolución no puede ser futura
        if fecha and fecha > timezone.now():
            self.add_error('fecha_resolver', 'La fecha de resolución no puede ser futura')

        # No se puede resolver antes de que se creara la incidencia
        if fecha and incidencia and fecha < incidencia.fecha:
            self.add_error('fecha_resolver', 'No puede ser anterior a la fecha de la incidencia')

        # No se puede resolver antes de ser contratado
        if fecha and trabajador and fecha.date() < trabajador.fechaContratacion:
            self.add_error('fecha_resolver', 'No puede ser anterior a la fecha de contratación del trabajador')

        # Si hay observaciones, que tengan un mínimo de contenido
        if observaciones and len(observaciones.strip()) < 5:
            self.add_error('observaciones', 'Las observaciones deben tener al menos 5 caracteres')

        return self.cleaned_data


class ResuelveEliminarForm(forms.ModelForm):

    class Meta:
        model = Resuelve
        fields = [
            'idUsuario',
            'idIncidencia',
            'fecha_resolver',
            'observaciones',
        ]
        labels = {
            'idUsuario': 'Trabajador',
            'idIncidencia': 'Incidencia',
            'fecha_resolver': 'Fecha de resolución',
            'observaciones': 'Observaciones',
        }
        widgets = {
            'fecha_resolver': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'observaciones': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.disabled = True

class BusquedaAvanzadaUsuarioForm(forms.Form):
    TIPOS = [
        ('', 'Todos'),
        ('administrador', 'Administrador'),
        ('trabajador', 'Trabajador'),
        ('cliente', 'Cliente'),
    ]

    texto = forms.CharField(
        required=False,
        label='Nombre, apellidos, usuario o correo',
        help_text='Mínimo 3 caracteres',
    )
    tipo = forms.ChoiceField(
        choices=TIPOS,
        required=False,
        label='Tipo de usuario',
        widget=forms.RadioSelect,
    )
    fecha_alta_desde = forms.DateField(
        required=False,
        label='Dado de alta desde',
        widget=forms.SelectDateWidget(years=range(2024, date.today().year + 1)),
    )

    def clean(self):
        super().clean()

        texto = self.cleaned_data.get('texto')
        tipo = self.cleaned_data.get('tipo')
        fecha_desde = self.cleaned_data.get('fecha_alta_desde')

        # 1) Ningún campo es obligatorio, pero hay que rellenar al menos uno
        if not texto and not tipo and not fecha_desde:
            self.add_error('texto', 'Introduce al menos un valor para buscar.')
            self.add_error('tipo', 'Introduce al menos un valor para buscar.')
            self.add_error('fecha_alta_desde', 'Introduce al menos un valor para buscar.')

        # 2) Si se escribe un texto, mínimo 3 caracteres
        if texto and len(texto) < 3:
            self.add_error('texto', 'Debes introducir al menos 3 caracteres.')

        # 3) La fecha de alta no puede ser futura
        if fecha_desde and fecha_desde > date.today():
            self.add_error('fecha_alta_desde', 'La fecha no puede ser posterior a hoy.')

        return self.cleaned_data


class BusquedaAvanzadaDireccionForm(forms.Form):

    ciudad = forms.CharField(
        required=False,
        label='Ciudad',
        help_text='Mínimo 3 caracteres',
        widget=forms.TextInput(attrs={'placeholder': 'Ej: Sevilla'}),
    )
    provincia = forms.CharField(
        required=False,
        label='Provincia',
        help_text='Mínimo 3 caracteres',
    )
    codigo_postal = forms.IntegerField(
        required=False,
        label='Código postal',
        widget=forms.NumberInput(attrs={'min': 1, 'max': 99999}),
    )

    def clean(self):
        super().clean()

        ciudad = self.cleaned_data.get('ciudad')
        provincia = self.cleaned_data.get('provincia')
        codigo_postal = self.cleaned_data.get('codigo_postal')

        # 1) Ningún campo es obligatorio, pero hay que rellenar al menos uno
        if not ciudad and not provincia and codigo_postal is None:
            self.add_error('ciudad', 'Introduce al menos un valor para buscar.')
            self.add_error('provincia', 'Introduce al menos un valor para buscar.')
            self.add_error('codigo_postal', 'Introduce al menos un valor para buscar.')

        # 2) Si se escribe ciudad o provincia, mínimo 3 caracteres
        if ciudad and len(ciudad) < 3:
            self.add_error('ciudad', 'Debes introducir al menos 3 caracteres.')
        if provincia and len(provincia) < 3:
            self.add_error('provincia', 'Debes introducir al menos 3 caracteres.')

        # 3) El código postal es positivo y tiene como máximo 5 cifras
        if codigo_postal is not None and not (1 <= codigo_postal <= 99999):
            self.add_error('codigo_postal', 'El código postal debe tener entre 1 y 5 cifras.')

        return self.cleaned_data


class BusquedaAvanzadaIncidenciaForm(forms.Form):

    texto = forms.CharField(
        required=False,
        label='Título o descripción',
        help_text='Mínimo 3 caracteres',
    )
    num_pista = forms.IntegerField(
        required=False,
        label='Número de pista',
    )
    fecha_desde = forms.DateTimeField(
        required=False,
        label='Fecha desde',
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
    )

    def clean(self):
        super().clean()

        texto = self.cleaned_data.get('texto')
        num_pista = self.cleaned_data.get('num_pista')
        fecha_desde = self.cleaned_data.get('fecha_desde')

        # 1) Ningún campo es obligatorio, pero hay que rellenar al menos uno
        if not texto and num_pista is None and fecha_desde is None:
            self.add_error('texto', 'Introduce al menos un valor para buscar.')
            self.add_error('num_pista', 'Introduce al menos un valor para buscar.')
            self.add_error('fecha_desde', 'Introduce al menos un valor para buscar.')

        # 2) Si se escribe un texto, mínimo 3 caracteres
        if texto and len(texto) < 3:
            self.add_error('texto', 'Debes introducir al menos 3 caracteres.')

        # 3) La fecha no puede ser futura
        if fecha_desde is not None and fecha_desde > timezone.now():
            self.add_error('fecha_desde', 'La fecha no puede ser posterior a hoy.')

        return self.cleaned_data


class BusquedaAvanzadaResuelveForm(forms.Form):

    texto = forms.CharField(
        required=False,
        label='Observaciones',
        help_text='Mínimo 3 caracteres',
    )
    trabajador = forms.ModelChoiceField(
        queryset=Trabajador.objects.all(),
        required=False,
        label='Trabajador',
        empty_label='Todos los trabajadores',
        widget=forms.Select,
    )
    fecha_desde = forms.DateField(
        required=False,
        label='Resuelta desde',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )

    def __init__(self, *args, **kwargs):
        # Si quien busca es un trabajador sólo ve sus resoluciones: no puede elegir trabajador
        self.solo_propias = kwargs.pop('solo_propias', False)
        super().__init__(*args, **kwargs)
        if self.solo_propias:
            del self.fields['trabajador']

    def clean(self):
        super().clean()

        texto = self.cleaned_data.get('texto')
        trabajador = self.cleaned_data.get('trabajador')
        fecha_desde = self.cleaned_data.get('fecha_desde')

        # 1) Ningún campo es obligatorio, pero hay que rellenar al menos uno
        if not texto and trabajador is None and fecha_desde is None:
            self.add_error('texto', 'Introduce al menos un valor para buscar.')
            if 'trabajador' in self.fields:
                self.add_error('trabajador', 'Introduce al menos un valor para buscar.')
            self.add_error('fecha_desde', 'Introduce al menos un valor para buscar.')

        # 2) Si se escribe un texto, mínimo 3 caracteres
        if texto and len(texto) < 3:
            self.add_error('texto', 'Debes introducir al menos 3 caracteres.')

        # 3) La fecha no puede ser futura
        if fecha_desde is not None and fecha_desde > date.today():
            self.add_error('fecha_desde', 'La fecha no puede ser posterior a hoy.')

        return self.cleaned_data


class BusquedaAvanzadaPolideportivoForm(forms.Form):

    texto = forms.CharField(
        required=False,
        label='Nombre o descripción',
        help_text='Mínimo 3 caracteres',
    )
    hora_apertura = forms.TimeField(
        required=False,
        label='Hora de apertura',
        widget=forms.TimeInput(attrs={'type': 'time'}),
    )
    hora_cierre = forms.TimeField(
        required=False,
        label='Hora de cierre',
        widget=forms.TimeInput(attrs={'type': 'time'}),
    )

    def clean(self):
        super().clean()

        texto = self.cleaned_data.get('texto')
        hora_apertura = self.cleaned_data.get('hora_apertura')
        hora_cierre = self.cleaned_data.get('hora_cierre')

        # 1) Ningún campo es obligatorio, pero hay que rellenar al menos uno
        if not texto and hora_apertura is None and hora_cierre is None:
            self.add_error('texto', 'Introduce al menos un valor para buscar.')
            self.add_error('hora_apertura', 'Introduce al menos un valor para buscar.')
            self.add_error('hora_cierre', 'Introduce al menos un valor para buscar.')

        # 2) Si se escribe un texto, mínimo 3 caracteres
        if texto and len(texto) < 3:
            self.add_error('texto', 'Debes introducir al menos 3 caracteres.')

        # 3) La hora de apertura debe ser anterior a la de cierre
        if hora_apertura is not None and hora_cierre is not None and hora_apertura >= hora_cierre:
            self.add_error('hora_apertura', 'La hora de apertura debe ser anterior a la de cierre.')
            self.add_error('hora_cierre', 'La hora de cierre debe ser posterior a la de apertura.')

        return self.cleaned_data


class BusquedaAvanzadaTrabajadorForm(forms.Form):

    texto = forms.CharField(
        required=False,
        label='Usuario, nombre, apellidos o puesto',
        help_text='Mínimo 3 caracteres',
    )
    descuento_activo = forms.NullBooleanField(
        required=False,
        label='Descuento activo',
        widget=forms.NullBooleanSelect,
    )
    fecha_contratacion_desde = forms.DateField(
        required=False,
        label='Contratado desde',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )

    def clean(self):
        super().clean()

        texto = self.cleaned_data.get('texto')
        descuento_activo = self.cleaned_data.get('descuento_activo')
        fecha_desde = self.cleaned_data.get('fecha_contratacion_desde')

        # 1) Ningún campo es obligatorio, pero hay que rellenar al menos uno
        if not texto and descuento_activo is None and fecha_desde is None:
            self.add_error('texto', 'Introduce al menos un valor para buscar.')
            self.add_error('descuento_activo', 'Introduce al menos un valor para buscar.')
            self.add_error('fecha_contratacion_desde', 'Introduce al menos un valor para buscar.')

        # 2) Si se escribe un texto, mínimo 3 caracteres
        if texto and len(texto) < 3:
            self.add_error('texto', 'Debes introducir al menos 3 caracteres.')

        # 3) La fecha de contratación no puede ser futura
        if fecha_desde is not None and fecha_desde > date.today():
            self.add_error('fecha_contratacion_desde', 'La fecha no puede ser posterior a hoy.')

        return self.cleaned_data