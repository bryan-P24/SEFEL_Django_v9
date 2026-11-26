from django.urls import path
from .views import informacion
app_name="informacion"
urlpatterns=[path("",informacion,name="lista")]
