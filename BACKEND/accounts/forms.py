from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser


CHAMPS_UTILISATEUR = {
    "username": forms.TextInput(attrs={"class": "form-control"}),
    "email": forms.EmailInput(attrs={"class": "form-control"}),
    "first_name": forms.TextInput(attrs={"class": "form-control"}),
    "last_name": forms.TextInput(attrs={"class": "form-control"}),
    "telephone": forms.TextInput(attrs={"class": "form-control"}),
    "photo": forms.ClearableFileInput(attrs={"class": "form-control"}),
}


class BootstrapPasswordMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update({"class": "form-control"})
        self.fields["password2"].widget.attrs.update({"class": "form-control"})


class InscriptionUtilisateurForm(BootstrapPasswordMixin, UserCreationForm):
    role = forms.ChoiceField(
        choices=[("participant", "Participant"), ("organisateur", "Organisateur")],
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = CustomUser
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "telephone",
            "photo",
            "password1",
            "password2",
        ]
        widgets = CHAMPS_UTILISATEUR


class ProfilForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ["first_name", "last_name", "email", "telephone", "photo"]
        widgets = {
            cle: CHAMPS_UTILISATEUR[cle]
            for cle in ["first_name", "last_name", "email", "telephone", "photo"]
        }


class UtilisateurCreationForm(BootstrapPasswordMixin, UserCreationForm):
    class Meta:
        model = CustomUser
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "telephone",
            "photo",
            "is_active",
            "password1",
            "password2",
        ]
        widgets = {
            **CHAMPS_UTILISATEUR,
            "role": forms.Select(attrs={"class": "form-select"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class UtilisateurModificationForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "telephone",
            "photo",
            "is_active",
        ]
        widgets = {
            **CHAMPS_UTILISATEUR,
            "role": forms.Select(attrs={"class": "form-select"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
