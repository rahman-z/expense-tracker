from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from .forms import registerform
from django.contrib import messages

# Create your views here.

def register_view(request):
    if request.method == 'POST':
        form = registerform(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('expense_list')
        else:
            messages.error(request, "Registration failed. Please fix the errors.")
    else:
        form = registerform()

    # ✅ Always return something!
    return render(request, 'accounts/register.html', {'form': form})
        
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user:
            login(request,user)
            return redirect ('expense_list')
        else:
            messages.error(request, "invalid username or password")
    return render (request,'accounts/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')