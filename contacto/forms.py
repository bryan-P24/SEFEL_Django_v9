"""Formularios y clean_* de GAIA adaptados a cotizaciones reales de SEFEL."""
import re
from django import forms
from django.core.exceptions import ValidationError

SERVICIOS = [
    ("estructuras", "Estructuras metálicas"), ("fabricacion", "Fabricación a medida"),
    ("obra_civil", "Obra civil"), ("mantencion", "Mantención y reparación"),
    ("otro", "Otro servicio"),
]


def validar_rut(valor):
    valor = re.sub(r"[.\s]", "", (valor or "")).upper()
    if not re.fullmatch(r"\d{7,8}-[\dK]", valor):
        raise ValidationError("Ingresa un RUT válido (con dígito verificador).")
    n, digito = valor.split("-")
    total, factor = 0, 2
    for x in reversed(n):
        total += int(x) * factor
        factor = 2 if factor == 7 else factor + 1
    resto = 11 - total % 11
    esperado = "0" if resto == 11 else "K" if resto == 10 else str(resto)
    if esperado != digito:
        raise ValidationError("El dígito verificador del RUT no coincide.")
    return valor


class CotizacionForm(forms.Form):
    nombre = forms.CharField(label="Nombre completo", min_length=2, max_length=120)
    correo = forms.EmailField(label="Correo electrónico", max_length=200)
    telefono = forms.CharField(label="Teléfono", min_length=8, max_length=22)
    servicio = forms.ChoiceField(label="Servicio solicitado", choices=SERVICIOS)
    comuna = forms.CharField(label="Comuna del proyecto", min_length=2, max_length=80)
    descripcion = forms.CharField(label="Descripción del requerimiento", min_length=10, max_length=4000, widget=forms.Textarea(attrs={"rows":5}))
    corporativo = forms.BooleanField(label="Represento una empresa", required=False)
    rut_empresa = forms.CharField(label="RUT de empresa", required=False, max_length=15)
    razon_social = forms.CharField(label="Razón social", required=False, max_length=200)
    orden_compra = forms.CharField(label="Orden de compra (opcional)", required=False, max_length=100)
    centro_costo = forms.CharField(label="Centro de costo (opcional)", required=False, max_length=100)
    urgente = forms.BooleanField(label="Requerimiento urgente", required=False)
    acepta_datos = forms.BooleanField(label="Acepto el tratamiento de mis datos", required=True)
    acepta_correo = forms.BooleanField(label="Deseo confirmación por correo", required=False)
    turnstile_token = forms.CharField(required=False, widget=forms.HiddenInput)
    archivos = forms.FileField(required=False, label="Archivo (opcional; JPG, PNG o PDF)")

    def clean_nombre(self):
        valor = self.cleaned_data["nombre"].strip()
        if not any(c.isalpha() for c in valor):
            raise ValidationError("Debe contener letras.")
        return valor

    def clean_telefono(self):
        valor = self.cleaned_data["telefono"].strip()
        if not re.fullmatch(r"\+?[\d\s()\-]{8,22}", valor) or len(re.sub(r"\D", "", valor)) < 8:
            raise ValidationError("Ingresa un teléfono válido de al menos 8 dígitos.")
        return valor

    def clean_archivos(self):
        file = self.cleaned_data.get("archivos")
        if not file: return file
        if file.size <= 0 or file.size > 10 * 1024 * 1024:
            raise ValidationError("Cada archivo debe pesar menos de 10 MB.")
        if file.content_type not in ("image/jpeg", "image/png", "application/pdf"):
            raise ValidationError("Solo se admiten JPG, PNG o PDF.")
        # La función del servidor valida también las firmas reales del archivo.
        return file

    def clean(self):
        c = super().clean()
        if c.get("corporativo"):
            try: c["rut_empresa"] = validar_rut(c.get("rut_empresa"))
            except ValidationError as err: self.add_error("rut_empresa", err)
            if len((c.get("razon_social") or "").strip()) < 2:
                self.add_error("razon_social", "Ingresa la razón social.")
        return c
