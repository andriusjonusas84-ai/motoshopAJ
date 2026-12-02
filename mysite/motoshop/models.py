from django.db import models
from django.contrib.auth.models import User, AbstractUser
from PIL import Image
from tinymce.models import HTMLField
from smart_selects.db_fields import ChainedForeignKey
import math
from django.utils.text import slugify
from django import forms
from django.views import generic


class CustomUser(AbstractUser):
    photo = models.ImageField(verbose_name='Nuotrauka',
                              upload_to='profile_pics',
                              null=True,
                              blank=True)

    favorites = models.ManyToManyField('Product', blank=True, related_name='favorited_by')

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.photo:
            img = Image.open(self.photo.path)
            min_side = min(img.width, img.height)
            left = (img.width - min_side) // 2
            top = (img.height - min_side) // 2
            right = left + min_side
            bottom = top + min_side
            img = img.crop((left, top, right, bottom))
            img = img.resize((300, 300), Image.LANCZOS)
            img.save(self.photo.path)

    class Meta:
        verbose_name = 'Vartotojas'
        verbose_name_plural = 'Vartotojai'


class ProductCategory(models.Model):
    title = models.CharField(verbose_name='Kategorija')

    class Meta:
        verbose_name = 'Kategorija'
        verbose_name_plural = 'Kategorijos'

    def __str__(self):
        return self.title


class Product(models.Model):
    title = models.CharField(verbose_name='Pavadinimas')
    code = models.CharField(verbose_name='Prekės kodas', max_length=10)
    product_category = models.ForeignKey(verbose_name='Prekės kategorija',
                                         to=ProductCategory,
                                         on_delete=models.CASCADE,
                                         null=True,
                                         blank=True)
    p_category = (
        ('1', 'Motociklai'),
        ('2', 'Atsarginės dalys'),
        ('3', 'Apranga'),
        ('4', 'Aksesuarai'),
    )
    category = models.CharField(verbose_name='Kategorija',
                                max_length=1,
                                choices=p_category)
    manufacturer = models.CharField(verbose_name='Gamintojas')
    sizes = (
        ('1', 'S'),
        ('2', 'M'),
        ('3', 'L'),
        ('4', 'XL'),
        ('5', 'XXL'),
    )
    size = models.CharField(verbose_name='Dydis',
                            max_length=1,
                            choices=sizes,
                            null=True,
                            blank=True)

    stock_quantity = models.PositiveIntegerField(verbose_name='Kiekis sandėlyje/pas tiekėją')
    stocked = models.BooleanField(verbose_name='Ar yra sandelyje?', default=True)
    definition = HTMLField(verbose_name='Aprašymas',
                           null=True,
                           blank=True)
    new_product = models.BooleanField(verbose_name='Ar prekė nauja', default=False)
    rrp = models.DecimalField(verbose_name='Rekom. mažmeninė kaina',
                              max_digits=8,
                              decimal_places=2)
    final_price = models.DecimalField(verbose_name='Pardavimo kaina',
                                      max_digits=8,
                                      decimal_places=2)
    cover = models.ImageField(verbose_name='Nuotrauka',
                              upload_to='product_covers',
                              null=True,
                              blank=True)

    class Meta:
        verbose_name = 'Prekė'
        verbose_name_plural = 'Prekės'

    def __str__(self):
        return self.title


class Order(models.Model):
    order_date = models.DateField(verbose_name='Užsakymo pateikimo data', auto_now_add=True)
    client = models.ForeignKey(verbose_name='Klientas',
                               to=CustomUser,
                               on_delete=models.DO_NOTHING,
                               db_constraint=False,
                               null=False,
                               blank=False,
                               related_name='orders')
    order_status = (
        ('1', 'Pateiktas'),
        ('2', 'Surenkamas'),
        ('3', 'Paruoštas'),
        ('4', 'Perduotas pristatymui'),
        ('5', 'Vėluoja'),
        ('6', 'Užbaigtas'),
        ('7', 'Atšauktas'),
    )
    status = models.CharField(verbose_name='Statusas',
                              max_length=1,
                              choices=order_status,
                              default='1')
    due_date = models.DateField(verbose_name='Užsakymo užbaigimo data')
    delivery_method = (
        ('1', 'Atsiėmimas parduotuvėje'),
        ('2', 'Pristatymas į namus'),
        ('3', 'Atsiėmimas paštomate'),
    )
    delivery = models.CharField(verbose_name='Pristatymo būdas',
                              max_length=1,
                              choices=delivery_method,
                              default='1')
    payment_method = (
        ('1', 'Elektroninė bankininkystė'),
        ('2', 'Apple/Google pay'),
        ('3', 'Grynieji arba banko kortelė'),
        ('4', 'Bankinis pavedimas'),
        ('5', 'Išsimokėtinai'),
    )
    payment = models.CharField(verbose_name='Apmokėjimo būdas',
                                max_length=1,
                                choices=payment_method,
                                default='1')

    class Meta:
        ordering = ['-pk']
        verbose_name = 'Užsakymas'
        verbose_name_plural = 'Užsakymai'

    def order_sum(self):
        return sum(line.order_line_sum() for line in self.ol.all())

    order_sum.short_description = 'Užsakymo suma'

    def product_quantity(self):
        return sum(line.quantity for line in self.ol.all())

    product_quantity.short_description = 'Prekių kiekis'

    def __str__(self):
        return f'{self.pk}'


class OrderLine(models.Model):
    order = models.ForeignKey(verbose_name='Užsakymas',
                              to=Order,
                              on_delete=models.DO_NOTHING,
                              db_constraint=False,
                              null=False,
                              blank=False,
                              related_name='ol')
    product_category = models.ForeignKey(verbose_name='Prekės kategorija',
                                         to=ProductCategory,
                                         on_delete=models.CASCADE,
                                         null=True,
                                         blank=True)
    product = ChainedForeignKey(verbose_name='Produktas',
                                to=Product,
                                chained_field="product_category",
                                chained_model_field="product_category",
                                show_all=False,
                                auto_choose=True,
                                sort=True,
                                on_delete=models.DO_NOTHING,
                                db_constraint=False,
                                null=False,
                                blank=False,
                                related_name='ol')

    price = models.DecimalField(verbose_name='Kaina',
                                max_digits=8,
                                decimal_places=2,
                                null=True,
                                blank=True)

    quantity = models.PositiveIntegerField(verbose_name='Kiekis')

    class Meta:
        verbose_name = 'Užsakymo eilutė'
        verbose_name_plural = 'Užsakymo eilutės'

    def order_line_sum(self):
        if self.quantity is None or self.price is None:
            return 0
        return self.quantity * self.price

    def save(self, *args, **kwargs):
        if self.price is None:
            self.price = self.product.final_price
        super().save(*args, **kwargs)

    order_line_sum.short_description = 'Prekės suma'

    def category_name(self):
        return self.product.get_category_display()

    def category_pk(self):
        return self.product_category.pk

    def __str__(self):
        return f'{self.product.title} - {self.quantity}'


class CartLine(models.Model):
    client = models.ForeignKey(verbose_name='Klientas',
                               to=CustomUser,
                               on_delete=models.CASCADE,
                               null=False,
                               blank=False,
                               related_name='cart_lines')
    product = models.ForeignKey(verbose_name='Produktas',
                                to=Product,
                                on_delete=models.CASCADE,
                                null=False,
                                blank=False,
                                related_name='cart_lines')

    quantity = models.PositiveIntegerField(verbose_name='Kiekis', default=1)

    class Meta:
        verbose_name = 'Krepšelio eilutė'
        verbose_name_plural = 'Krepšelio eilutės'
        unique_together = ('client', 'product')

    def cart_line_sum(self):
        return self.quantity * self.product.final_price

    cart_line_sum.short_description = 'Prekės suma'

    def __str__(self):
        return f'{self.product.title} - {self.quantity}'

class ProductReview(models.Model):
    product = models.ForeignKey(verbose_name='Produktas',
                                to="Product",
                                on_delete=models.CASCADE,
                                related_name='reviews')
    content = models.TextField(verbose_name='Komentaras')
    author = models.ForeignKey(verbose_name='Komentatorius',
                               to=CustomUser,
                               on_delete=models.CASCADE)
    created = models.DateTimeField(verbose_name='Komentaro data', auto_now_add=True)

    def __str__(self):
        return f"{self.content}"

    class Meta:
        ordering = ["-pk"]
        verbose_name = 'Komentaras'
        verbose_name_plural = 'Komentarai'
