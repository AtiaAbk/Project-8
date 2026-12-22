from django.contrib import admin

from .models import Registration, Workshop


class RegistrationInline(admin.TabularInline):
    """Inline view of registrations on the workshop edit page."""

    model = Registration
    extra = 0
    fields = ('registration_id', 'full_name', 'email', 'phone', 'status', 'submitted_at')
    readonly_fields = ('registration_id', 'submitted_at')


@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    """Admin configuration for workshops."""

    list_display = ('code', 'title', 'scheduled_date', 'registration_open')
    search_fields = ('code', 'title')
    list_filter = ('registration_open', 'scheduled_date')
    inlines = [RegistrationInline]


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    """Admin configuration for workshop registrations."""

    list_display = ('registration_id', 'full_name', 'workshop', 'status', 'submitted_at')
    search_fields = ('registration_id', 'full_name', 'email')
    list_filter = ('workshop', 'status')
    list_editable = ('status',)
    readonly_fields = ('registration_id', 'submitted_at')
