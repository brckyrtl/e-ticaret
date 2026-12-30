from django.core.management.base import BaseCommand

from magaza.models import Urun

URUNLER = [
    ("Kupa", "Seramik, 300 ml", "120.00", 25),
    ("Defter", "A5, çizgili", "65.50", 40),
    ("Sırt çantası", "20 litre", "749.90", 10),
    ("Kulaklık", "Kablolu", "299.00", 15),
]


class Command(BaseCommand):
    help = "Deneme için örnek ürünler ekler."

    def handle(self, *args, **options):
        for ad, aciklama, fiyat, stok in URUNLER:
            Urun.objects.get_or_create(ad=ad, defaults={
                "aciklama": aciklama, "fiyat": fiyat, "stok": stok})
        self.stdout.write("Örnek ürünler hazır.")
