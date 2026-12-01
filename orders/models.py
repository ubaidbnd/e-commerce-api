from django.db import models
from django.conf import settings
from products.models import Product
import uuid
from django.core.validators import MinValueValidator
# Create your models here.

class Order(models.Model):
    class StatusChoices(models.TextChoices):
        CONFIRMED = 'confirmed'
        CANCELLED = 'cancelled'
        SHIPPED = 'shipped'
        OUT_FOR_DELIVERY = 'out_for_delivery' 
        DELIVERED = 'delivered'
        
    order_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                             null=True, related_name='orders')
    status = models.CharField(max_length=20, choices=StatusChoices.choices,
                              default=StatusChoices.CONFIRMED)
    created_at = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=12, decimal_places=2,
                                validators=[MinValueValidator(0)], default=0)

    def __str__(self):
        owner = self.user.username if self.user else 'deleted user'
        return f'Order {self.order_id} by {owner}'

    class Meta:
        ordering = ['-created_at']

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    price = models.DecimalField(max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0)])
    quantity = models.PositiveSmallIntegerField(
               validators=[MinValueValidator(1)])

    @property
    def item_subtotal(self):
        return self.price * self.quantity

class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL,
                                on_delete=models.CASCADE,
                                related_name='cart')

    def __str__(self):
        return f"{self.user.username}'s cart"
    
class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['cart', 'product'],
                name='unique_product_per_cart')
        ]

    def __str__(self):
        return f"{self.cart.user.username}'s cart item"
