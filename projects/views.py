from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from captions.models import Caption, HashtagCollection
from content_calendar.models import ContentCalendar
from content_ideas.models import ContentIdea
from script_studio.models import VideoScript
from seo_studio.models import SEOResult
from subscriptions.models import Subscription
from thumbnail_studio.models import ThumbnailProject

from .forms import ContentProjectForm
from .models import ContentProject


@login_required
def projects_index_view(request):
    subscription, _ = Subscription.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ContentProjectForm(request.POST)
        if form.is_valid():
            current_count = ContentProject.objects.filter(user=request.user).count()
            if current_count >= subscription.monthly_project_limit:
                messages.warning(
                    request,
                    f"Project limit reached ({subscription.monthly_project_limit}) for your {subscription.get_plan_display()} plan.",
                )
            else:
                proj = form.save(commit=False)
                proj.user = request.user
                proj.save()
                messages.success(request, f"Project '{proj.title}' created!")
                return redirect("projects:index")
    else:
        form = ContentProjectForm()

    q = (request.GET.get("q") or "").strip()
    folder = (request.GET.get("folder") or "").strip()
    status = (request.GET.get("status") or "").strip()

    projects = ContentProject.objects.filter(user=request.user)
    if q:
        projects = projects.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(category__icontains=q))
    if folder:
        projects = projects.filter(folder_name=folder)
    if status:
        projects = projects.filter(status=status)

    folders = list(
        ContentProject.objects.filter(user=request.user).values_list("folder_name", flat=True).distinct()
    )
    return render(
        request,
        "projects/index.html",
        {
            "form": form,
            "projects": projects,
            "folders": folders,
            "selected_folder": folder,
            "selected_status": status,
            "q": q,
        },
    )


@login_required
def project_detail_view(request, pk):
    project = get_object_or_404(ContentProject, pk=pk, user=request.user)
    if request.method == "POST":
        form = ContentProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, "Project updated.")
            return redirect("projects:detail", pk=project.pk)
    else:
        form = ContentProjectForm(instance=project)

    return render(
        request,
        "projects/detail.html",
        {
            "project": project,
            "form": form,
            "ideas": ContentIdea.objects.filter(user=request.user, project=project),
            "scripts": VideoScript.objects.filter(user=request.user, project=project),
            "seo_results": SEOResult.objects.filter(user=request.user, project=project),
            "captions_list": Caption.objects.filter(user=request.user, project=project),
            "thumbnails": ThumbnailProject.objects.filter(user=request.user, project=project),
            "calendars": ContentCalendar.objects.filter(user=request.user, project=project),
        },
    )


@login_required
@require_POST
def delete_project_view(request, pk):
    project = get_object_or_404(ContentProject, pk=pk, user=request.user)
    project.delete()
    messages.info(request, "Project deleted.")
    return redirect("projects:index")


@login_required
def saved_content_view(request):
    q = (request.GET.get("q") or "").strip()
    content_type = (request.GET.get("type") or "all").strip()

    ideas = ContentIdea.objects.filter(user=request.user, is_saved=True)
    scripts = VideoScript.objects.filter(user=request.user)
    seo_results = SEOResult.objects.filter(user=request.user)
    captions_list = Caption.objects.filter(user=request.user)
    hashtags_list = HashtagCollection.objects.filter(user=request.user)
    thumbnails = ThumbnailProject.objects.filter(user=request.user)

    if q:
        ideas = ideas.filter(Q(title__icontains=q) | Q(topic__icontains=q) | Q(idea_description__icontains=q))
        scripts = scripts.filter(Q(title__icontains=q) | Q(topic__icontains=q) | Q(full_script__icontains=q))
        seo_results = seo_results.filter(Q(topic__icontains=q) | Q(description__icontains=q))
        captions_list = captions_list.filter(Q(topic__icontains=q) | Q(selected_caption__icontains=q))
        hashtags_list = hashtags_list.filter(Q(topic__icontains=q) | Q(all_hashtags_text__icontains=q))
        thumbnails = thumbnails.filter(Q(topic__icontains=q) | Q(selected_headline__icontains=q))

    return render(
        request,
        "projects/saved_content.html",
        {
            "q": q,
            "content_type": content_type,
            "ideas": ideas[:20] if content_type in ("all", "ideas") else [],
            "scripts": scripts[:20] if content_type in ("all", "scripts") else [],
            "seo_results": seo_results[:20] if content_type in ("all", "seo") else [],
            "captions_list": captions_list[:20] if content_type in ("all", "captions") else [],
            "hashtags_list": hashtags_list[:20] if content_type in ("all", "hashtags") else [],
            "thumbnails": thumbnails[:20] if content_type in ("all", "thumbnails") else [],
        },
    )
