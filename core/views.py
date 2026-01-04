from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.utils.timezone import localdate, now
from datetime import timedelta
from django.contrib.auth.models import User
from .models import Room, Booking, Customer
from .forms import BookingForm, RegistrationForm, RoomForm, AccountUpdateForm
from .email_utils import (
    send_registration_email,
    send_booking_confirmation_email,
    send_booking_cancellation_email,
    send_checkin_confirmation_email,
    send_checkout_confirmation_email
)
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from django.http import HttpResponse
from django.utils import timezone

def home(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            rooms = Room.objects.all()
            bookings = Booking.objects.filter(status__in=['booked', 'checked_in'])
        else:
            rooms = Room.objects.exclude(status='maintenance')
            try:
                bookings = Booking.objects.filter(
                    customer=request.user.customer_profile,
                    status__in=['booked', 'checked_in']
                )
            except AttributeError:
                bookings = Booking.objects.none()
    else:
        rooms = Room.objects.exclude(status='maintenance')
        bookings = Booking.objects.none()

    available_count = Room.objects.filter(status='available').count()
    total_rooms = Room.objects.count()

    context = {
        'rooms': rooms,
        'bookings': bookings,
        'available_count': available_count,
        'total_rooms': total_rooms,
    }
    return render(request, 'core/home.html', context)

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data

            try:
                customer = Customer.objects.get(phone=data['phone'])
                if customer.user:
                    messages.error(request, 'This phone number is already registered.')
                    return render(request, 'core/register.html', {'form': form})
            except Customer.DoesNotExist:
                customer = None

            user = User.objects.create_user(
                username=data['phone'],
                password=data['password1'],
                email=data['email']
            )

            if customer:
                customer.user = user
                customer.full_name = data['full_name']
                customer.id_card = data['id_card']
                customer.save()
            else:
                customer = Customer.objects.create(
                    user=user,
                    full_name=data['full_name'],
                    phone=data['phone'],
                    email=data['email'],
                    id_card=data['id_card']
                )

            login(request, user)
            messages.success(request, 'Registration successful. Welcome!')
            
            # Send welcome email
            if customer.email:
                send_registration_email(user, customer)
            
            return redirect('home')
    else:
        form = RegistrationForm()
    return render(request, 'core/register.html', {'form': form})

@login_required
def book_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    
    if room.status == 'maintenance':
        messages.error(request, 'This room is under maintenance and cannot be booked.')
        return redirect('home')
    
    existing_bookings = Booking.objects.filter(
        room=room,
        status__in=['booked', 'checked_in']
    ).order_by('check_in_datetime')
	
    existing_bookings = Booking.objects.filter(
    	room=room,
    	status__in=['booked', 'checked_in']
    ).order_by('check_in_datetime')

    events = [
        {
            'title': 'Occupied',
            'start': b.check_in_datetime.isoformat(),
            'end': b.check_out_datetime.isoformat(),
            'display': 'background',
            'backgroundColor': '#ff6b6b',
	    'borderColor': '#c92a2a',
            'textColor': 'white',
	    'display': 'block'
        } for b in existing_bookings
    ]
    
    initial = {}
    if request.user.is_authenticated and not request.user.is_staff:
        try:
            customer = request.user.customer_profile
            initial = {
                'full_name': customer.full_name,
                'phone': request.user.username,
                'email': customer.email,
                'id_card': customer.id_card,
            }
        except:
            pass

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            
            if request.user.is_authenticated and not request.user.is_staff:
                if data['phone'] != request.user.username:
                    messages.error(request, 'You can only book with your registered phone number.')
                    return render(request, 'core/book_room.html', {'form': form, 'room': room, 'events': events})

            customer, created = Customer.objects.get_or_create(
                phone=data['phone'],
                defaults={
                    'full_name': data['full_name'],
                    'email': data['email'],
                    'id_card': data['id_card'],
                }
            )
            if not created:
                customer.full_name = data['full_name']
                customer.email = data['email']
                customer.id_card = data['id_card']
                customer.save()
            
            overlap = Booking.objects.filter(
                room=room,
                status__in=['booked', 'checked_in'],
                check_in_datetime__lt=data['check_out_datetime'],
                check_out_datetime__gt=data['check_in_datetime']
            ).exists()
            
            if overlap:
                messages.error(request, 'The selected time period conflicts with an existing booking. Blocked periods are shown in red on the calendar.')
            else:
                booking = Booking.objects.create(
                    customer=customer,
                    room=room,
                    planned_check_in_datetime=data['check_in_datetime'],
                    planned_check_out_datetime=data['check_out_datetime'],
                    check_in_datetime=data['check_in_datetime'],
                    check_out_datetime=data['check_out_datetime'],
                )
                messages.success(request, f'Room {room.number} booked successfully!')
                
                # Send booking confirmation email
                if customer.email:
                    send_booking_confirmation_email(booking)
                
                return redirect('home')
    else:
        form = BookingForm(initial=dict(initial, **{
            'check_in_datetime': now().replace(minute=0, second=0, microsecond=0) + timedelta(hours=2),
            'check_out_datetime': now().replace(minute=0, second=0, microsecond=0) + timedelta(hours=3),
        }))

    return render(request, 'core/book_room.html', {
        'form': form,
        'room': room,
        'events': events
    })

@login_required
def my_bookings(request):
    if request.user.is_staff:
        return redirect('home')
    try:
        bookings = Booking.objects.filter(customer=request.user.customer_profile)
    except:
        bookings = Booking.objects.none()
    return render(request, 'core/my_bookings.html', {'bookings': bookings})

@login_required
def manage_account(request):
    if request.user.is_staff:
        messages.info(request, 'Staff accounts are managed in the admin panel.')
        return redirect('home')
    try:
        customer = request.user.customer_profile
    except:
        messages.error(request, 'No customer profile found.')
        return redirect('home')

    if request.method == 'POST':
        form = AccountUpdateForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account updated successfully.')
            return redirect('manage_account')
    else:
        form = AccountUpdateForm(instance=customer)
    return render(request, 'core/manage_account.html', {'form': form})

@login_required
def room_management(request):
    if not request.user.is_staff:
        return redirect('home')
    rooms = Room.objects.all()
    return render(request, 'core/room_management.html', {'rooms': rooms})

@login_required
def add_room(request):
    if not request.user.is_staff:
        return redirect('home')
    if request.method == 'POST':
        form = RoomForm(request.POST, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Room added successfully.')
            return redirect('room_management')
    else:
        form = RoomForm(user=request.user)
    return render(request, 'core/add_edit_room.html', {'form': form, 'title': 'Add Room'})

@login_required
def edit_room(request, room_id):
    if not request.user.is_staff:
        return redirect('home')
    room = get_object_or_404(Room, id=room_id)
    if request.method == 'POST':
        form = RoomForm(request.POST, instance=room, user=request.user)
        if form.is_valid():
            if not request.user.is_superuser:
                new_status = form.cleaned_data['status']
                if room.status == 'occupied' and new_status != 'occupied':
                    messages.error(request, 'Cannot change from Occupied. Use check-out process.')
                    return render(request, 'core/add_edit_room.html', {'form': form, 'title': 'Edit Room'})
                if room.status == 'available' and new_status == 'occupied':
                    messages.error(request, 'Cannot directly set to Occupied. Use check-in process.')
                    return render(request, 'core/add_edit_room.html', {'form': form, 'title': 'Edit Room'})
            form.save()
            messages.success(request, 'Room updated successfully.')
            return redirect('room_management')
    else:
        form = RoomForm(instance=room, user=request.user)
    return render(request, 'core/add_edit_room.html', {'form': form, 'title': 'Edit Room'})

@login_required
def delete_room(request, room_id):
    if not request.user.is_staff:
        return redirect('home')
    room = get_object_or_404(Room, id=room_id)
    if Booking.objects.filter(room=room, status__in=['booked', 'checked_in']).exists():
        messages.error(request, 'Cannot delete room with active bookings.')
        return redirect('room_management')
    if request.method == 'POST':
        room.delete()
        messages.success(request, 'Room deleted successfully.')
        return redirect('room_management')
    return render(request, 'core/delete_room.html', {'room': room})

@login_required
def reports(request):
    if not request.user.is_staff:
        return redirect('home')
    completed = Booking.objects.filter(status='checked_out')
    total_revenue = sum(b.total_price for b in completed)
    return render(request, 'core/reports.html', {'completed': completed, 'total_revenue': total_revenue})

@login_required
def check_in(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if booking.status != 'booked':
        messages.error(request, 'Can only check in booked reservations.')
        return redirect('home')
    
    booking.check_in_datetime = now()
    booking.status = 'checked_in'
    booking.room.status = 'occupied'
    booking.room.save()
    booking.save()
    messages.success(request, 'Check-in completed successfully.')
    
    # Send check-in confirmation email
    if booking.customer.email:
        send_checkin_confirmation_email(booking)
    
    return redirect('home')

@login_required
def check_out(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if booking.status != 'checked_in':
        messages.error(request, 'Can only check out currently occupied rooms.')
        return redirect('home')

    provisional_out = now()
    actual_in = booking.check_in_datetime or booking.planned_check_in_datetime
    delta = provisional_out - actual_in
    total_hours = delta.total_seconds() / 3600
    provisional_hours = max(1, round(total_hours))
    provisional_total = provisional_hours * booking.room.price_per_hour

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        if payment_method in ['cash', 'ewallet']:
            booking.payment_method = payment_method
            booking.check_out_datetime = now()
            booking.status = 'checked_out'
            booking.room.status = 'available'
            booking.room.save()
            booking.save()
            messages.success(request, 'Check-out and payment completed successfully.')
            
            # Send check-out confirmation email with invoice link
            if booking.customer.email:
                send_checkout_confirmation_email(booking)
            
            return redirect('home')
        else:
            messages.error(request, 'Please select a valid payment method.')

    context = {
        'booking': booking,
        'provisional_hours': provisional_hours,
        'provisional_total': provisional_total,
    }
    return render(request, 'core/check_out.html', context)

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if booking.customer.user != request.user and not request.user.is_staff:
        messages.error(request, 'You can only cancel your own bookings.')
        return redirect('home')
    if booking.status != 'booked':
        messages.error(request, 'Can only cancel booked reservations.')
    else:
        booking.status = 'canceled'
        booking.save()
        messages.success(request, 'Booking canceled successfully.')
        
        # Send cancellation confirmation email
        if booking.customer.email:
            send_booking_cancellation_email(booking)
    
    return redirect('home')

def invoice(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if booking.status != 'checked_out':
        messages.error(request, 'Invoice available only after check-out.')
        return redirect('home')
    return render(request, 'core/invoice.html', {'booking': booking})

def pdf_invoice(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if booking.status != 'checked_out':
        messages.error(request, 'PDF invoice available only after check-out.')
        return redirect('home')

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{booking.id}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Center', alignment=1))

    elements = []

    elements.append(Paragraph("Hotel Invoice", styles['Title']))
    elements.append(Spacer(1, 0.3*inch))

    invoice_date = timezone.localtime(timezone.now()).strftime('%m/%d/%Y')

    data = [
        ["6Sea Hotel", ""],
        ["123 Nguyen Hue Boulevard", ""],
        ["District 1, Ho Chi Minh City", f"Invoice Date: {invoice_date}"],
        ["Vietnam", f"Invoice #{booking.id}"],
    ]
    table = Table(data, colWidths=[3.5*inch, 3*inch])
    table.setStyle(TableStyle([('ALIGN', (1,0), (-1,-1), 'RIGHT')]))
    elements.append(table)
    elements.append(Spacer(1, 0.5*inch))

    elements.append(Paragraph("Bill To", styles['Heading3']))
    elements.append(Paragraph(f"{booking.customer.full_name}<br/>Phone: {booking.customer.phone}<br/>"
                              + (f"Email: {booking.customer.email}<br/>" if booking.customer.email else "")
                              + (f"ID/Passport: {booking.customer.id_card}" if booking.customer.id_card else ""), styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))

    elements.append(Paragraph("Booking Details", styles['Heading3']))
    details_data = [
        ['Room', f"{booking.room.number} ({booking.room.type})"],
        ['Actual Check-in', booking.check_in_datetime.astimezone(timezone.get_current_timezone()).strftime('%m/%d/%Y %H:%M')],
        ['Actual Check-out', booking.check_out_datetime.astimezone(timezone.get_current_timezone()).strftime('%m/%d/%Y %H:%M')],
        ['Hours Billed', str(booking.hours)],
        ['Rate per Hour', f"{booking.room.price_per_hour:,} đ"],
        ['Total Amount', f"{booking.total_price:,} đ"],
        ['Payment Method', booking.get_payment_method_display() or 'Not recorded'],
    ]
    details_table = Table(details_data, colWidths=[2*inch, 4.5*inch])
    details_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('BOX', (0,0), (-1,-1), 2, colors.black),
    ]))
    elements.append(details_table)
    elements.append(Spacer(1, 0.5*inch))

    elements.append(Paragraph("Thank you for your stay!", styles['Center']))

    doc.build(elements)
    return response