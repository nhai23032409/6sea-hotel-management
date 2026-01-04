from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings


class Command(BaseCommand):
    help = 'Test email configuration by sending a test email'

    def add_arguments(self, parser):
        parser.add_argument('recipient_email', type=str, help='Email address to send test email to')

    def handle(self, *args, **options):
        recipient_email = options['recipient_email']
        
        self.stdout.write(self.style.WARNING('Testing email configuration...'))
        self.stdout.write(f'Backend: {settings.EMAIL_BACKEND}')
        self.stdout.write(f'Host: {settings.EMAIL_HOST}')
        self.stdout.write(f'Port: {settings.EMAIL_PORT}')
        self.stdout.write(f'From: {settings.DEFAULT_FROM_EMAIL}')
        self.stdout.write(f'To: {recipient_email}')
        
        try:
            send_mail(
                subject='Test Email from 6Sea Hotel',
                message='This is a test email to verify your email configuration is working correctly.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient_email],
                fail_silently=False,
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Test email sent successfully to {recipient_email}!'))
            self.stdout.write(self.style.SUCCESS('Check your inbox (and spam folder).'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Failed to send email: {str(e)}'))
            self.stdout.write(self.style.WARNING('\nTroubleshooting tips:'))
            self.stdout.write('1. Check your EMAIL_HOST_USER and EMAIL_HOST_PASSWORD in environment variables')
            self.stdout.write('2. For Gmail, enable "App Passwords" in your Google Account settings')
            self.stdout.write('3. Make sure EMAIL_BACKEND is set to django.core.mail.backends.smtp.EmailBackend')
