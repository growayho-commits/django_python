from django.db import models

class ShipmentProfile(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('dispatched', 'Dispatched'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    order_id = models.CharField(max_length=100, unique=True)
    partner = models.ForeignKey('logistics_partners.LogisticsPartnerProfile', on_delete=models.SET_NULL, null=True, related_name='shipments')
    tracking_number = models.CharField(max_length=100, unique=True, blank=True, null=True)
    shipping_mode = models.CharField(max_length=20, choices=[('NIMBUSPOST', 'NimbusPost (Auto)'), ('MANUAL', 'Manual / Local Courier')], default='MANUAL')
    courier_name = models.CharField(max_length=120, blank=True, default='')
    tracking_url = models.URLField(blank=True, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    shipped_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Shipment for Order #{self.order_id} - {self.status}"