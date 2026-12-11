from django import forms
from .models import Client, Contact
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ["name", "logo"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "logo": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }


class ContactForm(forms.ModelForm):
    clients = forms.ModelMultipleChoiceField(
        queryset=Client.objects.filter(is_delinked=False).order_by("name"),
        required=False,                       # optional: none, one or many
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Contact
        fields = ["clients", "first_name", "surname", "email"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "surname": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, client=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._fixed_client = client
        if client is not None:
            self.fields.pop("clients", None)
        elif self.instance.pk:
            # Keep already-linked clients selectable, even if archived
            self.fields["clients"].queryset = (
                Client.objects
                .filter(Q(is_delinked=False) | Q(contacts=self.instance))
                .distinct()
                .order_by("name")
            )

    def save(self, commit=True):
        contact = super().save(commit=commit)
        if self._fixed_client is not None:
            if commit:
                contact.clients.add(self._fixed_client)
            else:
                original_save_m2m = self.save_m2m

                def save_m2m():
                    original_save_m2m()
                    contact.clients.add(self._fixed_client)

                self.save_m2m = save_m2m
        return contact


class StaffLoginForm(AuthenticationForm):
    """
    Extends Django's AuthenticationForm to:
      - Style the username/password widgets
      - Accept email OR username as the identifier
      - Reject non-staff users with a clear error
    """
    username = forms.CharField(
        label="Username or Email",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "you@example.com or username",
            "autofocus": True,
            "autocomplete": "username",
        }),
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "••••••••",
            "autocomplete": "current-password",
        }),
    )

    error_messages = {
        **AuthenticationForm.error_messages,
        "not_staff": "This account does not have staff access.",
    }

    def clean(self):
        # Run Django's normal auth first (handles inactive, bad password, etc.)
        cleaned = super().clean()

        user = getattr(self, "user_cache", None)
        if user is not None and not user.is_staff:
            raise forms.ValidationError(
                self.error_messages["not_staff"],
                code="not_staff",
            )

        return cleaned
    