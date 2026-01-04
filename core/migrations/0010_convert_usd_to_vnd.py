from django.db import migrations


def convert_usd_to_vnd(apps, schema_editor):
    """Convert all room prices from USD to VND (multiply by 25,000)"""
    Room = apps.get_model('core', 'Room')
    for room in Room.objects.all():
        room.price_per_night = room.price_per_night * 25000
        room.save()


def convert_vnd_to_usd(apps, schema_editor):
    """Reverse: Convert VND back to USD (divide by 25,000)"""
    Room = apps.get_model('core', 'Room')
    for room in Room.objects.all():
        room.price_per_night = room.price_per_night / 25000
        room.save()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0009_booking_planned_check_in_datetime_and_more'),
    ]

    operations = [
        migrations.RunPython(convert_usd_to_vnd, convert_vnd_to_usd),
    ]
