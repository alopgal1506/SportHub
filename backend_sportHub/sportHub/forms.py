from django import forms

class UsuarioForm(forms.Form):
    nombreUsuario=forms.CharField(label="NombreUsuario", required=True, max_length=20, help_text="20 carácteres como máximo")
    nombre=forms.CharField(label="Nombre", required=True, max_length=20, help_text="20 carácteres como máximo")
    apellidos=forms.CharField(label="Apellidos", required=True, max_length=50, help_text="50 carácteres como máximo")
    correoElectronico=forms.CharField(label="Nombre", required=True, max_length=50, help_text="50 carácteres como máximo")
    dni = forms.CharField(label="DNI",required=True,max_length=9,help_text="Introduce tu DNI (9 caracteres)")
    contrasenia = forms.CharField(label="Contraseña",required=True,max_length=128,widget=forms.PasswordInput,help_text="Introduce tu contraseña")
    telefono = forms.IntegerField(label="Teléfono",required=False,help_text="Introduce tu número de teléfono")
    fechaAlta = forms.DateField(label="Fecha de alta",required=True,widget=forms.DateInput(attrs={'type': 'date'}),help_text="Selecciona la fecha de alta")
    