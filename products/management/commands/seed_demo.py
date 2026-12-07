"""Create a handful of demo categories and products so the store is not empty.

    python manage.py seed_demo

Each product gets a real photo from `static/seed_images/`, copied into MEDIA_ROOT
the first time the product is created. See CREDITS.md for the photo sources and
licence (Pexels License).
"""

from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from products.models import Category, Product

CATEGORIES = ['إلكترونيات', 'ملابس', 'المنزل والمطبخ', 'رياضة']

SEED_IMAGES = Path(settings.BASE_DIR) / 'static' / 'seed_images'

PRODUCTS = [
    ('سماعة بلوتوث لاسلكية', 'إلكترونيات', '349.00', 14,
     'سماعة لاسلكية بعلبة شحن، تعمل حتى 24 ساعة متواصلة وصوت نقي للمكالمات.', 'earbuds.jpg'),
    ('شاحن سريع 25 واط', 'إلكترونيات', '189.00', 30,
     'شاحن USB-C سريع مع كابل 1 متر، متوافق مع معظم الهواتف الحديثة.', 'charger.jpg'),
    ('باور بانك 10000 مللي أمبير', 'إلكترونيات', '425.00', 9,
     'بطارية متنقلة بمنفذين، تشحن الهاتف مرتين كاملتين.', 'powerbank.jpg'),
    ('تيشيرت قطن أوفر سايز', 'ملابس', '249.00', 25,
     'قطن 100%، مقاسات من M إلى XXL، متوفر بثلاثة ألوان.', 'tshirt.jpg'),
    ('بنطلون جينز كلاسيك', 'ملابس', '549.00', 12,
     'جينز مستقيم بخصر مريح، خامة ثقيلة تدوم مع الاستخدام اليومي.', 'jeans.jpg'),
    ('جاكيت خفيف للموسم', 'ملابس', '699.00', 0,
     'جاكيت خفيف مقاوم للرياح، مناسب للصبح والمساء.', 'jacket.jpg'),
    ('طقم أكواب زجاج 6 قطع', 'المنزل والمطبخ', '159.00', 20,
     'أكواب زجاج مقاوم للحرارة، مناسبة للشاي والقهوة والعصائر.', 'glasses.jpg'),
    ('مقلاة غير لاصقة 26 سم', 'المنزل والمطبخ', '389.00', 8,
     'قاعدة سميكة وتوزيع حرارة متساوٍ، تصلح لكل أنواع البوتاجاز.', 'pan.jpg'),
    ('سجادة يوجا مانعة للانزلاق', 'رياضة', '299.00', 15,
     'سماكة 6 مم، سطح مانع للانزلاق وحزام حمل.', 'yogamat.jpg'),
    ('دمبل قابل للتعديل 10 كجم', 'رياضة', '459.00', 6,
     'أوزان قابلة للتعديل من 2 إلى 10 كجم للتمرين في المنزل.', 'dumbbell.jpg'),
]


class Command(BaseCommand):
    help = 'ينشئ أقسام ومنتجات تجريبية لـ إياد ستور'

    def handle(self, *args, **options):
        created_categories = {}
        for name in CATEGORIES:
            category, _ = Category.objects.get_or_create(
                slug=slugify(name, allow_unicode=True), defaults={'name': name}
            )
            created_categories[name] = category

        created = 0
        images = 0
        for name, category_name, price, stock, description, image_name in PRODUCTS:
            product, was_created = Product.objects.get_or_create(
                name=name,
                defaults={
                    'category': created_categories[category_name],
                    'price': Decimal(price),
                    'stock': stock,
                    'description': description,
                },
            )
            created += int(was_created)
            if image_name and not product.image:
                source = SEED_IMAGES / image_name
                if source.exists():
                    with source.open('rb') as handle:
                        product.image.save(image_name, File(handle), save=True)
                    images += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'تم إنشاء {created} منتج جديد و{len(created_categories)} قسم، '
                f'وإضافة {images} صورة.'
            )
        )
