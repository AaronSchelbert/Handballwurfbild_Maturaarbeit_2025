from django.urls import path, reverse
from django import forms
from django.shortcuts import render
from django.contrib import admin
from .models import Verein, Team, Spieler
# Register your models here.

class SpielerInline(admin.TabularInline):
    model = Spieler.teams.through
    extra = 3  # zeigt drei leere Felder für neue Spieler

class TeamInline(admin.TabularInline):
    model = Team
    extra = 1


class VereinAdmin(admin.ModelAdmin):
    list_display = ('name',)
    inlines = [TeamInline]

class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'verein')
    inlines = [SpielerInline]


from django.urls import reverse
from django.utils.html import format_html

@admin.register(Spieler)
class SpielerAdmin(admin.ModelAdmin):
    list_display = ('vorname', 'nachname', 'bulk_link')
    filter_horizontal = ('teams',)

    def bulk_link(self, obj=None):
        url = reverse('admin:core_spieler_bulk')
        return format_html('<a href="{}">Mehrere Spieler erstellen</a>', url)
    bulk_link.short_description = 'Bulk-Spieler'

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('bulk/', self.admin_site.admin_view(self.bulk_spieler_view), name='core_spieler_bulk'),
        ]
        return custom_urls + urls

    def bulk_spieler_view(self, request):
        from .models import Team
        class BulkSpielerForm(forms.Form):
            team = forms.ModelChoiceField(queryset=Team.objects.all(), required=True, label="Team für alle Spieler")
        erstellt = 0
        if request.method == 'POST':
            form = BulkSpielerForm(request.POST)
            if form.is_valid():
                team = form.cleaned_data['team']
                vornamen = request.POST.getlist('vorname')
                nachnamen = request.POST.getlist('nachname')
                for vorname, nachname in zip(vornamen, nachnamen):
                    vorname = vorname.strip()
                    nachname = nachname.strip()
                    if vorname and nachname:
                        spieler = Spieler.objects.create(vorname=vorname, nachname=nachname)
                        spieler.teams.add(team)
                        erstellt += 1
                return render(request, 'admin/bulk_spieler_result.html', {'erstellt': erstellt})
        else:
            form = BulkSpielerForm()
        return render(request, 'admin/bulk_spieler_form.html', {'form': form})

admin.site.register(Verein, VereinAdmin)
admin.site.register(Team, TeamAdmin)