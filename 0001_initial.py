from decimal import Decimal

import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def kimlik():
    return ("id", models.BigAutoField(
        auto_created=True, primary_key=True, serialize=False,
        verbose_name="ID"))


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Urun",
            fields=[
                kimlik(),
                ("ad", models.CharField(max_length=100)),
                ("aciklama", models.TextField(blank=True)),
                ("fiyat", models.DecimalField(
                    decimal_places=2, max_digits=10,
                    validators=[django.core.validators.MinValueValidator(
                        Decimal("0.01"))])),
                ("stok", models.PositiveIntegerField(default=0)),
                ("aktif", models.BooleanField(default=True)),
            ],
            options={"ordering": ["id"]},
        ),
        migrations.CreateModel(
            name="Siparis",
            fields=[
                kimlik(),
                ("durum", models.CharField(
                    choices=[
                        ("beklemede", "Ödeme bekliyor"),
                        ("odendi", "Ödendi"),
                        ("kargoda", "Kargoda"),
                        ("tamamlandi", "Tamamlandı"),
                        ("iptal", "İptal"),
                    ],
                    default="beklemede", max_length=20)),
                ("toplam", models.DecimalField(
                    decimal_places=2, default=0, max_digits=12)),
                ("olusturma", models.DateTimeField(auto_now_add=True)),
                ("kullanici", models.ForeignKey(
                    on_delete=django.db.models.deletion.PROTECT,
                    related_name="siparisler",
                    to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-id"]},
        ),
        migrations.CreateModel(
            name="SiparisKalemi",
            fields=[
                kimlik(),
                ("urun_adi", models.CharField(max_length=100)),
                ("birim_fiyat", models.DecimalField(
                    decimal_places=2, max_digits=10)),
                ("adet", models.PositiveIntegerField()),
                ("siparis", models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="kalemler", to="magaza.siparis")),
                ("urun", models.ForeignKey(
                    on_delete=django.db.models.deletion.PROTECT,
                    to="magaza.urun")),
            ],
        ),
    ]
