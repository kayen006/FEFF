from django.contrib import admin
from .models import Event, Registration

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'location', 'organizer', 'is_upcoming_display')
    list_filter = ('date', 'location')
    search_fields = ('title', 'description')
    date_hierarchy = 'date'
    
    def is_upcoming_display(self, obj):
        return obj.is_upcoming()
    is_upcoming_display.boolean = True
    is_upcoming_display.short_description = "Алда ма?"

@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('user', 'event', 'registration_date', 'is_confirmed')
    list_filter = ('is_confirmed', 'registration_date')
    search_fields = ('user__username', 'event__title')