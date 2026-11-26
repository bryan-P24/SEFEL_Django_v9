from .models import EnlaceInformativo

def enlaces_informativos(request):
    # QuerySet perezoso; GAIA utiliza context_processors para elementos editables.
    return {"enlaces_informativos":EnlaceInformativo.objects.filter(activo=True)}
