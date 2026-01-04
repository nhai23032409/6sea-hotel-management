from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.html import strip_tags
import logging

logger = logging.getLogger(__name__)


def send_email_notification(subject, template_name, context, recipient_email):
    """
    Generic function to send HTML email notifications
    """
    if not recipient_email:
        logger.warning(f"No recipient email provided for: {subject}")
        return False
    
    try:
        # Add hotel info to context
        context.update({
            'hotel_name': settings.HOTEL_NAME,
            'hotel_email': settings.HOTEL_EMAIL,
            'hotel_phone': settings.HOTEL_PHONE,
            'hotel_address': settings.HOTEL_ADDRESS,
        })
        
        # Render HTML content
        html_content = render_to_string(f'core/emails/{template_name}.html', context)
        text_content = strip_tags(html_content)
        
        # Create email
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient_email]
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        
        logger.info(f"Email sent successfully to {recipient_email}: {subject}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {recipient_email}: {str(e)}")
        return False


def send_registration_email(user, customer):
    """Send welcome email after successful registration"""
    subject = f"Welcome to {settings.HOTEL_NAME}!"
    context = {
        'full_name': customer.full_name,
        'username': user.username,
    }
    return send_email_notification(subject, 'registration', context, customer.email)


def send_booking_confirmation_email(booking):
    """Send booking confirmation email"""
    subject = f"Booking Confirmation - Room {booking.room.number}"
    context = {
        'booking': booking,
        'customer_name': booking.customer.full_name,
        'room_number': booking.room.number,
        'room_type': booking.room.type,
        'check_in': booking.planned_check_in_datetime,
        'check_out': booking.planned_check_out_datetime,
        'hours': booking.hours,
        'total_price': booking.total_price,
    }
    return send_email_notification(subject, 'booking_confirmation', context, booking.customer.email)


def send_booking_cancellation_email(booking):
    """Send booking cancellation confirmation email"""
    subject = f"Booking Cancelled - Room {booking.room.number}"
    context = {
        'booking': booking,
        'customer_name': booking.customer.full_name,
        'room_number': booking.room.number,
        'check_in': booking.planned_check_in_datetime,
        'check_out': booking.planned_check_out_datetime,
    }
    return send_email_notification(subject, 'booking_cancellation', context, booking.customer.email)


def send_checkin_confirmation_email(booking):
    """Send check-in confirmation email"""
    subject = f"Check-in Confirmed - Room {booking.room.number}"
    context = {
        'booking': booking,
        'customer_name': booking.customer.full_name,
        'room_number': booking.room.number,
        'check_in_time': booking.check_in_datetime,
        'expected_checkout': booking.planned_check_out_datetime,
    }
    return send_email_notification(subject, 'checkin_confirmation', context, booking.customer.email)


def send_checkout_confirmation_email(booking):
    """Send check-out confirmation email with invoice link"""
    subject = f"Check-out Complete - Room {booking.room.number}"
    context = {
        'booking': booking,
        'customer_name': booking.customer.full_name,
        'room_number': booking.room.number,
        'check_in_time': booking.check_in_datetime,
        'check_out_time': booking.check_out_datetime,
        'hours': booking.hours,
        'total_price': booking.total_price,
        'payment_method': booking.get_payment_method_display(),
        'booking_id': booking.id,
    }
    return send_email_notification(subject, 'checkout_confirmation', context, booking.customer.email)
