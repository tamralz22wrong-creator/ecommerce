from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField('الاسم', max_length=100, unique=True)
    slug = models.SlugField('المعرّف', max_length=120, unique=True, allow_unicode=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'قسم'
        verbose_name_plural = 'الأقسام'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return f"{reverse('products:home')}?category={self.slug}"


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        verbose_name='القسم',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
    )
    name = models.CharField('الاسم', max_length=200)
    description = models.TextField('الوصف', blank=True)
    price = models.DecimalField('السعر', max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField('الكمية المتاحة', default=0)
    image = models.ImageField('الصورة', upload_to='products_images/', null=True, blank=True)
    is_active = models.BooleanField('معروض في المتجر', default=True)
    created_at = models.DateTimeField('تاريخ الإضافة', auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'منتج'
        verbose_name_plural = 'المنتجات'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('products:detail', args=[self.pk])

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def initial(self):
        """First letter of the name, used by the placeholder tile when there is no image."""
        return self.name.strip()[:1] if self.name else '؟'
