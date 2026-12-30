"""İş kuralları: sipariş, ödeme ve durum değişikliği."""
from django.db import transaction
from rest_framework.exceptions import ValidationError

from .models import Siparis, SiparisKalemi, Urun

Durum = Siparis.Durum

# Yöneticinin yapabileceği durum geçişleri
GECISLER = {
    Durum.BEKLEMEDE: [Durum.IPTAL],
    Durum.ODENDI: [Durum.KARGODA, Durum.IPTAL],
    Durum.KARGODA: [Durum.TAMAMLANDI],
}


@transaction.atomic
def siparis_olustur(kullanici, kalemler):
    siparis = Siparis.objects.create(kullanici=kullanici)
    toplam = 0
    for kalem in kalemler:
        urun, adet = kalem["urun"], kalem["adet"]
        if adet > urun.stok:
            raise ValidationError(f"{urun.ad} için yeterli stok yok.")
        # Fiyat istemciden değil veritabanından alınır
        SiparisKalemi.objects.create(
            siparis=siparis, urun=urun, urun_adi=urun.ad,
            birim_fiyat=urun.fiyat, adet=adet)
        toplam += urun.fiyat * adet
    siparis.toplam = toplam
    siparis.save()
    return siparis


def _stok_degistir(siparis, yon):
    """yon=-1 stoktan düşer, yon=1 stoğa geri ekler."""
    for kalem in siparis.kalemler.order_by("urun_id"):
        # Satırı kilitle: aynı stok iki kez satılmasın
        urun = Urun.objects.select_for_update().get(pk=kalem.urun_id)
        if yon < 0 and (not urun.aktif or urun.stok < kalem.adet):
            raise ValidationError(f"{urun.ad} şu an satın alınamıyor.")
        urun.stok += yon * kalem.adet
        urun.save(update_fields=["stok"])


@transaction.atomic
def odeme_yap(siparis_id, basarili):
    siparis = Siparis.objects.select_for_update().get(pk=siparis_id)
    if siparis.durum != Durum.BEKLEMEDE:
        raise ValidationError("Bu sipariş ödeme beklemiyor.")
    if not basarili:
        raise ValidationError("Test ödemesi reddedildi.")
    _stok_degistir(siparis, -1)
    siparis.durum = Durum.ODENDI
    siparis.save(update_fields=["durum"])
    return siparis


@transaction.atomic
def durum_degistir(siparis_id, yeni):
    siparis = Siparis.objects.select_for_update().get(pk=siparis_id)
    if yeni not in GECISLER.get(siparis.durum, []):
        raise ValidationError("Bu durum değişikliği yapılamaz.")
    if siparis.durum == Durum.ODENDI and yeni == Durum.IPTAL:
        _stok_degistir(siparis, 1)
    siparis.durum = yeni
    siparis.save(update_fields=["durum"])
    return siparis
