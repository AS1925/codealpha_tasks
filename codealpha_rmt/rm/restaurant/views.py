from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .models import Menu,RestaurantTable,Reservation,Order,OrderItem,Inventory
from .serializers import MenuSerializers,RestaurantTableSerializer,ReservationSerializer,OrderSerializer,InventorySerializer
from django.db.models import Sum,F
from django.shortcuts import render,redirect
def dashboard(request):
    total_orders=Order.objects.count()
    total_menu=Menu.objects.count()
    total_tables=RestaurantTable.objects.count()
    total_inventory=Inventory.objects.count()
    return render(request,'dashboard.html',{"total_orders":total_orders,"total_menu":total_menu,"total_tables":total_tables,"total_inventory":total_inventory})
def menu_page(request):
    if request.method=="POST":
        Menu.objects.create(name=request.POST.get("name"),
                            price=request.POST.get("price"),
                            stock_quantity=request.POST.get("stock_quantity"))
    menu_items=Menu.objects.all()
    return render(request,'menu.html',{'menu_items':menu_items})
def reservation_page(request):
    if request.method=="POST":
        table=RestaurantTable.objects.get(id=request.POST.get('table'))
        Reservation.objects.create(customer_name=request.POST.get("customer_name"),table=table,reservation_time=request.POST.get("reservation_time"))
        table.available=False
        table.save()
        return redirect('/reservation-page/')
    reservations=Reservation.objects.all()
    tables=RestaurantTable.objects.all()
    return render(request,'reservations.html',{'reservations':reservations,'tables':tables})
def orders_page(request):
    if request.method == "POST":
        table = RestaurantTable.objects.get(id=request.POST.get("table"))
        menu_item = Menu.objects.get(id=request.POST.get("menu_item"))
        quantity = int(request.POST.get("quantity"))
        if menu_item.stock_quantity < quantity:
            return render(request,'orders.html',{'error':'Insufficient Stock'})
        total = menu_item.price * quantity
        order = Order.objects.create(table=table,total_amount=total)
        OrderItem.objects.create(order=order,menu_item=menu_item,quantity=quantity,subtotal=total)
        menu_item.stock_quantity -= quantity
        menu_item.save()
    orders = Order.objects.all()
    return render(request,'orders.html',{'tables': RestaurantTable.objects.all(),'menu_items': Menu.objects.all(),'orders': orders})
def inventory_page(request):
    if request.method=="POST":
        Inventory.objects.create(ingredient=request.POST.get("ingredient"),quantity=request.POST.get("quantity"),threshold=request.POST.get("threshold"))
    inventory=Inventory.objects.all()
    return render(request,'inventory.html',{"inventory":inventory})
def reports_page(request):
    sales=Order.objects.aggregate(total=Sum('total_amount'))
    low_stock=Inventory.objects.filter(quantity__lte=F('threshold'))
    return render(request,'reports.html',{'total_sales':sales['total'] or 0, 'low_stock':low_stock})
def delete_menu(request,id):
    Menu.objects.get(id=id).delete()
    return redirect('/menu-page/')
def cancel_reservation_ui(request,id):

    reservation=Reservation.objects.get(id=id)

    table=reservation.table

    table.available=True

    table.save()

    reservation.delete()

    return redirect('/reservation-page/')
@api_view(['GET','POST'])
def menu_list(request):
    if request.method=='GET':
        menu=Menu.objects.all()
        serializer=MenuSerializers(menu,many=True)
        return Response(serializer.data)
    elif request.method=='POST':
        serializer=MenuSerializers(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)
@api_view(['GET','POST'])
def table_list(request):
    if request.method=='GET':
        tables=RestaurantTable.objects.all()
        serializer=RestaurantTableSerializer(tables,many=True)
        return Response(serializer.data)
    elif request.method=='POST':
        serializer=RestaurantTableSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)
@api_view(['POST'])
def reserve_table(request):
    print(type(request.data))
    print(request.data)
    table_id=request.data.get("table")
    try:
        table=RestaurantTable.objects.get(id=table_id)
    except RestaurantTable.DoesNotExist:
        return Response({"error":"Table not found"}, status=404)
    if not table.available:
        return Response({"error":"Table already reserved"},stauts=400)
    serializer=ReservationSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        table.available=False
        table.save()
        return Response(serializer.data)
    return Response(serializer.errors,stauts=400)
@api_view(['POST'])
def place_order(request):
    table_id=request.data.get("table")
    items=request.data.get("items")
    order=Order.objects.create(table_id=table_id,total_amount=0)
    total=0
    for item in items:
        menu_item=Menu.objects.get(id=item["menu_id"])
        quantity=item["quantity"]
        subtotal=menu_item.price*quantity
        OrderItem.objects.create(order=order,menu_item=menu_item,quantity=quantity,subtotal=subtotal)
        if menu_item.stock_quantity<quantity:
            return Response({"error":f"not enough stock for {menu_item.name}"},status=400)
        menu_item.stock_quantity-=quantity
        menu_item.save()
        total+=subtotal
    order.total_amount=total
    order.save()
    return Response({"message":"Order Placed Successfully","order_id":order.id,"total_amount":total})
@api_view(['GET','POST'])
def inventory_list(request):
    if request.method=='GET':
        inventory=Inventory.objects.all()
        serializer=InventorySerializer(inventory,many=True)
        return Response(serializer.data)
    elif request.method=='POST':
        serializer=InventorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)
@api_view(['GET'])
def sales_report(request):
    total_sales=Order.objects.aggregate(total=Sum('total_amount'))
    print(total_sales)
    print(type(total_sales))
    return Response({"total_sales":total_sales['total'] or 0 })
@api_view(['GET'])
def stock_alerts(request):
    low_stock=Inventory.objects.filter(quantity__lte=F('threshold'))
    serializer=InventorySerializer(low_stock,many=True)
    return Response(serializer.data)
@api_view(['GET'])
def reservation_list(request):
    reservations=Reservation.objects.all()
    serializer=ReservationSerializer(reservations,many=True)
    return Response(serializer.data)
@api_view(['DELETE'])
def cancel_reservation(request,reservation_id):
    try:
        reservation=Reservation.objects.get(id=reservation_id)
    except Reservation.DoesNotExist:
        return Response({"error":"reservation not found"},status=404)
    table=reservation.table
    table.available=True
    table.save()
    reservation.delete()
    return Response({"message":"Reservation cancelled Successfully"})
@api_view(['PUT','DELETE'])
def menu_detail(request,menu_id):
    try:
        menu=Menu.objects.get(id=menu_id)
    except Menu.DoesNotExist:
        return Response({"error":"menu item not found"},status=404)
    if request.method=='PUT':
        serializer=MenuSerializers(menu,data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)
    elif request.method=='DELETE':
        menu.delete()
        return Response({"message":"Menu item deleted Successfully"})
@api_view(['PUT'])
def update_order_status(request,order_id):
    try:
        order=Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return Response({"error":"Order not found"},status=404)
    stauts_value=request.data.get("status")
    order.status=stauts_value
    order.save()
    return Response({"message":"Order status updated","status":order.status})

