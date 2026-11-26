from django.db import migrations,models

class Migration(migrations.Migration):
    initial=True
    dependencies=[]
    operations=[migrations.CreateModel(name="EnlaceInformativo",fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
        ("nombre_clave",models.CharField(max_length=80,unique=True)),
        ("titulo",models.CharField(max_length=120)),
        ("descripcion",models.CharField(max_length=350)),
        ("enlace",models.URLField(max_length=450)),
        ("activo",models.BooleanField(default=True)),
        ("orden",models.PositiveSmallIntegerField(default=0)),
        ("created",models.DateTimeField(auto_now_add=True)),
        ("updated",models.DateTimeField(auto_now=True)),
    ],options={"ordering":("orden","titulo"),"verbose_name":"Enlace informativo","verbose_name_plural":"Enlaces informativos"})]
