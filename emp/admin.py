from django.contrib import admin
from .models import Member, Event



@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = (
        'full_name',
        'phone',
        'email',
        'ministry',
        'joined_date',
        'status'
    )

    search_fields = ('full_name', 'phone', 'email')
    list_filter = ('ministry', 'status')
    list_per_page = 20

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'event_date',
        'start_time',
        'location',
        'is_featured',
        'is_published',
    )

    search_fields = ('title', 'location')

    list_filter = (
        'event_date',
        'is_featured',
        'is_published',
    )

    list_per_page = 20