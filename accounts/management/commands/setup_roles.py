from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group


class Command(BaseCommand):
    help = 'Initialize CAT business roles'

    def handle(self, *args, **kwargs):
        roles = ['Admin', 'User']

        for role in roles:
            group, created = Group.objects.get_or_create(
                name=role
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Role created: {role}'
                    )
                )
            else:
                self.stdout.write(
                    f'Role already exists: {role}'
                )

        self.stdout.write(
            self.style.SUCCESS(
                'CAT roles initialized successfully.'
            )
        )