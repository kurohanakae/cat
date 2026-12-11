from rest_framework.generics import ListAPIView

from accounts.permissions import IsCATUser
from devices.permissions import HasRegisteredDevice

from .models import Division, Plant
from .serializers import (
    DivisionSerializer,
    PlantSerializer,
)


class DivisionListView(ListAPIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    serializer_class = DivisionSerializer
    pagination_class = None

    queryset = Division.objects.filter(
        is_active=True,
    ).order_by('name')


class PlantListView(ListAPIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    serializer_class = PlantSerializer
    pagination_class = None

    queryset = Plant.objects.filter(
        is_active=True,
    ).order_by('name')
