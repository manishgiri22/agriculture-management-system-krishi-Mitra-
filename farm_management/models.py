from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Farm(models.Model):
    """Farm model representing a farmer's farm."""
    
    SOIL_TYPE_CHOICES = [
        ('clay', 'Clay'),
        ('sandy', 'Sandy'),
        ('loamy', 'Loamy'),
        ('silt', 'Silt'),
        ('peat', 'Peat'),
        ('chalky', 'Chalky'),
    ]
    
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='farms')
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=300)
    area = models.DecimalField(max_digits=10, decimal_places=2, help_text="Area in acres")
    soil_type = models.CharField(max_length=20, choices=SOIL_TYPE_CHOICES)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.farmer.username}"
    
    def get_total_crops(self):
        """Get total number of crops in this farm."""
        return self.crops.count()
    
    def get_active_crops(self):
        """Get number of active crops."""
        return self.crops.filter(status__in=['planted', 'growing', 'flowering']).count()

