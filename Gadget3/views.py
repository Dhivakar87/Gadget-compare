from urllib.parse import urlencode
import random
import hashlib

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from .forms import RegisterForm
from .models import Product, ShopPrice, CartItem, Order
from .seed import load_data
import re
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.db import connection
from django.contrib.auth.models import User


ICONS = {'Mobiles': '📱', 'Laptops': '💻', 'Earphones': '🎧', 'Smartwatches': '⌚',
         'Power Banks': '🔋', 'TVs': '📺', 'Speakers': '🔊'}


def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Account created. Please login.')
        return redirect('login')
    return render(request, 'Gadget3/register.html', {'form': form})


# ---------- colour-wise store price, stock and offers (no DB change) ----------
SHOP_OFFERS = {
    'Poorvika': ['10% instant discount on HDFC Bank cards', 'Free tempered glass + back cover',
                 'Exchange bonus up to Rs.2,000', 'No-cost EMI from Rs.{emi}/month'],
    'Croma': ['5% cashback on Croma credit card', 'Extended 1-year warranty at Rs.499',
              'Exchange bonus up to Rs.3,000', 'No-cost EMI from Rs.{emi}/month'],
    'Chennai Mobiles': ['Rs.500 off on UPI payment', 'Free home delivery + setup help',
                        'Old phone exchange up to Rs.2,500', 'Free earphones worth Rs.699'],
    'iMobiles': ['Flat 7% off with ICICI cards', 'Free 1-year screen replacement',
                 'Exchange bonus up to Rs.1,500', 'No-cost EMI from Rs.{emi}/month'],
}


def _h(*parts):
    return int(hashlib.md5('|'.join(str(p) for p in parts).encode()).hexdigest(), 16)


def _cf(product, color, shop):
    """Colour price factor. First colour = base price, other colours differ per store."""
    cl = product.color_list()
    if not color or not cl or color == cl[0]:
        return 1.0
    return 1 + ((_h(product.name, color, shop, 'c') % 601) - 100) / 10000.0   # -1% .. +5%


def _offers(product, color, shop, price):
    pool = SHOP_OFFERS.get(shop, ['Free delivery'])
    start = _h(product.name, color, shop, 'o') % len(pool)
    picks = [pool[start], pool[(start + 1 + _h(product.name, shop) % (len(pool) - 1)) % len(pool)]] if len(pool) > 1 else pool
    emi = int(round(price / 6.0 / 10) * 10)
    return [p.format(emi=emi) for p in dict.fromkeys(picks)]


def _price_matrix(product):
    prices = list(product.prices.all())
    sp_by_shop = {p.shop: p for p in prices}
    colors = product.color_list() or ['']
    storages = product.storage_list() or ['Standard']
    base_by_storage = {}
    for si, s in enumerate(storages):
        vps = {r.shop: r.price for r in product.variant_prices.filter(variant=s)}
        base_by_storage[s] = {sh: vps.get(sh, int(sp.price * (1 + 0.12 * si)))
                              for sh, sp in sp_by_shop.items()}
    matrix = {}
    for ci, c in enumerate(colors):
        matrix[c] = {}
        avail = {sh: (ci == 0 or _h(product.name, c, sh, 'a') % 4 != 0) for sh in sp_by_shop}
        if not any(avail.values()):
            avail = {sh: True for sh in sp_by_shop}
        for s in storages:
            rows = []
            for sh, base in base_by_storage[s].items():
                if not avail[sh]:
                    continue
                price = int(round(base * _cf(product, c, sh) / 10) * 10)
                rows.append({'shop': sh, 'price': price, 'url': reverse('add_to_cart', args=[sp_by_shop[sh].pk]),
                             'offers': _offers(product, c, sh, price)})
            rows.sort(key=lambda r: r['price'])
            best = rows[0]['price'] if rows else 0
            for r in rows:
                r['extra'] = r['price'] - best
            matrix[c][s] = {'rows': rows, 'out': [sh for sh in sp_by_shop if not avail[sh]]}
    return matrix


@login_required
def home(request):
    if not Product.objects.exists():
        load_data()
    q = request.GET.get('q', '')
    cat = request.GET.get('cat', '')
    shop = request.GET.get('shop', '')
    sort = request.GET.get('sort', '')
    names = list(Product.objects.values_list('category', flat=True).distinct())
    cats = [{'name': n, 'icon': ICONS.get(n, '📦')} for n in names]
    searching = bool(q or cat or shop)
    products = Product.objects.all().order_by('-rating', 'id')
    if q:
        products = products.filter(name__icontains=q)
    if cat:
        products = products.filter(category=cat)
    if shop:
        products = products.filter(prices__shop=shop).distinct()
    if sort:
        def lp(p):
            l = p.lowest()
            return l.price if l else 0
        products = list(products)
        if sort == 'low':
            products.sort(key=lp)
        elif sort == 'high':
            products.sort(key=lp, reverse=True)
        elif sort == 'rating':
            products.sort(key=lambda p: -p.rating)

    page, qs = None, ''
    if searching:
        page = Paginator(products, 24).get_page(request.GET.get('page'))
        products = page
        qs = urlencode({k: v for k, v in (('q', q), ('cat', cat), ('shop', shop), ('sort', sort)) if v})
        qs = qs + '&' if qs else ''

    sections, featured = [], []
    if not searching:
        featured = Product.objects.order_by('-rating')[:8]
        sections = [{'title': n, 'items': Product.objects.filter(category=n)[:8]} for n in names]
    return render(request, 'Gadget3/home.html', {
        'products': products, 'q': q, 'cat': cat, 'shop': shop, 'cats': cats,
        'searching': searching, 'sections': sections, 'featured': featured,
        'sort': sort, 'page': page, 'qs': qs,
    })


@login_required
def detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    similar = (Product.objects.filter(category=product.category).exclude(pk=pk)
               .order_by('-rating')[:12])
    same_brand = (Product.objects.filter(brand=product.brand).exclude(pk=pk)
                  .exclude(pk__in=[s.pk for s in similar])[:8])
    return render(request, 'Gadget3/detail.html',
                  {'product': product, 'matrix': _price_matrix(product),
                   'colors': product.color_list(), 'storages': product.storage_list(),
                   'gallery': product.gallery(),
                   'similar': similar, 'same_brand': same_brand})

@login_required
def compare(request):
    ids = [i for i in request.GET.get('ids', '').split(',') if i.isdigit()][:3]
    products = list(Product.objects.filter(pk__in=ids))
    if not products:
        products = list(Product.objects.order_by('-rating')[:2])
    return render(request, 'Gadget3/compare.html', {'products': products})


@login_required
def add_to_cart(request, price_id):
    sp = get_object_or_404(ShopPrice, pk=price_id)
    color = request.GET.get('color', '')
    storage = request.GET.get('storage', '')
    variant = ' / '.join(v for v in (color, storage) if v)
    vp = sp.product.variant_prices.filter(shop=sp.shop, variant=storage or 'Standard').first()
    sl = sp.product.storage_list()
    idx = sl.index(storage) if storage in sl else 0
    base = vp.price if vp else int(sp.price * (1 + 0.12 * idx))
    price = int(round(base * _cf(sp.product, color, sp.shop) / 10) * 10)
    CartItem.objects.create(user=request.user, shop_price=sp, variant=variant, unit_price=price)
    messages.success(request, f'{sp.product.name} from {sp.shop} added to cart.')
    return redirect('cart')


@login_required
def remove_from_cart(request, item_id):
    CartItem.objects.filter(pk=item_id, user=request.user).delete()
    return redirect('cart')


@login_required
def cart(request):
    items = CartItem.objects.filter(user=request.user).select_related('shop_price__product')
    total = sum(i.price() for i in items)
    return render(request, 'Gadget3/cart.html', {'items': items, 'total': total})


@login_required
def checkout(request):
    items = CartItem.objects.filter(user=request.user).select_related('shop_price__product')
    if request.method != 'POST' or not items:
        return redirect('cart')
    total = sum(i.price() for i in items)
    summary = '\n'.join(
        f'{i.shop_price.product.name}'
        f'{" [" + i.variant + "]" if i.variant else ""} '
                f'({i.shop_price.shop}) - Rs.{i.price()}' for i in items
    )
    method = request.POST['payment_method']
    order = Order.objects.create(
        user=request.user,
        full_name=request.POST['full_name'],
        address=request.POST['address'],
        phone=request.POST['phone'],
        payment_method=method,
        items_summary=summary,
        total=total,
    )
    items.delete()
    if method == 'COD':
        return redirect('success', order_id=order.id)
    return redirect('upi_page', order_id=order.id)


@login_required
def upi_page(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    if order.payment_status == 'PAID':
        return redirect('success', order_id=order.id)
    error = ''
    if request.method == 'POST':
        upi_id = request.POST.get('upi_id', '').strip()
        if '@' not in upi_id or len(upi_id) < 5:
            error = 'Enter a valid UPI ID, for example name@okaxis'
        else:
            order.upi_id = upi_id
            order.save()
            return redirect('processing', order_id=order.id)
    q = urlencode({
        'pa': settings.MERCHANT_UPI_ID,
        'pn': settings.MERCHANT_NAME,
        'am': getattr(settings, 'UPI_DEMO_AMOUNT', order.total),
        'cu': 'INR',
        'tn': f'Order {order.id}',
    })
    links = {
        'phonepe': 'phonepe://pay?' + q,
        'gpay': 'tez://upi/pay?' + q,
        'paytm': 'paytmmp://pay?' + q,
        'any': 'upi://pay?' + q,
    }
    return render(request, 'Gadget3/upi.html',
                  {'order': order, 'error': error, 'links': links})


@login_required
def processing(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    app = request.GET.get('app', '')
    if app and not order.upi_id:
        order.upi_id = app + ' app (demo)'
        order.save()
    if request.GET.get('done') == '1':
        order.payment_status = 'PAID'
        order.transaction_id = 'TXN' + str(random.randint(10000000, 99999999))
        order.save()
        return redirect('success', order_id=order.id)
    return render(request, 'Gadget3/processing.html', {'order': order})


@login_required
def success(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, 'Gadget3/success.html', {'order': order})


@login_required
def orders(request):
    my_orders = Order.objects.filter(user=request.user).order_by('-created_at')
    sort = request.GET.get('sort', '')
    return render(request, 'Gadget3/orders.html', {'orders': my_orders, 'sort': sort})



@login_required
def help_center(request):
    if request.method == 'POST':
        messages.success(request, 'Thanks! Our team will contact you soon.')
        return redirect('help')
    return render(request, 'Gadget3/help.html')



@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    if request.method == 'POST' and order.order_status == 'PLACED':
        order.order_status = 'CANCELLED'
        order.cancelled_at = timezone.now()
        order.cancel_reason = request.POST.get('reason', '')[:100]
        order.save()
        msg = f'Order ORD{order.id} cancelled.'
        if order.payment_status == 'PAID':
            msg += ' Your refund will be processed soon.'
        messages.success(request, msg)
    return redirect('orders')


@login_required
def set_location(request):
    if request.method == 'POST':
        pin = request.POST.get('pincode', '').strip()
        area = request.POST.get('area', '').strip()[:60]
        if re.fullmatch(r'\d{6}', pin):
            request.session['loc'] = f'{area}, {pin}' if area else pin
            messages.success(request, 'Delivery location updated.')
        else:
            messages.error(request, 'Enter a valid 6-digit pincode.')
    nxt = request.META.get('HTTP_REFERER', '')
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect('home')

def dbcheck(request):
    try:
        return HttpResponse(f"DB: {connection.vendor} | users: {User.objects.count()}")
    except Exception as e:
        return HttpResponse(f"DB ERROR: {type(e).__name__}: {e}", status=500)