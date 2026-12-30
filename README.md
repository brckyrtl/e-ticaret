# Deneme Mağazası (E-ticaret)

React, Django REST Framework ve PostgreSQL ile hazırlanmış e-ticaret
uygulaması.

## Özellikler
- Kayıt, giriş ve çıkış
- Ürün listesi ve sepet
- Sipariş oluşturma ve sipariş geçmişi
- Taklit (test) ödeme: kart bilgisi istenmez
- Ödemede stok düşme, iptalde stoğu geri ekleme
- Yönetici paneli: ürün ve sipariş yönetimi

## Gereksinim
Python 3.12+, Node.js 22.12+. PostgreSQL için Docker (isteğe bağlı).

## Arka yüz (birinci terminal)
```
cd backend
python -m venv .venv
```
Sanal ortamı açın. Windows: `.venv\Scripts\activate`,
Mac/Linux: `source .venv/bin/activate`
```
pip install -r requirements.txt
python manage.py migrate
python manage.py ornek_urunler
python manage.py createsuperuser
python manage.py runserver
```
`createsuperuser` ile açtığınız hesap yönetici panelini görür.

## Arayüz (ikinci terminal)
```
cd frontend
npm install
npm run dev
```
Terminalde yazan adresi açın (genellikle http://localhost:5173).

## PostgreSQL kullanmak
Varsayılan veritabanı SQLite'tır. PostgreSQL için ana klasörde
`docker compose up -d` çalıştırın. Sonra arka yüz terminalinde
`migrate` komutundan önce şunu yazın:

- Windows PowerShell: `$env:POSTGRES_HOST="127.0.0.1"`
- Mac/Linux: `export POSTGRES_HOST=127.0.0.1`

## Test
```
cd backend
python manage.py test
```

> Not: Öğrenme ve yerel kullanım içindir. Gerçek satış için kullanmayın.
