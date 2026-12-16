from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from .forms import ResidentRegistrationForm, StyledLoginForm
from .models import User, Zone


def home_view(request):
    if request.user.is_authenticated:
        return redirect('role_redirect')
    zones = Zone.objects.all()
    return render(request, 'accounts/home.html', {'zones': zones})


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = StyledLoginForm
    redirect_authenticated_user = True


def register_view(request):
    if request.user.is_authenticated:
        return redirect('role_redirect')
    if request.method == 'POST':
        form = ResidentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to Taka Safi, {user.first_name}! Your account has been created.')
            return redirect('role_redirect')
    else:
        form = ResidentRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def role_redirect_view(request):
    if request.user.role == User.Role.ADMIN:
        return redirect('admin_dashboard')
    if request.user.role == User.Role.COLLECTOR:
        return redirect('collector_home')
    return redirect('resident_home')