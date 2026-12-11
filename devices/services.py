
from ipaddress import ip_address

from .models import Device


def get_client_ip(request):
    value = request.META.get('REMOTE_ADDR')

    try:
        return str(ip_address(value))
    except (ValueError, TypeError):
        return None


def get_current_device(request):

    device_id = request.session.get('device_id')

    if not device_id:
        return None

    return Device.objects.filter(
        id=device_id,
        user=request.user,
        is_active=True,
    ).first()


def register_device(request, data):

    device_id = data.get('device_id')

    device = None

    if device_id:
        device = Device.objects.filter(
            id=device_id,
            user=request.user,
            is_active=True,
        ).first()

    if device is None:
        device = Device(user=request.user)

    device.name = data['name']
    device.browser = data.get('browser', '')
    device.operating_system = data.get(
        'operating_system', ''
    )

    device.ip_address = get_client_ip(request)
    device.save()

    request.session['device_id'] = str(device.id)

    return device
