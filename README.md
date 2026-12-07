# إياد ستور — E-commerce store (Django + DRF)

> **In English:** an Arabic-first (RTL) e-commerce store built with Django and Django REST Framework. Product catalogue with search, filter and sorting, a guest or signed-in cart, checkout that turns the cart into an order and cuts stock, and a small JSON API for the same flows. 93 automated tests pass. A static demo of the front end is live at <https://tamralz22wrong-creator.github.io/ecommerce-demo/> (orders there are not real).

An Arabic-first (RTL) online store built with Django and Django REST Framework:
product catalogue with search, filter and sorting, a guest or signed-in cart,
checkout that turns the cart into an order and cuts stock, and a small JSON API
that powers the same flows.

![واجهة المتجر على الكمبيوتر](docs/screenshots/home-desktop.png)

> **نسخة عرض سريعة:** <https://tamralz22wrong-creator.github.io/ecommerce-demo/> —
> نفس المتجر كصفحات ثابتة (HTML/CSS/JS) من غير سيرفر، عشان تشوف الشكل من غير تشغيل Django.
> الطلبات هناك تجريبية ومش حقيقية. الكود في ريبو `ecommerce-demo`، والريبو ده هو الأصل.

## المميزات

- **واجهة عربية RTL** كاملة: صفحة منتجات مع بحث وفلترة بالأقسام وترتيب بالسعر، صفحة تفاصيل لكل منتج، سلة، وصفحة إتمام طلب.
- **سلة تعمل للزائر وللمستخدم المسجل**: سلة الزائر مربوطة بالجلسة، وبتنضم لسلة الحساب أول ما يسجّل الدخول.
- **إتمام الطلب** بياخد صورة من سعر المنتج واسمه وقت الشراء، بينقص المخزون، وبيفرّغ السلة، وبيولّد رقم طلب للمتابعة.
- **حسابات**: تسجيل، دخول، خروج، وصفحة "حسابي" فيها آخر الطلبات.
- **لوحة تحكم** لإدارة الأقسام والمنتجات والطلبات (Django admin).
- **API** بـ DRF: منتجات، سلة، طلبات.
- **93 اختبار آلي** تغطي المتجر والسلة والطلبات والحسابات والـ API.

## Quick start

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_demo        # بيانات تجريبية (اختياري)
python manage.py createsuperuser  # حساب لوحة التحكم
python manage.py runserver
```

افتح <http://127.0.0.1:8000/> للمتجر، و<http://127.0.0.1:8000/admin/> للوحة التحكم.

## التشغيل على Windows

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## الاختبارات

كل الاختبارات بتشتغل بأمر واحد:

```bash
python manage.py test
```

النتيجة المتوقعة:

```
Ran 93 tests
OK
```

## مسارات الـ API

| Method | المسار | الوظيفة |
| --- | --- | --- |
| GET | `/api/products/` | قائمة المنتجات، وتقبل `q` للبحث و`category` للفلترة و`sort` للترتيب (`price_asc`, `price_desc`, `newest`) |
| GET | `/api/products/<id>/` | تفاصيل منتج |
| GET | `/api/cart/` | السلة الحالية (جلسة أو مستخدم) |
| POST | `/api/cart/items/` | إضافة منتج: `{"product": 1, "quantity": 2}` |
| PATCH | `/api/cart/items/<id>/` | تعديل الكمية: `{"quantity": 3}` |
| DELETE | `/api/cart/items/<id>/` | حذف عنصر |
| POST | `/api/cart/clear/` | تفريغ السلة |
| POST | `/api/orders/checkout/` | تحويل السلة لطلب: `{"customer_name", "phone", "address", "notes"}` |
| GET | `/api/orders/` | طلبات المستخدم المسجل |

## هيكل المشروع

```
config/        إعدادات المشروع والروابط
products/      الأقسام والمنتجات + صفحات المتجر + API المنتجات
cart/          السلة (زائر أو مستخدم) + API السلة
orders/        الطلبات وإتمام الشراء + API الطلبات
users/         التسجيل والدخول وصفحة الحساب
templates/     قوالب الصفحات (عربي RTL)
static/        التصميم (CSS) والجافاسكريبت
```

## إعدادات البيئة

| المتغير | الافتراضي | الوظيفة |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | مفتاح تطوير | مفتاح Django — لازم تغيّره قبل النشر |
| `DJANGO_DEBUG` | `1` | `0` في الإنتاج |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | الدومينات المسموح بها، مفصولة بفاصلة |
| `STORE_NAME` | `إياد ستور` | اسم المتجر في الهيدر وعنوان الصفحات |

## ملاحظات

- قاعدة البيانات SQLite للتطوير؛ أي قاعدة بيانات يدعمها Django تشتغل بتغيير `DATABASES`.
- رفع صور المنتجات بيتم من لوحة التحكم، والملفات بتتحفظ في `media/`.
- الدفع حالياً "عند الاستلام"؛ بوابات الدفع (Paymob/Fawry) لسه مش موصولة.
- صور المنتجات التجريبية في `static/seed_images/` من Pexels (رخصة Pexels) — المصادر والترخيص في [CREDITS.md](CREDITS.md). `python manage.py seed_demo` بينسخها لـ `media/` وبيربطها بالمنتجات.
