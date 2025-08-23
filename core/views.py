def add_spieler_view(request):
    vereine = Verein.objects.all()
    return render(request, 'core/add_spieler.html', {'vereine': vereine})
from django.shortcuts import render, get_object_or_404, redirect
from .models import Verein, Spieler, Team, WurfbildSession, Wurf

def vereinsliste(request):
    vereine = Verein.objects.all()
    return render(request, 'core/vereinsliste.html', {'vereine': vereine})



def index(request):
    spielersuche = request.GET.get('spielersuche')
    vereinsuche = request.GET.get('vereinsuche')

    if spielersuche:
        try:
            vorname, nachname = spielersuche.strip().split(" ", 1)
            spieler_qs = Spieler.objects.filter(vorname__iexact=vorname, nachname__iexact=nachname)
            if spieler_qs.count() == 1:
                return redirect('spieler_detail', pk=spieler_qs.first().pk)
            elif spieler_qs.count() > 1:
                # Mehrere Spieler gefunden: Liste anzeigen
                return render(request, 'core/index.html', {
                    'spielersuche': spielersuche,
                    'spieler_vorschlaege': spieler_qs,
                    'vereine': Verein.objects.all(),
                    'spieler_liste': Spieler.objects.all(),
                    'fehler': f'Mehrere Spieler mit dem Namen {vorname} {nachname} gefunden. Bitte auswählen:',
                })
            else:
                return render(request, 'core/index.html', {
                    'fehler': 'Kein Spieler mit diesem Namen gefunden.',
                    'vereine': Verein.objects.all(),
                    'spieler_liste': Spieler.objects.all(),
                })
        except ValueError:
            return render(request, 'core/index.html', {
                'fehler': 'Bitte Vor- und Nachname eingeben.',
                'vereine': Verein.objects.all(),
                'spieler_liste': Spieler.objects.all(),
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

    # Für Autocomplete: alle Vereine und Spieler
    vereine = Verein.objects.all()
    spieler_liste = Spieler.objects.all()
    return render(request, 'core/index.html', {
        'spielersuche': spielersuche,
        'vereine': vereine,
        'spieler_liste': spieler_liste,
    })

def vereins_detail(request, pk):
    verein = get_object_or_404(Verein, pk=pk)
    teams = verein.teams.all()  # via related_name
    return render(request, 'core/vereins_detail.html', {'verein': verein, 'teams': teams})

def spieler_detail(request, pk):
    spieler = get_object_or_404(Spieler, pk=pk)
    # Alle Schüsse (Würfe) des Spielers aus allen Sessions
    wuerfe = spieler.wurf_set.all()
    # Für SVG: Liste mit Koordinaten und Trefferstatus
    wuerfe_svg = [
        {
            'svg_x': float(w.x) / 3 * 300,
            'svg_y': float(w.y) / 2 * 200,
            'treffer': w.treffer,
            'session': w.session,
            'trikotnummer': w.trikotnummer,
            'wurfposition': getattr(w, 'wurfposition', None),
            'x': w.x,
            'y': w.y,
        }
        for w in wuerfe
    ]
    # Alle Würfe, bei denen der Spieler als Torwart gespeichert ist
    torwart_wuerfe = Wurf.objects.filter(torwart=spieler)
    torwart_wuerfe_svg = [
        {
            'svg_x': float(w.x) / 3 * 300,
            'svg_y': float(w.y) / 2 * 200,
            'treffer': w.treffer,
            'session': w.session,
            'trikotnummer': w.trikotnummer,
            'wurfposition': getattr(w, 'wurfposition', None),
            'x': w.x,
            'y': w.y,
        }
        for w in torwart_wuerfe
    ]
    wurfbilder = WurfbildSession.objects.filter(wuerfe__spieler=spieler).distinct()
    return render(request, 'core/spieler_detail.html', {
        'spieler': spieler,
        'wuerfe': wuerfe,
        'wuerfe_svg': wuerfe_svg,
        'torwart_wuerfe_svg': torwart_wuerfe_svg,
        'wurfbilder': wurfbilder,
    })

def team_detail(request, pk):
    team = get_object_or_404(Team, pk=pk)
    spieler = team.spieler.all()
    # Alle WurfbildSessions für das Team
    sessions = team.wurfbildsession_set.all()
    # Alle Würfe aus allen Sessions dieses Teams
    alle_wuerfe = []
    for session in sessions:
        alle_wuerfe.extend(session.wuerfe.all())
    # Für SVG: Liste mit Koordinaten und Trefferstatus
    wuerfe_svg = [
        {
            'svg_x': float(w.x) / 3 * 300,
            'svg_y': float(w.y) / 2 * 200,
            'treffer': w.treffer,
            'spieler': w.spieler,
            'trikotnummer': w.trikotnummer,
            'wurfposition': getattr(w, 'wurfposition', None),
            'x': w.x,
            'y': w.y,
        }
        for w in alle_wuerfe
    ]
    return render(request, 'core/team_detail.html', {
        'team': team,
        'spieler': spieler,
        'wuerfe_svg': wuerfe_svg,
        'alle_wuerfe': alle_wuerfe,
        'sessions': sessions,
    })