from django.db import models


class Brand(models.Model):
    name = models.CharField(max_length=100, verbose_name="Назва бренду")

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Назва категорії")

    def __str__(self):
        return self.name


class Sneaker(models.Model):
    title = models.CharField(max_length=200, verbose_name="Назва")
    slug = models.SlugField(unique=True, verbose_name="URL-слаг")
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, verbose_name="Бренд")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Категорія")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Ціна")
    image = models.ImageField(upload_to='sneakers/', blank=True, null=True, verbose_name="Зображення")
    description = models.TextField(blank=True, verbose_name="Опис")

    def __str__(self):
        return self.title


class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Очікує оплати'),
        ('paid_pending_approval', 'Оплачено (очікує підтвердження адміна)'),
        ('paid', 'Оплачено і підтверджено'),
        ('cancelled', 'Скасовано'),
    )

    first_name = models.CharField(max_length=50, verbose_name="Ім'я")
    last_name = models.CharField(max_length=50, verbose_name="Прізвище")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    address = models.CharField(max_length=250, verbose_name="Адреса / Нова Пошта")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата створення")
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending', verbose_name="Статус оплати")
    paid = models.BooleanField(default=False, verbose_name="Підтверджено адміном")

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'

    def __str__(self):
        return f"Order #{self.id} — {self.first_name} {self.last_name}"

    def get_total_cost(self):
        return sum(item.get_cost() for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    sneaker = models.ForeignKey(Sneaker, on_delete=models.CASCADE, verbose_name="Кросівки")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Ціна")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Кількість")
    size = models.CharField(max_length=10, default="42", verbose_name="Розмір")

    class Meta:
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'

    def __str__(self):
        return f"{self.sneaker.title} (Розмір: {self.size})"

    def get_cost(self):
        return self.price * self.quantity


