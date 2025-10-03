from django.contrib import admin
from django.utils.html import format_html

from .models import Manga, Tome, Panier, PanierItem

class MangaAdmin(admin.ModelAdmin):
    list_display = ('ref', 'nom', 'prix', 'nombre_tome')
    search_fields = ('nom', 'prix')

class TomeAdmin(admin.ModelAdmin):
    list_display = ('manga', 'numero', 'image_preview', 'image_url_display')
    search_fields = ('manga__nom',)
    readonly_fields = ('image_preview', 'image_url_display')
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="100" height="150" style="object-fit: cover;" />',
                obj.image.url
            )
        return "Aucune image"
    image_preview.short_description = "Aperçu de l'image"
    
    def image_url_display(self, obj):
        if obj.image_url:
            # Afficher l'URL signée avec expiration
            signed_url = obj.get_signed_image_url()
            return format_html(
                '<a href="{}" target="_blank" title="URL signée (expire dans 1h)">{}</a><br><small>URL signée avec expiration</small>',
                signed_url,
                signed_url[:50] + "..." if len(signed_url) > 50 else signed_url
            )
        return "Aucune image"
    image_url_display.short_description = "URL signée de l'image"

class PanierItemInline(admin.TabularInline):
    model = PanierItem
    extra = 0
    readonly_fields = ('prix_total',)

class PanierAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'total_tomes', 'total_prix', 'date_creation')
    list_filter = ('date_creation', 'date_modification')
    search_fields = ('utilisateur__username', 'utilisateur__email')
    readonly_fields = ('total_tomes', 'total_prix', 'date_creation', 'date_modification')
    inlines = [PanierItemInline]
    
    def total_tomes(self, obj):
        return obj.total_tomes
    total_tomes.short_description = "Total tomes"
    
    def total_prix(self, obj):
        return f"{obj.total_prix:.2f}€"
    total_prix.short_description = "Prix total"

class PanierItemAdmin(admin.ModelAdmin):
    list_display = ('panier', 'tome', 'quantite', 'prix_total', 'date_ajout')
    list_filter = ('date_ajout', 'panier__utilisateur')
    search_fields = ('panier__utilisateur__username', 'tome__manga__nom')
    readonly_fields = ('prix_total',)
    
    def prix_total(self, obj):
        return f"{obj.prix_total:.2f}€"
    prix_total.short_description = "Prix total"

admin.site.register(Manga, MangaAdmin)
admin.site.register(Tome, TomeAdmin)
admin.site.register(Panier, PanierAdmin)
admin.site.register(PanierItem, PanierItemAdmin)