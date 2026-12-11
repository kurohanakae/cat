from django.core.management.base import BaseCommand
from django.db import transaction

from organization.models import Division, Plant


class Command(BaseCommand):

    help = 'Initialize CAT organization master data'

    @transaction.atomic
    def handle(self, *args, **kwargs):

        divisions = [
            'MR',
            'Marketing',
            'Purchasing',
            'HRD',
            'Inventory',
            'PPC',
            'Produksi',
            'QC',
            'Maintenance',
            'Engineering',
            'IT',
        ]

        plants = [
            'Sangiang',
            'Jatake',
            'Cikarang',
        ]

        for name in divisions:

            division, created = Division.objects.get_or_create(
                name=name,
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Division created: {name}'
                    )
                )
            else:
                self.stdout.write(
                    f'Division exists: {name}'
                )

        for name in plants:

            plant, created = Plant.objects.get_or_create(
                name=name,
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Plant created: {name}'
                    )
                )
            else:
                self.stdout.write(
                    f'Plant exists: {name}'
                )

        self.stdout.write(
            self.style.SUCCESS(
                'CAT organization initialized successfully.'
            )
        )
