from django.contrib import admin

from .models import Person


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'email',
        'division',
        'organization_name',
        'is_active',
    )

    list_filter = (
        'division',
        'is_active',
    )

    search_fields = (
        'name',
        'email',
        'organization_name',
        'division__name',
    )

    autocomplete_fields = ('division',)

    readonly_fields = (
        'created_at',
        'updated_at',
    )
