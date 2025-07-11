from django.contrib import admin
from .models import Verein, Team, Spieler
# Register your models here.
class TeamInline(admin.TabularInline):
    model = Team
    extra = 1  # zeigt ein leeres zusätzliches Eingabefeld

class VereinAdmin(admin.ModelAdmin):
    list_display = ('name',)
    inlines = [TeamInline]

@admin.register(Spieler)
class SpielerAdmin(admin.ModelAdmin):
    list_display = ('vorname', 'nachname')
    filter_horizontal = ('teams',)  # schöneres M2M-Feld im Admin

admin.site.register(Verein, VereinAdmin)
admin.site.register(Team)  # Falls du Teams auch einzeln sehen/bearbeiten möchtest