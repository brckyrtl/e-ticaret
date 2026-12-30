from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from . import services
from .models import Siparis, Urun
from .serializers import (KayitSerializer, SiparisGirdi, SiparisSerializer,
                          UrunSerializer)

SIPARISLER = Siparis.objects.select_related(
    "kullanici").prefetch_related("kalemler")


def oturum_yaniti(kullanici, kod=200):
    token, _ = Token.objects.get_or_create(user=kullanici)
    return Response({"token": token.key, "ad": kullanici.username,
                     "yonetici": kullanici.is_staff}, status=kod)


class Acik(APIView):
    """Giriş gerektirmeyen, deneme sınırı olan görünüm."""
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "giris"


class Kayit(Acik):
    def post(self, request):
        veri = KayitSerializer(data=request.data)
        veri.is_valid(raise_exception=True)
        return oturum_yaniti(veri.save(), status.HTTP_201_CREATED)


class Giris(Acik):
    def post(self, request):
        kullanici = authenticate(
            username=str(request.data.get("username", "")),
            password=str(request.data.get("password", "")))
        if kullanici is None:
            return Response(
                {"detail": "Kullanıcı adı veya şifre hatalı."}, status=400)
        return oturum_yaniti(kullanici)


class Cikis(APIView):
    def post(self, request):
        request.auth.delete()
        return Response(status=204)


class Urunler(generics.ListAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    queryset = Urun.objects.filter(aktif=True)
    serializer_class = UrunSerializer


class Siparisler(generics.ListAPIView):
    serializer_class = SiparisSerializer

    def get_queryset(self):
        # Kullanıcı yalnızca kendi siparişlerini görür
        return SIPARISLER.filter(kullanici=self.request.user)

    def post(self, request):
        veri = SiparisGirdi(data=request.data)
        veri.is_valid(raise_exception=True)
        siparis = services.siparis_olustur(
            request.user, veri.validated_data["kalemler"])
        return Response(SiparisSerializer(siparis).data, status=201)


class Odeme(APIView):
    """Taklit ödeme: kart bilgisi istenmez, para çekilmez."""

    def post(self, request, pk):
        get_object_or_404(Siparis, pk=pk, kullanici=request.user)
        sonuc = request.data.get("sonuc")
        if sonuc not in ("basarili", "reddedildi"):
            return Response({"detail": "Geçersiz sonuç."}, status=400)
        siparis = services.odeme_yap(pk, sonuc == "basarili")
        return Response(SiparisSerializer(siparis).data)


class YonetimUrunler(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Urun.objects.all()
    serializer_class = UrunSerializer


class YonetimUrun(generics.UpdateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Urun.objects.all()
    serializer_class = UrunSerializer
    http_method_names = ["patch"]


class YonetimSiparisler(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = SIPARISLER.all()
    serializer_class = SiparisSerializer


class YonetimSiparis(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        get_object_or_404(Siparis, pk=pk)
        siparis = services.durum_degistir(pk, request.data.get("durum"))
        return Response(SiparisSerializer(siparis).data)
