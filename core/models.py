from django.db import models

class Verein(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Team(models.Model):
    name = models.CharField(max_length=100)
    verein = models.ForeignKey(Verein, on_delete=models.CASCADE, related_name='teams')

    def __str__(self):
        return f"{self.name} ({self.verein.name})"
    
class Spieler(models.Model):
    vorname = models.CharField(max_length=100)
    nachname = models.CharField(max_length=100)
    teams = models.ManyToManyField('Team', related_name='spieler')

    def __str__(self):
        return f"{self.vorname} {self.nachname}"


# Modell für eine Wurfbild-Session (eine Sammlung von Würfen für ein Team in einem bestimmten Kontext)
class WurfbildSession(models.Model):
    verein = models.ForeignKey(Verein, on_delete=models.CASCADE)
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, blank=True, default="")
    datum = models.DateField(null=True, blank=True)
    spieler = models.ManyToManyField(Spieler, through='WurfbildSessionSpieler')
    erstellt_am = models.DateTimeField(auto_now_add=True)
    torwart_verein = models.ForeignKey(Verein, on_delete=models.SET_NULL, null=True, blank=True, related_name='torwart_sessions')
    torwart_team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name='torwart_sessions')

    def __str__(self):
        if self.name:
            return f"{self.name} ({self.team.name}, {self.erstellt_am:%Y-%m-%d %H:%M})"
        return f"Wurfbild {self.team.name} ({self.erstellt_am:%Y-%m-%d %H:%M})"


# Zwischentabelle für temporäre Nummern pro Session
class WurfbildSessionSpieler(models.Model):
    session = models.ForeignKey(WurfbildSession, on_delete=models.CASCADE)
    spieler = models.ForeignKey(Spieler, on_delete=models.CASCADE)
    trikotnummer = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        unique_together = ('session', 'spieler')

    def __str__(self):
        return f"{self.spieler} in {self.session} (Trikotnummer: {self.trikotnummer})"


# Einzelner Wurf im Wurfbild
class Wurf(models.Model):
    session = models.ForeignKey(WurfbildSession, on_delete=models.CASCADE, related_name='wuerfe')
    spieler = models.ForeignKey(Spieler, on_delete=models.CASCADE)
    trikotnummer = models.PositiveIntegerField(null=True, blank=True)
    wurfposition = models.CharField(
        max_length=16,
        choices=[
            ("distanz", "Distanzschuss"),
            ("sechsmeter", "6-Meter"),
            ("penalty", "Penalty")
        ],
        default="distanz"
    )
    treffer = models.BooleanField()  # True = Treffer, False = Fehlschuss
    x = models.DecimalField(max_digits=4, decimal_places=2)  # 0.00 - 3.00
    y = models.DecimalField(max_digits=4, decimal_places=2)  # 0.00 - 2.00
    erstellt_am = models.DateTimeField(auto_now_add=True)
    torwart = models.ForeignKey(Spieler, on_delete=models.SET_NULL, null=True, blank=True, related_name='torwart_wuerfe')

    def __str__(self):
        status = "Treffer" if self.treffer else "Fehlschuss"
        return f"{self.spieler} (Trikotnummer: {self.trikotnummer}) - {status} bei ({self.x}, {self.y})"

