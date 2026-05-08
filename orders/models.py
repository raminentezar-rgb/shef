from django.db import models
from menu.models import MenuItem

class Table(models.Model):
    number = models.IntegerField(unique=True, verbose_name="Masa Numarası")
    qr_code = models.ImageField(upload_to='qrcodes/', blank=True, null=True, verbose_name="QR Kod")

    class Meta:
        verbose_name = "Masa"
        verbose_name_plural = "Masalar"

    def __str__(self):
        return f"Masa {self.number}"

class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Beklemede'),
        ('preparing', 'Hazırlanıyor'),
        ('ready', 'Servise Hazır'),
        ('served', 'Servis Edildi'),
        ('paid', 'Ödendi'),
        ('cancelled', 'İptal Edildi'),
    )
    table = models.ForeignKey(Table, related_name='orders', on_delete=models.SET_NULL, null=True, verbose_name="Masa")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Sipariş Durumu")
    total_price = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="Toplam Tutar (TL)")
    customer_phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Müşteri Telefon")
    is_paid = models.BooleanField(default=False, verbose_name="Ödendi mi?")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Sipariş Zamanı")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Güncellenme Zamanı")

    class Meta:
        verbose_name = "Sipariş"
        verbose_name_plural = "Siparişler"
        ordering = ['-created_at']

    def __str__(self):
        return f"Sipariş #{self.id} - {self.table}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name="Sipariş")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, verbose_name="Ürün")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Miktar")
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="Birim Fiyat")
    notes = models.CharField(max_length=255, blank=True, null=True, verbose_name="Müşteri Notu")

    class Meta:
        verbose_name = "Sipariş Kalemi"
        verbose_name_plural = "Sipariş Kalemleri"

    def __str__(self):
        return f"{self.quantity}x {self.menu_item.name}"
