from django import forms
from django.contrib.auth.forms import AuthenticationForm

from apps.announcements.models import Announcement
from apps.events.models import Event
from apps.members.models import Member

from .models import LedgerEntry, LevyRecord, TrackerItem

DT_FORMAT = "%Y-%m-%dT%H:%M"
DT_INPUTS = [DT_FORMAT, "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"]


def style(form):
    for f in form.fields.values():
        w = f.widget
        if isinstance(w, forms.CheckboxInput):
            w.attrs["class"] = "form-check-input"
        elif isinstance(w, forms.Select):
            w.attrs["class"] = "form-select"
        else:
            w.attrs["class"] = "form-control"


class PortalAuthForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style(self)

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError("This portal is for authorised officers only.", code="not_staff")


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["title", "category", "summary", "body", "published_at", "is_pinned", "is_published", "is_demo"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 8}),
            "summary": forms.Textarea(attrs={"rows": 2}),
            "published_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DT_FORMAT),
        }
        labels = {"is_demo": "Mark as sample / demonstration content", "is_published": "Published", "is_pinned": "Pin to top"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["published_at"].input_formats = DT_INPUTS
        style(self)


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["title", "kind", "summary", "description", "start", "end", "venue", "is_published", "is_demo"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 6}),
            "summary": forms.Textarea(attrs={"rows": 2}),
            "start": forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DT_FORMAT),
            "end": forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DT_FORMAT),
        }
        labels = {"is_demo": "Mark as sample / demonstration content", "is_published": "Published"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for n in ("start", "end"):
            self.fields[n].input_formats = DT_INPUTS
        style(self)

    def clean(self):
        data = super().clean()
        if data.get("start") and data.get("end") and data["end"] < data["start"]:
            self.add_error("end", "The end time cannot be before the start time.")
        return data


class LedgerForm(forms.ModelForm):
    class Meta:
        model = LedgerEntry
        fields = ["date", "kind", "category", "description", "amount", "is_demo"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}
        labels = {"is_demo": "Mark as sample / demonstration figure"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style(self)

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount <= 0:
            raise forms.ValidationError("Enter an amount greater than zero.")
        return amount


class LevyForm(forms.ModelForm):
    class Meta:
        model = LevyRecord
        fields = ["member", "label", "amount_due", "amount_received", "due_date", "is_demo"]
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}
        labels = {"is_demo": "Mark as sample / demonstration figure"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["member"].queryset = Member.objects.filter(status=Member.Status.APPROVED)
        style(self)

    def clean(self):
        data = super().clean()
        due, got = data.get("amount_due"), data.get("amount_received")
        if due is not None and due <= 0:
            self.add_error("amount_due", "Enter an amount greater than zero.")
        if due is not None and got is not None and got > due:
            self.add_error("amount_received", "The amount received cannot exceed the amount due.")
        if got is not None and got < 0:
            self.add_error("amount_received", "Amount cannot be negative.")
        return data


class TrackerForm(forms.ModelForm):
    class Meta:
        model = TrackerItem
        fields = ["title", "category", "detail", "status", "due_date", "is_demo"]
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"), "detail": forms.Textarea(attrs={"rows": 4})}
        labels = {"is_demo": "Mark as sample / demonstration item"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style(self)
