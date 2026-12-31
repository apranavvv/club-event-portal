from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Event, User


class SignUpForm(UserCreationForm):
    # "role" is left out on purpose, so everyone who signs up is a student.
    class Meta:
        model = User
        fields = ["username", "email"]


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["club", "title", "description", "starts_at", "venue", "seat_limit", "poster"]
        widgets = {"starts_at": forms.DateTimeInput(attrs={"type": "datetime-local"})}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        # Organisers can only post events for their own clubs.
        self.fields["club"].queryset = user.clubs.all()
