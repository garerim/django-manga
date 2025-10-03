from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import TemplateHTMLRenderer
from django.shortcuts import render, get_object_or_404
from django.db.models import Q
import json
from produit.models import Manga, Tome
from rest_framework_simplejwt.authentication import JWTAuthentication
from .tasks import long_task

@login_required
def home(request):
    return render(request, "collection.html")
  
class CollectionView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    renderer_classes = [TemplateHTMLRenderer]
    template_name = 'collection.html'
    
    def get(self, request):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return redirect('connexion')
          
        user = request.user
        collection_tomes = user.tomes_possedes.select_related('manga')

        mangas_dict = {}
        for tome in collection_tomes:
            manga = tome.manga
            if manga.nom not in mangas_dict:
                mangas_dict[manga.nom] = []
            mangas_dict[manga.nom].append({
                "numero": tome.numero,
                "image": tome.image,
                "image_url": tome.image_url,
            })

        context = {
            "mangas_collection": mangas_dict,
            "total_tomes": collection_tomes.count()
        }

        print(context)  # plus de TypeError
        return Response(context, template_name=self.template_name)
  
class RechercheView(APIView):
    authentication_classes = [JWTAuthentication,]
    permission_classes = [IsAuthenticated,]
    
    def get(self, request):
        user = request.user  # déjà dispo grâce au JWT

        # 🔎 Récupération des paramètres
        search_query = request.GET.get('search', '').strip()
        min_tomes = request.GET.get('min_tomes', '').strip()
        
        filters = Q()
        
        if search_query:
            filters &= Q(nom__icontains=search_query)
        
        if min_tomes.isdigit():
            filters &= Q(nombre_tome__gte=int(min_tomes))
        
        mangas = Manga.objects.filter(filters) if filters else Manga.objects.all()
        
        # ⚡ Conversion directe en liste de dict
        data = list(mangas.values("id", "nom", "nombre_tome"))

        task = long_task.delay(data)
        
        return Response({
            "results": data,
            "search_query": search_query,
            "min_tomes": min_tomes,
            "count": len(data),
        })

class MangaDetailView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get(self, request, manga_nom):  
        manga = get_object_or_404(Manga, nom=manga_nom)

        # Pagination params
        page = int(request.GET.get("page", 1))  # page actuelle (par défaut 1)
        page_size = int(request.GET.get("page_size", 10))  # nb d'items par page (par défaut 10)

        # Queryset des tomes
        tomes_qs = manga.tomes.all().order_by("numero")

        # Pagination
        start = (page - 1) * page_size
        end = start + page_size
        tomes_page = tomes_qs[start:end]

        # Data manga
        manga_data = {
            "id": manga.id,
            "ref": str(manga.ref),
            "nom": manga.nom,
            "prix": float(manga.prix),
            "nombre_tome": manga.nombre_tome
        }

        # Data tomes paginés
        tomes_data = [
            {
                "id": tome.id,
                "numero": tome.numero,
                "image": tome.image.url if tome.image else None,
                "image_url": tome.image_url,
                "possesseurs_count": tome.possesseurs.count()
            }
            for tome in tomes_page
        ]

        return Response({
            "manga": manga_data,
            "tomes": tomes_data,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": tomes_qs.count(),
                "has_next": end < tomes_qs.count(),
                "has_previous": start > 0,
            }
        })