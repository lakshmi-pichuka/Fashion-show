from django.conf import settings
from django.db import models
from decimal import Decimal

class Product(models.Model):
    AUDIENCE_CHOICES = [("Women", "Women"), ("Men", "Men"), ("Kids", "Kids")]
    CATEGORY_CHOICES = [
        ("Dresses", "Dresses"), ("Tops", "Tops"), ("Ethnic", "Ethnic Wear"),
        ("Jeans", "Jeans"), ("Shirts", "Shirts"), ("Footwear", "Footwear"),
        ("Accessories", "Accessories"), ("Kids Wear", "Kids Wear"),
    ]
    name = models.CharField(max_length=180)
    audience = models.CharField(max_length=10, choices=AUDIENCE_CHOICES)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image_url = models.URLField(blank=True)
    sizes = models.CharField(max_length=100, blank=True, help_text="Example: XS, S, M, L, XL")
    stock = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "-created_at"]

    def __str__(self):
        return self.name

class Order(models.Model):
    STATUS_CHOICES = [("Placed", "Placed"), ("Processing", "Processing"), ("Shipped", "Shipped"), ("Delivered", "Delivered")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=12)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Placed")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.pk} - {self.user}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def line_total(self):
        return self.quantity * self.unit_price
