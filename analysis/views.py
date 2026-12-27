import mimetypes
import re
from pathlib import Path

from django.conf import settings
from django.http import HttpResponse, JsonResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from .forms import ProfileForm, VideoForm
from .models import Analysis
from .pose import PoseError
from .services import analyze_video

SAMPLE_PROGRESS = [("Jul 1", 65), ("Jul 8", 72), ("Jul 15", 78), ("Jul 22", 85)]
JOINT_COLORS = {"shoulder": "#60a5fa", "elbow": "#4ade80", "hip": "#facc15", "spine": "#f87171"}


@ensure_csrf_cookie
@require_GET
def home(request):
    return render(request, "home.html", {"form": ProfileForm()})


@require_POST
def analyze(request):
    profile, upload = ProfileForm(request.POST), VideoForm(request.POST, request.FILES)
    if not (profile.is_valid() and upload.is_valid()):
        problems = {**profile.errors, **upload.errors}
        message = " ".join(f"{name.replace('_', ' ').title()}: {errors[0]}" for name, errors in problems.items())
        return JsonResponse({"error": message}, status=400)
    if not request.session.session_key:
        request.session.create()
    item = Analysis(
        session_key=request.session.session_key, profile=profile.cleaned_data,
        video=upload.cleaned_data["video"],
    )
    item.video.save(item.video.name, item.video.file, save=False)
    try:
        for name, value in analyze_video(item.video.path, item.profile).items():
            setattr(item, name, value)
        item.save()
    except PoseError as error:
        item.video.delete(save=False)
        return JsonResponse({"error": str(error)}, status=422)
    except Exception:
        item.video.delete(save=False)
        raise
    return JsonResponse({"url": reverse("results", args=[item.pk])})


def _owned(request, pk):
    return get_object_or_404(Analysis, pk=pk, session_key=request.session.session_key or "")


def _donut(score, colors):
    return {"score": score, "color": colors[0] if score >= 80 else colors[1] if score >= 50 else colors[2]}


@require_GET
def results(request, pk):
    item = _owned(request, pk)
    history = Analysis.objects.filter(
        session_key=item.session_key, created_at__lte=item.created_at
    ).values_list("created_at", "total_score")
    progress = SAMPLE_PROGRESS + [(timezone.localtime(at).strftime("%b %d"), score) for at, score in history]
    joints = []
    for name, color in JOINT_COLORS.items():
        data = item.joint_scores[name]
        percent = round(100 * data["score"] / data["max"])
        risk = 100 - percent
        joints.append({**data, "name": name.title(), "color": color, "percent": percent, "risk": risk,
                       "level": "danger" if risk > 50 else "warning" if risk > 30 else "success"})
    total = item.total_score
    return render(request, "results.html", {
        "item": item,
        "joints": joints,
        "verdict": "🌟 Excellent Performance!" if total >= 80 else "👍 Good Performance" if total >= 60
        else "⚙️ Needs Improvement" if total >= 40 else "💪 Keep Training",
        "donuts": [
            ("Technique Score", _donut(total, ("#4ade80", "#facc15", "#f87171"))),
            ("Fitness Potential", _donut(item.fitness_potential, ("#60a5fa", "#3b82f6", "#2563eb"))),
        ],
        "progress": {"labels": [p[0] for p in progress], "scores": [p[1] for p in progress]},
    })


def _ranged_file(request, path):
    """Serve a video with HTTP Range support so the player can seek."""
    size = path.stat().st_size
    start, end = 0, size - 1
    match = re.fullmatch(r"bytes=(\d*)-(\d*)", request.headers.get("Range", ""))
    partial = bool(match and any(match.groups()))
    if partial:
        first, last = match.groups()
        if first:
            start = int(first)
            end = min(int(last), end) if last else end
        else:
            start = max(size - int(last), 0)
        if start > end:
            return HttpResponse(status=416, headers={"Content-Range": f"bytes */{size}"})

    def chunks():
        with path.open("rb") as handle:
            handle.seek(start)
            left = end - start + 1
            while left and (data := handle.read(min(65536, left))):
                left -= len(data)
                yield data

    response = StreamingHttpResponse(
        chunks(), status=206 if partial else 200,
        content_type=mimetypes.guess_type(path.name)[0] or "video/mp4",
    )
    response["Accept-Ranges"] = "bytes"
    response["Content-Length"] = end - start + 1
    if partial:
        response["Content-Range"] = f"bytes {start}-{end}/{size}"
    return response


@require_GET
def user_video(request, pk):
    return _ranged_file(request, Path(_owned(request, pk).video.path))


@require_GET
def reference_video(request, number):
    path = settings.BASE_DIR / "static" / "videos" / f"ref{number}.mp4"
    if not path.is_file():
        return HttpResponse(status=404)
    return _ranged_file(request, path)
