from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit

from creator_profiles.forms import OnboardingForm
from creator_profiles.models import CreatorProfile
from creator_profiles.services import ensure_default_platforms

from .forms import (
    AccountSettingsForm,
    RegisterForm,
    StudioAuthenticationForm,
    StudioPasswordChangeForm,
)


@method_decorator(ratelimit(key="ip", rate="20/m", method="POST", block=True), name="dispatch")
class StudioLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = StudioAuthenticationForm
    redirect_authenticated_user = True


class StudioLogoutView(LogoutView):
    next_page = "dashboard:landing"


@ratelimit(key="ip", rate="15/m", method="POST", block=True)
def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
            login(request, user)
            messages.success(request, "Welcome! Let's personalize your creator profile in 1 minute.")
            return redirect("accounts:onboarding")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def onboarding_view(request):
    ensure_default_platforms()
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = OnboardingForm(request.POST, instance=profile)
        if form.is_valid():
            with transaction.atomic():
                form.save()
                request.user.is_onboarded = True
                request.user.save(update_fields=["is_onboarded"])
            messages.success(request, "Your creator profile is ready! All AI tools are now personalized for you.")
            return redirect("dashboard:home")
    else:
        form = OnboardingForm(instance=profile)

    return render(request, "accounts/onboarding.html", {"form": form, "profile": profile})


@login_required
def settings_view(request):
    account_form = AccountSettingsForm(instance=request.user)
    password_form = StudioPasswordChangeForm(user=request.user)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "update_account":
            account_form = AccountSettingsForm(request.POST, instance=request.user)
            if account_form.is_valid():
                account_form.save()
                messages.success(request, "Account settings updated successfully.")
                return redirect("accounts:settings")
        elif action == "change_password":
            password_form = StudioPasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password changed successfully.")
                return redirect("accounts:settings")

    return render(
        request,
        "accounts/settings.html",
        {
            "account_form": account_form,
            "password_form": password_form,
        },
    )
