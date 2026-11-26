"""Relaciones como las aprendidas en GAIA, conservando las tablas de Supabase.

Proyecto tiene relación con Cliente (ForeignKey) y trabajadores/proveedores
(ManyToManyField con tabla intermedia); managed=False significa que Django no
crea ni modifica estas tablas ya existentes.
"""
import uuid
from django.db import models
from cotizaciones.models import Cliente

class Trabajador(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4)
    nombre=models.CharField(max_length=160)
    rut=models.CharField(max_length=12,blank=True,null=True)
    class Meta:
        managed=False
        db_table="trabajador"
    def __str__(self): return self.nombre

class Proveedor(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4)
    nombre=models.CharField(max_length=160)
    rut=models.CharField(max_length=12,blank=True,null=True)
    class Meta:
        managed=False
        db_table="proveedor"
    def __str__(self): return self.nombre

class Proyecto(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4)
    cliente=models.ForeignKey(Cliente,on_delete=models.SET_NULL,null=True,db_column="cliente_id")
    nombre=models.CharField(max_length=160)
    descripcion=models.TextField()
    ficha_tecnica=models.TextField()
    comuna=models.CharField(max_length=80)
    estado=models.CharField(max_length=30)
    publicado=models.BooleanField(default=False)
    autoriza_publicacion=models.BooleanField(default=False)
    creado_en=models.DateTimeField()
    trabajadores=models.ManyToManyField(Trabajador,through="ProyectoTrabajador",related_name="proyectos")
    proveedores=models.ManyToManyField(Proveedor,through="ProyectoProveedor",related_name="proyectos")
    class Meta:
        managed=False
        db_table="proyecto"
    def __str__(self): return self.nombre

class ProyectoTrabajador(models.Model):
    proyecto=models.ForeignKey(Proyecto,on_delete=models.CASCADE,db_column="proyecto_id")
    trabajador=models.ForeignKey(Trabajador,on_delete=models.CASCADE,db_column="trabajador_id")
    class Meta:
        managed=False
        db_table="proyecto_trabajador"
        unique_together=(("proyecto","trabajador"),)
        constraints=[models.UniqueConstraint(fields=["proyecto","trabajador"],name="proyecto_trabajador_unico_django")]

class ProyectoProveedor(models.Model):
    proyecto=models.ForeignKey(Proyecto,on_delete=models.CASCADE,db_column="proyecto_id")
    proveedor=models.ForeignKey(Proveedor,on_delete=models.CASCADE,db_column="proveedor_id")
    class Meta:
        managed=False
        db_table="proyecto_proveedor"
        unique_together=(("proyecto","proveedor"),)
        constraints=[models.UniqueConstraint(fields=["proyecto","proveedor"],name="proyecto_proveedor_unico_django")]
