import json
from decimal import Decimal
import iyzipay
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Count
from django.db.models.functions import TruncDate, TruncHour, TruncMonth
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.admin.views.decorators import staff_member_required
from django.conf import settings
from .models import Order

# Iyzico Options
iyzico_options = {
    'api_key': settings.IYZICO_API_KEY,
    'secret_key': settings.IYZICO_SECRET_KEY,
    'base_url': settings.IYZICO_BASE_URL
}

@staff_member_required
def dashboard(request):
    orders = Order.objects.exclude(status__in=['paid', 'cancelled']).order_by('created_at')
    return render(request, 'orders/dashboard.html', {'orders': orders})

@csrf_exempt
@staff_member_required
def api_update_status(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            order_id = data.get('order_id')
            new_status = data.get('status')
            
            order = Order.objects.get(id=order_id)
            order.status = new_status
            if new_status == 'paid':
                order.is_paid = True
            order.save()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Invalid method'})

def checkout_page(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if order.is_paid:
        return redirect('orders:invoice_page', order_id=order.id)

    # Iyzico Checkout Form Initialization
    buyer = {
        'id': 'BY789',
        'name': 'Müşteri',
        'surname': 'Müşteri',
        'gsmNumber': '+905350000000',
        'email': 'email@email.com',
        'identityNumber': '74300864791',
        'lastLoginDate': '2015-10-05 12:43:35',
        'registrationDate': '2013-04-21 15:12:09',
        'registrationAddress': 'Nisantasi',
        'ip': request.META.get('REMOTE_ADDR'),
        'city': 'Istanbul',
        'country': 'Turkey',
        'zipCode': '34732'
    }
    address = {
        'contactName': 'Müşteri',
        'city': 'Istanbul',
        'country': 'Turkey',
        'address': 'Nisantasi',
        'zipCode': '34732'
    }
    
    basket_items = []
    for item in order.items.all():
        basket_items.append({
            'id': str(item.menu_item.id),
            'name': item.menu_item.name,
            'category1': 'Food',
            'itemType': 'PHYSICAL',
            'price': str(item.price * item.quantity)
        })

    request_data = {
        'locale': 'tr',
        'conversationId': str(order.id),
        'price': str(order.total_price),
        'paidPrice': str(order.total_price),
        'currency': 'TRY',
        'basketId': 'B67832',
        'paymentGroup': 'PRODUCT',
        'callbackUrl': settings.IYZICO_CALLBACK_URL,
        'enabledInstallments': ['2', '3', '6', '9'],
        'buyer': buyer,
        'shippingAddress': address,
        'billingAddress': address,
        'basketItems': basket_items
    }

    checkout_form_initialize = iyzipay.CheckoutFormInitialize().create(request_data, iyzico_options)
    initialize_result = json.loads(checkout_form_initialize.read().decode('utf-8'))
    checkout_form_content = initialize_result.get('checkoutFormContent')
    error_message = initialize_result.get('errorMessage')

    return render(request, 'orders/checkout.html', {
        'order': order,
        'checkout_form_content': checkout_form_content,
        'error_message': error_message
    })

@csrf_exempt
def iyzico_callback(request):
    token = request.POST.get('token')
    checkout_form = iyzipay.CheckoutForm().retrieve({'token': token}, iyzico_options)
    result = json.loads(checkout_form.read().decode('utf-8'))
    
    if result.get('status') == 'success' and result.get('paymentStatus') == 'SUCCESS':
        order_id = result.get('conversationId')
        order = Order.objects.get(id=order_id)
        order.is_paid = True
        order.status = 'paid'
        order.save()
        return redirect('orders:invoice_page', order_id=order.id)
    else:
        # Handle error
        return render(request, 'orders/payment_failed.html', {'error': result.get('errorMessage')})

def invoice_page(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'orders/invoice.html', {'order': order})

@staff_member_required
def financial_report(request):
    today = timezone.now().date()
    paid_orders = Order.objects.filter(is_paid=True)
    total_sales = sum(order.total_price for order in paid_orders)
    
    # فرض می‌کنیم کارمزد میانگین ۲.۵٪ است
    commission_rate = Decimal('0.025') 
    total_commission = total_sales * commission_rate
    net_income = total_sales - total_commission
    
    # شاخص رشد (مقایسه ۳۰ روز اخیر با ۳۰ روز قبل)
    sixty_days_ago = today - timedelta(days=60)
    thirty_days_ago = today - timedelta(days=30)
    
    previous_sales = Order.objects.filter(
        is_paid=True, 
        created_at__date__gte=sixty_days_ago,
        created_at__date__lt=thirty_days_ago
    ).aggregate(total=Sum('total_price'))['total'] or 0
    
    growth_pct = 0
    if previous_sales > 0:
        growth_pct = ((float(total_sales) - float(previous_sales)) / float(previous_sales)) * 100

    # تحلیل سرعت سرویس (میانگین زمان آماده‌سازی)
    served_orders = Order.objects.filter(status='served', is_paid=True)
    total_wait_time = 0
    for order in served_orders:
        # فرض می‌کنیم زمان سرویس ثبت شده (در پروژه‌های واقعی نیاز به فیلد جداگانه است اما فعلاً تخمین می‌زنیم)
        pass 
    
    # تحلیل فعالیت میزها
    table_stats = Order.objects.filter(is_paid=True).values('table__number').annotate(
        order_count=Count('id'),
        total_spent=Sum('total_price')
    ).order_by('-total_spent')

    # داده‌های نمودار ۳۰ روز اخیر (Daily Trend)
    labels_30d = []
    sales_30d = []
    
    for i in range(29, -1, -1):
        date = today - timedelta(days=i)
        day_sales = Order.objects.filter(
            is_paid=True, 
            created_at__date=date
        ).aggregate(total=Sum('total_price'))['total'] or 0
        
        labels_30d.append(date.strftime('%d %b'))
        sales_30d.append(float(day_sales))

    # داده‌های نمودار ماهانه سال جاری (Monthly Comparison)
    current_year = today.year
    monthly_sales = Order.objects.filter(
        is_paid=True, 
        created_at__year=current_year
    ).annotate(month=TruncMonth('created_at')).values('month').annotate(total=Sum('total_price')).order_by('month')

    month_labels = []
    month_values = []
    month_names = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
    
    # پر کردن تمام ۱۲ ماه (حتی اگر فروش نداشته باشند)
    monthly_dict = {m['month'].month: float(m['total']) for m in monthly_sales}
    for m in range(1, 13):
        month_labels.append(month_names[m-1])
        month_values.append(monthly_dict.get(m, 0.0))

    # پرفروش ترین محصولات
    from orders.models import OrderItem
    top_items = OrderItem.objects.filter(order__is_paid=True).values('menu_item__name').annotate(
        total_qty=Sum('quantity'),
        total_revenue=Sum('price')
    ).order_by('-total_qty')[:5]

    # توزیع فروش بر اساس ساعت (Peak Hours)
    hourly_sales = Order.objects.filter(is_paid=True).annotate(
        hour=TruncHour('created_at')
    ).values('hour').annotate(count=Count('id')).order_by('hour')
    
    hour_labels = [h['hour'].strftime('%H:00') for h in hourly_sales]
    hour_counts = [h['count'] for h in hourly_sales]

    # میانگین ارزش هر سفارش (AOV)
    avg_order_value = total_sales / paid_orders.count() if paid_orders.count() > 0 else 0

    context = {
        'orders': paid_orders,
        'total_sales': total_sales,
        'total_commission': total_commission,
        'net_income': net_income,
        'commission_rate': commission_rate * 100,
        'order_count': paid_orders.count(),
        'avg_order_value': avg_order_value,
        'growth_pct': growth_pct,
        'table_stats': table_stats,
        'chart_labels': json.dumps(labels_30d),
        'chart_data': json.dumps(sales_30d),
        'month_labels': json.dumps(month_labels),
        'month_data': json.dumps(month_values),
        'top_items': top_items,
        'hour_labels': json.dumps(hour_labels),
        'hour_counts': json.dumps(hour_counts),
    }
    return render(request, 'orders/reports.html', context)
