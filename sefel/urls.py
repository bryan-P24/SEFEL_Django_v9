from django.contrib import admin
from django.urls import include, path
from core import views as core_views
from proyectos import views as proyectos_views

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", core_views.home, name="inicio"),
    path("nosotros/", core_views.nosotros, name="nosotros"),
    path("servicios/", core_views.servicios, name="servicios"),
    path("portafolio/", proyectos_views.portafolio, name="portafolio"),
    path("carpeta-virtual/", proyectos_views.carpeta_virtual, name="carpeta_virtual"),
    path("intranet/", core_views.intranet, name="intranet"),
    path("cotizar/", core_views.cotizar_spa, name="cotizar_spa"),
    path("contacto/", include("contacto.urls")),
    path("informacion/", include("informacion.urls")),
    path("api/", include("cotizaciones.urls")),
    path("correo/", include("correo.urls")),
]
handler404 = "core.views.error_404"
