from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Leave

class MemberForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "first_name", "role")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [c for c in User.Role.choices if c[0] != "ADMIN"]

class LeaveForm(forms.ModelForm):
    class Meta:
        model = Leave
        fields = ("start", "end", "reason")
        widgets = {
            "start": forms.DateInput(attrs={"type": "date"}),
            "end": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean(self):
        data = super().clean()
        start, end = data.get("start"), data.get("end")
        if start and end:
            if end < start:
                raise forms.ValidationError("End date is before start date.")
            old = Leave.objects.filter(user=self.user, start__lte=end, end__gte=start)
            if old.exclude(status="Rejected").exists():
                raise forms.ValidationError("You already have leave on these dates.")
        return data