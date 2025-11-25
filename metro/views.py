from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models
from django.db.models import F, Q, Sum
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse
from django.dispatch import receiver
from allauth.socialaccount.signals import pre_social_login
from collections import deque
import random
import string
from datetime import date
from .models import User, Station, MetroLine, Ticket, StationConnection, DailyFootfall, OTP
from .forms import SignUpForm, TicketPurchaseForm, ProfileEditForm, ScanTicketForm, OfflineTicketForm


def generate_otp():
    return ''.join(random.choices(string.digits, k=6))


@receiver(pre_social_login)
def set_user_type_on_social_login(sender, request, sociallogin, **kwargs):
    """Set user type to passenger for Google login users"""
    if sociallogin.account.provider == 'google':
        # Check if this is a new user
        if sociallogin.is_existing:
            # Existing user, just update if needed
            user = sociallogin.user
            if not user.user_type:
                user.user_type = 'passenger'
                user.save()
        else:
            # New user will be created, set defaults
            user = sociallogin.user
            user.user_type = 'passenger'
            user.balance = 0


def home(request):
    if request.user.is_authenticated:
        if hasattr(request.user, 'user_type'):
            if request.user.user_type == 'admin':
                return redirect('admin_dashboard')
            elif request.user.user_type == 'scanner':
                return redirect('scanner_dashboard')
            else:
                return redirect('passenger_dashboard')
        else:
            return redirect('passenger_dashboard')
    return render(request, 'metro/home.html')


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=raw_password)
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'metro/signup.html', {'form': form})


@login_required
def passenger_dashboard(request):
    recent_tickets = request.user.tickets.order_by('-purchased_at')[:5]
    context = {
        'balance': request.user.balance,
        'recent_tickets': recent_tickets,
        'active_tickets': request.user.tickets.filter(status='active').count(),
    }
    return render(request, 'metro/passenger_dashboard.html', context)


def find_shortest_path(origin, destination):
    """Find shortest path between two stations using BFS"""
    if origin == destination:
        return []
    
    queue = deque([(origin, [origin])])
    visited = set()
    
    while queue:
        current_station, path = queue.popleft()
        
        if current_station in visited:
            continue
        visited.add(current_station)
        
        # Get all connections from current station
        connections = StationConnection.objects.filter(from_station=current_station)
        
        for connection in connections:
            next_station = connection.to_station
            new_path = path + [next_station]
            
            if next_station == destination:
                return new_path
            
            queue.append((next_station, new_path))
    
    return []


def calculate_price(path_length):
    """Calculate ticket price based on number of stations"""
    base_price = 10
    per_station_price = 5
    return base_price + (path_length - 1) * per_station_price


@login_required
def buy_ticket(request):
    if request.user.user_type != 'passenger':
        messages.error(request, 'Only passengers can buy tickets.')
        return redirect('home')
    
    if request.method == 'POST':
        form = TicketPurchaseForm(request.POST)
        if form.is_valid():
            origin = form.cleaned_data['origin']
            destination = form.cleaned_data['destination']
            
            # Find shortest path
            path = find_shortest_path(origin, destination)
            
            if not path:
                messages.error(request, 'No route available between selected stations.')
                return redirect('buy_ticket')
            
            # Calculate price
            price = calculate_price(len(path))
            
            # Check if user has sufficient balance
            if request.user.balance < price:
                messages.error(request, 'Insufficient balance. Please add funds.')
                return redirect('add_balance')
            
            # Generate OTP
            otp_code = generate_otp()
            otp = OTP.objects.create(user=request.user, code=otp_code)
            
            # Send OTP via email
            send_mail(
                'Metro Ticket Purchase OTP',
                f'Your OTP for ticket purchase is: {otp_code}',
                settings.DEFAULT_FROM_EMAIL,
                [request.user.email],
                fail_silently=False,
            )
            
            # Store ticket details in session
            request.session['pending_ticket'] = {
                'origin_id': origin.id,
                'destination_id': destination.id,
                'price': str(price),
                'path': [station.id for station in path],
                'otp_id': otp.id
            }
            
            return redirect('verify_otp')
    else:
        form = TicketPurchaseForm()
    
    return render(request, 'metro/buy_ticket.html', {'form': form})


@login_required
def verify_otp(request):
    if 'pending_ticket' not in request.session:
        return redirect('buy_ticket')
    
    if request.method == 'POST':
        otp_code = request.POST.get('otp')
        pending_ticket = request.session['pending_ticket']
        
        try:
            otp = OTP.objects.get(id=pending_ticket['otp_id'], code=otp_code, user=request.user)
            if otp.is_valid():
                # Create ticket
                origin = Station.objects.get(id=pending_ticket['origin_id'])
                destination = Station.objects.get(id=pending_ticket['destination_id'])
                from decimal import Decimal
                price = Decimal(pending_ticket['price'])
                
                # Deduct balance
                request.user.deduct_balance(price)
                
                # Create ticket
                ticket = Ticket.objects.create(
                    user=request.user,
                    origin=origin,
                    destination=destination,
                    price=price,
                    path=pending_ticket['path']
                )
                
                # Mark OTP as used
                otp.is_used = True
                otp.save()
                
                # Clear session
                del request.session['pending_ticket']
                
                # Send confirmation email
                send_mail(
                    'Metro Ticket Purchase Confirmation',
                    f'Your ticket from {origin.name} to {destination.name} has been purchased successfully.\nTicket ID: {ticket.ticket_id}\nPrice: Rs. {price}',
                    settings.DEFAULT_FROM_EMAIL,
                    [request.user.email],
                    fail_silently=False,
                )
                
                messages.success(request, f'Ticket purchased successfully! Ticket ID: {ticket.ticket_id}')
                return redirect('view_tickets')
            else:
                messages.error(request, 'Invalid or expired OTP.')
        except OTP.DoesNotExist:
            messages.error(request, 'Invalid OTP.')
    
    return render(request, 'metro/verify_otp.html')


@login_required
def view_tickets(request):
    tickets = request.user.tickets.order_by('-purchased_at')
    return render(request, 'metro/view_tickets.html', {'tickets': tickets})


@login_required
def add_balance(request):
    if request.method == 'POST':
        from decimal import Decimal
        try:
            amount = Decimal(request.POST.get('amount', '0'))
            if amount > 0:
                request.user.add_balance(amount)
                messages.success(request, f'Rs. {amount} added to your balance.')
                return redirect('passenger_dashboard')
        except:
            messages.error(request, 'Invalid amount.')
    return render(request, 'metro/add_balance.html')


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('passenger_dashboard')
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'metro/edit_profile.html', {'form': form})


# Scanner Views
@login_required
def scanner_dashboard(request):
    if request.user.user_type != 'scanner':
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    today_scans = Ticket.objects.filter(
        Q(entry_scan_time__date=date.today()) | Q(exit_scan_time__date=date.today())
    ).count()
    
    context = {
        'today_scans': today_scans
    }
    return render(request, 'metro/scanner_dashboard.html', context)


@login_required
def scan_ticket(request):
    if request.user.user_type != 'scanner':
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    if request.method == 'POST':
        form = ScanTicketForm(request.POST)
        if form.is_valid():
            ticket_id = form.cleaned_data['ticket_id']
            scan_type = form.cleaned_data['scan_type']
            station = form.cleaned_data['station']
            
            try:
                ticket = Ticket.objects.get(ticket_id=ticket_id)
                
                if ticket.is_expired():
                    messages.error(request, 'This ticket has expired.')
                elif scan_type == 'entry':
                    if ticket.mark_entry():
                        # Update footfall
                        footfall, created = DailyFootfall.objects.get_or_create(
                            station=station,
                            date=date.today()
                        )
                        footfall.entry_count = F('entry_count') + 1
                        footfall.save()
                        messages.success(request, 'Entry recorded successfully.')
                    else:
                        messages.error(request, 'Ticket is not valid for entry.')
                else:  # exit
                    if ticket.mark_exit():
                        # Update footfall
                        footfall, created = DailyFootfall.objects.get_or_create(
                            station=station,
                            date=date.today()
                        )
                        footfall.exit_count = F('exit_count') + 1
                        footfall.save()
                        messages.success(request, 'Exit recorded successfully.')
                    else:
                        messages.error(request, 'Ticket is not valid for exit.')
                        
            except Ticket.DoesNotExist:
                messages.error(request, 'Invalid ticket ID.')
    else:
        form = ScanTicketForm()
    
    return render(request, 'metro/scan_ticket.html', {'form': form})


@login_required
def create_offline_ticket(request):
    if request.user.user_type != 'scanner':
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    if request.method == 'POST':
        form = OfflineTicketForm(request.POST)
        if form.is_valid():
            passenger_name = form.cleaned_data['passenger_name']
            origin = form.cleaned_data['origin']
            destination = form.cleaned_data['destination']
            
            # Create or get offline user
            username = f"offline_{passenger_name}_{timezone.now().timestamp()}"
            offline_user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': passenger_name,
                    'user_type': 'passenger',
                    'email': f"{username}@offline.local"
                }
            )
            
            # Find path and calculate price
            path = find_shortest_path(origin, destination)
            if not path:
                messages.error(request, 'No route available.')
                return redirect('create_offline_ticket')
            
            price = calculate_price(len(path))
            
            # Create ticket
            ticket = Ticket.objects.create(
                user=offline_user,
                origin=origin,
                destination=destination,
                price=price,
                path=[station.id for station in path],
                is_offline_purchase=True,
                status='used',
                used_at=timezone.now()
            )
            
            messages.success(request, f'Offline ticket created. ID: {ticket.ticket_id}, Price: Rs. {price}')
            return redirect('scanner_dashboard')
    else:
        form = OfflineTicketForm()
    
    return render(request, 'metro/create_offline_ticket.html', {'form': form})


# Admin Views
def admin_login(request):
    """Custom admin login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user and user.user_type == 'admin':
            login(request, user)
            return redirect('admin_dashboard')
        else:
            return render(request, 'metro/admin_login.html', {'error': 'Invalid admin credentials'})
    
    return render(request, 'metro/admin_login.html')


@login_required
def admin_dashboard(request):
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    recent_tickets = Ticket.objects.order_by('-purchased_at')[:5]
    lines = MetroLine.objects.all()
    
    context = {
        'total_stations': Station.objects.count(),
        'total_lines': MetroLine.objects.count(),
        'active_lines': MetroLine.objects.filter(is_active=True).count(),
        'today_footfall': DailyFootfall.objects.filter(date=date.today()).aggregate(
            total=Sum(F('entry_count') + F('exit_count'))
        )['total'] or 0,
        'recent_tickets': recent_tickets,
        'lines': lines
    }
    return render(request, 'metro/admin_dashboard.html', context)


@login_required
def admin_stations(request):
    """View all stations with their line associations"""
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    stations = Station.objects.all().prefetch_related('lines')
    lines = MetroLine.objects.all()
    
    context = {
        'stations': stations,
        'lines': lines
    }
    return render(request, 'metro/admin_stations.html', context)


@login_required
def admin_users(request):
    """View and manage all users"""
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    users = User.objects.all().order_by('-created_at')
    
    context = {
        'users': users,
        'total_users': users.count(),
        'passengers_count': users.filter(user_type='passenger').count(),
        'scanners_count': users.filter(user_type='scanner').count(),
        'admins_count': users.filter(user_type='admin').count(),
    }
    return render(request, 'metro/admin_users.html', context)


@login_required
def add_station(request):
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        line_ids = request.POST.getlist('lines')
        
        station = Station.objects.create(name=name)
        station.lines.set(line_ids)
        
        messages.success(request, f'Station {name} added successfully.')
        return redirect('admin_dashboard')
    
    lines = MetroLine.objects.all()
    return render(request, 'metro/add_station.html', {'lines': lines})


@login_required
def add_line(request):
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        color = request.POST.get('color')
        
        MetroLine.objects.create(name=name, color=color)
        messages.success(request, f'Metro line {name} added successfully.')
        return redirect('admin_dashboard')
    
    return render(request, 'metro/add_line.html')


@login_required
def manage_services(request):
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    if request.method == 'POST':
        line_id = request.POST.get('line_id')
        action = request.POST.get('action')
        
        line = get_object_or_404(MetroLine, id=line_id)
        
        if action == 'toggle_active':
            line.is_active = not line.is_active
            line.save()
            status = 'activated' if line.is_active else 'deactivated'
            messages.success(request, f'{line.name} line {status}.')
        elif action == 'toggle_tickets':
            line.can_purchase_tickets = not line.can_purchase_tickets
            line.save()
            status = 'enabled' if line.can_purchase_tickets else 'disabled'
            messages.success(request, f'Ticket purchase {status} for {line.name} line.')
    
    lines = MetroLine.objects.all()
    return render(request, 'metro/manage_services.html', {'lines': lines})


@login_required
def view_footfall(request):
    if request.user.user_type != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    selected_date = request.GET.get('date', date.today())
    footfall_data = DailyFootfall.objects.filter(date=selected_date).select_related('station')
    
    total_footfall = footfall_data.aggregate(
        total_entry=models.Sum('entry_count'),
        total_exit=models.Sum('exit_count')
    )
    
    context = {
        'footfall_data': footfall_data,
        'selected_date': selected_date,
        'total_entry': total_footfall['total_entry'] or 0,
        'total_exit': total_footfall['total_exit'] or 0
    }
    return render(request, 'metro/view_footfall.html', context)