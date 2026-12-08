from django import forms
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
            'fechaAlta'
        ]
        labels = {
            'nombreUsuario': 'Nombre de usuario',
            'nombre': 'Nombre',
            'correoElectronico': 'Correo Electrónico',
            'dni': 'DNI',
            'contrasenia': 'Contraseña',
            'telefono': 'Número de teléfono',
            'fechaAlta': 'Fecha de Alta',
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
           'descripion': 'Descripción',
           'hora_apertura': 'Hora de Apertura',
           'hora_cierre': 'Hora de Ciere',
           'idUsuario':'Usuario',
           'idDireccion': 'Dirección',
       }
       widgets = {
            'hora_apertura': forms.TimeInput(
                format='%H:%M',
                attrs={'type': 'time'},
            ),
            'hora_cierre': forms.TimeInput(
                format='%H:%M',
                attrs={'type': 'time'},
            ),
        }

       
class IncidenciaForm(forms.ModelForm):

   class Meta:
       model = Incidencia
       fields = [
           'titulo',
           'descripcion',
           'num_pista',
           'fecha',
       ]


       labels = {
           'titulo': 'Titulo',
           'descripion': 'Descripción',
           'num_pista': 'Número de pista',
           'fecha': 'Fecha',
       }


       widgets = {
            'fecha': forms.DateInput(attrs={'type': 'date'}),       
        }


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
            'fechaAlta': forms.DateInput(attrs={'type': 'date'}),
            'fechaContratacion': forms.DateInput(attrs={'type': 'date'}),
        }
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
               'idUsuario': 'Usuario',
               'idIncidencia': 'Incidencia',
               'fecha_resolver': 'Fecha resuelta',
               'observaciones':'Observaciones'
           }
  
           widgets = {
               'fecha_resolver': forms.DateInput(attrs={'type': 'date'}),  
           }

