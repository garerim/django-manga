"""
URL configuration for mysite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from accounts import views as account_view
from connect import views as connect_view
from produit import views as produit_view
from mysite import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', account_view.accueil, name="accueil"),
    path("home/", connect_view.home, name="home"),
    path("home/collection/", connect_view.CollectionView.as_view(), name="collection"),
    path("home/recherche", connect_view.RechercheView.as_view(), name="recherche"),
    path("deconnexion/", account_view.deconnexion, name="deconnexion"),
    path("connexion/", account_view.connexion, name="connexion"),
    path("inscription/", account_view.inscription, name="inscription"),
    path('home/manga/<str:manga_nom>/', connect_view.MangaDetailView.as_view(), name='details'),
    
    # URLs du panier
    path('panier/', produit_view.PanierDetailView.as_view(), name='panier'),
    path('panier/ajouter/<int:tome_id>/', produit_view.AjouterAuPanierDetailView.as_view(), name='ajouter_au_panier'),
    path('panier/retirer/<int:tome_id>/', produit_view.RetirerDuPanierDetailView.as_view(), name='retirer_du_panier'),
    path('panier/modifier-quantite/<int:tome_id>/', produit_view.ModifierQuantiteDetailView.as_view(), name='modifier_quantite'),
    path('panier/vider/', produit_view.ViderPanierDetailView.as_view(), name='vider_panier'),
    path('panier/commander/', produit_view.CommanderView.as_view(), name='commander'),
    path('commande-confirmee/', produit_view.CommandeConfirmeeView.as_view(), name='commande_confirmee'),
    
    # URLs des commandes
    path('mes-commandes/', produit_view.HistoriqueCommandesView.as_view(), name='historique_commandes'),
    path('commande/<int:commande_id>/', produit_view.DetailCommandeView.as_view(), name='detail_commande'),
    
    path('auth/', include('djoser.urls')),
    path('auth/', include('djoser.urls.jwt')),
]

if settings.DEBUG:
    urlpatterns += [
        path('__debug__/', include('debug_toolbar.urls')),
    ]
