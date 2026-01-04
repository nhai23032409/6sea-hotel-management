from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('book/<int:room_id>/', views.book_room, name='book_room'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('manage-account/', views.manage_account, name='manage_account'),
    path('change-password/', auth_views.PasswordChangeView.as_view(
        template_name='core/password_change.html',
        success_url='/change-password/done/'
    ), name='change_password'),
    path('change-password/done/', auth_views.PasswordChangeDoneView.as_view(
        template_name='core/password_change_done.html'
    ), name='password_change_done'),
    
    # Password Reset URLs
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='core/password_reset.html',
        html_email_template_name='core/emails/password_reset_email.html',
        email_template_name='core/emails/password_reset_email.txt',
        subject_template_name='core/emails/password_reset_subject.txt',
        success_url='/password-reset/done/'
    ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='core/password_reset_done.html'
    ), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='core/password_reset_confirm.html',
        success_url='/login/'
    ), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='core/password_reset_complete.html'
    ), name='password_reset_complete'),
    
    path('rooms/', views.room_management, name='room_management'),
    path('rooms/add/', views.add_room, name='add_room'),
    path('rooms/edit/<int:room_id>/', views.edit_room, name='edit_room'),
    path('rooms/delete/<int:room_id>/', views.delete_room, name='delete_room'),
    path('reports/', views.reports, name='reports'),
    path('checkin/<int:booking_id>/', views.check_in, name='check_in'),
    path('checkout/<int:booking_id>/', views.check_out, name='check_out'),
    path('cancel/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('invoice/<int:booking_id>/', views.invoice, name='invoice'),
    path('pdf-invoice/<int:booking_id>/', views.pdf_invoice, name='pdf_invoice'),
]