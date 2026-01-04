from django.contrib import admin
from django.contrib import messages
from .models import Room, Customer, Booking

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('number', 'type', 'price_per_hour', 'status')
    search_fields = ('number',)

    def save_model(self, request, obj, form, change):
        if change and not request.user.is_superuser:
            original = Room.objects.get(pk=obj.pk)
            if original.status == 'occupied' and obj.status != 'occupied':
                messages.error(request, 'Cannot change from Occupied in admin. Use check-out process.')
                return
            if original.status == 'available' and obj.status == 'occupied':
                messages.error(request, 'Cannot directly set to Occupied in admin.')
                return
        super().save_model(request, obj, form, change)

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    search_fields = ('full_name', 'phone')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('room', 'customer', 'check_in_datetime', 'check_out_datetime', 'status')
    list_filter = ('status', 'check_in_datetime')