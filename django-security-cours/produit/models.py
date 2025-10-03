from django.db import models
from django.contrib.auth.models import User
import uuid
from django.core.exceptions import PermissionDenied

class Manga(models.Model):
    ref = models.UUIDField(editable=False, unique=True)
    nom = models.CharField(max_length=100)
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    nombre_tome = models.IntegerField()

    def save(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        if user is not None and not user.is_staff:
            raise PermissionDenied("Seuls les utilisateurs du staff peuvent ajouter ou modifier un manga.")

        is_new = self.pk is None
        if not self.ref:
            self.ref = uuid.uuid4()

        super().save(*args, **kwargs)

        current_count = self.tomes.count()

        if is_new:
            for i in range(1, self.nombre_tome + 1):
                Tome.objects.create(manga=self, numero=i)
        else:
            if self.nombre_tome > current_count:
                for i in range(current_count + 1, self.nombre_tome + 1):
                    Tome.objects.create(manga=self, numero=i)
            elif self.nombre_tome < current_count:
                self.tomes.filter(numero__gt=self.nombre_tome).delete()

    def __str__(self):
        return self.nom

class Tome(models.Model):
    manga = models.ForeignKey(Manga, on_delete=models.CASCADE, related_name='tomes')
    numero = models.IntegerField()
    possesseurs = models.ManyToManyField(User, related_name='tomes_possedes', blank=True)
    image = models.ImageField(upload_to='matheo/', blank=True, null=True, help_text="Image de couverture du tome")

    @property
    def image_url(self):
        """
        Retourne l'URL signée avec expiration de l'image stockée sur Google Cloud Storage
        """
        if self.image:
            return self.image.url
        return None
    
    def get_signed_image_url(self, expiration_seconds=None):
        """
        Génère une URL signée avec expiration personnalisée pour l'image
        """
        if not self.image:
            return None
            
        try:
            from django.core.files.storage import default_storage
            if hasattr(default_storage, 'generate_signed_url'):
                return default_storage.generate_signed_url(
                    self.image.name, 
                    expiration_seconds=expiration_seconds
                )
            else:
                # Fallback vers l'URL standard
                return self.image.url
        except Exception:
            return self.image.url

    def __str__(self):
        return f"Tome {self.numero} de {self.manga.nom}"

class Panier(models.Model):
    """
    Modèle pour gérer le panier d'achat des utilisateurs
    """
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE, related_name='panier')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Panier de {self.utilisateur.username}"
    
    @property
    def total_tomes(self):
        """Retourne le nombre total de tomes dans le panier"""
        return sum(item.quantite for item in self.items.all())
    
    @property
    def total_prix(self):
        """Retourne le prix total du panier"""
        return sum(item.prix_total for item in self.items.all())
    
    def ajouter_tome(self, tome, quantite=1):
        """Ajoute un tome au panier ou met à jour la quantité"""
        item, created = PanierItem.objects.get_or_create(
            panier=self,
            tome=tome,
            defaults={'quantite': quantite}
        )
        if not created:
            item.quantite += quantite
            item.save()
        return item
    
    def retirer_tome(self, tome):
        """Retire un tome du panier"""
        try:
            item = self.items.get(tome=tome)
            item.delete()
            return True
        except PanierItem.DoesNotExist:
            return False
    
    def vider(self):
        """Vide complètement le panier"""
        self.items.all().delete()

class PanierItem(models.Model):
    """
    Modèle pour les éléments individuels dans le panier
    """
    panier = models.ForeignKey(Panier, on_delete=models.CASCADE, related_name='items')
    tome = models.ForeignKey(Tome, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField(default=1)
    date_ajout = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['panier', 'tome']
    
    @property
    def prix_total(self):
        """Retourne le prix total pour cet item (tome * quantité)"""
        return self.tome.manga.prix * self.quantite
    
    def __str__(self):
        return f"{self.quantite}x {self.tome} dans le panier de {self.panier.utilisateur.username}"

class Commande(models.Model):
    """
    Modèle pour stocker les commandes effectuées par les utilisateurs
    """
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('confirmee', 'Confirmée'),
        ('expediee', 'Expédiée'),
        ('livree', 'Livrée'),
        ('annulee', 'Annulée'),
    ]
    
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='commandes')
    numero_commande = models.CharField(max_length=50, unique=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='confirmee')
    total_tomes = models.PositiveIntegerField(default=0)
    total_prix = models.DecimalField(max_digits=10, decimal_places=2)
    date_commande = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date_commande']
    
    def save(self, *args, **kwargs):
        if not self.numero_commande:
            # Générer un numéro de commande unique
            import uuid
            self.numero_commande = f"CMD-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Commande {self.numero_commande} - {self.utilisateur.username} ({self.total_prix}€)"
    
    @property
    def items_count(self):
        """Retourne le nombre d'éléments dans la commande"""
        return self.items.count()

class CommandeItem(models.Model):
    """
    Modèle pour les éléments individuels dans une commande
    """
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='items')
    manga_nom = models.CharField(max_length=100)
    tome_numero = models.PositiveIntegerField()
    quantite = models.PositiveIntegerField(default=1)
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)
    prix_total = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return f"{self.quantite}x {self.manga_nom} Tome {self.tome_numero} - {self.prix_total}€"