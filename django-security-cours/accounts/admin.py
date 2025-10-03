from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from django.core.mail import send_mail
import random

@admin.action(description="Envoyer un code de promotion")
def envoyer_code_promotion(modeladmin, request, queryset):
    for user in queryset:
        # Envoyer un mail avec un code de promotion
        code = random.randint(100000, 999999)
        subject = f'Code de promotion pour {user.username}'
        plain_message = f'Voici votre code de promotion : {code}'
        html_message = f'<p>Voici votre code de promotion : <strong>{code}</strong></p>'
        send_mail(
                subject=subject,
                message=plain_message,
                from_email='mathgar73660@gmail.com',
                recipient_list=[user.email],
                html_message=html_message,
                fail_silently=False
            )

class CustomUserAdmin(UserAdmin):
    actions = [envoyer_code_promotion]


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)