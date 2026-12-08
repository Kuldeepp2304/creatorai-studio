from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from ai_tools.services.gemini_client import AIConfigurationError, AIGenerationError, AIQuotaExceededError
from ai_tools.services.script_service import generate_video_script
from content_ideas.models import ContentIdea
from creator_profiles.models import CreatorProfile

from .forms import ScriptWriterForm, VideoScriptEditForm
from .models import VideoScript


@login_required
@ratelimit(key="user", rate="15/m", method="POST", block=True)
def script_writer_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    source_idea = None
    from_idea_id = request.GET.get("from_idea") or request.POST.get("source_idea_id")
    if from_idea_id:
        source_idea = ContentIdea.objects.filter(pk=from_idea_id, user=request.user).first()

    initial = {
        "niche": profile.niche,
        "target_audience": profile.target_audience,
        "language": profile.primary_language or "English",
        "tone": profile.get_content_style_display(),
    }
    if source_idea:
        initial.update({
            "topic": source_idea.title,
            "niche": source_idea.niche or profile.niche,
            "target_audience": source_idea.target_audience or profile.target_audience,
            "duration": source_idea.suggested_duration or "60 seconds",
            "important_points": f"Concept: {source_idea.content_concept}\nHook: {source_idea.opening_hook}",
            "project": source_idea.project_id,
        })

    if request.method == "POST":
        form = ScriptWriterForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                res = generate_video_script(
                    user=request.user,
                    topic=cd["topic"],
                    niche=cd["niche"],
                    platform=cd["platform"],
                    script_format=cd["script_format"],
                    language=cd["language"],
                    duration=cd["duration"],
                    num_characters=cd["num_characters"],
                    target_audience=cd["target_audience"],
                    tone=cd["tone"],
                    script_style=cd["script_style"],
                    important_points=cd["important_points"],
                    things_to_avoid=cd["things_to_avoid"],
                )
                script_obj = VideoScript.objects.create(
                    user=request.user,
                    project=cd.get("project"),
                    source_idea=source_idea,
                    topic=cd["topic"],
                    niche=cd["niche"],
                    platform=cd["platform"],
                    script_format=cd["script_format"],
                    language=cd["language"],
                    duration=cd["duration"],
                    num_characters=cd["num_characters"],
                    target_audience=cd["target_audience"],
                    tone=cd["tone"],
                    script_style=cd["script_style"],
                    important_points=cd["important_points"],
                    things_to_avoid=cd["things_to_avoid"],
                    title=res.title[:255],
                    opening_hook=res.opening_hook,
                    full_script=res.full_script,
                    scene_breakdown=[s.model_dump() for s in res.scene_breakdown],
                    dialogues=res.dialogues,
                    character_personalities=res.character_personalities,
                    facial_expressions=res.facial_expressions,
                    camera_directions=res.camera_directions,
                    visual_suggestions=res.visual_suggestions,
                    bgm_suggestions=res.bgm_suggestions,
                    ending=res.ending,
                    cta=res.cta[:255],
                    raw_ai_data=res.model_dump(),
                )
                messages.success(request, "Script generated and saved!")
                return redirect("script_studio:detail", pk=script_obj.pk)
            except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                messages.error(request, str(exc))
    else:
        form = ScriptWriterForm(initial=initial, user=request.user)

    scripts_qs = VideoScript.objects.filter(user=request.user).select_related("project")
    paginator = Paginator(scripts_qs, 8)
    scripts_page = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "scripts/index.html",
        {"form": form, "scripts_page": scripts_page, "source_idea": source_idea},
    )


@login_required
def script_detail_view(request, pk):
    script = get_object_or_404(VideoScript, pk=pk, user=request.user)
    if request.method == "POST":
        form = VideoScriptEditForm(request.POST, instance=script, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Script changes saved!")
            return redirect("script_studio:detail", pk=script.pk)
    else:
        form = VideoScriptEditForm(instance=script, user=request.user)

    return render(request, "scripts/detail.html", {"script": script, "form": form})


@login_required
@require_POST
def delete_script_view(request, pk):
    script = get_object_or_404(VideoScript, pk=pk, user=request.user)
    script.delete()
    messages.info(request, "Script deleted.")
    return redirect("script_studio:index")
