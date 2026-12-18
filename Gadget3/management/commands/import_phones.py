import csv
import hashlib

from django.core.management.base import BaseCommand, CommandError
from Gadget3.models import Product, ShopPrice, VariantPrice

SHOPS = ['Poorvika', 'Croma', 'Chennai Mobiles', 'iMobiles']
COLORS = ['Black', 'Blue', 'Silver', 'Gold', 'Green', 'Red', 'Purple', 'White']


def h(*parts):
    return int(hashlib.md5('|'.join(str(p) for p in parts).encode()).hexdigest(), 16)


def jit(*parts):
    return (h(*parts) % 801 - 400) / 10000.0


def money(x):
    step = 10 if x >= 1000 else 1
    return max(int(round(x / step) * step), 1)


def num(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def make_specs(r):
    ram, sto = num(r['RAM (MB)']), num(r['Internal storage (GB)'])
    rear, front = num(r['Rear camera']), num(r['Front camera'])
    bat, scr, cpu = num(r['Battery capacity (mAh)']), num(r['Screen size (inches)']), num(r['Processor'])
    parts = []
    if ram >= 1000:
        parts.append(f'{ram / 1000:g}GB RAM')
    elif ram > 0:
        parts.append(f'{int(ram)}MB RAM')
    if sto >= 1:
        parts.append(f'{sto:g}GB storage')
    elif sto > 0:
        parts.append(f'{int(sto * 1000)}MB storage')
    if rear > 0:
        parts.append(f'{rear:g}MP camera')
    if front > 0:
        parts.append(f'{front:g}MP selfie')
    if bat > 0:
        parts.append(f'{int(bat)}mAh battery')
    if scr > 0:
        parts.append(f'{scr:g} inch display')
    if cpu > 0:
        parts.append(f'{int(cpu)}-core processor')
    return ' | '.join(parts)[:200]


class Command(BaseCommand):
    help = 'Import phones from the Kaggle NDTV CSV into the Mobiles category'

    def add_arguments(self, parser):
        parser.add_argument('csv_path')
        parser.add_argument('--limit', type=int, default=300)
        parser.add_argument('--per-brand', type=int, default=8)
        parser.add_argument('--min-price', type=int, default=3000)
        parser.add_argument('--clear', action='store_true',
                            help='Delete the existing Mobiles first')

    def handle(self, *args, **o):
        try:
            with open(o['csv_path'], encoding='utf-8-sig', newline='') as f:
                rows = list(csv.DictReader(f))
        except OSError:
            raise CommandError(f"Cannot open {o['csv_path']}. Keep the CSV next to manage.py.")

        by = {}
        for r in sorted(rows, key=lambda r: -num(r['Price'])):
            if num(r['Price']) < o['min_price'] or r['4G/ LTE'] != 'Yes':
                continue
            if r['Operating system'] not in ('Android', 'iOS'):
                continue
            lst = by.setdefault(r['Brand'], [])
            if len(lst) < o['per_brand']:
                lst.append(r)
        chosen = sorted((r for lst in by.values() for r in lst), key=lambda r: -num(r['Price']))
        chosen = chosen[:o['limit']]

        if o['clear']:
            Product.objects.filter(category='Mobiles').delete()
            self.stdout.write('Old Mobiles deleted.')

        made = 0
        for r in chosen:
            name = r['Name'].strip()[:120]
            if Product.objects.filter(name=name).exists():
                continue
            price = int(num(r['Price']))
            sto = num(r['Internal storage (GB)'])
            tiers = []
            if sto >= 1:
                tiers.append(f'{sto:g}GB')
                if 16 <= sto <= 256 and price >= 8000:
                    tiers.append(f'{sto * 2:g}GB')
            start = h(name) % len(COLORS)
            colors = ','.join(COLORS[(start + i) % len(COLORS)] for i in range(3))
            p = Product.objects.create(
                name=name, brand=r['Brand'].strip()[:50], category='Mobiles',
                specs=make_specs(r), rating=round(3.8 + (h(name, 'r') % 10) / 10, 1),
                emoji='📱', colors=colors, storages=','.join(tiers))
            base = {}
            for shop in SHOPS:
                base[shop] = money(price * (1 + jit(name, shop)))
                ShopPrice.objects.create(product=p, shop=shop, price=base[shop])
            for i, v in enumerate(tiers or ['Standard']):
                for shop in SHOPS:
                    vp = base[shop] if i == 0 else money(
                        price * (1 + 0.12 * i) * (1 + jit(name, v, shop)))
                    VariantPrice.objects.create(product=p, shop=shop, variant=v, price=vp)
            made += 1

        self.stdout.write(self.style.SUCCESS(f'Done. {made} phones imported.'))