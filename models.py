from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Urun(models.Model):
    ad = models.CharField(max_length=100)
    aciklama = models.TextField(blank=True)
    fiyat = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))])
    stok = models.PositiveIntegerField(default=0)
    aktif = models.BooleanField(default=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.ad


class Siparis(models.Model):
    class Durum(models.TextChoices):
        BEKLEMEDE = "beklemede", "Ödeme bekliyor"
        ODENDI = "odendi", "Ödendi"
        KARGODA = "kargoda", "Kargoda"
        TAMAMLANDI = "tamamlandi", "Tamamlandı"
        IPTAL = "iptal", "İptal"

    kullanici = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name="siparisler")
    durum = models.CharField(
        max_length=20, choices=Durum.choices, default=Durum.BEKLEMEDE)
    toplam = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    olusturma = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]


class SiparisKalemi(models.Model):
    siparis = models.ForeignKey(
        Siparis, on_delete=models.CASCADE, related_name="kalemler")
    urun = models.ForeignKey(Urun, on_delete=models.PROTECT)
    # Ad ve fiyat sipariş anındaki haliyle saklanır
    urun_adi = models.CharField(max_length=100)
    birim_fiyat = models.DecimalField(max_digits=10, decimal_places=2)
    adet = models.PositiveIntegerField()
