"""Modelo propio editable desde Django Admin, adaptado de GAIA Información.
No duplica clientes ni cotizaciones de Supabase.
"""
from django.db import models

class EnlaceInformativo(models.Model):
    nombre_clave=models.CharField(max_length=80,unique=True)
    titulo=models.CharField(max_length=120)
    descripcion=models.CharField(max_length=350)
    enlace=models.URLField(max_length=450)
    activo=models.BooleanField(default=True)
    orden=models.PositiveSmallIntegerField(default=0)
    created=models.DateTimeField(auto_now_add=True)
    updated=models.DateTimeField(auto_now=True)

    class Meta:
        ordering=("orden","titulo")
        verbose_name="Enlace informativo"
        verbose_name_plural="Enlaces informativos"

    def __str__(self): return self.titulo
