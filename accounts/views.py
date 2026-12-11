
from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_protect

from rest_framework import status
from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .permissions import IsCATUser, is_cat_user
from .serializers import LoginSerializer, UserSerializer


@api_view(['GET'])
@permission_classes([AllowAny])
def csrf_view(request):

    return Response({
        'csrfToken': get_token(request._request)
    })


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_protect
def login_view(request):

    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    user = authenticate(
        request=request._request,
        username=serializer.validated_data['username'],
        password=serializer.validated_data['password'],
    )

    if user is None or not is_cat_user(user):
        return Response({
            'message': 'Invalid username or password',
        }, status=status.HTTP_401_UNAUTHORIZED)

    login(request._request, user)

    return Response({
        'message': 'Login successful',
        'user': UserSerializer(user).data,
        'csrfToken': get_token(request._request),
    })


@api_view(['POST'])
@permission_classes([IsCATUser])
def logout_view(request):

    logout(request._request)

    return Response({
        'message': 'Logout successful',
    })


@api_view(['GET'])
@permission_classes([IsCATUser])
def me_view(request):

    return Response(
        UserSerializer(request.user).data
    )
