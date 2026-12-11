from rest_framework import serializers
from .models import User

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

class UserSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'is_staff',
            'is_superuser',
            'roles',
            'permissions',
        ]

        read_only_fields = fields

    def get_roles(self, obj):
        return list(
            obj.groups.values_list('name', flat=True)
        )

    def get_permissions(self, obj):
        return sorted(obj.get_all_permissions())