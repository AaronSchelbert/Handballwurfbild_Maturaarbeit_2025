from django.shortcuts import render
from django.http import HttpRequest
from .models import Verein

def index(request: HttpRequest):
    spielersuche = request.GET.get('spielersuche')
    vereinsuche = request.GET.get('vereinsuche')
    
    context = {
        'spielersuche': spielersuche,
        'vereinsuche': vereinsuche,
    }
    return render(request, 'core/index.html', context)

def vereinsliste(request):
    vereine = Verein.objects.all()
    return render(request, 'core/vereinsliste.html', {'vereine': vereine})
