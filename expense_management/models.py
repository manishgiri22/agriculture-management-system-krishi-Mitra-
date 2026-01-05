from django.db import models
from django.contrib.auth import get_user_model
from crop_management.models import Crop

User = get_user_model()


class Expense(models.Model):
    """Expense model for tracking farm expenses."""
    
    CATEGORY_CHOICES = [
        ('seeds', 'Seeds'),
        ('fertilizer', 'Fertilizer'),
        ('pesticides', 'Pesticides'),
        ('labor', 'Labor'),
        ('irrigation', 'Irrigation'),
        ('equipment', 'Equipment'),
        ('transport', 'Transport'),
        ('other', 'Other'),
    ]
    
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expenses')
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='expenses', null=True, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.CharField(max_length=300)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()
    receipt = models.ImageField(upload_to='expenses/', blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.description} - ₹{self.amount}"

