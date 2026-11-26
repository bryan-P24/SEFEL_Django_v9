from django.contrib import admin
from .models import EnlaceInformativo

@admin.register(EnlaceInformativo)
class EnlaceInformativoAdmin(admin.ModelAdmin):
    list_display=("titulo","activo","orden","updated")
    list_filter=("activo",)
    search_fields=("titulo","descripcion")
