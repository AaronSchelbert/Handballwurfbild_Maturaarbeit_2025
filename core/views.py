from django.shortcuts import render, get_object_or_404, redirect
from .models import Verein, Spieler, Team

def vereinsliste(request):
    vereine = Verein.objects.all()
    return render(request, 'core/vereinsliste.html', {'vereine': vereine})



def index(request):
    spielersuche = request.GET.get('spielersuche')
    vereinsuche = request.GET.get('vereinsuche')

    if spielersuche:
        try:
            vorname, nachname = spielersuche.strip().split(" ", 1)
            spieler = Spieler.objects.get(vorname__iexact=vorname, nachname__iexact=nachname)
            return redirect('spieler_detail', pk=spieler.pk)
        except (Spieler.DoesNotExist, ValueError):
            return render(request, 'core/index.html', {
                'fehler': 'Kein Spieler mit diesem Namen gefunden.',
            })

    if vereinsuche:
        try:
            verein = Verein.objects.get(name__iexact=vereinsuche.strip())
            return redirect('vereins_detail', pk=verein.pk)
        except Verein.DoesNotExist:
            return render(request, 'core/index.html', {
                'vereinsuche': vereinsuche,
                'fehler': 'Kein Verein mit diesem Namen gefunden.',
            })

    return render(request, 'core/index.html', {
        'spielersuche': spielersuche,
    })

def vereins_detail(request, pk):
    verein = get_object_or_404(Verein, pk=pk)
    teams = verein.teams.all()  # via related_name
    return render(request, 'core/vereins_detail.html', {'verein': verein, 'teams': teams})

def spieler_detail(request, pk):
    spieler = get_object_or_404(Spieler, pk=pk)
    return render(request, 'core/spieler_detail.html', {'spieler': spieler})

def team_detail(request, pk):
    team = get_object_or_404(Team, pk=pk)
    spieler = team.spieler.all()
    return render(request, 'core/team_detail.html', {'team': team, 'spieler': spieler})