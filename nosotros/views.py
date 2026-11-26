from django.shortcuts import render

def nosotros(request):
    return render(request,"core/index.html",{"initial_view":"nosotros"})
