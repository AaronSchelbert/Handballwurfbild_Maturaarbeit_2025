# Wurfbild-Feature URLs
from django.urls import path
from . import views
from . import views_wurfbild
from .views_wurfbild import (
    WurfbildStartView,
    WurfbildSpielerView,
    WurfbildTrikotnummernView,
    WurfbildWuerfeView,
    WurfbildFertigView,
    wurfbild_detail,
)

urlpatterns = [
    path('', views.index, name='index'),
    path('vereine/', views.vereinsliste, name='vereinsliste'),
    path('verein/<int:pk>/', views.vereins_detail, name='vereins_detail'),
    path('team/<int:pk>/', views.team_detail, name='team_detail'),
    path('spieler/<int:pk>/', views.spieler_detail, name='spieler_detail'),
    path('wurfbild/start/', WurfbildStartView.as_view(), name='wurfbild_start'),
    path('wurfbild/spieler/<int:session_id>/', WurfbildSpielerView.as_view(), name='wurfbild_spieler'),
    path('wurfbild/trikotnummern/<int:session_id>/', WurfbildTrikotnummernView.as_view(), name='wurfbild_trikotnummern'),
    path('wurfbild/wuerfe/<int:session_id>/', WurfbildWuerfeView.as_view(), name='wurfbild_wuerfe'),
    path('wurfbild/fertig/<int:session_id>/', WurfbildFertigView.as_view(), name='wurfbild_fertig'),
    path('wurfbild/detail/<int:pk>/', wurfbild_detail, name='wurfbild_detail'),
    path('ajax/torwart_teams/', views_wurfbild.ajax_torwart_teams, name='ajax_torwart_teams'),
    path('ajax/add_spieler/', views_wurfbild.ajax_add_spieler, name='ajax_add_spieler'),
    path('verein/add_spieler/', views.add_spieler_view, name='add_spieler_view'),
    path('wurfbild/wurf_delete/<int:wurf_id>/<int:session_id>/', views_wurfbild.wurf_delete, name='wurf_delete'),
]