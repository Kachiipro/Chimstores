from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
         return f"{self.name}"

class Goods(models.Model):
    name = models.CharField(max_length=200, unique=True)
    generic_name = models.CharField(max_length=200, default= "unamed")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, related_name='goods', null=True, blank = True)
    quantity = models.PositiveIntegerField(default=0)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    pkt_price = models.DecimalField(max_digits=10, decimal_places=2)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2)
    expiry_date = models.DateField(null=True, blank=True)  
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def save(self, *args, **kwargs):
        if self.name:  
            # Capitalize only the first letter, keep the rest as is
            self.name = self.name.capitalize()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name}"
