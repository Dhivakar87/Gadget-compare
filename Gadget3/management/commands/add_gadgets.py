from django.core.management.base import BaseCommand

from Gadget3 import seed
from Gadget3.models import Product


class Command(BaseCommand):
    help = 'Add 100+ gadgets with different prices in every store'

    def add_arguments(self, parser):
        parser.add_argument('--skip-reprice', action='store_true',
                            help='do not change the prices of the old products')

    def handle(self, *args, **opts):
        if not Product.objects.exists():
            seed.load_data()
        seed.fix_ram()
        added = seed.load_more()
        self.stdout.write(self.style.SUCCESS(f'{added} new products added.'))
        if not opts['skip_reprice']:
            seed.reprice_all(names=[d[1] for d in seed.DATA])
            self.stdout.write(self.style.SUCCESS('Old products re-priced per store.'))
        self.stdout.write(f'Total products now: {Product.objects.count()}')