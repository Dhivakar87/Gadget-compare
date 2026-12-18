import time

from django.core.management.base import BaseCommand

from Gadget3.image import find_images
from Gadget3.models import Product, ProductImage


class Command(BaseCommand):
    help = 'Fetch pictures from the internet for ALL products in one go'

    def add_arguments(self, parser):
        parser.add_argument('--all', action='store_true',
                            help='also replace products that already have a picture')

    def handle(self, *args, **opts):
        done = 0
        for p in Product.objects.all():
            has_real = p.image or (p.image_url and 'placehold.co' not in p.image_url)
            if has_real and not opts['all']:
                continue
            urls = find_images(p)
            if not urls:
                self.stdout.write(f'no picture found: {p.name}')
                continue
            p.image_url = urls[0]
            p.save()
            p.images.all().delete()
            for u in urls[1:]:
                ProductImage.objects.create(product=p, url=u)
            done += 1
            self.stdout.write(f'ok: {p.name}')
            time.sleep(0.5)
        self.stdout.write(self.style.SUCCESS(f'Pictures added for {done} products.'))