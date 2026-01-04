from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from datetime import timedelta

class Room(models.Model):
    number = models.CharField('Room Number', max_length=10, unique=True)
    type = models.CharField('Room Type', max_length=50)
    price_per_hour = models.DecimalField(
        'Price per Hour (VND)',
        max_digits=12,
        decimal_places=0,
        validators=[MinValueValidator(1)]
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ('available', 'Available'),
            ('occupied', 'Occupied'),
            ('maintenance', 'Maintenance'),
        ],
        default='available'
    )

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f"{self.number} ({self.type})"

class Customer(models.Model):
    user = models.OneToOneField('auth.User', on_delete=models.CASCADE, null=True, blank=True, related_name='customer_profile')
    full_name = models.CharField('Full Name', max_length=100)
    phone = models.CharField('Phone Number', max_length=20, unique=True)
    email = models.EmailField('Email', blank=True)
    id_card = models.CharField('ID Card/Passport', max_length=20, blank=True)

    def __str__(self):
        return self.full_name

class Booking(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    booking_date = models.DateTimeField('Booking Date', auto_now_add=True)
    planned_check_in_datetime = models.DateTimeField('Planned Check-in Date & Time')
    planned_check_out_datetime = models.DateTimeField('Planned Check-out Date & Time')
    check_in_datetime = models.DateTimeField('Actual Check-in Date & Time', null=True, blank=True)
    check_out_datetime = models.DateTimeField('Actual Check-out Date & Time', null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('booked', 'Booked'),
            ('checked_in', 'Checked In'),
            ('checked_out', 'Checked Out'),
            ('canceled', 'Canceled'),
        ],
        default='booked'
    )
    payment_method = models.CharField(
        max_length=20,
        choices=[('cash', 'Cash'), ('ewallet', 'E-Wallet')],
        blank=True,
        null=True
    )

    class Meta:
        ordering = ['-check_in_datetime']

    def __str__(self):
        return f"{self.room} - {self.customer} ({self.check_in_datetime} to {self.check_out_datetime})"

    def clean(self):
        if self.check_out_datetime <= self.check_in_datetime:
            raise ValidationError("Check-out must be after check-in.")
        if self.check_out_datetime < self.check_in_datetime + timedelta(hours=1):
            raise ValidationError("Minimum stay is 1 hour.")

    @property
    def hours(self):
        in_time = self.check_in_datetime or self.planned_check_in_datetime
        out_time = self.check_out_datetime or self.planned_check_out_datetime
        delta = out_time - in_time
        total_hours = delta.total_seconds() / 3600
        return max(1, round(total_hours))

    @property
    def total_price(self):
        return self.hours * self.room.price_per_hour