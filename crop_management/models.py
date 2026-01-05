from django.db import models
from django.utils import timezone
from datetime import timedelta
from farm_management.models import Farm


class Crop(models.Model):
    """Crop model representing crops grown on farms."""
    
    STATUS_CHOICES = [
        ('planned', 'Planned'),
        ('planted', 'Planted'),
        ('growing', 'Growing'),
        ('flowering', 'Flowering'),
        ('harvesting', 'Harvesting'),
        ('harvested', 'Harvested'),
        ('sold', 'Sold'),
    ]
    
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='crops')
    name = models.CharField(max_length=200)
    variety = models.CharField(max_length=100, blank=True)
    area = models.DecimalField(max_digits=10, decimal_places=2, help_text="Area in acres")
    planting_date = models.DateField()
    expected_harvest_date = models.DateField()
    actual_harvest_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    expected_yield = models.DecimalField(max_digits=10, decimal_places=2, help_text="Expected yield in kg", null=True, blank=True)
    actual_yield = models.DecimalField(max_digits=10, decimal_places=2, help_text="Actual yield in kg", null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-planting_date']
    
    def __str__(self):
        return f"{self.name} - {self.farm.name}"
    
    def days_until_harvest(self):
        """Calculate days until expected harvest."""
        if self.status in ['harvested', 'sold']:
            return 0
        delta = self.expected_harvest_date - timezone.now().date()
        return max(0, delta.days)
    
    def is_harvest_ready(self):
        """Check if crop is ready for harvest."""
        return self.days_until_harvest() <= 7 and self.status not in ['harvested', 'sold']
    
    def get_total_expenses(self):
        """Get total expenses for this crop."""
        return self.expenses.aggregate(total=models.Sum('amount'))['total'] or 0
    
    def get_total_sales(self):
        """Get total sales for this crop."""
        return self.sales.aggregate(total=models.Sum('amount'))['total'] or 0
    
    def get_profit(self):
        """Calculate profit for this crop."""
        return self.get_total_sales() - self.get_total_expenses()

