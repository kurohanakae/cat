
from rest_framework import status

from rest_framework.decorators import (
    api_view,
    permission_classes,
)

from rest_framework.response import Response

from accounts.permissions import IsCATUser

from .models import Device

from .serializers import (
    DeviceSerializer,
    DeviceRegistrationSerializer,
    DeviceRenameSerializer,
)

from .services import (
    register_device,
    get_current_device,
)


@api_view(['POST'])
@permission_classes([IsCATUser])
def register_view(request):

    serializer = DeviceRegistrationSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    device = register_device(
        request,
        serializer.validated_data,
    )

    return Response({
        'message': 'Device registered successfully',
        'device': DeviceSerializer(device).data,
    }, status=status.HTTP_200_OK)


@api_view(['GET', 'PATCH'])
@permission_classes([IsCATUser])
def current_view(request):

    device = get_current_device(request)

    if device is None:
        return Response({
            'registered': False,
            'device': None,
        })

    if request.method == 'PATCH':

        serializer = DeviceRenameSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        device.name = serializer.validated_data['name']
        device.save()

    return Response({
        'registered': True,
        'device': DeviceSerializer(device).data,
    })


@api_view(['GET'])
@permission_classes([IsCATUser])
def list_view(request):

    devices = Device.objects.filter(
        user=request.user,
        is_active=True,
    )

    return Response(
        DeviceSerializer(devices, many=True).data
    )
