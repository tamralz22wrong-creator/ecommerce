"""Create a handful of demo categories and products so the store is not empty.

    python manage.py seed_demo
"""

from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from products.models import Category, Product

CATEGORIES = ['إلكترونيات', 'ملابس', 'المنزل والمطبخ', 'رياضة']

PRODUCTS = [
    ('سماعة بلوتوث لاسلكية', 'إلكترونيات', '349.00', 14,
     'سماعة لاسلكية بعلبة شحن، تعمل حتى 24 ساعة متواصلة وصوت نقي للمكالمات.'),
    ('شاحن سريع 25 واط', 'إلكترونيات', '189.00', 30,
     'شاحن USB-C سريع مع كابل 1 متر، متوافق مع معظم الهواتف الحديثة.'),
    ('باور بانك 10000 مللي أمبير', 'إلكترونيات', '425.00', 9,
     'بطارية متنقلة بمنفذين، تشحن الهاتف مرتين كاملتين.'),
    ('تيشيرت قطن أوفر سايز', 'ملابس', '249.00', 25,
     'قطن 100%، مقاسات من M إلى XXL، متوفر بثلاثة ألوان.'),
    ('بنطلون جينز كلاسيك', 'ملابس', '549.00', 12,
     'جينز مستقيم بخصر مريح، خامة ثقيلة تدوم مع الاستخدام اليومي.'),
    ('جاكيت خفيف للموسم', 'ملابس', '699.00', 0,
     'جاكيت خفيف مقاوم للرياح، مناسب للصبح والمساء.'),
    ('طقم أكواب زجاج 6 قطع', 'المنزل والمطبخ', '159.00', 20,
     'أكواب زجاج مقاوم للحرارة، مناسبة للشاي والقهوة والعصائر.'),
    ('مقلاة غير لاصقة 26 سم', 'المنزل والمطبخ', '389.00', 8,
     'قاعدة سميكة وتوزيع حرارة متساوٍ، تصلح لكل أنواع البوتاجاز.'),
    ('سجادة يوجا مانعة للانزلاق', 'رياضة', '299.00', 15,
     'سماكة 6 مم، سطح مانع للانزلاق وحزام حمل.'),
    ('دمبل قابل للتعديل 10 كجم', 'رياضة', '459.00', 6,
     'أوزان قابلة للتعديل من 2 إلى 10 كجم للتمرين في المنزل.'),
]


class Command(BaseCommand):
    help = 'ينشئ أقسام ومنتجات تجريبية للمتجر'

    def handle(self, *args, **options):
        created_categories = {}
        for name in CATEGORIES:
            category, _ = Category.objects.get_or_create(
                slug=slugify(name, allow_unicode=True), defaults={'name': name}
            )
            created_categories[name] = category

        created = 0
        for name, category_name, price, stock, description in PRODUCTS:
            _, was_created = Product.objects.get_or_create(
                name=name,
                defaults={
                    'category': created_categories[category_name],
                    'price': Decimal(price),
                    'stock': stock,
                    'description': description,
                },
            )
            created += int(was_created)

        self.stdout.write(
            self.style.SUCCESS(
                f'تم إنشاء {created} منتج جديد و{len(created_categories)} قسم.'
            )
        )
