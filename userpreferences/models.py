from django.db import models
from django.contrib.auth.models import User

class UserPreference(models.Model):
    user = models.OneToOneField(to=User, on_delete=models.CASCADE)
    currency = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return str(self.user) + 's' + 'preferences'
    


class UserPreference(models.Model):
    user = models.OneToOneField(to=User, on_delete=models.CASCADE)
    currency = models.CharField(max_length=255, blank=True, null=True)
    # Add this line:
    monthly_limit = models.DecimalField(max_digits=10, decimal_places=2, default=5000) 

    def __str__(self):
        return str(self.user) + 's' + 'preferences'