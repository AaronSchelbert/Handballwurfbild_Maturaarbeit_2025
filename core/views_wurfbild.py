# Delete a Wurf (shot) by ID and redirect back to shot entry
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.http import HttpResponseRedirect

@require_POST
def wurf_delete(request, wurf_id, session_id):
    wurf = get_object_or_404(Wurf, id=wurf_id)
    wurf.delete()
    return HttpResponseRedirect(reverse('wurfbild_wuerfe', args=[session_id]))
from django.views.decorators.csrf import csrf_exempt
import json
# AJAX-View: Mehrere Spieler zu Verein hinzufügen
@csrf_exempt
def ajax_add_spieler(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        verein_id = data.get('verein_id')
        namen = data.get('namen', [])
        try:
            verein = Verein.objects.get(id=verein_id)
        except Verein.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Verein nicht gefunden.'})
        hinzugefügt = 0
        for name in namen:
            name = name.strip()
            if name:
                verein.spieler_set.create(name=name)
                hinzugefügt += 1
        return JsonResponse({'success': True, 'message': f'{hinzugefügt} Spieler hinzugefügt.'})
    return JsonResponse({'success': False, 'message': 'Ungültige Anfrage.'})
from django.http import JsonResponse
# AJAX-View für Torwart-Team-Liste
def ajax_torwart_teams(request):
    verein_id = request.GET.get('verein_id')
    teams = []
    if verein_id:
        try:
            verein_id = int(verein_id)
            teams_qs = Team.objects.filter(verein_id=verein_id)
            teams = [{'id': t.id, 'name': str(t)} for t in teams_qs]
        except (ValueError, TypeError):
            pass
    return JsonResponse({'teams': teams})
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django import forms
from .models import Verein, Team, Spieler, WurfbildSession, WurfbildSessionSpieler, Wurf

# Einzelnes Wurfbild anzeigen
def wurfbild_detail(request, pk):
    session = get_object_or_404(WurfbildSession, pk=pk)
    wuerfe = session.wuerfe.all()
    wuerfe_svg = []
    for wurf in wuerfe:
        svg_x = float(wurf.x) / 3 * 300
        svg_y = float(wurf.y) / 2 * 200
        wuerfe_svg.append({
            'svg_x': svg_x,
            'svg_y': svg_y,
            'treffer': wurf.treffer,
            'spieler': wurf.spieler,
            'trikotnummer': wurf.trikotnummer,
            'wurfposition': getattr(wurf, 'wurfposition', None),
            'x': wurf.x,
            'y': wurf.y,
        })
    return render(request, 'core/wurfbild_wuerfe.html', {
        'session': session,
        'wuerfe': wuerfe,
        'wuerfe_svg': wuerfe_svg,
    })

# Schritt 2b: Trikotnummern für gewählte Spieler erfassen
class TrikotnummernForm(forms.Form):
    def __init__(self, *args, **kwargs):
        spieler_queryset = kwargs.pop('spieler_queryset')
        nummern = kwargs.pop('nummern', {})
        super().__init__(*args, **kwargs)
        for spieler in spieler_queryset:
            self.fields[f'trikotnummer_{spieler.id}'] = forms.IntegerField(
                label=f"Trikotnummer für {spieler}", required=False, initial=nummern.get(str(spieler.id), ''))

class WurfbildTrikotnummernView(View):
    def get(self, request, session_id):
        session = get_object_or_404(WurfbildSession, id=session_id)
        session_spieler = WurfbildSessionSpieler.objects.filter(session=session)
        # Nur die tatsächlich ausgewählten Torwarte anzeigen
        # Nur die tatsächlich ausgewählten Torwarte anzeigen (Session-Spieler, die im Torwart-Team sind)
        if session.torwart_team:
            torwart_ids = set(session.torwart_team.spieler.values_list('id', flat=True))
            session_torwart_ids = set(session_spieler.filter(spieler_id__in=torwart_ids).values_list('spieler_id', flat=True))
            torwart_queryset = session.torwart_team.spieler.filter(id__in=session_torwart_ids)
        else:
            torwart_queryset = Spieler.objects.none()
        # Feldspieler: alle Session-Spieler, die nicht im Torwart-Team sind
        if session.torwart_team:
            torwart_ids = set(torwart_queryset.values_list('id', flat=True))
            spieler_queryset = Spieler.objects.filter(id__in=session_spieler.values_list('spieler_id', flat=True)).exclude(id__in=torwart_ids)
        else:
            spieler_queryset = Spieler.objects.filter(id__in=session_spieler.values_list('spieler_id', flat=True))
        nummern = {str(ss.spieler.id): ss.trikotnummer for ss in session_spieler}
        form = TrikotnummernForm(spieler_queryset=list(spieler_queryset) + list(torwart_queryset), nummern=nummern)
        return render(request, 'core/wurfbild_trikotnummern.html', {
            'form': form,
            'session': session,
            'spieler_queryset': spieler_queryset,
            'torwart_queryset': torwart_queryset,
        })

    def post(self, request, session_id):
        session = get_object_or_404(WurfbildSession, id=session_id)
        session_spieler = WurfbildSessionSpieler.objects.filter(session=session)
        spieler_queryset = Spieler.objects.filter(id__in=session_spieler.values_list('spieler_id', flat=True))
        torwart_queryset = session.torwart_team.spieler.all() if session.torwart_team else Spieler.objects.none()
        form = TrikotnummernForm(request.POST, spieler_queryset=spieler_queryset | torwart_queryset)
        if form.is_valid():
            for spieler in spieler_queryset | torwart_queryset:
                nummer = form.cleaned_data.get(f'trikotnummer_{spieler.id}', None)
                ssp, _ = WurfbildSessionSpieler.objects.get_or_create(session=session, spieler=spieler)
                ssp.trikotnummer = nummer
                ssp.save()
            return redirect('wurfbild_wuerfe', session_id=session.id)
        return render(request, 'core/wurfbild_trikotnummern.html', {
            'form': form,
            'session': session,
            'spieler_queryset': spieler_queryset,
            'torwart_queryset': torwart_queryset,
        })


# Schritt 1: Verein und Team wählen
class VereinTeamForm(forms.Form):
    name = forms.CharField(max_length=100, label="Name des Wurfbilds", required=False)
    datum = forms.DateField(label="Datum", required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    verein = forms.ModelChoiceField(queryset=Verein.objects.all(), label="Verein")
    team = forms.ModelChoiceField(queryset=Team.objects.none(), label="Team")
    torwart_verein = forms.ModelChoiceField(queryset=Verein.objects.all(), label="Verein des Torwarts")
    torwart_team = forms.ModelChoiceField(queryset=Team.objects.none(), label="Team des Torwarts", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        verein_id = self.data.get('verein') or self.initial.get('verein')
        torwart_verein_id = self.data.get('torwart_verein') or self.initial.get('torwart_verein')
        # Feldspieler-Team Auswahl
        if verein_id:
            try:
                verein_id = int(verein_id)
                teams = Team.objects.filter(verein_id=verein_id)
                self.fields['team'].queryset = teams
            except (ValueError, TypeError):
                self.fields['team'].queryset = Team.objects.none()
        else:
            self.fields['team'].queryset = Team.objects.none()
        # Torwart-Team Auswahl
        if torwart_verein_id:
            try:
                torwart_verein_id = int(torwart_verein_id)
                torwart_teams = Team.objects.filter(verein_id=torwart_verein_id)
                self.fields['torwart_team'].queryset = torwart_teams
            except (ValueError, TypeError):
                self.fields['torwart_team'].queryset = Team.objects.none()
        else:
            self.fields['torwart_team'].queryset = Team.objects.none()

# Schritt 2: Spieler auswählen und temporäre Nummern vergeben


# Schritt 3: Wurf hinzufügen
class WurfForm(forms.Form):
    spieler = forms.ModelChoiceField(queryset=Spieler.objects.none(), label="Werfer")
    wurfposition = forms.ChoiceField(
        choices=[
            ("distanz", "Distanzschuss"),
            ("sechsmeter", "6-Meter"),
            ("penalty", "Penalty")
        ],
        widget=forms.RadioSelect,
        label="Wurfposition"
    )
    treffer = forms.ChoiceField(choices=[(True, "Treffer"), (False, "Fehlschuss")], widget=forms.RadioSelect)
    x = forms.DecimalField(max_digits=4, decimal_places=2, label="X-Koordinate")
    y = forms.DecimalField(max_digits=4, decimal_places=2, max_value=2, label="Y-Koordinate")

    def __init__(self, *args, **kwargs):
        spieler_queryset = kwargs.pop('spieler_queryset')
        super().__init__(*args, **kwargs)
        self.fields['spieler'].queryset = spieler_queryset

# Views für die einzelnen Schritte
class WurfbildStartView(View):
    def get(self, request):
        form = VereinTeamForm()
        return render(request, 'core/wurfbild_start.html', {'form': form})

    def post(self, request):
        form = VereinTeamForm(request.POST)
        if form.is_valid():
            verein = form.cleaned_data['verein']
            team = form.cleaned_data['team']
            name = form.cleaned_data.get('name', "")
            datum = form.cleaned_data.get('datum', None)
            torwart_team = form.cleaned_data.get('torwart_team', None)
            session = WurfbildSession.objects.create(
                verein=verein,
                team=team,
                name=name,
                datum=datum,
                torwart_team=torwart_team
            )
            return redirect('wurfbild_spieler', session_id=session.id)
        return render(request, 'core/wurfbild_start.html', {'form': form})


class WurfbildSpielerView(View):
    def get(self, request, session_id):
        session = get_object_or_404(WurfbildSession, id=session_id)
        spieler_queryset = session.team.spieler.all()
        torwart_queryset = session.torwart_team.spieler.all() if session.torwart_team else Spieler.objects.none()
        selected_spieler_ids = list(session.spieler.values_list('id', flat=True))
        return render(request, 'core/wurfbild_spieler.html', {
            'spieler_queryset': spieler_queryset,
            'torwart_queryset': torwart_queryset,
            'session': session,
            'selected_spieler_ids': selected_spieler_ids,
        })

    def post(self, request, session_id):
        session = get_object_or_404(WurfbildSession, id=session_id)
        spieler_queryset = session.team.spieler.all()
        torwart_queryset = session.torwart_team.spieler.all() if session.torwart_team else Spieler.objects.none()
        # Spieler, die ausgewählt wurden
        selected_ids = request.POST.getlist('spieler')
        torwart_ids = request.POST.getlist('torwart')
        # Zuerst alle ausgewählten Spieler hinzufügen
        for spieler in spieler_queryset:
            if str(spieler.id) in selected_ids:
                WurfbildSessionSpieler.objects.get_or_create(session=session, spieler=spieler)
        for torwart in torwart_queryset:
            if str(torwart.id) in torwart_ids:
                WurfbildSessionSpieler.objects.get_or_create(session=session, spieler=torwart)
        # Dann alle nicht ausgewählten Spieler aus der Session entfernen
        alle_ids = set(selected_ids) | set(torwart_ids)
        WurfbildSessionSpieler.objects.filter(session=session).exclude(spieler_id__in=alle_ids).delete()
        return redirect('wurfbild_trikotnummern', session_id=session.id)

class WurfbildWuerfeView(LoginRequiredMixin, View):
    def get(self, request, session_id):
        session = get_object_or_404(WurfbildSession, id=session_id)
        session_spieler = WurfbildSessionSpieler.objects.filter(session=session)
        # Nur die tatsächlich ausgewählten Torwarte anzeigen (Session-Spieler, die im Torwart-Team sind)
        if session.torwart_team:
            session_selected_ids = set(session_spieler.values_list('spieler_id', flat=True))
            torwart_ids_team = set(session.torwart_team.spieler.values_list('id', flat=True))
            session_torwart_ids = session_selected_ids & torwart_ids_team
            # Only goalkeepers with trikotnummer assigned
            torwart_ids_with_nummer = set(session_spieler.filter(spieler_id__in=session_torwart_ids).exclude(trikotnummer__isnull=True).values_list('spieler_id', flat=True))
            torwart_queryset = session.torwart_team.spieler.filter(id__in=torwart_ids_with_nummer)
            torwart_ids = set(torwart_queryset.values_list('id', flat=True))
        else:
            torwart_queryset = Spieler.objects.none()
            torwart_ids = set()
        # Werfer nach Trikotnummer sortieren
        # Werfer QuerySet nach Trikotnummer sortieren (None am Ende)
        from django.db.models import Case, When, Value, IntegerField
        trikotnummern = {ssp.spieler.id: ssp.trikotnummer for ssp in session_spieler}
        whens = [When(id=pk, then=Value(num if num is not None else 999)) for pk, num in trikotnummern.items()]
        # Only field players with trikotnummer assigned
        field_spieler_ids_with_nummer = set(session_spieler.filter(spieler_id__in=session_selected_ids - torwart_ids_team).exclude(trikotnummer__isnull=True).values_list('spieler_id', flat=True))
        spieler_queryset = Spieler.objects.filter(id__in=field_spieler_ids_with_nummer)
        spieler_queryset = spieler_queryset.annotate(
            sort_num=Case(*whens, default=Value(999), output_field=IntegerField())
        ).order_by('sort_num')
        current_torwart_id = request.session.get(f'torwart_{session_id}', None)
        # Build a dict: {spieler_id: trikotnummer}
        trikotnummern = {ssp.spieler.id: ssp.trikotnummer for ssp in session_spieler}
        form = WurfForm(spieler_queryset=spieler_queryset)
        wuerfe = session.wuerfe.all()
        wuerfe_svg = []
        for wurf in wuerfe:
            svg_x = float(wurf.x) / 3 * 300
            svg_y = float(wurf.y) / 2 * 200
            wuerfe_svg.append({
                'svg_x': svg_x,
                'svg_y': svg_y,
                'treffer': wurf.treffer,
                'spieler': wurf.spieler,
                'trikotnummer': wurf.trikotnummer,
                'wurfposition': getattr(wurf, 'wurfposition', None),
                'x': wurf.x,
                'y': wurf.y,
            })
        return render(request, 'core/wurfbild_wuerfe.html', {
            'form': form,
            'session': session,
            'wuerfe': wuerfe,
            'wuerfe_svg': wuerfe_svg,
            'trikotnummern': trikotnummern,
            'torwart_queryset': torwart_queryset,
            'current_torwart_id': current_torwart_id,
        })

    def post(self, request, session_id):
        session = get_object_or_404(WurfbildSession, id=session_id)
        session_spieler = WurfbildSessionSpieler.objects.filter(session=session)
        # Nur die tatsächlich ausgewählten Torwarte anzeigen (Session-Spieler, die im Torwart-Team sind)
        if session.torwart_team:
            session_selected_ids = set(session_spieler.values_list('spieler_id', flat=True))
            torwart_ids_team = set(session.torwart_team.spieler.values_list('id', flat=True))
            session_torwart_ids = session_selected_ids & torwart_ids_team
            torwart_queryset = session.torwart_team.spieler.filter(id__in=session_torwart_ids)
        else:
            torwart_queryset = Spieler.objects.none()
        spieler_queryset = Spieler.objects.filter(id__in=session_spieler.values_list('spieler_id', flat=True)).exclude(id__in=torwart_queryset.values_list('id', flat=True))
        form = WurfForm(request.POST, spieler_queryset=spieler_queryset)
        # Torwart-Wechsel
        if 'set_torwart' in request.POST:
            torwart_id = request.POST.get('torwart_select')
            request.session[f'torwart_{session_id}'] = torwart_id
            return redirect('wurfbild_wuerfe', session_id=session.id)
        if 'add_more' in request.POST:
            if form.is_valid():
                spieler = form.cleaned_data['spieler']
                # Trikotnummer aus Session-Spieler holen
                try:
                    session_spieler_obj = WurfbildSessionSpieler.objects.get(session=session, spieler=spieler)
                    trikotnummer = session_spieler_obj.trikotnummer
                except WurfbildSessionSpieler.DoesNotExist:
                    trikotnummer = None
                wurfposition = form.cleaned_data['wurfposition']
                x = form.cleaned_data['x']
                y = form.cleaned_data['y']
                # Automatisch Fehlschuss, wenn außerhalb des Bereichs
                if x < 0 or x > 3 or y < 0 or y > 2:
                    treffer = False
                else:
                    treffer = form.cleaned_data['treffer'] == 'True' or form.cleaned_data['treffer'] is True
                # Aktuellen Torwart aus der Session holen
                torwart_id = request.session.get(f'torwart_{session_id}', None)
                torwart_obj = None
                if torwart_id:
                    try:
                        torwart_obj = Spieler.objects.get(id=torwart_id)
                    except Spieler.DoesNotExist:
                        torwart_obj = None
                Wurf.objects.create(
                    session=session,
                    spieler=spieler,
                    trikotnummer=trikotnummer,
                    wurfposition=wurfposition,
                    treffer=treffer,
                    x=x,
                    y=y,
                    torwart=torwart_obj
                )
                return redirect('wurfbild_wuerfe', session_id=session.id)
        elif 'abschliessen' in request.POST:
            return redirect('wurfbild_fertig', session_id=session.id)
        wuerfe = session.wuerfe.all()
        wuerfe_svg = []
        for wurf in wuerfe:
            svg_x = float(wurf.x) / 3 * 300
            svg_y = float(wurf.y) / 2 * 200
            wuerfe_svg.append({
                'svg_x': svg_x,
                'svg_y': svg_y,
                'treffer': wurf.treffer,
                'spieler': wurf.spieler,
                'trikotnummer': wurf.trikotnummer,
                'x': wurf.x,
                'y': wurf.y,
            })
        return render(request, 'core/wurfbild_wuerfe.html', {
            'form': form,
            'session': session,
            'wuerfe': wuerfe,
            'wuerfe_svg': wuerfe_svg,
            'torwart_queryset': torwart_queryset,
            'current_torwart_id': request.session.get(f'torwart_{session_id}', None),
        })

class WurfbildFertigView(View):
    def get(self, request, session_id):
        session = get_object_or_404(WurfbildSession, id=session_id)
        wuerfe = session.wuerfe.all()
        return render(request, 'core/wurfbild_fertig.html', {'session': session, 'wuerfe': wuerfe})
