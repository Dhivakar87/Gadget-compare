import hashlib
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import Product, ProductImage, ShopPrice, CartItem, Order, VariantPrice
from .image import find_images


def _jit(*parts):
    h = int(hashlib.md5('|'.join(parts).encode()).hexdigest(), 16)
    return (h % 801 - 400) / 10000.0


class ShopPriceInline(admin.TabularInline):
    model = ShopPrice
    extra = 4


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 4


class VariantPriceInline(admin.TabularInline):
    model = VariantPrice
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'category', 'rating')
    search_fields = ('name', 'brand')
    list_filter = ('category',)
    inlines = [ShopPriceInline, VariantPriceInline, ProductImageInline]
    actions = ['fetch_images', 'gen_prices']

    @admin.action(description='Fetch matching images from the internet')
    def fetch_images(self, request, queryset):
        for p in queryset:
            urls = find_images(p)
            if urls:
                p.image_url = urls[0]
                p.save()
                p.images.all().delete()
                for u in urls[1:]:
                    ProductImage.objects.create(product=p, url=u)

    @admin.action(description='Generate varied store prices and variants (demo)')
    def gen_prices(self, request, queryset):
        for p in queryset:
            sps = list(p.prices.all())
            if not sps:
                continue
            base = sum(s.price for s in sps) / len(sps)
            for sp in sps:
                sp.price = int(round(base * (1 + _jit(p.name, sp.shop)) / 10) * 10)
                sp.save()
            p.variant_prices.all().delete()
            for i, v in enumerate(p.storage_list() or ['Standard']):
                tier = base * (1 + 0.12 * i)
                for sp in sps:
                    price = int(round(tier * (1 + _jit(p.name, v, sp.shop)) / 10) * 10)
                    VariantPrice.objects.create(product=p, shop=sp.shop, variant=v, price=price)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'full_name', 'total', 'payment_method',
                    'payment_status', 'order_status', 'transaction_id', 'created_at')
    list_editable = ('payment_status', 'order_status')
    list_filter = ('payment_status', 'order_status', 'payment_method')
    search_fields = ('full_name', 'phone', 'transaction_id', 'user__username')
    readonly_fields = ('items_summary', 'created_at')
    ordering = ('-created_at',)
    actions = ['mark_shipped', 'mark_delivered']

    @admin.action(description='Mark selected orders as Shipped')
    def mark_shipped(self, request, queryset):
        queryset.update(order_status='SHIPPED')

    @admin.action(description='Mark selected orders as Delivered')
    def mark_delivered(self, request, queryset):
        queryset.update(order_status='DELIVERED')


admin.site.register(ShopPrice)
admin.site.register(CartItem)


# User page: username, first name, last name and email come BEFORE the password
admin.site.unregister(User)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'id', 'first_name', 'last_name', 'email', 'is_staff')
    readonly_fields = ('id', 'last_login', 'date_joined')
    fieldsets = (
        ('Name', {'fields': ('username', 'id', 'first_name', 'last_name', 'email')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser',
                                    'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
        ('Password', {'fields': ('password',)}),
    )