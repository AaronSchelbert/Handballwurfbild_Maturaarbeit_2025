from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('vereine/', views.vereinsliste, name='vereinsliste'),
    path('verein/<int:pk>/', views.vereins_detail, name='vereins_detail'),
    path('team/<int:pk>/', views.team_detail, name='team_detail'),
    path('spieler/<int:pk>/', views.spieler_detail, name='spieler_detail'),
]