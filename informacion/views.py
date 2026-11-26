from django.shortcuts import render
from django.core.paginator import Paginator
from .models import EnlaceInformativo

def informacion(request):
    q=EnlaceInformativo.objects.filter(activo=True)
    page_obj=Paginator(q,12).get_page(request.GET.get("page"))
    return render(request,"informacion/informacion.html",{"page_obj":page_obj})
