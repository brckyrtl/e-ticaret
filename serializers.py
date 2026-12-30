from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Siparis, SiparisKalemi, Urun
from .services import GECISLER


class KayitSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "password"]

    def validate(self, veri):
        validate_password(veri["password"], User(username=veri["username"]))
        return veri

    def create(self, veri):
        return User.objects.create_user(**veri)


class UrunSerializer(serializers.ModelSerializer):
    class Meta:
        model = Urun
        fields = ["id", "ad", "aciklama", "fiyat", "stok", "aktif"]


class KalemSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiparisKalemi
        fields = ["urun_adi", "birim_fiyat", "adet"]


class KalemGirdi(serializers.Serializer):
    urun = serializers.PrimaryKeyRelatedField(
        queryset=Urun.objects.filter(aktif=True))
    adet = serializers.IntegerField(min_value=1, max_value=100)


class SiparisGirdi(serializers.Serializer):
    kalemler = KalemGirdi(many=True, allow_empty=False, max_length=50)

    def validate_kalemler(self, kalemler):
        idler = [k["urun"].id for k in kalemler]
        if len(idler) != len(set(idler)):
            raise serializers.ValidationError("Aynı ürün iki kez eklenemez.")
        return kalemler


class SiparisSerializer(serializers.ModelSerializer):
    kalemler = KalemSerializer(many=True, read_only=True)
    musteri = serializers.CharField(
        source="kullanici.username", read_only=True)
    durum_adi = serializers.CharField(
        source="get_durum_display", read_only=True)
    sonraki_durumlar = serializers.SerializerMethodField()

    class Meta:
        model = Siparis
        fields = ["id", "musteri", "durum", "durum_adi", "toplam",
                  "olusturma", "kalemler", "sonraki_durumlar"]

    def get_sonraki_durumlar(self, siparis):
        return [{"deger": d.value, "ad": d.label}
                for d in GECISLER.get(siparis.durum, [])]
