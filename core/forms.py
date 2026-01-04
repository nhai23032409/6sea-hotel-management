from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.models import User
from django.utils.timezone import now
from datetime import timedelta
from .models import Room, Customer

class BookingForm(forms.Form):
    full_name = forms.CharField(label='Full Name', max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    phone = forms.CharField(
        label='Phone Number',
        max_length=20,
        validators=[RegexValidator(r'^\+?\d{7,15}$', 'Phone must be 7-15 digits, optional leading +.')],
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. +12025550123 or 0901234567'})
    )
    email = forms.EmailField(label='Email', required=False, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    id_card = forms.CharField(label='ID Card/Passport', max_length=20, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    check_in_datetime = forms.DateTimeField(
        label='Check-in Date & Time',
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'})
    )
    check_out_datetime = forms.DateTimeField(
        label='Check-out Date & Time',
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'})
    )

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get('check_in_datetime')
        check_out = cleaned_data.get('check_out_datetime')
        current = now()

        if check_in and check_in < current:
            self.add_error('check_in_datetime', "Check-in time cannot be in the past.")
        if check_out and check_out < current:
            self.add_error('check_out_datetime', "Check-out time cannot be in the past.")
        if check_in and check_out:
            if check_out <= check_in:
                self.add_error('check_out_datetime', "Check-out must be after check-in.")
            if check_out < check_in + timedelta(hours=1):
                self.add_error('check_out_datetime', "Minimum stay is 1 hour.")

        return cleaned_data

class RegistrationForm(forms.Form):
    full_name = forms.CharField(
        label='Full Name',
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your full name'})
    )
    phone = forms.CharField(
        label='Phone Number (used as username)',
        max_length=20,
        validators=[RegexValidator(r'^\+?\d{7,15}$', 'Phone must be 7-15 digits, optional leading +. Example: +12025550123 or 0901234567')],
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. +12025550123'})
    )
    email = forms.EmailField(
        label='Email (Required)',
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'your@email.com'}),
        help_text='Required for password recovery and notifications'
    )
    id_card = forms.CharField(
        label='ID Card/Passport',
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional'})
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text='At least 8 characters. Cannot be too common or entirely numeric.'
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if User.objects.filter(username=phone).exists():
            raise ValidationError("This phone number is already registered.")
        return phone

    def clean_password1(self):
        password1 = self.cleaned_data['password1']
        try:
            validate_password(password1)
        except ValidationError as e:
            raise ValidationError(e.messages)
        return password1

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError("Passwords do not match.")
        return cleaned_data

class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = '__all__'
        widgets = {
            'number': forms.TextInput(attrs={'class': 'form-control'}),
            'type': forms.TextInput(attrs={'class': 'form-control'}),
            'price_per_hour': forms.NumberInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user and user.is_superuser:
            self.fields['status'].choices = [
                ('available', 'Available'),
                ('occupied', 'Occupied'),
                ('maintenance', 'Maintenance'),
            ]
        else:
            if self.instance and self.instance.pk:
                current = self.instance.status
                if current == 'available':
                    self.fields['status'].choices = [
                        ('available', 'Available'),
                        ('maintenance', 'Maintenance'),
                    ]
                elif current == 'occupied':
                    self.fields['status'].choices = [('occupied', 'Occupied')]
                elif current == 'maintenance':
                    self.fields['status'].choices = [
                        ('maintenance', 'Maintenance'),
                        ('available', 'Available'),
                    ]
            else:
                self.fields['status'].choices = [
                    ('available', 'Available'),
                    ('maintenance', 'Maintenance'),
                ]

class AccountUpdateForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['full_name', 'email', 'id_card']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'id_card': forms.TextInput(attrs={'class': 'form-control'}),
        }