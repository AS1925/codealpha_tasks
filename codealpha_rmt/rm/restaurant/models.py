from django.db import models
class Menu(models.Model):
    name=models.CharField(max_length=200)
    price=models.DecimalField(max_digits=10,decimal_places=2)
    category=models.CharField(max_length=100)
    stock_quantity=models.IntegerField(default=0)
    def __str__(self):
        return self.name
class RestaurantTable(models.Model):
    table_number=models.IntegerField(unique=True)
    seats=models.IntegerField()
    available=models.BooleanField(default=True)
    def __str__(self):
        return f"Table {self.table_number}"
class Reservation(models.Model):
    customer_name=models.CharField(max_length=200)
    table=models.ForeignKey(RestaurantTable,on_delete=models.CASCADE)
    reservation_time=models.DateTimeField()
    def __str__(self):
        return self.customer_name
class Order(models.Model):
    STAUTS_CHOICES=[('Pending','Pending'), ('Preparing','Preparing'),('Completed','Completed'),]
    table=models.ForeignKey(RestaurantTable,on_delete=models.CASCADE)
    total_amount=models.DecimalField(max_digits=10,decimal_places=2,default=0)
    status=models.CharField(max_length=20,choices=STAUTS_CHOICES,default='Pending')
    created_at=models.DateTimeField(auto_now_add=True)
class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE)
    menu_item=models.ForeignKey(Menu,on_delete=models.CASCADE)
    quantity=models.IntegerField(default=1)
    subtotal=models.DecimalField(max_digits=10,decimal_places=2,default=0)
    def __str__(self):
        return f"{self.menu_item.name}-{self.quantity}"
class Inventory(models.Model):
    ingredient=models.CharField(max_length=200)
    quantity=models.IntegerField()
    threshold=models.IntegerField()
    def __str__(self):
        return self.ingredient

