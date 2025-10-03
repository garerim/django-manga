from django.shortcuts import get_object_or_404, redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import TemplateHTMLRenderer
from rest_framework_simplejwt.authentication import JWTAuthentication
from .models import Tome, Panier, PanierItem, Commande, CommandeItem
from django.utils import timezone
from django.db import transaction

# Create your views here.

def get_or_create_panier(user):
    """Récupère ou crée un panier pour l'utilisateur"""
    panier, created = Panier.objects.get_or_create(utilisateur=user)
    return panier

class PanierView(APIView):
    """
    Vue pour afficher le panier de l'utilisateur
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    renderer_classes = [TemplateHTMLRenderer]
    template_name = 'panier.html'
    
    def get(self, request):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return redirect('connexion')
        
        user = request.user
        panier = get_or_create_panier(user)
        
        context = {
            'panier': panier,
            'items': panier.items.select_related('tome__manga').all(),
            'total_tomes': panier.total_tomes,
            'total_prix': panier.total_prix,
        }
        
        return Response(context, template_name=self.template_name)

class AjouterAuPanierView(APIView):
    """
    Vue pour ajouter un tome au panier
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request, tome_id):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return JsonResponse({'error': 'Non authentifié'}, status=401)
        
        try:
            tome = get_object_or_404(Tome, id=tome_id)
            user = request.user
            panier = get_or_create_panier(user)
            
            # Récupérer la quantité depuis les données POST
            quantite = int(request.data.get('quantite', 1))
            
            # Ajouter le tome au panier
            item = panier.ajouter_tome(tome, quantite)
            
            return JsonResponse({
                'success': True,
                'message': f'{tome} ajouté au panier',
                'quantite': item.quantite,
                'total_tomes': panier.total_tomes,
                'total_prix': float(panier.total_prix)
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

class RetirerDuPanierView(APIView):
    """
    Vue pour retirer un tome du panier
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request, tome_id):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return JsonResponse({'error': 'Non authentifié'}, status=401)
        
        try:
            tome = get_object_or_404(Tome, id=tome_id)
            print(tome)
            user = request.user
            print(user)
            panier = get_or_create_panier(user)
            print(panier)

            # Retirer le tome du panier
            success = panier.retirer_tome(tome)
            
            if success:
                return JsonResponse({
                    'success': True,
                    'message': f'{tome} retiré du panier',
                    'total_tomes': panier.total_tomes,
                    'total_prix': float(panier.total_prix)
                })
            else:
                return JsonResponse({'error': 'Tome non trouvé dans le panier'}, status=404)
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

class ModifierQuantiteView(APIView):
    """
    Vue pour modifier la quantité d'un tome dans le panier
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request, tome_id):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return JsonResponse({'error': 'Non authentifié'}, status=401)
        
        try:
            tome = get_object_or_404(Tome, id=tome_id)
            user = request.user
            panier = get_or_create_panier(user)
            
            # Récupérer la nouvelle quantité
            nouvelle_quantite = int(request.data.get('quantite', 1))
            
            if nouvelle_quantite <= 0:
                # Si quantité <= 0, retirer l'item
                success = panier.retirer_tome(tome)
                if success:
                    return JsonResponse({
                        'success': True,
                        'message': f'{tome} retiré du panier',
                        'total_tomes': panier.total_tomes,
                        'total_prix': float(panier.total_prix)
                    })
                else:
                    return JsonResponse({'error': 'Tome non trouvé dans le panier'}, status=404)
            else:
                # Mettre à jour la quantité
                try:
                    item = panier.items.get(tome=tome)
                    item.quantite = nouvelle_quantite
                    item.save()
                    
                    return JsonResponse({
                        'success': True,
                        'message': f'Quantité de {tome} mise à jour',
                        'quantite': item.quantite,
                        'prix_total': float(item.prix_total),
                        'total_tomes': panier.total_tomes,
                        'total_prix': float(panier.total_prix)
                    })
                except PanierItem.DoesNotExist:
                    return JsonResponse({'error': 'Tome non trouvé dans le panier'}, status=404)
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

class ViderPanierView(APIView):
    """
    Vue pour vider complètement le panier
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return JsonResponse({'error': 'Non authentifié'}, status=401)
        
        try:
            user = request.user
            panier = get_or_create_panier(user)
            
            # Vider le panier
            panier.vider()
            
            return JsonResponse({
                'success': True,
                'message': 'Panier vidé',
                'total_tomes': 0,
                'total_prix': 0.0
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

class PanierDetailView(APIView):
    """
    Vue pour afficher le panier de l'utilisateur
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return redirect('connexion')
        
        user = request.user
        panier = get_or_create_panier(user)
        
        # Préparer les données des items pour l'API
        items_data = []
        for item in panier.items.select_related('tome__manga').all():
            items_data.append({
                'id': item.id,
                'tome': {
                    'id': item.tome.id,
                    'numero': item.tome.numero,
                    'manga_nom': item.tome.manga.nom,
                    'image': item.tome.image.url if item.tome.image else None,
                    'image_url': item.tome.image_url,
                },
                'quantite': item.quantite,
                'prix_unitaire': float(item.tome.manga.prix),
                'prix_total': float(item.prix_total)
            })
        
        context = {
            'panier': {
                'id': panier.id,
                'total_tomes': panier.total_tomes,
                'total_prix': float(panier.total_prix),
                'items': items_data
            }
        }
        
        return Response(context)

class AjouterAuPanierDetailView(APIView):
    """
    Vue pour ajouter un tome au panier
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request, tome_id):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return Response({'error': 'Non authentifié'}, status=401)
        
        try:
            tome = get_object_or_404(Tome, id=tome_id)
            user = request.user
            panier = get_or_create_panier(user)
            
            # Récupérer la quantité depuis les données POST
            quantite = int(request.data.get('quantite', 1))
            
            # Ajouter le tome au panier
            item = panier.ajouter_tome(tome, quantite)
            
            return Response({
                'success': True,
                'message': f'{tome} ajouté au panier',
                'quantite': item.quantite,
                'total_tomes': panier.total_tomes,
                'total_prix': float(panier.total_prix)
            })
            
        except Exception as e:
            return Response({'error': str(e)}, status=400)

class RetirerDuPanierDetailView(APIView):
    """
    Vue pour retirer un tome du panier
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request, tome_id):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return Response({'error': 'Non authentifié'}, status=401)
        
        try:
            tome = get_object_or_404(Tome, id=tome_id)
            user = request.user
            panier = get_or_create_panier(user)
            
            # Retirer le tome du panier
            success = panier.retirer_tome(tome)
            
            if success:
                return Response({
                    'success': True,
                    'message': f'{tome} retiré du panier',
                    'total_tomes': panier.total_tomes,
                    'total_prix': float(panier.total_prix)
                })
            else:
                return Response({'error': 'Tome non trouvé dans le panier'}, status=404)
                
        except Exception as e:
            return Response({'error': str(e)}, status=400)

class ModifierQuantiteDetailView(APIView):
    """
    Vue pour modifier la quantité d'un tome dans le panier
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request, tome_id):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return Response({'error': 'Non authentifié'}, status=401)
        
        try:
            tome = get_object_or_404(Tome, id=tome_id)
            user = request.user
            panier = get_or_create_panier(user)
            
            # Récupérer la nouvelle quantité
            nouvelle_quantite = int(request.data.get('quantite', 1))
            
            # Vérifier que l'item existe dans le panier
            try:
                item = panier.items.get(tome=tome)
            except PanierItem.DoesNotExist:
                return Response({'error': 'Tome non trouvé dans le panier'}, status=404)
            
            if nouvelle_quantite <= 0:
                # Si quantité <= 0, retirer l'item
                success = panier.retirer_tome(tome)
                if success:
                    return Response({
                        'success': True,
                        'message': f'{tome} retiré du panier',
                        'total_tomes': panier.total_tomes,
                        'total_prix': float(panier.total_prix)
                    })
                else:
                    return Response({'error': 'Erreur lors de la suppression'}, status=400)
            elif nouvelle_quantite > 10:
                # Limiter à 10 maximum
                return Response({'error': 'Quantité maximale de 10 autorisée'}, status=400)
            else:
                # Mettre à jour la quantité
                item.quantite = nouvelle_quantite
                item.save()
                return Response({
                    'success': True,
                    'message': f'Quantité de {tome} mise à jour',
                    'quantite': item.quantite,
                    'prix_total': float(item.prix_total),
                    'total_tomes': panier.total_tomes,
                    'total_prix': float(panier.total_prix)
                })
                
        except ValueError:
            return Response({'error': 'Quantité invalide'}, status=400)
        except Exception as e:
            return Response({'error': str(e)}, status=400)

class ViderPanierDetailView(APIView):
    """
    Vue pour vider complètement le panier
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return Response({'error': 'Non authentifié'}, status=401)
        
        try:
            user = request.user
            panier = get_or_create_panier(user)
            
            # Vider le panier
            panier.vider()
            
            return Response({
                'success': True,
                'message': 'Panier vidé',
                'total_tomes': 0,
                'total_prix': 0.0
            })
            
        except Exception as e:
            return Response({'error': str(e)}, status=400)

class CommanderView(APIView):
    """
    Vue pour traiter la commande et vider le panier
    Transaction atomique : soit tout réussit, soit tout échoue
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    @transaction.atomic
    def post(self, request):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return Response({'error': 'Non authentifié'}, status=401)
        
        try:
            user = request.user
            panier = get_or_create_panier(user)
            
            if panier.total_tomes == 0:
                return Response({'error': 'Votre panier est vide'}, status=400)
            
            total_tomes = panier.total_tomes
            total_prix = panier.total_prix
            items_commande = []
            
            with transaction.atomic():
                commande = Commande.objects.create(
                    utilisateur=user,
                    total_tomes=total_tomes,
                    total_prix=total_prix,
                    statut='confirmee'
                )
                
                for item in panier.items.all():
                    CommandeItem.objects.create(
                        commande=commande,
                        manga_nom=item.tome.manga.nom,
                        tome_numero=item.tome.numero,
                        quantite=item.quantite,
                        prix_unitaire=item.tome.manga.prix,
                        prix_total=item.prix_total
                    )
                    
                    item.tome.possesseurs.add(user)
                    
                    items_commande.append({
                        'manga_nom': item.tome.manga.nom,
                        'tome_numero': item.tome.numero,
                        'quantite': item.quantite,
                        'prix_unitaire': float(item.tome.manga.prix),
                        'prix_total': float(item.prix_total)
                    })
                
                panier.vider()
                
                print(f"✅ Transaction atomique réussie pour la commande {commande.numero_commande}")
            
            return Response({
                'success': True,
                'message': f'Commande {commande.numero_commande} effectuée avec succès !',
                'commande': {
                    'numero_commande': commande.numero_commande,
                    'total_tomes': total_tomes,
                    'total_prix': float(total_prix),
                    'items': items_commande,
                    'date_commande': timezone.now().isoformat(),
                    'statut': commande.statut
                }
            })
            
        except Exception as e:
            print(f"❌ Erreur dans la transaction atomique: {str(e)}")
            return Response({'error': f'Erreur lors de la commande: {str(e)}'}, status=400)

class CommandeConfirmeeView(APIView):
    """
    Vue pour afficher la page de confirmation de commande
    L'email de confirmation est maintenant envoyé automatiquement par le signal
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return redirect('connexion')
        
        user = request.user
        
        # Récupérer les détails de la commande depuis la session pour l'affichage
        commande_details = request.session.get('commande_details', {})
        
        context = {
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            },
            'commande_details': commande_details
        }
        
        if commande_details:
            print(f"✅ Page de confirmation affichée pour la commande {commande_details.get('numero_commande', 'N/A')}")
        
        return Response(context)

class HistoriqueCommandesView(APIView):
    """
    Vue pour afficher l'historique des commandes de l'utilisateur
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return redirect('connexion')
        
        user = request.user
        commandes = Commande.objects.filter(utilisateur=user).prefetch_related('items')
        
        # Préparer les données des commandes pour l'API
        commandes_data = []
        for commande in commandes:
            items_data = []
            for item in commande.items.all():
                items_data.append({
                    'id': item.id,
                    'manga_nom': item.manga_nom,
                    'tome_numero': item.tome_numero,
                    'quantite': item.quantite,
                    'prix_unitaire': float(item.prix_unitaire),
                    'prix_total': float(item.prix_total)
                })
            
            commandes_data.append({
                'id': commande.id,
                'numero_commande': commande.numero_commande,
                'total_tomes': commande.total_tomes,
                'total_prix': float(commande.total_prix),
                'statut': commande.statut,
                'date_commande': commande.date_commande.isoformat(),
                'items': items_data
            })
        
        context = {
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            },
            'commandes': commandes_data
        }
        
        return Response(context)

class DetailCommandeView(APIView):
    """
    Vue pour afficher le détail d'une commande spécifique
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get(self, request, commande_id):
        if 'HTTP_AUTHORIZATION' not in request.META:
            return redirect('connexion')
        
        user = request.user
        commande = get_object_or_404(Commande, id=commande_id, utilisateur=user)
        items = commande.items.all()
        
        # Préparer les données des items pour l'API
        items_data = []
        for item in items:
            items_data.append({
                'id': item.id,
                'manga_nom': item.manga_nom,
                'tome_numero': item.tome_numero,
                'quantite': item.quantite,
                'prix_unitaire': float(item.prix_unitaire),
                'prix_total': float(item.prix_total)
            })
        
        context = {
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            },
            'commande': {
                'id': commande.id,
                'numero_commande': commande.numero_commande,
                'total_tomes': commande.total_tomes,
                'total_prix': float(commande.total_prix),
                'statut': commande.statut,
                'date_commande': commande.date_commande.isoformat()
            },
            'items': items_data
        }
        
        return Response(context)
