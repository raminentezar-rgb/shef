from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Kategori Adı")
    image = models.ImageField(upload_to='categories/', null=True, blank=True, verbose_name="Görsel")
    order = models.IntegerField(default=0, verbose_name="Sıra")

    class Meta:
        verbose_name = "Kategori"
        verbose_name_plural = "Kategoriler"
        ordering = ['order']

    def __str__(self):
        return self.name

class MenuItem(models.Model):
    category = models.ForeignKey(Category, related_name='items', on_delete=models.CASCADE, verbose_name="Kategori")
    name = models.CharField(max_length=150, verbose_name="Ürün Adı")
    description = models.TextField(blank=True, null=True, verbose_name="Açıklama")
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="Fiyat (TL)")
    image = models.ImageField(upload_to='menu_items/', null=True, blank=True, verbose_name="Görsel")
    is_available = models.BooleanField(default=True, verbose_name="Mevcut")

    class Meta:
        verbose_name = "Ürün"
        verbose_name_plural = "Ürünler"

    def __str__(self):
        return self.name
