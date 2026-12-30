from django.urls import path

from . import views

urlpatterns = [
    path("kayit/", views.Kayit.as_view()),
    path("giris/", views.Giris.as_view()),
    path("cikis/", views.Cikis.as_view()),
    path("urunler/", views.Urunler.as_view()),
    path("siparisler/", views.Siparisler.as_view()),
    path("siparisler/<int:pk>/ode/", views.Odeme.as_view()),
    path("yonetim/urunler/", views.YonetimUrunler.as_view()),
    path("yonetim/urunler/<int:pk>/", views.YonetimUrun.as_view()),
    path("yonetim/siparisler/", views.YonetimSiparisler.as_view()),
    path("yonetim/siparisler/<int:pk>/", views.YonetimSiparis.as_view()),
]
