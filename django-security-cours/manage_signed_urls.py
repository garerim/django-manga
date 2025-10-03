#!/usr/bin/env python
"""
Script de gestion des URLs signées pour l'administration
"""
import os
import sys
import django
from datetime import datetime, timedelta

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from produit.models import Tome
from django.conf import settings

def generate_signed_url_for_tome(tome_id, expiration_hours=1):
    """
    Génère une URL signée pour un tome spécifique
    """
    try:
        tome = Tome.objects.get(id=tome_id)
        if not tome.image:
            return None, "Aucune image pour ce tome"
        
        expiration_seconds = expiration_hours * 3600
        signed_url = tome.get_signed_image_url(expiration_seconds)
        
        if signed_url:
            return signed_url, f"URL signée générée (expire dans {expiration_hours}h)"
        else:
            return None, "Erreur lors de la génération de l'URL signée"
            
    except Tome.DoesNotExist:
        return None, "Tome non trouvé"
    except Exception as e:
        return None, f"Erreur: {str(e)}"

def list_tomes_with_images():
    """
    Liste tous les tomes avec images et leurs URLs signées
    """
    print("📚 Liste des tomes avec images et leurs URLs signées")
    print("=" * 80)
    
    tomes = Tome.objects.filter(image__isnull=False).select_related('manga')
    
    if not tomes.exists():
        print("❌ Aucun tome avec image trouvé")
        return
    
    for tome in tomes:
        print(f"\n📖 {tome}")
        print(f"   Manga: {tome.manga.nom}")
        print(f"   Chemin: {tome.image.name}")
        
        # URL signée avec expiration par défaut
        signed_url = tome.get_signed_image_url()
        if signed_url:
            print(f"   URL signée: {signed_url}")
            print(f"   ⏰ Expire dans {settings.GS_SIGNED_URL_EXPIRATION} secondes")
        else:
            print("   ❌ Impossible de générer l'URL signée")

def main():
    """Fonction principale"""
    print("🔐 Gestionnaire d'URLs signées pour Google Cloud Storage")
    print("=" * 60)
    
    while True:
        print("\nOptions disponibles:")
        print("1. Lister tous les tomes avec images")
        print("2. Générer une URL signée pour un tome spécifique")
        print("3. Configuration actuelle")
        print("4. Quitter")
        
        choice = input("\nChoisissez une option (1-4): ").strip()
        
        if choice == "1":
            list_tomes_with_images()
            
        elif choice == "2":
            try:
                tome_id = int(input("ID du tome: "))
                expiration_hours = int(input("Expiration en heures (défaut: 1): ") or "1")
                
                url, message = generate_signed_url_for_tome(tome_id, expiration_hours)
                print(f"\n{message}")
                if url:
                    print(f"URL: {url}")
                    
            except ValueError:
                print("❌ ID invalide")
            except Exception as e:
                print(f"❌ Erreur: {e}")
                
        elif choice == "3":
            print(f"\n⚙️ Configuration actuelle:")
            print(f"   Bucket: {settings.GS_BUCKET_NAME}")
            print(f"   Expiration par défaut: {settings.GS_SIGNED_URL_EXPIRATION} secondes")
            print(f"   Expiration en heures: {settings.GS_SIGNED_URL_EXPIRATION / 3600:.1f}h")
            
        elif choice == "4":
            print("👋 Au revoir!")
            break
            
        else:
            print("❌ Option invalide")

if __name__ == "__main__":
    main()
