from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from .serializer import RegisterSerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from django.contrib.auth import logout
from django.contrib.auth.forms import AuthenticationForm
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework.response import Response

def accueil(request):
    return redirect("/connexion/")

def deconnexion(request):
    logout(request)
    return redirect("/connexion/")

# def connexion(request):
#     if request.method == "POST":
#         form = AuthenticationForm(request, data=request.POST)
#         if form.is_valid():
#             user = form.get_user()
#             login(request, user)
#             return redirect("home")  # redirige vers la page d'accueil
#     else:
#         form = AuthenticationForm()
#     return render(request, "connexion.html", {"form": form})

@api_view(['GET',   'POST'])
@permission_classes([AllowAny])
def connexion(request):
    username = request.data.get('username') or request.POST.get('username')
    password = request.data.get('password') or request.POST.get('password')

    if not username or not password:
        return Response({
            'detail': 'username and password are required'
        }, status=400)

    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response({'detail': 'Invalid credentials'}, status=400)

    login(request, user)

    refresh = RefreshToken.for_user(user)
    access = str(refresh.access_token)
    refresh_token = str(refresh)

    response_data = {
        'access': access,
        'refresh': refresh_token,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
        }
    }

    response = Response(response_data)
    # response['Authorization'] = f'JWT {access}'
    return response   

def inscription(request):
    if request.method == "POST":
        form = RegisterSerializer(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) 
            return redirect("home") 
    else:
        form = RegisterSerializer()
    return render(request, "inscription.html", {"form": form})
  

