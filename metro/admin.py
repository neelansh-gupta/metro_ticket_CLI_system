from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Station, MetroLine, StationConnection, Ticket, DailyFootfall, OTP


class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'user_type', 'balance', 'is_active')
    list_filter = ('user_type', 'is_active', 'is_staff')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('user_type', 'balance', 'phone')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('user_type', 'balance', 'phone')}),
    )


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')
    list_filter = ('is_active', 'lines')
    search_fields = ('name',)
    filter_horizontal = ('lines',)


@admin.register(MetroLine)
class MetroLineAdmin(admin.ModelAdmin):
    list_display = ('name', 'color', 'is_active', 'can_purchase_tickets')
    list_filter = ('is_active', 'can_purchase_tickets')


@admin.register(StationConnection)
class StationConnectionAdmin(admin.ModelAdmin):
    list_display = ('from_station', 'to_station', 'line', 'distance')
    list_filter = ('line',)
    search_fields = ('from_station__name', 'to_station__name')


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('ticket_id', 'user', 'origin', 'destination', 'status', 'price', 'purchased_at')
    list_filter = ('status', 'is_offline_purchase')
    search_fields = ('ticket_id', 'user__username')
    readonly_fields = ('ticket_id',)


@admin.register(DailyFootfall)
class DailyFootfallAdmin(admin.ModelAdmin):
    list_display = ('station', 'date', 'entry_count', 'exit_count')
    list_filter = ('date', 'station')
    date_hierarchy = 'date'


admin.site.register(User, UserAdmin)