from django.contrib import admin
from .models import *
admin.site.register(Menu)
admin.site.register(RestaurantTable)
admin.site.register(Reservation)
admin.site.register(Order)
admin.site.register(Inventory)
admin.site.register(OrderItem)
