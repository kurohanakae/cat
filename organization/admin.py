from django.contrib import admin

from .models import Division, Plant


@admin.register(Division)
class DivisionAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'is_active',
        'created_at',
        'updated_at',
    )

    list_filter = ('is_active',)

    search_fields = ('name',)

    readonly_fields = (
        'created_at',
        'updated_at',
    )


@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'is_active',
        'created_at',
        'updated_at',
    )

    list_filter = ('is_active',)

    search_fields = ('name',)

    readonly_fields = (
        'created_at',
        'updated_at',
    )
