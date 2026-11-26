from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory
from .views import EnviarCorreoPruebaAPIView
class CorreoProtegido(SimpleTestCase):
    def test_no_permite_envio_anonimo(self):
        r=EnviarCorreoPruebaAPIView.as_view()(APIRequestFactory().post("/correo/prueba/", {"mensaje":"Hola prueba"}))
        self.assertIn(r.status_code,(401,403))
