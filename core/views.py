from django.shortcuts import render
from .models import Verein

def vereinsliste(request):
    vereine = Verein.objects.all()
    return render(request, 'core/vereinsliste.html', {'vereine': vereine})


def index(request):
    return render(request, 'core/index.html')
