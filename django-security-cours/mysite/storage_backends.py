from django.conf import settings
from storages.backends.gcloud import GoogleCloudStorage
from storages.utils import setting
from google.cloud import storage
from datetime import datetime, timedelta
import os

class GoogleCloudMediaStorage(GoogleCloudStorage):
    """
    Google Cloud Storage pour les fichiers média (images, etc.)
    avec support des URLs signées
    """
    bucket_name = setting('GS_BUCKET_NAME')
    file_overwrite = False
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialiser le client Google Cloud Storage
        self._client = None
    
    @property
    def client(self):
        """Client Google Cloud Storage avec authentification"""
        if self._client is None:
            credentials_path = os.path.join(settings.BASE_DIR, "credentials/mindmap-460721-fb95cc1bb4f6.json")
            self._client = storage.Client.from_service_account_json(credentials_path)
        return self._client
    
    def url(self, name):
        """
        Génère une URL signée avec expiration pour le fichier
        """
        if not name:
            return None
            
        try:
            # Obtenir le bucket
            bucket = self.client.bucket(self.bucket_name)
            blob = bucket.blob(name)
            
            # Générer une URL signée avec expiration
            expiration_time = datetime.utcnow() + timedelta(seconds=setting('GS_SIGNED_URL_EXPIRATION', 3600))
            
            # Générer l'URL signée
            signed_url = blob.generate_signed_url(
                version="v4",
                expiration=expiration_time,
                method="GET"
            )
            
            return signed_url
            
        except Exception as e:
            # En cas d'erreur, retourner l'URL publique standard
            return super().url(name)
    
    def generate_signed_url(self, name, expiration_seconds=None):
        """
        Méthode utilitaire pour générer une URL signée avec expiration personnalisée
        """
        if not name:
            return None
            
        try:
            bucket = self.client.bucket(self.bucket_name)
            blob = bucket.blob(name)
            
            if expiration_seconds is None:
                expiration_seconds = setting('GS_SIGNED_URL_EXPIRATION', 3600)
                
            expiration_time = datetime.utcnow() + timedelta(seconds=expiration_seconds)
            
            signed_url = blob.generate_signed_url(
                version="v4",
                expiration=expiration_time,
                method="GET"
            )
            
            return signed_url
            
        except Exception as e:
            return None
