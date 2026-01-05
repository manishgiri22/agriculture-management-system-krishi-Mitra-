from django.db import models
from django.contrib.auth import get_user_model
from crop_management.models import Crop

User = get_user_model()


class Sale(models.Model):
    """Sale model for tracking farm sales."""
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('partial', 'Partial'),
        ('paid', 'Paid'),
    ]
    
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sales')
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='sales', null=True, blank=True)
    buyer_name = models.CharField(max_length=200)
    buyer_phone = models.CharField(max_length=15, blank=True)
    buyer_email = models.EmailField(blank=True)
    product_name = models.CharField(max_length=200)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, help_text="Quantity in kg")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    sale_date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-sale_date']
    
    def __str__(self):
        return f"{self.product_name} - ₹{self.amount}"
    
    def get_remaining_amount(self):
        """Calculate remaining payment amount."""
        return self.amount - self.paid_amount
    
    def save(self, *args, **kwargs):
        """Auto-calculate amount if not provided."""
        if not self.amount:
            self.amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)

