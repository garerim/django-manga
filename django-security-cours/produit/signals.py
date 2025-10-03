from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.utils import timezone
from .models import Commande


@receiver(post_save, sender=Commande)
def envoyer_mail_confirmation(sender, instance, created, **kwargs):
    """
    Signal pour envoyer automatiquement un email de confirmation
    lors de la création d'une nouvelle commande
    """
    if created and instance.statut == 'confirmee':
        try:
            user = instance.utilisateur
            
            # Construire le contenu de l'email
            subject = f'Confirmation de commande - {user.username}'
            
            # Construire le récapitulatif des articles
            recap_items = ""
            for item in instance.items.all():
                recap_items += f"""
                    <tr style="border-bottom: 1px solid #eee;">
                        <td style="padding: 10px; text-align: left;">{item.manga_nom}</td>
                        <td style="padding: 10px; text-align: center;">Tome {item.tome_numero}</td>
                        <td style="padding: 10px; text-align: center;">{item.quantite}</td>
                        <td style="padding: 10px; text-align: right;">{item.prix_unitaire:.2f}€</td>
                        <td style="padding: 10px; text-align: right; font-weight: bold;">{item.prix_total:.2f}€</td>
                    </tr>
                """
            
            # Message HTML pour l'email
            html_message = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #28a745; text-align: center;">✅ Commande confirmée !</h2>
                    
                    <p>Bonjour <strong>{user.username}</strong>,</p>
                    
                    <p>Votre commande a été traitée avec succès. Merci pour votre achat !</p>
                    
                    <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h3 style="margin-top: 0; color: #333;">Détails de la commande</h3>
                        <p><strong>Numéro de commande :</strong> {instance.numero_commande}</p>
                        <p><strong>Client :</strong> {user.username}</p>
                        <p><strong>Email :</strong> {user.email}</p>
                        <p><strong>Date :</strong> {instance.date_commande.strftime('%d/%m/%Y à %H:%M')}</p>
                        <p><strong>Statut :</strong> <span style="color: #28a745; font-weight: bold;">Confirmée</span></p>
                    </div>
                    
                    <div style="background: white; border: 1px solid #ddd; border-radius: 5px; margin: 20px 0; overflow: hidden;">
                        <h3 style="background: #007bff; color: white; margin: 0; padding: 15px; text-align: center;">📚 Récapitulatif de votre commande</h3>
                        <table style="width: 100%; border-collapse: collapse;">
                            <thead>
                                <tr style="background: #f8f9fa;">
                                    <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd;">Manga</th>
                                    <th style="padding: 10px; text-align: center; border-bottom: 2px solid #ddd;">Tome</th>
                                    <th style="padding: 10px; text-align: center; border-bottom: 2px solid #ddd;">Qté</th>
                                    <th style="padding: 10px; text-align: right; border-bottom: 2px solid #ddd;">Prix unit.</th>
                                    <th style="padding: 10px; text-align: right; border-bottom: 2px solid #ddd;">Total</th>
                                </tr>
                            </thead>
                            <tbody>
                                {recap_items}
                            </tbody>
                            <tfoot>
                                <tr style="background: #e9ecef; font-weight: bold;">
                                    <td colspan="4" style="padding: 15px; text-align: right; border-top: 2px solid #007bff;">Total général :</td>
                                    <td style="padding: 15px; text-align: right; border-top: 2px solid #007bff; color: #28a745; font-size: 1.1em;">{instance.total_prix:.2f}€</td>
                                </tr>
                            </tfoot>
                        </table>
                    </div>
                    
                    <div style="background: #e3f2fd; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h4 style="margin-top: 0; color: #1976d2;">Prochaines étapes</h4>
                        <ul style="margin: 0; padding-left: 20px;">
                            <li>Vos tomes ont été ajoutés à votre collection</li>
                            <li>Vous pouvez continuer à explorer notre catalogue</li>
                            <li>N'hésitez pas à nous contacter pour toute question</li>
                        </ul>
                    </div>
                    
                    <p style="text-align: center; margin-top: 30px;">
                        <a href="http://127.0.0.1:8000/home/recherche/" 
                           style="background: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">
                            🛍️ Continuer mes achats
                        </a>
                    </p>
                    
                    <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
                    <p style="text-align: center; color: #666; font-size: 14px;">
                        Merci de votre confiance !<br>
                        L'équipe Manga Collection
                    </p>
                </div>
            </body>
            </html>
            """
            
            # Construire le récapitulatif pour le message texte
            recap_text = ""
            for item in instance.items.all():
                recap_text += f"- {item.manga_nom} - Tome {item.tome_numero} (x{item.quantite}) : {item.prix_total:.2f}€\n"
            
            # Message texte simple pour les clients qui ne supportent pas HTML
            plain_message = f"""
            Bonjour {user.username},
            
            Votre commande a été traitée avec succès. Merci pour votre achat !
            
            Détails de la commande :
            - Numéro de commande : {instance.numero_commande}
            - Client : {user.username}
            - Email : {user.email}
            - Date : {instance.date_commande.strftime('%d/%m/%Y à %H:%M')}
            - Statut : Confirmée
            
            Récapitulatif de votre commande :
            {recap_text}
            Total général : {instance.total_prix:.2f}€
            
            Prochaines étapes :
            - Vos tomes ont été ajoutés à votre collection
            - Vous pouvez continuer à explorer notre catalogue
            - N'hésitez pas à nous contacter pour toute question
            
            Merci de votre confiance !
            L'équipe Manga Collection
            """
            
            # Envoyer l'email
            send_mail(
                subject=subject,
                message=plain_message,
                from_email='mathgar73660@gmail.com',
                recipient_list=[user.email],
                html_message=html_message,
                fail_silently=False
            )
            
            print(f"✅ Email de confirmation envoyé automatiquement à {user.email} pour la commande {instance.numero_commande}")
            
        except Exception as e:
            print(f"❌ Erreur lors de l'envoi automatique de l'email pour la commande {instance.numero_commande}: {str(e)}")
            # Ne pas lever l'exception pour éviter d'interrompre la création de la commande
