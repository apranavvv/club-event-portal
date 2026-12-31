from io import BytesIO

import qrcode
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .decorators import role_required
from .forms import EventForm, SignUpForm
from .models import Event, Registration


def signup(request):
    form = SignUpForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})


@never_cache
@login_required
def home(request):
    q = request.GET.get("q", "")
    events = Event.objects.filter(
        status=Event.Status.APPROVED,
        starts_at__gte=timezone.now(),
        title__icontains=q,
    )
    return render(request, "home.html", {"events": events, "q": q})


@never_cache
@login_required
def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk, status=Event.Status.APPROVED)
    reg = event.registrations.filter(student=request.user).first()
    return render(request, "event_detail.html", {"event": event, "reg": reg})


@role_required("organiser")
def create_event(request):
    form = EventForm(request.POST or None, request.FILES or None, user=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, "Event submitted for admin approval.")
        return redirect("home")
    return render(request, "event_form.html", {"form": form})


@role_required("student")
@require_POST
def register_event(request, pk):
    event = get_object_or_404(
        Event, pk=pk, status=Event.Status.APPROVED, starts_at__gte=timezone.now()
    )
    Registration.register(event, request.user)
    return redirect("event_detail", pk=pk)


@login_required
@require_POST
def cancel_registration(request, pk):
    get_object_or_404(Registration, event_id=pk, student=request.user).cancel()
    return redirect("event_detail", pk=pk)


@login_required
def qr_code(request, pk):
    reg = get_object_or_404(
        Registration,
        event_id=pk,
        student=request.user,
        status=Registration.Status.CONFIRMED,
    )
    url = request.build_absolute_uri(reverse("check_in", args=[reg.qr_token]))
    buffer = BytesIO()
    qrcode.make(url).save(buffer, format="PNG")
    return HttpResponse(buffer.getvalue(), content_type="image/png")


@never_cache
@role_required("organiser")
def check_in(request, token):
    reg = get_object_or_404(Registration, qr_token=token)
    organisers = reg.event.club.organisers
    if not (request.user.is_superuser or organisers.filter(pk=request.user.pk).exists()):
        raise PermissionDenied

    confirmed = reg.status == Registration.Status.CONFIRMED
    if request.method == "POST" and confirmed and not reg.attended_at:
        reg.attended_at = timezone.now()
        reg.save(update_fields=["attended_at"])
        return redirect("check_in", token=token)
    return render(request, "checkin.html", {"reg": reg, "confirmed": confirmed})
