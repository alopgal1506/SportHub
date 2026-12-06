from django import forms
from .models import Usuario
class UsuarioEliminarForm(forms.ModelForm):

    class Meta:
        model = Usuario
        fields = [
            'nombreUsuario',
            'nombre',
            'apellidos',
            'correoElectronico',
            'dni',
            'telefono',
            'fechaAlta',
        ]
        labels = {
            'nombreUsuario': 'Nombre de usuario',
            'correoElectronico': 'Correo electrónico',
            'dni': 'DNI',
            'telefono': 'Número de teléfono',
            'fechaAlta': 'Fecha de alta',
        }
        widgets = {
            'fechaAlta': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo queremos MOSTRAR los datos, no editarlos
        for campo in self.fields.values():
            campo.disabled = True