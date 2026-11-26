from django.urls import path
from .views import EnviarCorreoPruebaAPIView
app_name="correo"
urlpatterns=[path("prueba/",EnviarCorreoPruebaAPIView.as_view(),name="prueba")]
