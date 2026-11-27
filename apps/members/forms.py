from datetime import date

from django import forms

from .models import Member


class MemberRegistrationForm(forms.ModelForm):
    confirms_indigene = forms.BooleanField(
        label="I confirm that I am a Wase indigene (or applying on that basis).",
        error_messages={"required": "Please confirm this to continue."},
    )
    consent = forms.BooleanField(
        label="I agree that WASESA may store these details for membership administration.",
        error_messages={"required": "Consent is required to register."},
    )
    # Honeypot: real people never see or fill this field.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    class Meta:
        model = Member
        fields = ["full_name", "email", "phone", "category", "institution", "programme", "graduation_year", "community"]
        labels = {"full_name": "Full name", "graduation_year": "Year of graduation", "community": "Ward or community in Wase (optional)"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-check-input"
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"
        self.fields["category"].choices = [("", "Select your category")] + list(Member.Category.choices)
        self.fields["graduation_year"].widget.attrs.update({"min": 1960, "max": date.today().year, "placeholder": "e.g. 2024"})
        self.fields["website"].widget.attrs["class"] = "form-control"

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Invalid submission.")
        return ""

    def clean(self):
        data = super().clean()
        if data.get("category") == Member.Category.GRADUATE and not data.get("graduation_year"):
            self.add_error("graduation_year", "Graduates must provide their year of graduation.")
        year = data.get("graduation_year")
        if year and not (1960 <= year <= date.today().year):
            self.add_error("graduation_year", "Enter a valid year.")
        return data
