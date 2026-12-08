from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ConnectedSocialAccountForm, OnboardingForm
from .models import ConnectedSocialAccount, CreatorProfile
from .services import ensure_default_platforms


@login_required
def profile_view(request):
    ensure_default_platforms()
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    social_accounts = ConnectedSocialAccount.objects.filter(user=request.user).select_related("platform")

    profile_form = OnboardingForm(instance=profile)
    social_form = ConnectedSocialAccountForm()

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "save_profile":
            profile_form = OnboardingForm(request.POST, instance=profile)
            if profile_form.is_valid():
                profile_form.save()
                request.user.is_onboarded = True
                request.user.save(update_fields=["is_onboarded"])
                messages.success(request, "Creator profile updated!")
                return redirect("creator_profiles:profile")
        elif action == "add_social":
            social_form = ConnectedSocialAccountForm(request.POST)
            if social_form.is_valid():
                obj, _ = ConnectedSocialAccount.objects.update_or_create(
                    user=request.user,
                    platform=social_form.cleaned_data["platform"],
                    defaults={
                        "handle_or_name": social_form.cleaned_data["handle_or_name"],
                        "public_url": social_form.cleaned_data["public_url"],
                    },
                )
                messages.success(request, f"Saved {obj.platform.name} handle.")
                return redirect("creator_profiles:profile")
        elif action == "delete_social":
            acc = get_object_or_404(ConnectedSocialAccount, pk=request.POST.get("account_id"), user=request.user)
            acc.delete()
            messages.info(request, "Removed social handle.")
            return redirect("creator_profiles:profile")

    return render(
        request,
        "creator_profiles/profile.html",
        {
            "profile": profile,
            "profile_form": profile_form,
            "social_form": social_form,
            "social_accounts": social_accounts,
        },
    )
