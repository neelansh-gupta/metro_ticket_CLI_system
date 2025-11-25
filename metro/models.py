from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
import uuid
from datetime import timedelta


class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('passenger', 'Passenger'),
        ('admin', 'Admin'),
        ('scanner', 'Ticket Scanner'),
    )
    
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='passenger')
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    phone = models.CharField(max_length=15, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def add_balance(self, amount):
        from decimal import Decimal
        self.balance += Decimal(str(amount))
        self.save()
        return self.balance
    
    def deduct_balance(self, amount):
        from decimal import Decimal
        amount = Decimal(str(amount))
        if self.balance >= amount:
            self.balance -= amount
            self.save()
            return True
        return False


class MetroLine(models.Model):
    name = models.CharField(max_length=100, unique=True)
    color = models.CharField(max_length=20)
    is_active = models.BooleanField(default=True)
    can_purchase_tickets = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class Station(models.Model):
    name = models.CharField(max_length=100)
    lines = models.ManyToManyField(MetroLine, related_name='stations')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def is_transfer_station(self):
        return self.lines.count() > 1


class StationConnection(models.Model):
    from_station = models.ForeignKey(Station, on_delete=models.CASCADE, related_name='outgoing_connections')
    to_station = models.ForeignKey(Station, on_delete=models.CASCADE, related_name='incoming_connections')
    line = models.ForeignKey(MetroLine, on_delete=models.CASCADE)
    distance = models.IntegerField(default=1)  # Distance in stations
    
    class Meta:
        unique_together = ['from_station', 'to_station', 'line']
    
    def __str__(self):
        return f"{self.from_station} -> {self.to_station} ({self.line})"


class Ticket(models.Model):
    TICKET_STATUS = (
        ('active', 'Active'),
        ('used', 'Used'),
        ('in_use', 'In Use'),
        ('expired', 'Expired'),
    )
    
    ticket_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tickets')
    origin = models.ForeignKey(Station, on_delete=models.CASCADE, related_name='tickets_from')
    destination = models.ForeignKey(Station, on_delete=models.CASCADE, related_name='tickets_to')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=TICKET_STATUS, default='active')
    purchased_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField()
    path = models.JSONField(default=list)  # Store the path as JSON
    entry_scan_time = models.DateTimeField(null=True, blank=True)
    exit_scan_time = models.DateTimeField(null=True, blank=True)
    is_offline_purchase = models.BooleanField(default=False)
    
    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(days=1)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Ticket {self.ticket_id} - {self.user.username}"
    
    def is_expired(self):
        return timezone.now() > self.expires_at
    
    def mark_entry(self):
        if self.status == 'active':
            self.status = 'in_use'
            self.entry_scan_time = timezone.now()
            self.save()
            return True
        return False
    
    def mark_exit(self):
        if self.status == 'in_use':
            self.status = 'used'
            self.exit_scan_time = timezone.now()
            self.used_at = timezone.now()
            self.save()
            return True
        return False


class DailyFootfall(models.Model):
    station = models.ForeignKey(Station, on_delete=models.CASCADE, related_name='footfall_records')
    date = models.DateField()
    entry_count = models.IntegerField(default=0)
    exit_count = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ['station', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.station.name} - {self.date}: {self.entry_count + self.exit_count} total"


class OTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    
    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=10)
        super().save(*args, **kwargs)
    
    def is_valid(self):
        return not self.is_used and timezone.now() < self.expires_at