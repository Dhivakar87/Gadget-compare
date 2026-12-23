from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import timedelta


class Product(models.Model):
    name = models.CharField(max_length=120)
    brand = models.CharField(max_length=50)
    category = models.CharField(max_length=30)
    specs = models.CharField(max_length=200)
    rating = models.FloatField(default=4.0)
    emoji = models.CharField(max_length=5, default='📦')
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    image_url = models.URLField(max_length=2000, blank=True)
    colors = models.CharField(max_length=120, blank=True, help_text='Comma separated, e.g. Black,Blue,Pink')
    storages = models.CharField(max_length=120, blank=True, help_text='Comma separated, e.g. 128GB,256GB')
    ram = models.CharField(max_length=40, blank=True, help_text='e.g. 8GB,12GB')
    display = models.CharField(max_length=80, blank=True)

    def __str__(self):
        return self.name

    def color_list(self):
        return [c.strip() for c in self.colors.split(',') if c.strip()]

    def storage_list(self):
        return [s.strip() for s in self.storages.split(',') if s.strip()]

    def spec_list(self):
        return [s.strip() for s in self.specs.split('|') if s.strip()]

    def picture(self):
        if self.image:
            return self.image.url
        if self.image_url and 'placehold.co' not in self.image_url:
            return self.image_url
        return reverse('product_art', args=[self.pk, 0])

    def gallery(self):
        urls = []
        if self.image:
            urls.append(self.image.url)
        if self.image_url and 'placehold.co' not in self.image_url:
            urls.append(self.image_url)
        for pi in self.images.all():
            u = pi.src()
            if u and 'placehold.co' not in u and u not in urls:
                urls.append(u)
        n = 0
        while len(urls) < 6:
            urls.append(reverse('product_art', args=[self.pk, n]))
            n += 1
        return urls

    def brand_logo(self):
        return reverse('brand_art', args=[self.brand])

    def lowest(self):
        return self.prices.order_by('price').first()

    def highest(self):
        return self.prices.order_by('-price').first()

    def saving(self):
        l, h = self.lowest(), self.highest()
        return (h.price - l.price) if l and h else 0

    def mrp(self):
        l = self.lowest()
        return int(round(l.price * 1.18 / 100.0) * 100) if l else 0

    def discount(self):
        l, m = self.lowest(), self.mrp()
        return round((m - l.price) * 100 / m) if l and m else 0

class VariantPrice(models.Model):
    product = models.ForeignKey(Product, related_name='variant_prices', on_delete=models.CASCADE)
    shop = models.CharField(max_length=50)
    variant = models.CharField(max_length=60)
    price = models.PositiveIntegerField()


class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    url = models.URLField(max_length=2000, blank=True)

    def src(self):
        return self.image.url if self.image else self.url

    def __str__(self):
        return f'{self.product.name} image'


class ShopPrice(models.Model):
    product = models.ForeignKey(Product, related_name='prices', on_delete=models.CASCADE)
    shop = models.CharField(max_length=50)
    price = models.PositiveIntegerField()

    class Meta:
        ordering = ['price']

    def __str__(self):
        return f'{self.product.name} - {self.shop} - {self.price}'


class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    shop_price = models.ForeignKey(ShopPrice, on_delete=models.CASCADE)
    variant = models.CharField(max_length=80, blank=True)
    unit_price = models.PositiveIntegerField(default=0)
    added_at = models.DateTimeField(auto_now_add=True)

    def price(self):
        return self.unit_price or self.shop_price.price

class Order(models.Model):
    PAYMENT_CHOICES = [
        ('COD', 'Cash on Delivery'),
        ('UPI', 'UPI'),
        ('CARD', 'Credit / Debit Card'),
    ]
    PAYMENT_STATUS = [
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('FAILED', 'Failed'),
    ]
    ORDER_STATUS = [
        ('PLACED', 'Placed'),
        ('SHIPPED', 'Shipped'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_CHOICES)
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS, default='PENDING')
    order_status = models.CharField(max_length=10, choices=ORDER_STATUS, default='PLACED')
    upi_id = models.CharField(max_length=60, blank=True)
    transaction_id = models.CharField(max_length=30, blank=True)
    items_summary = models.TextField()
    total = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancel_reason = models.CharField(max_length=100, blank=True)

    def expected_delivery(self):
        return self.created_at + timedelta(days=3)

    def __str__(self):
        return f'Order {self.id} - {self.user.username}'