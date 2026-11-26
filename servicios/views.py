from django.shortcuts import render

def servicios(request):
    return render(request,"core/index.html",{"initial_view":"servicios"})
