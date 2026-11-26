from django.test import SimpleTestCase
from .forms import CotizacionForm, validar_rut
from django.core.exceptions import ValidationError

class ValidacionesFormulario(SimpleTestCase):
    def test_rechaza_telefono_muy_corto(self):
        form=CotizacionForm(data={"nombre":"Cliente Demo","correo":"test@example.com","telefono":"12",
        "servicio":"estructuras","comuna":"Coelemu","descripcion":"Necesito una estructura para bodega.","acepta_datos":"on"})
        self.assertFalse(form.is_valid())
        self.assertIn("telefono",form.errors)

    def test_exige_consentimiento(self):
        form=CotizacionForm(data={"nombre":"Cliente Demo","correo":"test@example.com","telefono":"+56912345678",
        "servicio":"estructuras","comuna":"Coelemu","descripcion":"Necesito una estructura para bodega."})
        self.assertFalse(form.is_valid())
        self.assertIn("acepta_datos",form.errors)

    def test_rut_valido(self):
        self.assertEqual(validar_rut("12.345.678-5"),"12345678-5")

    def test_rut_invalido(self):
        with self.assertRaises(ValidationError): validar_rut("12.345.678-4")
