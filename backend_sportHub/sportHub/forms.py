from django import forms
from datetime import date, datetime
from .models import Trabajador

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
        if fecha_desde is not None and fecha_desde > datetime.now():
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