from datetime import date

from django import forms
from django.utils import timezone

from .models import Usuario, Direccion, Polideportivo, Incidencia, Trabajador, Resuelve


class UsuarioForm(forms.ModelForm):

    class Meta:
        model = Usuario
        fields = [
            'nombreUsuario',
            'nombre',
            'apellidos',
            'correoElectronico',
            'dni',
            'contrasenia',
            'telefono',
            'fechaAlta',
        ]
        labels = {
            'nombreUsuario': 'Nombre de usuario',
            'nombre': 'Nombre',
            'apellidos': 'Apellidos',
            'correoElectronico': 'Correo Electrónico',
            'dni': 'DNI',
            'contrasenia': 'Contraseña',
            'telefono': 'Número de teléfono',
            'fechaAlta': 'Fecha de Alta',
        }
        widgets = {
            'contrasenia': forms.PasswordInput(),
            'fechaAlta': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Al editar, la contraseña no es obligatoria
        if self.instance.pk:
            self.fields['contrasenia'].required = False
            self.fields['contrasenia'].help_text = "Déjala vacía para no cambiarla"

    # Conservamos la contraseña anterior
    def clean_contrasenia(self):
        contrasenia = self.cleaned_data.get('contrasenia')
        if not contrasenia and self.instance.pk:
            return self.instance.contrasenia
        return contrasenia

    def clean(self):
        super().clean()

        nombreUsuario = self.cleaned_data.get('nombreUsuario')
        correo = self.cleaned_data.get('correoElectronico')
        dni = self.cleaned_data.get('dni')

        # Comprobamos que no exista otro usuario con ese nombre de usuario
        usuarioNombre = Usuario.objects.filter(nombreUsuario=nombreUsuario).first()
        if (not (usuarioNombre is None
                 or (not self.instance is None and usuarioNombre.pk == self.instance.pk))):
            self.add_error('nombreUsuario', 'Ya existe un usuario con ese nombre de usuario')

        # Comprobamos que no exista otro usuario con ese correo
        usuarioCorreo = Usuario.objects.filter(correoElectronico=correo).first()
        if (not (usuarioCorreo is None
                 or (not self.instance is None and usuarioCorreo.pk == self.instance.pk))):
            self.add_error('correoElectronico', 'Ya existe un usuario con ese correo')

        # Comprobamos que no exista otro usuario con ese DNI
        usuarioDni = Usuario.objects.filter(dni=dni).first()
        if (not (usuarioDni is None
                 or (not self.instance is None and usuarioDni.pk == self.instance.pk))):
            self.add_error('dni', 'Ya existe un usuario con ese DNI')

        return self.cleaned_data


class UsuarioEliminarForm(forms.ModelForm):

    class Meta:
        model = Usuario
        fields = [
            'nombreUsuario',
            'nombre',
            'apellidos',
            'correoElectronico',
            'dni',
            'contrasenia',
            'telefono',
            'fechaAlta',
        ]
        labels = {
            'nombreUsuario': 'Nombre de usuario',
            'nombre': 'Nombre',
            'apellidos': 'Apellidos',
            'correoElectronico': 'Correo Electrónico',
            'dni': 'DNI',
            'contrasenia': 'Contraseña',
            'telefono': 'Número de teléfono',
            'fechaAlta': 'Fecha de Alta',
        }
        widgets = {
            'contrasenia': forms.PasswordInput(),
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

    class Meta:
        model = Trabajador
        fields = [
            # campos de usuario
            'nombreUsuario',
            'nombre',
            'apellidos',
            'correoElectronico',
            'dni',
            'contrasenia',
            'telefono',
            'fechaAlta',
            # campos de trabajador
            'codigoDescuento',
            'puesto',
            'fechaContratacion',
            'descuento',
        ]
        labels = {
            'nombreUsuario': 'Nombre de usuario',
            'nombre': 'Nombre',
            'apellidos': 'Apellidos',
            'correoElectronico': 'Correo Electrónico',
            'dni': 'DNI',
            'contrasenia': 'Contraseña',
            'telefono': 'Número de teléfono',
            'fechaAlta': 'Fecha de Alta',
            'codigoDescuento': 'Código de descuento',
            'puesto': 'Puesto',
            'fechaContratacion': 'Fecha de contratación',
            'descuento': 'Descuento',
        }
        widgets = {
            'contrasenia': forms.PasswordInput(),
            'fechaAlta': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'fechaContratacion': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Al editar, la contraseña no es obligatoria
        if self.instance.pk:
            self.fields['contrasenia'].required = False
            self.fields['contrasenia'].help_text = "Déjala vacía para no cambiarla"

    # Conservamos la contraseña anterior
    def clean_contrasenia(self):
        contrasenia = self.cleaned_data.get('contrasenia')
        if not contrasenia and self.instance.pk:
            return self.instance.contrasenia
        return contrasenia

    def clean(self):
        super().clean()

        codigo = self.cleaned_data.get('codigoDescuento')
        puesto = self.cleaned_data.get('puesto')
        fecha = self.cleaned_data.get('fechaContratacion')
        fechaAlta = self.cleaned_data.get('fechaAlta')
        descuento = self.cleaned_data.get('descuento')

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

        # El descuento asignado debe estar activo
        if descuento and not descuento.activo:
            self.add_error('descuento', 'El descuento seleccionado no está activo')

        return self.cleaned_data


class TrabajadorEliminarForm(forms.ModelForm):

    class Meta:
        model = Trabajador
        fields = [
            # campos de usuario
            'nombreUsuario',
            'nombre',
            'apellidos',
            'correoElectronico',
            'dni',
            'contrasenia',
            'telefono',
            'fechaAlta',
            # campos de trabajador
            'codigoDescuento',
            'puesto',
            'fechaContratacion',
            'descuento',
        ]
        labels = {
            'nombreUsuario': 'Nombre de usuario',
            'nombre': 'Nombre',
            'apellidos': 'Apellidos',
            'correoElectronico': 'Correo Electrónico',
            'dni': 'DNI',
            'contrasenia': 'Contraseña',
            'telefono': 'Número de teléfono',
            'fechaAlta': 'Fecha de Alta',
            'codigoDescuento': 'Código de descuento',
            'puesto': 'Puesto',
            'fechaContratacion': 'Fecha de contratación',
            'descuento': 'Descuento aplicado',
        }
        widgets = {
            'contrasenia': forms.PasswordInput(),
            'fechaAlta': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'fechaContratacion': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.disabled = True

class ResuelveForm(forms.ModelForm):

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

    def clean(self):
        super().clean()

        trabajador = self.cleaned_data.get('idUsuario')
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
        ('normal', 'Usuario normal'),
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

    def clean(self):
        super().clean()

        texto = self.cleaned_data.get('texto')
        trabajador = self.cleaned_data.get('trabajador')
        fecha_desde = self.cleaned_data.get('fecha_desde')

        # 1) Ningún campo es obligatorio, pero hay que rellenar al menos uno
        if not texto and trabajador is None and fecha_desde is None:
            self.add_error('texto', 'Introduce al menos un valor para buscar.')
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