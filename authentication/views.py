from django.contrib import messages
from django.contrib.auth import auth, logout
from django.contrib.auth.models import User
from django.shortcuts import redirect, render


def register(request):
    if request.method == 'GET':
        return render(request, 'authentication/register.html')

    if request.method == 'POST':
        # Get data from the form
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        # Context to keep field values if validation fails
        context = {
            'fieldValues': request.POST
        }

        # VALIDATION
        # Check if username exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken')
            return render(request, 'authentication/register.html', context)
        
        # Check if email exists
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return render(request, 'authentication/register.html', context)

        # Check password length
        if len(password) < 6:
            messages.error(request, 'Password too short')
            return render(request, 'authentication/register.html', context)

        # CREATE USER
        user = User.objects.create_user(username=username, email=email)
        user.set_password(password)
        user.save()

        messages.success(request, 'Account created successfully! Please Login')
        return redirect('login')

def login_page(request):
    if request.method == 'GET':
        return render(request, 'authentication/login.html')

    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = auth.authenticate(username=username, password=password)

        if user is not None:
            auth.login(request, user)
            return redirect('expenses') 
        else:
            messages.error(request, 'Invalid credentials')
            return render(request, 'authentication/login.html')
        
def logout_user(request):
    logout(request)
    messages.success(request, 'You have been logged out')
    return redirect('login')