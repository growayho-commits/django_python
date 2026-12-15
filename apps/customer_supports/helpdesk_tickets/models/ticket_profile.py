from django.db import models
from django.conf import settings

class HelpdeskTicket(models.Model):
    PRIORITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]
    
    DEPARTMENT_CHOICES = [
        ('SUPPORT', 'Customer Support'),
        ('FINANCE', 'Finance & Accounts / ERP'),
        ('LOGISTICS', 'Logistics & Shipments'),
        ('CATALOGS', 'Catalogs & Inventory'),
        ('SELLERS', 'Sellers Operations'),
        ('MERCHANTS', 'Merchants & B2B'),
        ('EXECUTIVES', 'Field Executives'),
        ('PRO_NETWORK', 'Professional Network'),
        ('SUPERUSER', 'Superuser / Command'),
    ]

    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved'),
        ('Closed', 'Closed'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    subject = models.CharField(max_length=255)
    description = models.TextField()
    department = models.CharField(max_length=24, choices=DEPARTMENT_CHOICES, default='SUPPORT')
    shift_note = models.CharField(max_length=255, blank=True, default='')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='Medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Open')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.subject