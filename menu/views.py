import json
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Category, MenuItem
from orders.models import Table, Order, OrderItem

def menu_page(request, table_number):
    table = get_object_or_404(Table, number=table_number)
    categories = Category.objects.all()
    items = MenuItem.objects.filter(is_available=True)
    
    context = {
        'table_id': table.id,
        'table_number': table.number,
        'categories': categories,
        'items': items,
    }
    return render(request, 'menu/index.html', context)

@csrf_exempt
def api_order(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            table_id = data.get('table_id')
            items_data = data.get('items', [])
            
            if not table_id:
                return JsonResponse({'success': False, 'error': 'Masa bilgisi eksik. Lütfen sayfayı yenileyin.'})

            try:
                table = Table.objects.get(id=table_id)
            except Table.DoesNotExist:
                # Fallback: try to get the first table if ID matches nothing (for safety)
                table = Table.objects.first()
                if not table:
                    return JsonResponse({'success': False, 'error': 'Masa bulunamadı.'})
            
            # Create Order
            order = Order.objects.create(table=table)
            
            total_price = 0
            for item in items_data:
                try:
                    menu_item = MenuItem.objects.get(id=item['id'])
                    quantity = int(item['quantity'])
                    price = menu_item.price
                    
                    OrderItem.objects.create(
                        order=order,
                        menu_item=menu_item,
                        quantity=quantity,
                        price=price
                    )
                    total_price += price * quantity
                except MenuItem.DoesNotExist:
                    continue
                
            order.total_price = total_price
            order.save()
            
            return JsonResponse({'success': True, 'order_id': order.id})
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': f"Sistem hatası: {str(e)}"})
            
    return JsonResponse({'success': False, 'error': 'Geçersiz istek metodu.'})

def legal_page(request, page_type):
    titles = {
        'distance-selling': 'Mesafeli Satış Sözleşmesi',
        'refund-policy': 'İptal ve İade Koşulları',
        'privacy-policy': 'Gizlilik Politikası'
    }
    context = {
        'title': titles.get(page_type, 'Yasal Bilgilendirme'),
        'page_type': page_type
    }
    return render(request, f'legal/{page_type}.html', context)
