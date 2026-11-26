from django.urls import path
from .views import CotizacionesAPIView, CotizacionDetalleAPIView
app_name="cotizaciones"
urlpatterns=[
    path("cotizaciones/",CotizacionesAPIView.as_view(),name="lista"),
    path("cotizaciones/<uuid:id>/",CotizacionDetalleAPIView.as_view(),name="detalle"),
]
