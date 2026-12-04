from django.db import models
from django.conf import settings
from products.models import Product
import uuid
from django.core.validators import MinValueValidator
from decimal import Decimal
# Create your models here.

class Order(models.Model):

    class PaymentMethod(models.TextChoices):
        COD = 'cod', 'Cash on Delivery'
        ONLINE = 'online', 'Online Payment'

    class StatusChoices(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        CANCELLED = 'cancelled', 'Cancelled'
        SHIPPED = 'shipped', 'Shipped'
        OUT_FOR_DELIVERY = 'out_for_delivery', 'Out For Delivery'
        DELIVERED = 'delivered', 'Delivered'
        
    order_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                             related_name='orders')
    status = models.CharField(max_length=20, choices=StatusChoices.choices,
                              default=StatusChoices.PENDING, db_index=True)
    total = models.DecimalField(max_digits=12, decimal_places=2,
                                validators=[MinValueValidator(Decimal('0.00'))],
                                default=Decimal('0.00'))
    shipping_address = models.TextField(max_length=500)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices,
                                      default=PaymentMethod.COD)
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at'])
            ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total__gte=0),
                name='order_total_gte_0'
            ),

        ]

    def __str__(self):
            return f'Order {self.order_id} by {self.user.email} {self.get_status_display()}'

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    price = models.DecimalField(max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(Decimal('0.00'))])
    quantity = models.PositiveSmallIntegerField(
               validators=[MinValueValidator(1)])

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['order', 'product'],
                                    name='unique_product_per_order'),
            models.CheckConstraint(condition=models.Q(quantity__gte=1),
                                   name='orderitem_quantity_gte_1')
        ]

    @property
    def item_subtotal(self):
        return self.price * self.quantity

class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL,
                                on_delete=models.CASCADE,
                                related_name='cart')

    def __str__(self):
        return f"{self.user.email}'s cart"
    
class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['cart', 'product'],
                name='unique_product_per_cart'),
            models.CheckConstraint(condition=models.Q(quantity__gte=1),
                                   name='cartitem_quantity_gte_1')
        ]

    def __str__(self):
        return f"{self.cart.user.email}'s cart item"
