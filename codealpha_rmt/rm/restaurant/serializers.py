from rest_framework import serializers
from .models import Menu,RestaurantTable,Reservation,Order,Inventory
class MenuSerializers(serializers.ModelSerializer):
    class Meta:
        model=Menu
        fields='__all__'
class RestaurantTableSerializer(serializers.ModelSerializer):
    class Meta:
        model=RestaurantTable
        fields='__all__'
class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model=Reservation
        fields='__all__'
class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model=Order
        fields='__all__'
class InventorySerializer(serializers.ModelSerializer):
    class Meta:
        model=Inventory
        fields='__all__'