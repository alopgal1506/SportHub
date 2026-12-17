from datetime import date

from django import forms
from django.utils import timezone

from .models import Usuario, Direccion, Polideportivo, Incidencia, Trabajador, Resuelve, Descuento
from django.contrib.auth.forms import UserCreationForm

class UsuarioForm(forms.ModelForm):
    password = forms.CharField(
        label="Contraseña",
        required=False,
        widget=forms.PasswordInput()
    )

    class Meta:
        model = Usuario
        fields = [
            'username', 'first_name', 'last_name', 'email',
            'dni', 'telefono', 'rol'
        ]
        labels = {
            'username': 'Nombre de usuario',
            'first_name': 'Nombre',
            'last_name': 'Apellidos',
            'email': 'Correo electrónico',
            'dni': 'DNI',
            'telefono': 'Número de teléfono',
            'rol': 'Rol',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['password'].required = False
            self.fields['password'].help_text = "Déjala vacía para no cambiarla"
        else:
            self.fields['password'].required = True

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        email = cleaned_data.get('email')
        dni = cleaned_data.get('dni')

        usuario_nombre = Usuario.objects.filter(username=username).first()
        if usuario_nombre and usuario_nombre.pk != self.instance.pk:
            self.add_error('username', 'Ya existe un usuario con ese nombre de usuario')

        usuario_correo = Usuario.objects.filter(email=email).first()
        if usuario_correo and usuario_correo.pk != self.instance.pk:
            self.add_error('email', 'Ya existe un usuario con ese correo')

        if dni:
            usuario_dni = Usuario.objects.filter(dni=dni).first()
            if usuario_dni and usuario_dni.pk != self.instance.pk:
                self.add_error('dni', 'Ya existe un usuario con ese DNI')

        return cleaned_data

    def save(self, commit=True):
        usuario = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            usuario.set_password(password)
        elif not usuario.pk:
            raise forms.ValidationError("La contraseña es obligatoria.")
        if commit:
            usuario.save()
            self.save_m2m()
        return usuario


class UsuarioEliminarForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = [
            'username', 'first_name', 'last_name',
            'email', 'dni', 'telefono', 'rol'
        ]
        labels = {
            'username': 'Nombre de usuario',
            'first_name': 'Nombre',
            'last_name': 'Apellidos',
            'email': 'Correo electrónico',
            'dni': 'DNI',
            'telefono': 'Número de teléfono',
            'rol': 'Rol',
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
    # Estos campos pertenecen al Usuario relacionado, no directamente a Trabajador.
    username = forms.CharField(label="Nombre de usuario")
    first_name = forms.CharField(label="Nombre")
    last_name = forms.CharField(label="Apellidos")
    email = forms.EmailField(label="Correo electrónico")
    dni = forms.CharField(label="DNI", required=False)
    telefono = forms.IntegerField(label="Número de teléfono", required=False)
    password = forms.CharField(
        label="Contraseña",
        required=False,
        widget=forms.PasswordInput()
    )

    class Meta:
        model = Trabajador
        fields = [
            'codigoDescuento',
            'puesto',
            'fechaContratacion',
            'descuento',
        ]
        labels = {
            'codigoDescuento': 'Código de descuento',
            'puesto': 'Puesto',
            'fechaContratacion': 'Fecha de contratación',
            'descuento': 'Descuento',
        }
        widgets = {
            'fechaContratacion': forms.DateInput(
                attrs={'type': 'date'}, format='%Y-%m-%d'
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.usuario_id:
            usuario = self.instance.usuario
            self.fields['username'].initial = usuario.username
            self.fields['first_name'].initial = usuario.first_name
            self.fields['last_name'].initial = usuario.last_name
            self.fields['email'].initial = usuario.email
            self.fields['dni'].initial = usuario.dni
            self.fields['telefono'].initial = usuario.telefono
            self.fields['password'].required = False
            self.fields['password'].help_text = "Déjala vacía para no cambiarla"
        else:
            self.fields['password'].required = True

    def clean(self):
        cleaned_data = super().clean()
        codigo = cleaned_data.get('codigoDescuento')
        puesto = cleaned_data.get('puesto')
        fecha = cleaned_data.get('fechaContratacion')
        descuento = cleaned_data.get('descuento')
        username = cleaned_data.get('username')
        email = cleaned_data.get('email')
        dni = cleaned_data.get('dni')

        if codigo:
            repetido = Trabajador.objects.filter(
                codigoDescuento=codigo
            ).exclude(pk=self.instance.pk).exists()
            if repetido:
                self.add_error('codigoDescuento', 'Ya existe un trabajador con ese código de descuento')

        if codigo and (len(codigo) < 4 or ' ' in codigo):
            self.add_error('codigoDescuento', 'El código debe tener al menos 4 caracteres y no contener espacios')

        if puesto and any(c.isdigit() for c in puesto):
            self.add_error('puesto', 'El puesto no puede contener números')

        if fecha and fecha > date.today():
            self.add_error('fechaContratacion', 'La fecha de contratación no puede ser futura')

        if fecha and self.instance.pk and self.instance.usuario_id:
            fecha_alta = self.instance.usuario.date_joined.date()
            if fecha < fecha_alta:
                self.add_error('fechaContratacion', 'No puede ser anterior a la fecha de alta del usuario')

        if descuento and not descuento.activo:
            self.add_error('descuento', 'El descuento seleccionado no está activo')

        if username:
            usuarios = Usuario.objects.filter(username=username)
            if self.instance.pk and self.instance.usuario_id:
                usuarios = usuarios.exclude(pk=self.instance.usuario_id)
            if usuarios.exists():
                self.add_error('username', 'Ya existe un usuario con ese nombre de usuario')

        if email:
            usuarios = Usuario.objects.filter(email=email)
            if self.instance.pk and self.instance.usuario_id:
                usuarios = usuarios.exclude(pk=self.instance.usuario_id)
            if usuarios.exists():
                self.add_error('email', 'Ya existe un usuario con ese correo')

        if dni:
            usuarios = Usuario.objects.filter(dni=dni)
            if self.instance.pk and self.instance.usuario_id:
                usuarios = usuarios.exclude(pk=self.instance.usuario_id)
            if usuarios.exists():
                self.add_error('dni', 'Ya existe un usuario con ese DNI')

        return cleaned_data

    def save(self, commit=True):
        trabajador = super().save(commit=False)

        if trabajador.usuario_id:
            usuario = trabajador.usuario
        else:
            usuario = Usuario()

        usuario.username = self.cleaned_data['username']
        usuario.first_name = self.cleaned_data['first_name']
        usuario.last_name = self.cleaned_data['last_name']
        usuario.email = self.cleaned_data['email']
        usuario.dni = self.cleaned_data.get('dni') or None
        usuario.telefono = self.cleaned_data.get('telefono')
        password = self.cleaned_data.get('password')

        if password:
            usuario.set_password(password)
        elif not usuario.pk:
            raise forms.ValidationError("La contraseña es obligatoria.")

        usuario.rol = Usuario.TRABAJADOR

        if commit:
            usuario.save()
            trabajador.usuario = usuario
            trabajador.save()
            self.save_m2m()
        else:
            trabajador.usuario = usuario

        return trabajador


class TrabajadorEliminarForm(forms.ModelForm):
    username = forms.CharField(label="Nombre de usuario", disabled=True, required=False)
    first_name = forms.CharField(label="Nombre", disabled=True, required=False)
    last_name = forms.CharField(label="Apellidos", disabled=True, required=False)
    email = forms.EmailField(label="Correo electrónico", disabled=True, required=False)
    dni = forms.CharField(label="DNI", disabled=True, required=False)
    telefono = forms.IntegerField(label="Número de teléfono", disabled=True, required=False)

    class Meta:
        model = Trabajador
        fields = [
            'codigoDescuento',
            'puesto',
            'fechaContratacion',
            'descuento',
        ]
        labels = {
            'codigoDescuento': 'Código de descuento',
            'puesto': 'Puesto',
            'fechaContratacion': 'Fecha de contratación',
            'descuento': 'Descuento aplicado',
        }
        widgets = {
            'fechaContratacion': forms.DateInput(
                attrs={'type': 'date'}, format='%Y-%m-%d'
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.usuario_id:
            usuario = self.instance.usuario
            self.fields['username'].initial = usuario.username
            self.fields['first_name'].initial = usuario.first_name
            self.fields['last_name'].initial = usuario.last_name
            self.fields['email'].initial = usuario.email
            self.fields['dni'].initial = usuario.dni
            self.fields['telefono'].initial = usuario.telefono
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

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request')
        super().__init__(*args, **kwargs)
        usuario = self.request.user
        if usuario.rol == Usuario.TRABAJADOR:
            trabajador = usuario.trabajador
            self.initial['idUsuario'] = trabajador.pk
            self.fields['idUsuario'].widget = forms.HiddenInput()
            self.fields['idUsuario'].disabled = True
            resueltas = Resuelve.objects.filter(idUsuario=trabajador).exclude(
                pk=self.instance.pk).values('idIncidencia')
            self.fields['idIncidencia'].queryset = Incidencia.objects.exclude(pk__in=resueltas)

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
    
class RegistroForm(UserCreationForm):
    roles = ((Usuario.CLIENTE, 'Cliente'), (Usuario.TRABAJADOR, 'Trabajador'))
    rol = forms.ChoiceField(choices=roles)
    # Solo clientes
    fecha_nacimiento = forms.DateField(required=False, label='Fecha de nacimiento (clientes)',
                                       widget=forms.DateInput(attrs={'type': 'date'}))
    deporte_favorito = forms.CharField(required=False, max_length=30, label='Deporte favorito (clientes)')
    # Solo trabajadores
    puesto = forms.CharField(required=False, max_length=50, label='Puesto (trabajadores)')
    codigoDescuento = forms.CharField(required=False, max_length=20, label='Código de descuento (trabajadores)')
    fechaContratacion = forms.DateField(required=False, label='Fecha de contratación (trabajadores)',
                                        widget=forms.DateInput(attrs={'type': 'date'}))
    descuento = forms.ModelChoiceField(queryset=Descuento.objects.filter(activo=True),
                                       required=False, label='Descuento (trabajadores)')

    class Meta:
        model = Usuario
        fields = ('username', 'email', 'password1', 'password2', 'rol')

    def clean(self):
        super().clean()
        datos = self.cleaned_data
        rol = int(datos.get('rol') or 0)

        if rol == Usuario.CLIENTE:
            nacimiento = datos.get('fecha_nacimiento')
            if not nacimiento:
                self.add_error('fecha_nacimiento', 'Obligatorio para clientes')
            elif (date.today() - nacimiento).days < 16 * 365.25:
                self.add_error('fecha_nacimiento', 'Debes tener al menos 16 años')

        if rol == Usuario.TRABAJADOR:
            for campo in ('puesto', 'codigoDescuento', 'fechaContratacion', 'descuento'):
                if not datos.get(campo):
                    self.add_error(campo, 'Obligatorio para trabajadores')
            codigo = datos.get('codigoDescuento')
            if codigo and Trabajador.objects.filter(codigoDescuento=codigo).exists():
                self.add_error('codigoDescuento', 'Ese código ya existe')
            fecha = datos.get('fechaContratacion')
            if fecha and fecha > date.today():
                self.add_error('fechaContratacion', 'No puede ser futura')
        return datos

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.rol = int(self.cleaned_data['rol'])
        if commit:
            usuario.save()
        return usuario