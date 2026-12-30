from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework.test import APITestCase

from .models import Urun


class MagazaTesti(APITestCase):
    def setUp(self):
        cache.clear()
        self.ayse = User.objects.create_user("ayse", password="x")
        self.ali = User.objects.create_user("ali", password="x")
        self.yonetici = User.objects.create_user(
            "patron", password="x", is_staff=True)
        self.urun = Urun.objects.create(ad="Kupa", fiyat="100.00", stok=5)

    def siparis_ver(self, adet=2):
        self.client.force_authenticate(self.ayse)
        return self.client.post(
            "/api/siparisler/",
            {"kalemler": [{"urun": self.urun.id, "adet": adet,
                           "fiyat": "1.00"}]},
            format="json")

    def ode(self, no, sonuc="basarili"):
        return self.client.post(
            f"/api/siparisler/{no}/ode/", {"sonuc": sonuc}, format="json")

    def stok(self):
        self.urun.refresh_from_db()
        return self.urun.stok

    def test_kayit_ve_giris(self):
        veri = {"username": "yeni", "password": "Uzun-Sifre-4821"}
        self.assertEqual(
            self.client.post("/api/kayit/", veri).status_code, 201)
        self.assertIn("token", self.client.post("/api/giris/", veri).data)

    def test_fiyat_sunucuda_hesaplanir(self):
        self.assertEqual(self.siparis_ver().data["toplam"], "200.00")

    def test_stoktan_fazla_siparis_reddedilir(self):
        self.assertEqual(self.siparis_ver(6).status_code, 400)
        self.assertEqual(self.ayse.siparisler.count(), 0)

    def test_odeme(self):
        no = self.siparis_ver().data["id"]
        self.assertEqual(self.ode(no, "reddedildi").status_code, 400)
        self.assertEqual(self.stok(), 5)
        self.assertEqual(self.ode(no).data["durum"], "odendi")
        self.assertEqual(self.stok(), 3)
        self.assertEqual(self.ode(no).status_code, 400)  # ikinci kez ödenmez
        self.assertEqual(self.stok(), 3)

    def test_baskasinin_siparisi(self):
        no = self.siparis_ver().data["id"]
        self.client.force_authenticate(self.ali)
        self.assertEqual(self.ode(no).status_code, 404)
        self.assertEqual(self.client.get("/api/siparisler/").data, [])

    def test_yonetim_yetkisi_ve_iptal(self):
        no = self.siparis_ver().data["id"]
        self.ode(no)
        adres = f"/api/yonetim/siparisler/{no}/"
        self.assertEqual(
            self.client.patch(adres, {"durum": "iptal"}).status_code, 403)
        self.client.force_authenticate(self.yonetici)
        self.assertEqual(
            self.client.patch(adres, {"durum": "iptal"}).status_code, 200)
        self.assertEqual(self.stok(), 5)
