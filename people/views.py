from rest_framework.generics import ListAPIView
from rest_framework.filters import SearchFilter

from accounts.permissions import IsCATUser
from devices.permissions import HasRegisteredDevice

from .models import Person
from .serializers import PersonSerializer


class PersonListView(ListAPIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    serializer_class = PersonSerializer

    filter_backends = [SearchFilter]

    search_fields = [
        'name',
        'email',
        'division__name',
        'organization_name',
    ]

    queryset = Person.objects.filter(
        is_active=True,
    ).select_related(
        'division',
    ).order_by('name')
