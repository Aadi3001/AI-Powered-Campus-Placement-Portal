from rest_framework import generics, permissions
from .serializers import RegisterSerializer
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView


class RegisterView(generics.CreateAPIView):
    """
    Public endpoint: anyone can POST here to create a new account.
    """
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'register'


class MeView(APIView):
    """GET -> basic details of the logged-in user, including their role."""

    def get(self, request):
        user = request.user
        return Response({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role,
        })


class LoginView(TokenObtainPairView):
    """The standard JWT login, limited to slow down password guessing."""
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'