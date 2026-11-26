from django.urls import path
from . import views
app_name="proyectos"
urlpatterns=[path("",views.portafolio,name="portafolio"),path("carpeta/",views.carpeta_virtual,name="carpeta")]
