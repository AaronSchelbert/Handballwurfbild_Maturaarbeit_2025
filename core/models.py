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