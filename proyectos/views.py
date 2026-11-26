from django.shortcuts import render

def portafolio(request):
    return render(request,"core/index.html",{"initial_view":"portafolio"})

def carpeta_virtual(request):
    return render(request,"core/index.html",{"initial_view":"carpeta"})
