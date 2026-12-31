import uuid

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.utils import timezone


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        ORGANISER = "organiser", "Club organiser"
        ADMIN = "admin", "Admin"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)


class Club(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    organisers = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="clubs", blank=True
    )

    def __str__(self):
        return self.name


class Event(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending approval"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="events")
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    starts_at = models.DateTimeField()
    venue = models.CharField(max_length=150)
    seat_limit = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    poster = models.ImageField(upload_to="posters/", blank=True)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["starts_at"]

    def __str__(self):
        return self.title

    def seats_left(self):
        taken = self.registrations.filter(status=Registration.Status.CONFIRMED).count()
        return max(self.seat_limit - taken, 0)


class Registration(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        WAITLISTED = "waitlisted", "Waitlisted"
        CANCELLED = "cancelled", "Cancelled"

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="registrations"
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="registrations",
    )
    status = models.CharField(max_length=10, choices=Status.choices)
    qr_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    joined_at = models.DateTimeField(default=timezone.now)  # waitlist order
    attended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["event", "student"], name="one_registration_per_student"
            )
        ]

    def __str__(self):
        return f"{self.student} - {self.event} ({self.status})"

    @classmethod
    @transaction.atomic
    def register(cls, event, student):
        # Lock the event row so two requests can't both take the last seat.
        event = Event.objects.select_for_update().get(pk=event.pk)
        if event.status != Event.Status.APPROVED:
            raise ValueError("Event is not open for registration")

        reg = cls.objects.filter(event=event, student=student).first()
        if reg and reg.status != cls.Status.CANCELLED:
            return reg

        reg = reg or cls(event=event, student=student)
        reg.status = (
            cls.Status.CONFIRMED if event.seats_left() else cls.Status.WAITLISTED
        )
        reg.joined_at = timezone.now()
        reg.save()
        return reg

    @transaction.atomic
    def cancel(self):
        event = Event.objects.select_for_update().get(pk=self.event_id)
        self.refresh_from_db()
        if self.status == self.Status.CANCELLED:
            return

        freed_seat = self.status == self.Status.CONFIRMED
        self.status = self.Status.CANCELLED
        self.save(update_fields=["status"])

        if freed_seat and event.seats_left():
            next_in_line = (
                event.registrations.filter(status=self.Status.WAITLISTED)
                .order_by("joined_at", "pk")
                .first()
            )
            if next_in_line:
                next_in_line.status = self.Status.CONFIRMED
                next_in_line.save(update_fields=["status"])
