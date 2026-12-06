from django import forms
from .models import Usuario, Direccion, Polideportivo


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

    def __init__(self, *args, **kwargs): #Hacemos esto cuando un campo queremos que se deje vacio.
        super().__init__(*args, **kwargs)
        # Al editar, la contraseña no es obligatoria
        if self.instance.pk:
            self.fields['contrasenia'].required = False
            self.fields['contrasenia'].help_text = "Déjala vacía para no cambiarla"
    
    #Conservamos la contraseña anterior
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
        }

    def clean(self):
        super().clean()

        nombre = self.cleaned_data.get('nombre')

        # Comprobamos que no exista otro polideportivo con ese nombre
        polideportivo = Polideportivo.objects.filter(nombre=nombre).first()

        if (not (nombre is None
                    or (not self.instance is None and nombre.pk == self.instance.pk))):
                   self.add_error('nombre', 'Ya existe un polideportivo con ese nombre')
        return self.cleaned_data