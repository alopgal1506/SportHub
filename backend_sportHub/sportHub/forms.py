from django import forms
from .models import Usuario, Direccion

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
            'fechaAlta'
        ]
        labels = {
            'nombreUsuario': 'Nombre de usuario',
            'nombre': 'Nombre',
            'correoElectronico': 'ejemplo@gmail.com',
            'dni': 'DNI',
            'contrasenia': '.....',
            'telefono': 'Número de teléfono',
            'fechaAlta': 'dd/MM/YYYY',
        }

        widgets = {
            'contrasenia': forms.PasswordInput(),
            'fechaAlta': forms.DateInput(attrs={'type': 'date'}),
        }
        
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
        
class PolideportivoForm(forms.ModelForm):

    class Meta:
        model = Direccion
        fields = [
            'nombre',
            'descripion',
            'provincia',
            'hora_apertura',
            'hora_cierre',
            'idDireccion',
        ]

        labels = {
            'nombre': 'Nombre del Polideportivo',
            'descripion': 'Escribe una descripción',
            'provincia': 'Nombre provincia',
            'hora_apertura': 'HH:MM',
            'hora_cierre': 'HH:MM',
            'idDireccion': 'Seleccione una opción',
        }

        widgets = {
            'calleNumero': forms.Textarea(attrs={'rows': 2}),
        }

class TrabajadorForm(forms.ModelForm):
     class Meta:
            model = Direccion
            fields = [
                'codigoDescuento',
                'puesto',
                'fechaContratacion',
                'hora_apertura',
                'hora_cierre',
                'idDireccion',
            ]
    
            labels = {
                'nombre': 'Nombre del Polideportivo',
                'descripion': 'Escribe una descripción',
                'provincia': 'Nombre provincia',
                'hora_apertura': 'HH:MM',
                'hora_cierre': 'HH:MM',
                'idDireccion': 'Seleccione una opción',
            }
    
            widgets = {
                'calleNumero': forms.Textarea(attrs={'rows': 2}),
            }