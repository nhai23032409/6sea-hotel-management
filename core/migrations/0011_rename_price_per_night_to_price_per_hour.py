# Generated migration for switching from nightly to hourly pricing

from django.db import migrations, models
from django.core.validators import MinValueValidator
from decimal import Decimal

def convert_nightly_to_hourly(apps, schema_editor):
    """Convert nightly prices to hourly prices by dividing by 24"""
    Room = apps.get_model('core', 'Room')
    for room in Room.objects.all():
        # Divide by 24 to get hourly rate, round to nearest integer
        room.price_per_night = round(Decimal(room.price_per_night) / 24)
        room.save()

def convert_hourly_to_nightly(apps, schema_editor):
    """Reverse: Convert hourly prices back to nightly prices by multiplying by 24"""
    Room = apps.get_model('core', 'Room')
    for room in Room.objects.all():
        room.price_per_night = Decimal(room.price_per_night) * 24
        room.save()

class Migration(migrations.Migration):

    dependencies = [
        ('core', '0010_convert_usd_to_vnd'),
    ]

    operations = [
        # First convert the data while field is still named price_per_night
        migrations.RunPython(convert_nightly_to_hourly, convert_hourly_to_nightly),
        
        # Then rename the field
        migrations.RenameField(
            model_name='room',
            old_name='price_per_night',
            new_name='price_per_hour',
        ),
        
        # Update the field definition
        migrations.AlterField(
            model_name='room',
            name='price_per_hour',
            field=models.DecimalField(
                decimal_places=0,
                max_digits=12,
                validators=[MinValueValidator(1)],
                verbose_name='Price per Hour (VND)'
            ),
        ),
    ]
