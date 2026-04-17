from django.shortcuts import render,redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .models import Service, Booking
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from reportlab.pdfgen import canvas

# Create your views here.

def home(request):
    return render(request, "main/home.html")

def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            return render(request, "main/register.html", {"error": "Username already exists"})

        User.objects.create_user(username=username, email=email, password=password)
        return redirect('/login/')

    return render(request, "main/register.html")

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('/')
        else:
            return render(request, "main/login.html", {"error": "Invalid credentials"})

    return render(request, "main/login.html")

def logout_view(request):
    logout(request)
    return redirect('/')

@login_required
def book_service(request):
    services = Service.objects.all()

    if request.method == "POST":
        service_id = request.POST.get("service")
        date = request.POST.get("date")
        time = request.POST.get("time")

        Booking.objects.create(
            user=request.user,
            service_id=service_id,
            date=date,
            time=time
        )

        return redirect('/my-bookings/')

    return render(request, "main/book.html", {"services": services})

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user)
    return render(request, "main/my_bookings.html", {"bookings": bookings})

@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('/')

    bookings = Booking.objects.all().order_by('-date')
    return render(request, "main/admin_dashboard.html", {"bookings": bookings})

@login_required
def update_status(request, id):
    if not request.user.is_staff:
        return redirect('/')

    booking = Booking.objects.get(id=id)
    booking.status = request.POST.get("status")
    booking.save()

    return redirect('/admin-dashboard/')

def download_bill(request, id):
    booking = Booking.objects.get(id=id)

    # Security check (VERY IMPORTANT)
    if request.user != booking.user and not request.user.is_staff:
        return HttpResponse("Unauthorized", status=403)

    if booking.status != "Completed":
        return HttpResponse("Bill not available until service is completed")

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="bill.pdf"'

    p = canvas.Canvas(response)

    # Title
    p.setFont("Helvetica-Bold", 16)
    p.drawString(200, 800, "Car Service Bill")

    # Details
    p.setFont("Helvetica", 12)
    p.drawString(100, 750, f"Customer: {booking.user.username}")
    p.drawString(100, 720, f"Service: {booking.service.name}")
    p.drawString(100, 690, f"Date: {booking.date}")
    p.drawString(100, 660, f"Time: {booking.time}")
    p.drawString(100, 630, f"Amount: ₹{booking.service.price}")

    p.drawString(100, 580, "Thank you for choosing our service!")

    p.save()
    return response